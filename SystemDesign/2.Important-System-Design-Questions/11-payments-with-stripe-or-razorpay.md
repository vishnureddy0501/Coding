# 11 — Payments with Stripe or Razorpay ★★★★★

Stripe/Razorpay collects the card, UPI, or bank details. **Your backend still owns the business decision:** what the user is buying, the correct amount, whether an order is paid, and whether a refund is allowed.

Never trust “payment successful” sent directly by the frontend. Confirm from a verified gateway webhook (and, when needed, a server-to-server status fetch).

## 1. Who owns what?

| Gateway owns | Your application owns |
| --- | --- |
| Card / UPI entry screen and sensitive payment details | Order, product/ticket, correct price, access/fulfilment |
| Charging, payment method authentication, payment status | Your payment records, refunds requested by users/admins |
| Gateway payment/order IDs | Mapping gateway IDs to your order/user |

Do **not** store card number, CVV, bank/UPI credentials, or gateway secret key in your database. Use the gateway checkout UI/SDK and keep the secret key only on the backend.

## 2. Keep these collections/tables

Your existing business entity can be called `orders`, `bookings`, or `subscriptions`. Below, it is called `orders`.

```text
orders
├── id
├── user_id
├── status                 # payment_pending | paid | cancelled | refunded
└── created_at

payments                  # one logical payment for an order
├── id
├── order_id
├── provider               # stripe | razorpay
├── provider_reference     # Stripe PaymentIntent ID / Razorpay Order ID
├── provider_payment_id    # actual completed payment ID, nullable initially
├── amount_minor           # 49900 means ₹499.00 if currency has 2 decimals
├── currency               # INR, USD, ...
├── status                 # created | pending | succeeded | failed | cancelled
├── idempotency_key        # unique: protects a retry of creation
├── failure_code, failure_message  # nullable
└── created_at, updated_at

refunds                   # one row for each full or partial refund request
├── id, payment_id
├── provider_refund_id
├── amount_minor, currency
├── status                 # requested | pending | succeeded | failed | cancelled
├── reason
├── idempotency_key        # unique
└── requested_by, created_at, updated_at

webhook_events            # audit + duplicate protection
├── id
├── provider
├── provider_event_id      # unique with provider
├── event_type
├── payload_json           # keep only safe payload needed for audit
├── status                 # received | processed | failed
├── processed_at, error
└── received_at

outbox_events             # optional but strongly recommended
├── id, event_type, payload_json
├── status                 # pending | sent
└── created_at
```

Important database rules:

```text
UNIQUE(payments.idempotency_key)
UNIQUE(provider, provider_reference)
UNIQUE(provider, provider_payment_id)       # when present
UNIQUE(webhook_events.provider, provider_event_id)
UNIQUE(refunds.idempotency_key)
```

### Why each one exists

- `orders`: the thing the user wants to buy. Payment status is not the whole business order.
- `payments`: your reliable mapping from an order to Stripe/Razorpay.
- `refunds`: refunds are asynchronous and can fail; never represent them with only `orders.refunded = true`.
- `webhook_events`: gateways can retry and can deliver events out of order. Store/deduplicate them.
- `outbox_events`: lets you send email, grant access, or issue a ticket **after** your database commit without losing the event.

## 3. Payment status is different from order status

```text
Order:   payment_pending ──> paid ──> fulfilled
                           └──> cancelled

Payment: created → pending → succeeded
                     └──→ failed / cancelled

Refund:  requested → pending → succeeded
                        └──→ failed / cancelled
```

An order becomes `paid` only after the gateway reports a final successful/captured payment. Then fulfil the order (create ticket, enable subscription, etc.).

## 4. Create-payment flow

```text
1. Client says: “I want to pay for order O101.”
2. Backend loads O101 and calculates price from its own database.
3. Backend creates a local payments row: status = created.
4. Backend creates a Stripe PaymentIntent / Razorpay Order using an idempotency key.
5. Save the returned provider reference in payments.
6. Send only safe checkout details/reference to the frontend.
7. Frontend completes payment using the gateway SDK/UI.
8. Gateway sends webhook → backend verifies it → backend confirms payment.
```

The frontend must never decide the amount. A user can change frontend values in the browser; the backend must calculate `amount_minor` from the product/order stored in the database.

## 5. Webhook is the source of truth

```text
Gateway → POST /webhooks/stripe-or-razorpay
             ↓
1. Verify webhook signature using the raw request body + webhook secret.
2. Insert webhook event using provider_event_id (duplicate insert = ignore safely).
3. In one DB transaction, lock/read the related payment.
4. Move payment/order only to the valid next state.
5. Insert an outbox event such as payment_succeeded.
6. Return a quick 2xx response. A worker later sends email/creates ticket.
```

The “success page” after checkout is useful for UX, but it is not proof of payment. Razorpay recommends webhooks for automation and says instant user-facing confirmation can be supplemented with an API fetch; validate callback/webhook signatures. [Razorpay integration guidance](https://razorpay.com/docs/server-integration/python/test-app/)

Gateways can send the same webhook more than once. The unique `provider_event_id` makes processing **idempotent**: the first request changes state; later copies do nothing.

## 6. Retry rules

### Client retries “Pay” button

Reuse the same local payment and idempotency key. Return its existing provider reference; do not create another charge.

### Backend timeout while creating a payment

The result is **unknown**, not automatically failed. Retry the same provider request with the same idempotency key, or fetch the provider object using the saved reference. Stripe supports idempotency keys for safe retries of create/update requests. [Stripe idempotency docs](https://docs.stripe.com/api/idempotent_requests)

### Payment declined

Mark that payment `failed` after verified gateway status. Let the user choose another payment method. Do not automatically keep charging their card.

### Temporary gateway/network failure

Retry only safe server-to-server operations with exponential backoff and jitter:

```text
wait ~1 second → ~2 seconds → ~4 seconds → stop after a small limit
```

Use the same idempotency key for every retry. Retry network timeouts, `429`, and temporary `5xx` errors—not invalid request errors or a user’s payment decline.

## 7. Refund flow

```text
1. Check your refund policy and that payment is succeeded/captured.
2. Calculate refundable amount from your DB.
3. In one transaction, create refunds(status = requested) with a new idempotency key.
4. Call gateway refund API using the original payment reference.
5. Save gateway refund ID and move refund to pending.
6. Webhook/API fetch confirms succeeded or failed.
7. Only then update business state: refunded / partially_refunded.
```

Before creating a refund, ensure:

```text
sum(successful or pending refunds) + requested amount <= original paid amount
```

This prevents two simultaneous support requests from refunding more than the user paid. Partial refunds mean multiple `refunds` rows are valid. Stripe supports full and partial refunds up to the remaining refundable amount. [Stripe refunds docs](https://docs.stripe.com/api/refunds/create)

Do not call the refund API twice after a timeout. Reuse the same refund idempotency key, then look up the gateway refund status.

## 8. Circuit breaker: when and why

A circuit breaker wraps calls from **your backend to the payment gateway**.

```text
closed:    calls flow normally
open:      gateway has repeatedly failed → fail fast; do not send more calls briefly
half-open: after a short wait, allow one test call
```

Example policy: after several temporary failures in one minute, open the breaker for 30 seconds. Show “Payments are temporarily unavailable. Please try again shortly.”

Important: an open circuit breaker does **not** mean an existing payment failed. Existing payments may still succeed through the gateway. Keep them `pending` and reconcile them later.

Use it for payment creation, payment-status fetches, and refunds. Do not use it to reject/ignore incoming webhooks.

## 9. Reconciliation job (production must-have)

Even good webhooks can be delayed, misconfigured, or temporarily missed.

Every few minutes, run a job for old `created`/`pending` payments and refunds:

```text
1. Fetch current status from Stripe/Razorpay using provider reference.
2. Compare gateway status with your local status.
3. Apply the same idempotent state-update logic.
4. Alert when a payment stays pending too long or amounts do not match.
```

This is your safety net for “customer paid but my app did not update.”

## 10. Security checklist

- Keep gateway secret keys and webhook secrets in AWS Parameter Store/Secrets Manager, never frontend code or Git.
- Use HTTPS for checkout and webhook endpoints.
- Verify every webhook signature before parsing/processing it.
- Store money as an integer in the smallest currency unit; never use floating-point amounts.
- Check provider reference, amount, currency, and expected order before marking an order paid.
- Restrict refund APIs to authorised admin/support users and keep an audit record.
- Redact secrets and sensitive payment details from logs.
- Use gateway test mode and test success, failure, duplicate webhook, delayed webhook, timeout, and refund scenarios before production.

## 11. The simple production answer

> My backend creates a local payment record before calling Stripe/Razorpay and uses an idempotency key. The frontend only opens the gateway checkout; it never confirms payment itself. A verified, deduplicated webhook changes payment and order status in one database transaction. Refunds have their own records and lifecycle. I use exponential-backoff retries only for safe temporary failures, a circuit breaker to stop hammering an unavailable gateway, and a reconciliation job to repair missed or delayed webhook updates.

## Quick check

**Can I mark an order paid when the frontend says success?**  
No. Treat it as a display hint. Confirm through a verified webhook or backend API status fetch.

**Why is a refund its own collection?**  
It can be partial, pending, failed, retried, and audited separately from the original payment.

**What is the first action after a timeout from the gateway?**  
Treat the result as unknown. Reuse the idempotency key or fetch the provider status; do not create a second charge.
