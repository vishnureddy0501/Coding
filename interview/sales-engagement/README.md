# Sales Engagement — Simple Interview Notes

Help a salesperson send emails, follow up, receive replies, and see the prospect's activity.

**Stack:** frontend → FastAPI → MongoDB → Celery/Redis workers → Gmail.

These are flow notes, not a complete application. No full code or runnable project is included.

## Read in order

1. This page: overall design, data, and APIs.
2. [Gmail](01-gmail.md): connect an account and receive messages.
3. [Email workflows](02-email-workflows.md): sending, tracking, and follow-ups.
4. [Jobs and failures](03-jobs-and-reliability.md): workers, safe retries, and scaling.
5. [Frontend and interview questions](04-frontend-and-interview.md).

## 1. Important words

| Word | Meaning |
| --- | --- |
| Prospect | Person the salesperson wants to contact. |
| Template | Reusable email with fields like `{{firstName}}`. |
| Sequence | Steps such as “send now, follow up after two days.” |
| Enrollment | One prospect added to a sequence. |
| Worker | A separate process doing slow work in the background. |
| Outbox | Saved pending work, so a crash does not make us forget it. |

## 2. Architecture

```mermaid
flowchart TB
    U["Frontend"] --> A["FastAPI"]
    A --> D[("MongoDB: emails and pending work")]
    D --> P["Dispatcher"]
    P --> Q[("Redis queue")]
    Q --> W["Celery workers"]
    W --> G["Gmail API"]
    G --> N["Google Pub/Sub"]
    N -->|Mailbox change| A
    W -->|Save results| D
```

FastAPI accepts requests. MongoDB stores business data. Redis holds queued jobs. Workers send emails or fetch mailbox changes.

## 3. What do we store?

| Collection | Main fields / purpose |
| --- | --- |
| `prospects` | Email, name, company. |
| `mailboxes` | Connected Gmail identity, encrypted tokens, token expiry, last sync checkpoint. |
| `templates` | Subject, content, allowed placeholders. |
| `sequences` | Ordered steps, delays, business timezone, version. |
| `enrollments` | Prospect, sequence version, current step, next run time, status. |
| `emails` | Unique request key, frozen content, due time, status, attempt ID, Gmail IDs, stable email Message-ID. |
| `messages` | Received/sent Gmail message details, including mailbox ID and reply headers. |
| `activities` | Sent, reply, open signal, click signal, bounce. |
| `suppressions` | Addresses that must not receive further outreach. |
| `tracking_links` | Random token mapped to an email and allowed destination. |
| `outbox` | Work waiting to reach Celery. |

Keep a customer/company ID on records and check access on every API. Gmail message IDs must be stored with their mailbox ID.

## 4. Main APIs

| API | Purpose |
| --- | --- |
| `POST/GET /prospects` | Manage prospects. |
| `POST/GET /templates` | Manage email templates. |
| `GET /gmail/connect`, `GET /gmail/callback` | Connect Gmail. |
| `DELETE /mailboxes/{id}` | Disconnect Gmail. |
| `POST /emails`, `GET /emails/{id}` | Queue a send and read its progress. |
| `POST /emails/{id}/cancel` | Cancel before sending starts. |
| `GET /messages`, `GET /prospects/{id}/activities` | Inbox and timeline. |
| `POST /sequences`, `POST /sequences/{id}/enrollments` | Create steps and enroll prospects. |
| `POST /enrollments/{id}/pause` | Stop future steps. |
| `POST /webhooks/gmail` | Receive verified Pub/Sub notifications. |
| `GET /track/open/{token}`, `GET /track/click/{token}` | Pixel or redirect tracking. |
| `GET/POST /unsubscribe/{token}` | Show confirmation / save opt-out. |

Return `202 Accepted` when an email is queued. It does not mean Gmail has sent it.

## 5. Packages: only the useful ones

| Package | Why |
| --- | --- |
| `fastapi`, `uvicorn` | HTTP APIs and API server. |
| `pydantic` | Validate request fields. |
| `pymongo` | Read/write MongoDB. |
| `celery[redis]` | Background jobs with Redis as the queue. |
| `google-auth-oauthlib`, `google-auth` | Google consent flow and token refresh. |
| `google-api-python-client` | Call Gmail methods. |
| `cryptography` | Encrypt stored refresh tokens; keep the key separately. |

Python already provides `email.message.EmailMessage` for building email, `base64` for encoding, and `zoneinfo` for timezones.

For synchronous database/Google calls, use normal `def` API handlers or workers. Do not put blocking calls directly inside `async def`. [FastAPI + MongoDB](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/integrations/fastapi-integration/)
