# Round 1 — Practice Lab

Do each exercise without internet. Time-box investigation to 20 minutes, then spend 10 minutes explaining the result.

## Exercise 1: Incorrect cache behavior

```python
cache = {}

def get_profile(user_id, include_private=False):
    if user_id in cache:
        return cache[user_id]

    profile = database_load(user_id, include_private)
    cache[user_id] = profile
    return profile
```

Questions:

1. Describe the security/correctness bug.
2. Give the smallest reproducing sequence.
3. Fix the cache key or caching policy.
4. Write a regression test.

Expected insight: the response varies by `include_private`, but the cache key does not. A public request could receive a previously cached private representation.

## Exercise 2: Lost update

```python
def reserve(ticket_id):
    ticket = db.get(ticket_id)
    if ticket.status == "AVAILABLE":
        ticket.status = "RESERVED"
        db.save(ticket)
        return True
    return False
```

Questions:

1. Why can two callers both return `True`?
2. How would you reproduce it?
3. Compare a transaction with row locking, an atomic conditional update, and optimistic locking.

Expected insight: the read and write are separate. Prefer an atomic update such as “update where status is AVAILABLE” and check the affected-row count.

## Exercise 3: Retry amplification

```python
def call_service():
    for attempt in range(5):
        try:
            return http_get("/data", timeout=10)
        except Exception:
            continue
```

Find problems involving total latency, swallowed exceptions, immediate synchronized retries, retrying permanent failures, and lack of observability. Propose bounded exponential backoff with jitter and a retryability policy.

## Exercise 4: Pagination boundary

```python
def paginate(items, page, size):
    start = page * size
    end = start + size
    return items[start:end]
```

Is `page` zero-based or one-based? The code cannot answer that; the API contract must. Write tests for the first page, partial last page, out-of-range page, invalid size, and negative values.

## Mock-round procedure

During a mock, keep this written template beside you:

```text
Expected:
Actual:
Smallest reproduction:
First known-good boundary:
First known-bad boundary:
Current hypothesis:
Experiment and predicted result:
Root cause:
Regression test:
Additional risks checked:
```

## Evaluation rubric

Score each category from 0 to 2:

- Reproduces before editing
- Narrows the failure systematically
- Uses tools effectively
- Fixes root cause
- Adds or updates tests
- Checks edge cases and regressions
- Communicates evidence and uncertainty

A score of 11/14 or better in two consecutive timed mocks is a good readiness signal.
