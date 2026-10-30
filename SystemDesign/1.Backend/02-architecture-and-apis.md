# 02 — Architecture and API design

## Start with a modular monolith

For most new products, this is the best first choice:

```text
FastAPI application
├── users module
├── jobs module
├── applications module
└── notifications module
         ↓
     PostgreSQL
```

One deployment does **not** mean messy code. Modules should have clear ownership and avoid directly changing each other’s tables.

Use microservices only when you truly need independent deploys/scaling, separate ownership, or fault isolation. Microservices add network failures, distributed tracing, deployment complexity, and data consistency problems.

## Layers inside one backend

```text
Route/controller → validation → service/business rules → repository → database
```

| Layer | Job |
|---|---|
| Route | Read request and return HTTP response |
| Schema | Validate input/output |
| Service | Business decision and transaction boundary |
| Repository | Database query details |

## REST API basics that matter

```text
POST   /jobs                 create job
GET    /jobs/{job_id}        fetch one job
GET    /jobs?location=...    list/filter jobs
PATCH  /jobs/{job_id}        partial update
DELETE /jobs/{job_id}        delete
```

Use clear HTTP status codes:

| Situation | Code |
|---|---:|
| Created | 201 |
| Invalid input | 400 or 422 |
| Not logged in | 401 |
| Logged in but forbidden | 403 |
| Missing item | 404 |
| Conflict, duplicate | 409 |

## Pagination

Never return an unbounded list.

```text
GET /jobs?limit=20&cursor=last_seen_id
```

- Offset pagination (`page=5`) is simple but becomes slow/inconsistent at deep pages.
- Cursor pagination uses a stable ordered field such as `(created_at, id)` and is best for feeds/lists.

## Idempotency

An idempotent request has the same final result even if sent twice.

Important for payments, bookings, webhooks, and retrying clients.

```text
Client sends Idempotency-Key: abc
API stores key + result
Retry with abc → return previous result, do not charge twice
```

## Check yourself

1. Why not start every application as microservices?
2. What is the difference between 401 and 403?
3. Why is idempotency important for payments?

### Answers

1. They add operational and distributed-data complexity before it is needed.
2. 401 means unauthenticated; 403 means authenticated but not allowed.
3. Network retries must not create a second charge.

## Practice: create a job application API

**Question:** Prevent a candidate applying twice to the same job.

**Answer:**

```text
POST /jobs/{job_id}/applications
body: { resume_id: "..." }
```

Create a unique database constraint on `(job_id, candidate_id)`. Return `201` for the first request and `409` for a true duplicate. Add an idempotency key if the request triggers payment or other side effects.
