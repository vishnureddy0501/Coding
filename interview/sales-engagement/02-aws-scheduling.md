# AWS Scheduling, SQS, and Sending Limits

[Back](README.md)

## 1. Who decides the time, and who runs the code?

```text
FastAPI saves email
        ↓
EventBridge Scheduler remembers when it is due
        ↓
Scheduler sends email ID to SQS
        ↓
Python worker loads email and checks sending allowance
        ↓
Gmail API call → save result → acknowledge SQS message
```

**Scheduler = when. SQS = waiting work. Worker = execution.**

| Schedule | Expression |
| --- | --- |
| Once at a chosen time | `at(2026-12-01T09:00:00)` |
| Every 12 hours | `rate(12 hours)` |
| Every day at 9 AM | `cron(0 9 * * ? *)` |

Choose a timezone such as `Asia/Kolkata`. Target the SQS queue ARN and give Scheduler an execution role allowed to call `sqs:SendMessage`. Put IDs in the message, not credentials or full email bodies. [Scheduler targets](https://docs.aws.amazon.com/scheduler/latest/UserGuide/managing-targets-templated.html)

Use EventBridge for future schedules: SQS message delays alone support only up to 15 minutes. For very large backlogs, keep future work in MongoDB and periodically enqueue eligible due emails. [SQS delay limit](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-delay-queues.html)

## 2. Thousands of emails, but the limit is 100

First define **100 per what, and for which account?** It could mean emails/minute, emails/day, API quota units, or simultaneous requests. These are different limits.

Assume **100 emails per minute for one mailbox**; this is an example, not a stated Gmail allowance.

```mermaid
flowchart LR
    B["1,000 saved emails"] --> Q["Eligible work in SQS"]
    Q --> W["Workers"]
    W --> L{"Shared mailbox allowance?"}
    L -->|Available| G["Send through Gmail"]
    L -->|Exhausted| D["Set next eligible time and defer"]
    D --> B
```

- Reserve sending allowance atomically in one shared limiter, such as Redis.
- Every worker uses the same mailbox counter. Ten workers must not each assume they can send 100.
- Pace sends within the allowed time window; do not assume a burst of 100 is permitted.
- Keep the rest pending and try after the next eligible time. Do not sleep inside a worker for hours.
- Check project-wide limits as well as mailbox limits.

| If the limit means… | What we do |
| --- | --- |
| 100/minute | Spread 1,000 sends across roughly 10 minutes of capacity, plus delays/retries. |
| 100/day | 1,000 emails require ten daily allowances. Queueing cannot make them send today. |
| 100 concurrent sends | Use a shared concurrency limit; also enforce any separate per-minute/day quota. |

**More workers do not increase a provider quota.** Use an appropriate provider/account allowance if the required volume cannot fit; do not bypass limits by rotating accounts. Gmail API usage quotas and actual mailbox sending restrictions are separate. [Gmail limit errors](https://developers.google.com/workspace/gmail/api/guides/handle-errors)

Keep long-term waiting work in the database; SQS messages have finite retention. If deferring a consumed job, save its next run/pending-dispatch state before acknowledging it.

## 3. Only the important reliability rules

| Case | Handling |
| --- | --- |
| Same request submitted twice | Unique request key returns the existing email. |
| SQS delivers again | Atomically claim the email; skip already completed sends. |
| Worker crashes | Visibility timeout lets SQS redeliver; inspect send state before retrying. |
| Gmail response lost | Mark unknown and reconcile Sent/history; no blind resend. |
| Mailbox revoked or recipient opted out | Pause/skip even if the email is already queued. |
| Temporary known rejection | Retry later with bounded backoff; respect provider retry timing. |
| Repeated processing failure | Move to an SQS dead-letter queue for investigation. |

A stable email Message-ID helps reconciliation but does not guarantee Gmail deduplication. Adding SQS also does not guarantee exactly-once email. [SQS duplicate delivery](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html)

For a direct polling worker, acknowledge with SQS deletion after the outcome is safely recorded. For Lambda consuming SQS, use its event-source success/failure handling. Configure worker visibility timeout and processing failures separately from Scheduler's delivery retries/DLQ. [Visibility timeout](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html)

> Interview answer: “We accept thousands of intended sends, keep them durably, and release only the allowed amount. EventBridge controls timing, SQS buffers work, and workers share the same mailbox limiter. Excess emails wait; scaling workers never bypasses Gmail limits.”
