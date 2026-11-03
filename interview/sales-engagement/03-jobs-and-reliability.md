# 3. Jobs, Idempotency, and Failures

[Back](README.md)

## What runs where?

| Part | Simple job |
| --- | --- |
| FastAPI | Receive request, validate, save, return quickly. |
| MongoDB | Remember email state and pending work. |
| Redis | Hold jobs waiting for workers. |
| Celery worker | Execute jobs. |
| Celery Beat | Periodically create jobs such as “find due emails.” |

FastAPI `BackgroundTasks` runs inside the API process. Use it for small non-critical work, not durable scheduled email. Celery workers run separately. [FastAPI guidance](https://fastapi.tiangolo.com/tutorial/background-tasks/)

## Reliable flow

```mermaid
flowchart LR
    A["Save email + pending work together"] --> D["Dispatcher"]
    D --> Q["Redis queue"]
    Q --> W["Celery worker"]
    W --> G["Gmail"]
    W --> DB["Save result"]
```

The saved pending work is an **outbox**. If enqueue fails, the dispatcher tries again later.

Save email/outbox in one MongoDB transaction, or use a pending-dispatch field in the email document so one write stores both. Multi-document transactions require a replica set.

## Important syntax only

| Syntax | Meaning |
| --- | --- |
| `@celery.task` | Mark a function as a background task. |
| `send_email.delay(email_id)` | Put an immediate job on the queue. |
| `send_email.apply_async(args=[email_id], countdown=30)` | Request execution after 30 seconds. |
| `celery.conf.beat_schedule` | Define recurring scans/maintenance jobs. |
| `find_one_and_update(...)` | Atomically claim an eligible email in MongoDB. |
| `create_index(..., unique=True)` | Prevent duplicate business records. |

Pass only IDs in jobs. Workers read fresh data from the database. Long-term schedules belong in MongoDB; Beat scans due records. Do not load months of delayed jobs into worker memory. [Celery calling guide](https://docs.celeryq.dev/en/stable/userguide/calling.html)

## How would we run it?

Install packages in a future backend project:

```bash
pip install "fastapi[standard]" "celery[redis]" pymongo
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib cryptography
```

Once MongoDB/Redis and these application modules are configured, start three processes:

```bash
uvicorn app.main:app --reload
celery -A app.celery_app:celery worker --loglevel=info
celery -A app.celery_app:celery beat --loglevel=info
```

These are command examples, not a runnable app supplied in this folder. Use `--reload` only during development.

Run one Beat scheduler per schedule, but multiple workers. Example periodic work: due-email scan every minute, daily watch renewal, and regular missed-message reconciliation. [Celery workers](https://docs.celeryq.dev/en/stable/getting-started/first-steps-with-celery.html), [Beat](https://docs.celeryq.dev/en/stable/userguide/periodic-tasks.html)

## Idempotency = repeating work must not repeat its effect

| Where | Rule |
| --- | --- |
| User clicks Send twice | Same request key returns the same email record. Reject changed content under that key. |
| Sequence step runs twice | Unique enrollment + step key creates one intended email. |
| Two workers see one job | Atomic status claim allows one worker to dispatch. |
| Same Gmail message arrives again | Upsert by mailbox ID + Gmail message ID. |
| Same activity arrives again | Unique activity event key. |

A Celery task ID is useful for tracing; it does **not** automatically prevent duplicate execution. Database rules remain necessary.

## The dangerous failure

```text
Gmail sent email → response lost → our worker cannot tell whether it sent
```

Mark it **unknown**. Search Sent/history using the saved Message-ID; do not blindly send again. Message-ID helps matching but does not make Gmail deduplicate sends.

An expired worker claim also does not prove that sending failed. Reconcile old in-flight attempts before allowing another send.

| Failure | What to do |
| --- | --- |
| Known temporary failure before dispatch | Retry a few times with increasing delay and randomness. |
| Rate limit | Wait according to provider guidance. |
| Revoked Gmail permission | Pause mailbox and request reconnect. |
| Invalid input | Fix it; repeated retries will not help. |
| Queue unavailable | Leave outbox pending. |
| Uncertain provider result | Reconcile; never apply a generic send retry. |
| Repeated failure | Keep for review and alert. |

For scale: add API/worker instances, separate send/sync work, limit calls per mailbox/company, and index due-time queries. Watch queue age, unknown sends, sync delay, and provider errors.
