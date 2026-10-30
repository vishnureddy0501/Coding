# 12 — Important system-design practice

Try each question for 20–40 minutes. First use the template from lesson 11; then compare with the expected focus.

## 1. URL shortener ★★★★★

**Focus:** unique ID generation, read-heavy cache, redirect latency, expiry, async analytics.

**Expected core:** API + SQL mapping table; Redis cache for `code → URL`; queue for click analytics; unique code constraint.

## 2. Notification system ★★★★★

**Focus:** async queue, retries, DLQ, provider failures, delivery history.

**Expected core:** notification DB record → queue → channel workers; idempotency key; retry with backoff; DLQ after max attempts.

## 3. Ticket/seat booking ★★★★★

**Focus:** concurrency and preventing double booking.

**Expected core:** SQL source of truth; atomic conditional update/transaction; short seat hold expiry; payment idempotency.

## 4. File upload service ★★★★

**Focus:** S3 presigned URLs, metadata, async processing, CDN.

**Expected core:** API creates signed URL; browser uploads to S3; DB stores metadata; worker scans/transforms file.

## 5. Chat system ★★★★★

**Focus:** WebSocket, message ordering, offline users, fanout.

**Expected core:** WebSocket gateway; message store; per-conversation sequence; broker/Redis PubSub between gateways; push notification for offline users.

## 6. Social feed ★★★★★

**Focus:** fanout on write vs fanout on read, pagination, cache.

**Expected core:** begin fanout-on-read for simplicity; cursor pagination; cache popular feed segments. Discuss hybrid approach for celebrities.

## 7. Job portal ★★★★

**Focus:** search, pagination, applications, deduplication.

**Expected core:** PostgreSQL source of truth; OpenSearch for jobs; cursor pagination; unique `(job_id, candidate_id)` application rule; S3 resumes.

## 8. Payment webhook handler ★★★★★

**Focus:** idempotency, security, eventual processing.

**Expected core:** verify provider signature; store webhook event ID unique; return fast; worker updates payment/order; retry safe.

## 9. Rate limiter ★★★★

**Focus:** Redis atomic operations and policy choice.

**Expected core:** token bucket/fixed window in Redis; key per user/IP; return 429; consider distributed consistency.

## 10. Analytics events pipeline ★★★★

**Focus:** high-write event ingestion, Kafka, batching, replay.

**Expected core:** API/event SDK → Kafka → independent consumers → warehouse/analytics store; partition by user/event key; tolerate duplicates.

## Final revision questions

1. Why should database constraints enforce money/booking correctness?
2. When is Kafka overkill?
3. Why are immutable Docker tags useful?
4. Why is an API server ideally stateless?
5. What is the default cache pattern?

### Answers

1. Concurrent application code can race; the database is the final shared authority.
2. When a DB-backed job worker handles low-volume simple asynchronous work.
3. You know exactly what version runs and can roll back safely.
4. Any instance can handle any request, enabling load balancing and replacement.
5. Cache-aside: cache read, database on miss, cache result with TTL.
