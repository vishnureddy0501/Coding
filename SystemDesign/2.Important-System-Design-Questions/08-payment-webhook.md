# 08 — Design Payment and Webhook Handling ★★★★★

## Requirements

- Create payment for an order.
- Handle provider webhook safely.
- Never double charge or double mark an order paid.
- Keep audit history.

## Core flow

```text
Client → API creates pending payment
Client → payment provider
Provider → POST /webhooks/payment
Webhook API → verify signature → DB → queue/outbox
```

Do not trust the frontend “payment succeeded” message as final truth. Provider webhook or provider verification is authoritative.

## Data

```text
payments(id, order_id, provider_payment_id unique, status, amount)
webhook_events(provider_event_id unique, payload, received_at)
```

## Webhook handler

```text
1. Verify provider signature.
2. Insert provider_event_id (unique).
3. If duplicate insert fails, return 200: already handled.
4. Update payment/order in a DB transaction.
5. Write outbox event for invoice/notification.
6. Return 2xx quickly.
```

Providers retry webhooks, so duplicate events are normal.

## Idempotency for payment creation

Client may time out then retry `POST /payments`.

```text
Idempotency-Key: same-key-on-retry
```

Store the key/result. Return the first payment result instead of creating another provider payment.

## Check yourself

1. Why verify webhook signature?
2. Why return 200 for duplicate known event?
3. Why do payments need idempotency key?

### Answers

1. Anyone could otherwise pretend to be the payment provider.
2. It stops provider retries; the event has already been safely handled.
3. Client retries must not create multiple payments/charges.
