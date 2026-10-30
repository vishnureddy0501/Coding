# 11 — A repeatable 45-minute interview template

Use this order for almost every backend design question.

## 1. Clarify: 3–5 minutes

Say:

```text
I will first confirm requirements, estimate rough scale, design a simple version,
then discuss bottlenecks and reliability.
```

Ask functional requirements, traffic, latency, durability, ordering, and consistency needs.

## 2. Estimate: 3–5 minutes

State rough assumptions:

```text
10M users, 1M daily active, 10 actions/user/day
≈ 10M writes/day; peak traffic may be 10x average.
```

You are showing that storage, bandwidth, and QPS influence design.

## 3. API and data model: 5–8 minutes

Show only key endpoints/tables.

```text
POST /shorten { long_url }
GET /{code}

urls(code PK, long_url, owner_id, created_at, expires_at)
```

## 4. High-level design: 10 minutes

Start small:

```text
Client → API → DB
```

Add components with reasons:

```text
Redis: hot reads
Queue: async work
S3: large files
Search index: full-text search
```

## 5. Deep dive: 10 minutes

Pick the highest-risk part: seat booking race, duplicate payment, feed fanout, message ordering, or DB index.

## 6. Reliability/trade-offs: 5 minutes

Discuss timeout, retry/idempotency, cache failure, replica lag, monitoring, and eventual scaling path.

## Common mistakes

- Starting with Kafka, sharding, Kubernetes, or microservices without reason.
- Forgetting database indexes/constraints.
- Saying “exactly once” without explaining duplicate handling.
- Ignoring error/retry behavior.
- Giving a huge AWS diagram instead of data flow.

## Check yourself

1. When should you mention a cache?
2. What is a good deep dive?
3. Should you estimate exact numbers perfectly?

### Answers

1. When repeated read cost/latency justifies it.
2. The part most likely to break correctness or scale.
3. No; sensible assumptions and their design impact are enough.

## Practice: URL shortener outline

**Answer outline:**

```text
Requirements: create short URL, redirect, optional expiry/analytics
API: POST /urls, GET /{code}
DB: urls(code unique, long_url, expiry)
Scale: cache code → URL in Redis because redirects are read-heavy
Correctness: unique code generation with DB uniqueness constraint
Async: click analytics goes to queue, does not slow redirect
```
