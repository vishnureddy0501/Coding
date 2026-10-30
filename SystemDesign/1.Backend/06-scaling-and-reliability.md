# 06 — Scaling and reliability

## Make API servers stateless

```text
Client → Load balancer → API 1 / API 2 / API 3
                            ↓
                     DB, Redis, object storage
```

Any request should work on any API instance. Do not store session/cart/upload state only in one server’s memory or disk.

## Scale in the correct order

1. Measure the bottleneck.
2. Add an index or fix a slow query.
3. Add cache for repeated reads.
4. Move slow work to a worker.
5. Add API instances behind a load balancer.
6. Scale database carefully: replica, partition, then shard only if needed.

Adding servers cannot fix one slow database query.

## Timeouts, retries, and backoff

Every network call can fail or hang.

```text
Service A → Service B
```

Use:

- **Timeout:** stop waiting after a small known time.
- **Retry:** only transient failures; not every 4xx error.
- **Exponential backoff:** wait 1s, 2s, 4s instead of retrying immediately.
- **Jitter:** random small delay so all callers do not retry together.

## Circuit breaker and bulkhead

| Pattern | Meaning |
|---|---|
| Circuit breaker | Stop calling a failing dependency for a short time |
| Bulkhead | Limit one dependency so it cannot consume all threads/connections |

Example: recommendation service fails. Product page should still load without recommendations.

## Rate limiting and backpressure

Rate limits protect a service from abuse or overload.

```text
100 requests/minute per user/IP
```

Backpressure means slowing/rejecting work when downstream systems cannot keep up. A full queue is a signal to reduce producers, add workers, or reject non-critical requests.

## Check yourself

1. Why does statelessness help scaling?
2. Why are immediate retries dangerous?
3. What is graceful degradation?

### Answers

1. Any load-balanced instance can serve any request.
2. They amplify a dependency outage and can cause a retry storm.
3. Keep core function working while omitting a failing non-critical feature.

## Practice: recommendation API is down

**Question:** Your product page calls product, inventory, and recommendation services. Recommendation is failing. What should happen?

**Answer:** Set a short timeout, use circuit breaker after repeated failures, and return the page without recommendations (or cached recommendations). Do not make the product page wait forever or fail entirely.
