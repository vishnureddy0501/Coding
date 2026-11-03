# 2. Sending, Tracking, and Follow-ups

[Back](README.md)

## Send one email

```mermaid
flowchart LR
    U["User clicks Send"] --> A["FastAPI saves email and pending job"]
    A --> Q["Celery queue"]
    Q --> W["Worker checks latest state"]
    W --> G["Gmail sends"]
    G --> D["Save Gmail IDs and result"]
    D --> UI["UI shows Sent"]
```

The worker checks: due time, cancellation, connected Gmail, recipient opt-out, reply status, and sending limits.

Replace template variables before dispatch and save the final content. A retry should use the same content, not a newly changed template.

### Important Python syntax

| Syntax | Purpose |
| --- | --- |
| `EmailMessage()` | Build headers, plain text, HTML, and attachments. |
| `urlsafe_b64encode(message.as_bytes()).decode()` | Encode the email for Gmail. |
| `gmail.users().messages().send(userId="me", body={"raw": raw}).execute()` | Send it through Gmail. |

Save a stable email `Message-ID` before sending. Store Gmail's returned message/thread IDs afterwards. Use the connected sender or a permitted alias. [Sending guide](https://developers.google.com/workspace/gmail/api/guides/sending)

### What do statuses mean?

```text
scheduled → queued → sending → sent
                        ↘ unknown / failed
```

- **Sent:** Gmail accepted it, not proof of inbox delivery.
- **Unknown:** the request may have succeeded, but we lost the response.
- **Failed:** a known rejection or validation error.
- **Canceled:** stopped before provider dispatch.

Never automatically resend an unknown email; check Gmail's Sent/history first. Details are in [jobs and failures](03-jobs-and-reliability.md).

## Tracking

| Feature | Flow | What to remember |
| --- | --- | --- |
| Open | Add a tiny image URL → image requested → save activity → return image. | Image blocking and privacy prefetching make it approximate. |
| Click | Replace link with tracking token → record visit → redirect to stored destination. | Bots/scanners can trigger it. |
| Reply | Sync inbound email → match original → save reply activity. | Separate human replies from out-of-office responses. |
| Bounce | Receive delivery-failure message → match original → classify failure. | A permanent bounce stops future outreach. |
| Unsubscribe | Confirmation/one-click POST → save suppression → stop future sends. | Recheck suppression even for already-queued jobs. |

Use random tracking tokens, not recipient email in URLs. Keep allowed click destinations on the backend. Open/click events are separate activities; do not replace “sent” with “opened” as though all events form one strict chain.

Store attachments privately, validate size/type, and scan uploads. Sanitize templates and received HTML. Show tracking as signals, not guaranteed human actions.

## Sequences

Example: introduction today → follow-up after two business days → final message later.

```text
Enroll prospect → calculate nextRunAt → scheduler finds due step
              → create one email → worker rechecks → send
              → advance step and schedule the next one
```

- Store the sequence version used at enrollment.
- Store due times in UTC; calculate business hours using the chosen timezone.
- Create only the next step, not weeks of queued follow-ups.
- Reply, unsubscribe, permanent bounce, or pause stops future steps.
- Advance only after confirmed sending, not after an unknown result.
- A reply can stop pending work, but cannot recall a Gmail send already in flight.

Respect recipient consent, sender authentication, Gmail quotas, and unsubscribe rules. More workers do not increase one mailbox's allowed sending volume. [Sender guidelines](https://support.google.com/mail/answer/81126)
