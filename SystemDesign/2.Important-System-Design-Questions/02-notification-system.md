# 02 — Design a Notification System ★★★★★

## Requirements

- Send email, push, SMS, and in-app notifications.
- Retry temporary failures.
- Track delivery status.
- Never block the main user request.

## API and data

```text
POST /notifications
{ user_id, channel, template, data, idempotency_key }
```

```text
notifications
- id
- user_id
- channel
- payload/template
- status: pending/sent/failed
- idempotency_key (unique)
- attempt_count
```

## Architecture

```text
Order/other service
       ↓ event
Notification API → DB + outbox
       ↓
Queue
       ↓
Email worker / Push worker / SMS worker
       ↓
External provider
```

## Why separate workers by channel?

Email provider failure should not stop push notifications. Each worker can have its own retry rules and scale independently.

## Retry flow

```text
Provider temporary failure
→ retry after 1s, 2s, 4s
→ after maximum attempts → DLQ + failed status
```

## Prevent duplicates

The queue is usually at-least-once. A worker can receive the same notification twice.

Use notification ID/idempotency key:

```text
Already sent this notification ID? → do nothing
Otherwise → call provider → mark sent
```

## Check yourself

1. Why is direct email sending from order API bad?
2. Why use a DLQ?
3. How do you avoid two identical notification sends?

### Answers

1. Slow/failing provider delays or fails the order API.
2. Keep permanently failing messages for inspection instead of retrying forever.
3. Unique idempotency key and worker-side processed/sent record.
