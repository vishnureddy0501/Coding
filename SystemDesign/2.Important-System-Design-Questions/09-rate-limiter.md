# 09 — Design a Rate Limiter ★★★★

## Requirements

- Limit abusive users/IPs.
- Work across many API instances.
- Return a clear response when limit is exceeded.

```text
Client → API → Redis rate-limit check → API logic
```

Redis is shared by all API instances, so limits remain consistent across them.

## Simple fixed-window counter

```text
Key: rate:user:123:2026-10-21T10:05
INCR key
EXPIRE key 60 seconds
```

If count exceeds 100, return:

```text
HTTP 429 Too Many Requests
Retry-After: 30
```

## Token bucket: better mental model

```text
Bucket capacity: 100 tokens
Refill: 10 tokens/second
Each request: consumes 1 token
No tokens: reject
```

It allows short bursts but limits sustained traffic.

## What to limit

| Endpoint | Key |
|---|---|
| Login | IP + account identifier |
| Normal API | user ID or API key |
| Public endpoint | IP |
| Expensive search | user/API key, stricter limit |

Use an atomic Redis script/command so two concurrent requests cannot both incorrectly pass the final token.

## Check yourself

1. Why cannot in-memory counter work with many API instances?
2. What response code means rate limited?
3. Why is token bucket useful?

### Answers

1. Each server sees only its own requests.
2. 429.
3. It permits small bursts while controlling long-term rate.
