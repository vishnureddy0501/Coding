# 05 — Background jobs, queues, and Kafka

Do not make a user wait for slow non-critical work.

```text
User creates order
       ↓
API saves order and returns success
       ↓
Queue/event
       ↓
Worker sends email, invoice, analytics
```

## Database job table vs message broker

| Use a database job table | Use a queue/Kafka |
|---|---|
| Simple app, low volume | High throughput |
| One/few workers | Many independent consumers |
| Tasks are internal | Need event replay/streaming |
| You want least infrastructure | Services must be loosely coupled |

A database-backed worker is valid asynchronous design. Do not add Kafka just because “real systems use Kafka.”

## Queue vs Kafka

| Queue (SQS/RabbitMQ) | Kafka |
|---|---|
| One job handled by one worker | Event stream read by many consumer groups |
| Task disappears after acknowledgement | Events retained and replayable |
| Good for email/image processing | Good for analytics, audit, many services |

## Delivery guarantees

| Type | Meaning | Risk |
|---|---|---|
| At-most-once | Never retry | Can lose message |
| At-least-once | Retry until acknowledged | Duplicate message possible |
| Exactly-once | Very hard end-to-end | Usually use idempotency instead |

Most systems use **at-least-once + idempotent consumer**.

## Retry and DLQ

```text
Worker fails
  → retry after delay
  → retry again with exponential backoff
  → after limit, send to DLQ
```

### Exponential backoff

**Exponential backoff** means waiting longer after every failed retry instead of retrying immediately.

```text
1st failure → wait 1 second
2nd failure → wait 2 seconds
3rd failure → wait 4 seconds
4th failure → wait 8 seconds
```

Why? If an email provider or another service is temporarily down, thousands of immediate retries make the outage worse. Waiting gives that service time to recover and reduces pressure on it.

Never retry a permanently invalid message forever.

## Transactional outbox

Problem:

```text
Save order in DB succeeds
Publish “order created” fails
```

Solution: in the same DB transaction, save order **and** outbox event. A worker reads unsent outbox rows and publishes them.

The worker can publish the same event twice. For example, it sends `order_created`, then crashes before marking that outbox row as sent. On restart, it sends `order_created` again.

The consumer must be **idempotent**: it should safely ignore an event it has already processed.

```text
Consumer receives event_id = e123
    ↓
Already processed e123? → yes: do nothing
    ↓ no
Save e123 as processed → send email / do work
```

So duplicate publication is safe because the email worker processes `e123` only once. The same idea prevents duplicate invoices, notifications, or inventory changes.

## Check yourself

1. Why must a queue consumer handle duplicates?
2. When is a database job table enough?
3. What problem does the outbox solve?

### Answers

1. A worker can process a message and crash before acknowledging it.
2. Low-volume background work with simple requirements.
3. DB success and event publishing are otherwise two separate operations that can disagree.

## Practice: order confirmation

**Question:** A payment succeeds. Email and invoice creation must not delay the response. Design it.

**Answer:** In one transaction, save payment status and an `payment_succeeded` outbox row. Return success. A worker publishes/reads the event; email and invoice consumers each store a processed-event ID before doing work, so retries do not send duplicate emails or invoices.
