# Backend System Design — Practical Roadmap

This is for backend interviews and real projects. Learn in order; do not try to memorize every distributed-systems term on day one.

## What “good system design” means

You should be able to:

1. Clarify requirements and estimate scale.
2. Pick a simple first architecture.
3. Explain database, cache, queue, and API choices.
4. Identify failures, trade-offs, and next scaling steps.

## Learning order

| Lesson | Focus | Must remember |
|---|---|---|
| [01](01-design-thinking.md) | Design process | Requirements → estimates → simple design → bottlenecks |
| [02](02-architecture-and-apis.md) | Services and APIs | Start modular monolith; API correctness matters |
| [03](03-databases-and-indexes.md) | Data | Query pattern decides database and index |
| [04](04-caching.md) | Redis/cache | Cache-aside, TTL, invalidation, stampede |
| [05](05-async-jobs-and-messaging.md) | Queues/Kafka | Async work, retries, idempotency, outbox |
| [06](06-scaling-and-reliability.md) | Scale/failure | Stateless app, load balancing, timeout, retry |
| [07](07-distributed-systems.md) | Distributed data | Replication, partition, consistency, locks |
| [08](08-files-search-and-realtime.md) | S3/search/WebSocket | Store files outside app; search is separate |
| [09](09-security-and-auth.md) | Secure backend | AuthN vs AuthZ, rate limit, secrets |
| [10](10-observability-and-deployment.md) | Operate safely | Logs, metrics, traces, health, CI/CD |
| [11](11-interview-template.md) | Interview answer | Repeatable 45-minute design structure |
| [12](12-important-design-practice.md) | Practice | Design common systems end to end |

## How to study a lesson

1. Read it once.
2. Close it and answer its **Check yourself** questions aloud.
3. Draw the practice architecture on paper.
4. Compare your answer with the supplied answer.

## What to focus on for 3+ years experience

- APIs, authentication, pagination, idempotency.
- SQL/Mongo data modeling, indexes, transactions, Redis.
- Kafka/queues: retries, DLQ, duplicate messages, outbox.
- Horizontal scaling, database bottlenecks, failure handling.
- A clear answer for URL shortener, notifications, booking, chat, feed, and file upload.

Do not start with Raft, multi-region consensus, or Kubernetes internals. Learn them only after the core path is comfortable.
