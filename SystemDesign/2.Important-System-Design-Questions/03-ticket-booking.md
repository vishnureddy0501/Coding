# 03 — Design Ticket / Seat Booking ★★★★★

The main problem is simple: **many users can click the last seat at the same time, but only one may buy it.**

Correctness matters more than speed. It is better to show “seat no longer available” than sell it twice.

## 1. Scope

- Show available seats for one show.
- Hold selected seats for a few minutes.
- Take payment and confirm the booking.
- Release seats after failed, abandoned, or cancelled payment.
- Send confirmation after a successful booking.

We are booking a seat **for a particular show**, not a permanent venue seat. `A1` can be booked for the 6 PM show and still be available for the 9 PM show.

## 2. Seat states

```text
available ── hold ──> held ── payment succeeds ──> booked
    ▲                    │                               │
    └── hold expires / payment fails ─────────────────────┘ cancellation (if allowed)
```

| State | Meaning |
| --- | --- |
| `available` | Anyone can try to hold it. |
| `held` | Temporarily reserved for one booking. Has a timeout. |
| `booked` | Payment succeeded. Nobody else can buy it. |

## 3. Data model

```text
venues(id, name, city)
seats(id, venue_id, row_label, seat_number)

movies(id, title, duration_minutes)
shows(id, movie_id, venue_id, starts_at)
bookings(id, user_id, show_id, status, created_at)

show_seats(
  show_id, seat_id, status,
  hold_until, booking_id, price
)

payments(
  id, booking_id, provider, provider_payment_id,
  amount, currency, status, idempotency_key, created_at
)
```

The relationship is:

```text
Venue → physical seats
   │
   └── Show (one movie at one time)

Show + physical seat → show_seats
```

- `seats` is the physical seating layout, for example seat `A1` in a venue.
- `shows` is one movie at one time in one venue.
- `show_seats` is that physical seat's availability **for one particular show**. This is where it becomes `held` or `booked`; `seats` itself is never booked.
- `booking_id` is empty while available; it points to the booking while the seat is held or booked.
- `bookings` is one purchase attempt. It groups one or more selected seats for one user and show.
- `payments` stores the payment attempt for a booking. A client retry reuses the same payment row and idempotency key, so the provider does not charge twice.

Create one `show_seats` row for every seat in the show's venue when the show is created.

For a multiplex later, add `auditoriums` and change `venue_id` on `seats` and `shows` to `auditorium_id`. It is not needed for this first design.

```text
PRIMARY KEY(show_id, seat_id)
UNIQUE(payments.provider, payments.provider_payment_id)
```

That one row is the final source of truth for whether a seat can be sold.

### How one booking connects to seats and payment

```text
Booking B101 (user, show)
   ├── show_seat: A1, status = booked, booking_id = B101
   ├── show_seat: A2, status = booked, booking_id = B101
   └── payment: status = succeeded, booking_id = B101
```

## 4. APIs

```http
GET  /shows/{showId}/seats
POST /shows/{showId}/holds
     { "seatIds": ["seat-uuid-1", "seat-uuid-2"] }

POST /bookings/{bookingId}/pay
POST /payments/webhook
POST /bookings/{bookingId}/cancel
```

The hold response includes `bookingId` and `holdUntil`. The UI should display a countdown such as “Pay within 5:00”.

## 5. High-level design

```text
Client → Booking API → PostgreSQL          ← final seat truth
                         │
                         ├── Payment provider
                         │       └── webhook → Booking API
                         │
                         └── Outbox / queue → confirmation worker → email/SMS
```

- PostgreSQL decides who owns the seat.
- The payment provider decides whether money was paid.
- A queue sends notifications later; email failure must not undo a valid booking.

## 6. Hold seats safely (most important part)

When the user clicks **Continue**, create a pending booking and attempt to hold every requested seat in one database transaction. The API receives seat IDs; `A1` is only the label shown to the user.

```sql
UPDATE show_seats
SET status = 'held',
    hold_until = now() + interval '5 minutes',
    booking_id = :booking_id
WHERE show_id = :show_id
  AND seat_id = :seat_id
  AND (status = 'available' OR (status = 'held' AND hold_until < now()));
```

For multiple seats, run this for every seat in the **same transaction**.

```text
All requested rows updated → commit → hold succeeds
Even one row not updated   → rollback → tell user that a seat is unavailable
```

Why this works: the conditional update is atomic. When two users attempt `A1`, only one update changes the row. The other update changes zero rows.

Do not rely on only the UI, Redis, or “check then update” logic. They can all race under concurrent requests.

## 7. Payment and confirmation

Do **not** keep a database transaction open while waiting for the payment provider. Payment is an external network call and can be slow.

```text
1. Hold seats + create booking(status = `payment_pending`) in one DB transaction.
2. Create a `payments` row with status `initiated`, then call the payment provider with its idempotency key.
3. Provider sends payment success/failure webhook.
4. Webhook transaction updates the payment, booking, and seats.
5. After commit, publish booking-confirmed event for email/SMS.
```

On a successful webhook, lock/read the booking and update only if it is still the same pending booking:

```text
booking: payment_pending → confirmed
its show_seats: held by this booking → booked
payment: initiated → succeeded
```

If the same webhook arrives again, it finds an already confirmed booking and does nothing. This is **idempotency**.

## 8. Important failure cases

| Case | What should happen |
| --- | --- |
| Two users select one seat | One atomic hold succeeds; the other user sees unavailable. |
| User closes the page | Hold expires after 5 minutes; scheduled cleanup releases it. |
| Payment fails | Mark booking `payment_failed`; release only seats held by that booking. |
| Payment request is retried | Reuse the same idempotency key so the provider does not charge twice. |
| Webhook arrives twice | Process once; later copies are harmless. |
| Webhook arrives after hold expired | Do not sell a seat that may belong to another user. Mark for refund/manual handling; choose a hold time long enough to make this rare. |
| Email/SMS fails | Keep booking confirmed; retry notification from the queue. |
| User cancels a confirmed ticket | Follow refund policy, mark booking cancelled, then release the seat only when your business rule allows it. |

### Release expired holds

Run a small scheduled job every minute:

```sql
UPDATE show_seats
SET status = 'available', hold_until = NULL, booking_id = NULL
WHERE status = 'held' AND hold_until < now();
```

Always make state changes using a condition in the database, not based only on an earlier read.

## 9. Scaling

Start with PostgreSQL and transactions. This handles a lot of traffic correctly.

- Cache `GET /shows/{id}/seats` in Redis only as a fast display hint.
- Always re-check availability in PostgreSQL when creating a hold.
- Partition/shard later by `show_id` if one database becomes too large.
- Put a virtual waiting room/rate limit in front of a blockbuster sale to protect the database.
- Use a queue/outbox for confirmation, analytics, and audit events—not for the final seat decision.

## 10. Good interview answer

> I model availability per show and seat, not just per venue seat. A user first gets a five-minute hold. PostgreSQL performs a conditional update inside one transaction, so two users cannot hold the same seat. Payment happens outside the database transaction. The payment webhook confirms the booking and changes only that booking’s held seats to booked. Idempotency keys protect payment retries and duplicate webhooks. A cleanup job releases expired holds, while notifications run asynchronously after the booking transaction commits.

## Quick check

**What actually prevents double booking?**  
The atomic conditional database update/transaction on the `show_seats` row.

**Why is Redis not the final truth?**  
Cache values can be stale or lost. PostgreSQL provides the transaction and conditional write needed to decide one winner.

**Why keep payment outside the transaction?**  
Network calls can be slow or fail. Holding database locks during payment would block other users and reduce reliability.
