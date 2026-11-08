# Sales Engagement — High-Level Notes

Help salespeople connect Gmail, schedule emails, receive replies, and see customer activity.

**Stack: FastAPI + MongoDB + EventBridge Scheduler + SQS + Python workers.**

Read: [Gmail connection and tokens](01-gmail.md) → [AWS scheduling and sending limits](02-aws-scheduling.md).

## 1. Architecture

```mermaid
flowchart TB
    UI["Frontend"] --> API["FastAPI"]
    API --> DB[("MongoDB: emails, mailbox tokens, status")]
    API --> S["EventBridge Scheduler"]
    S -->|When due| Q["Amazon SQS"]
    Q --> W["Python workers"]
    W --> R["Shared sending-limit check"]
    R -->|Allowed| G["Gmail API"]
    W -->|Save outcome| DB
    G --> P["Google Pub/Sub"]
    P -->|Mailbox changed| API
```

| Part | Responsibility |
| --- | --- |
| Frontend | Connect Gmail, compose/schedule emails, show status. |
| FastAPI | Validate requests and save the intended work. |
| Database | Store messages, schedules, credentials, and outcomes. |
| EventBridge Scheduler | Decide when a job should enter SQS. |
| SQS | Hold jobs until workers can handle them. |
| Worker | Check eligibility, refresh credentials if needed, and send. |
| Shared rate limiter | Keep all workers within mailbox/project limits. |

Python workers can run in ECS/Fargate, or use Lambda with an SQS trigger. Keep them separate from API requests.

## 2. Basic flow

```text
User schedules email → save email ID, content, time and status
                   → create AWS schedule
                   → due time: SQS gets email ID
                   → worker checks status, quota and Gmail connection
                   → send → save Gmail IDs and result → UI updates
```

Save a pending-schedule marker with the email. Retry schedule creation if AWS is temporarily unavailable. Never lose the intended send because schedule creation failed.

**Status:** scheduled → queued → sending → sent / failed / unknown.

“Sent” means Gmail accepted the request. “Unknown” means the response was lost and needs checking before any resend.

## 3. Frontend

- Gmail connection status and reconnect button.
- Composer with recipient, subject, template, and chosen sending time.
- Email list showing queued/sent/failed/unknown.
- Activity timeline showing replies and optional tracking signals.
- Poll FastAPI for status initially; add server-pushed updates later.

## 4. Packages: just the essentials

| Package | Purpose |
| --- | --- |
| `fastapi`, `uvicorn` | Backend API and server. |
| `pydantic` | Validate requests. |
| `boto3` | EventBridge Scheduler and SQS calls. |
| `pymongo` | Store business data. |
| `google-auth-oauthlib`, `google-auth` | Gmail connection and token refresh. |
| `google-auth-httplib2`, `google-api-python-client` | Google's Python API client/transport. |
| `cryptography` | Encrypt saved refresh tokens. |
| `redis`, optional | Shared atomic rate-limit counters across workers. |

Python's `email`, `base64`, and `zoneinfo` handle message formatting, encoding, and timezones. Celery is unnecessary for this direct SQS-worker design.
