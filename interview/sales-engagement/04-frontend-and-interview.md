# 4. Frontend and Interview Answers

[Back](README.md)

## Frontend flow

Keep the UI in Vue or your existing frontend framework. FastAPI owns business state.

```text
Prospects / Templates / Sequences / Inbox / Activities / Gmail Settings
                             ↓
                         FastAPI APIs
                             ↓
                  Display backend status
```

| Screen | Important behavior |
| --- | --- |
| Gmail settings | Connect/reconnect/disconnect; never store Google tokens in the browser. |
| Composer | Rich-text editor, variable preview, attachment checks. |
| Send button | Reuse one request key if the HTTP response is lost. Show “Queued” first. |
| Scheduler | Show the selected timezone and pass an unambiguous scheduled time. |
| Prospect list | Backend pagination/filtering; do not download every contact. |
| Inbox/timeline | Show messages and activities from backend records. |
| Status updates | Poll initially; SSE can push server updates later. |

Use `quill` for rich text. Vue Query can cache API responses; Pinia can hold UI choices. Do not keep duplicate copies of all backend data in every store.

Sanitize received email HTML, block remote images initially, and check access on the backend. Never show “Sent” just because the frontend request started.

## Common director questions

| Question | Simple answer |
| --- | --- |
| Why FastAPI plus Celery? | FastAPI accepts requests; workers handle slow/retryable work. |
| Why Redis? | It distributes pending Celery jobs; MongoDB keeps business truth. |
| How do you avoid losing a scheduled send? | Save due time and pending work before queuing. |
| How do you avoid duplicates? | Unique request/step keys plus atomic worker claims. |
| Is exactly-once email guaranteed? | No; a lost Gmail response needs reconciliation before resending. |
| How do you receive replies? | Gmail watch → Pub/Sub → history sync → message matching. |
| What if notifications are missed? | Periodically sync from the last successful checkpoint. |
| How do you stop follow-ups? | Check reply, opt-out, bounce, and pause state before dispatch. |
| Are opens/clicks accurate? | Approximate signals; proxies and scanners can trigger them. |
| How do you scale? | Add workers, split queues, index due work, and enforce shared provider limits. |
| What if Gmail disconnects? | Pause sending and show reconnect-required. |
| What if a prospect replies during sending? | Stop future work; a provider request already in flight may be too late to cancel. |

## What to build first?

1. Prospects/templates and database keys.
2. Connect Gmail and send one email safely.
3. Receive messages and identify replies.
4. Add jobs, scheduling, and sequence stop rules.
5. Add tracking and a clear activity timeline.

> “FastAPI saves what the user wants to do. Celery workers perform it. Gmail handles the actual email. We save results, stop follow-ups on replies or opt-outs, and treat uncertain sends carefully.”

When discussing experience, distinguish what you actually built from what you are proposing here.
