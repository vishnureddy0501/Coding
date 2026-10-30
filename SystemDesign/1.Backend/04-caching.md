# 04 — Caching with Redis

Cache means keeping a copy of expensive data in faster storage.

```text
API → Redis cache → hit: return quickly
                 → miss: DB → put Redis → return
```

## Cache-aside: default pattern

```text
1. Read Redis key.
2. If found, return it.
3. If absent, read database.
4. Store result in Redis with TTL.
5. Return result.
```

Use it for profiles, job details, popular lists, feature flags, and rate limits.

## Invalidation

Cache becomes dangerous when it returns old data unexpectedly.

On update:

```text
Write database first → delete cache key
```

The next read repopulates it. This is simpler than trying to update every cached copy.

## Important failures

| Problem | Meaning | Simple protection |
|---|---|---|
| Cache outage | Redis unavailable | Fall back to DB; protect DB with limits |
| Stale value | Cache not invalidated | TTL + delete on writes |

## Redis is not your main database

Redis is excellent for fast temporary data. Keep the source of truth in PostgreSQL/Mongo unless you intentionally design durable Redis storage.

## Check yourself

1. What happens on a cache miss?
2. Why delete cache after DB write instead of update cache first?

### Answers

1. Read DB, set cache with TTL, return data.
2. The database remains the source of truth; deleting avoids inconsistent cached copies.

## Practice: cache job details

**Question:** Design the cache key and invalidation for `GET /jobs/{id}`.

**Answer:** Use `job:{id}` with a TTL such as 10 minutes. On `PATCH /jobs/{id}`, update PostgreSQL first, then delete `job:{id}`. If Redis is down, read PostgreSQL directly.
