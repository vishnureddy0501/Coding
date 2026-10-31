# Important Backend System Design Questions

These are the highest-value interview questions for backend engineers. Do them in order.

| # | Question | Main concept |
|---:|---|---|
| [01](01-url-shortener.md) | URL Shortener | Read-heavy cache, unique IDs |
| [02](02-notification-system.md) | Notification System | Queue, retries, DLQ, idempotency |
| [03](03-ticket-booking.md) | Ticket Booking | Concurrency, transactions, seat hold |
| [04](04-file-upload.md) | File Upload | S3, presigned URL, async processing |
| [05](05-chat-system.md) | Chat System | WebSocket, ordering, offline users |
| [06](06-social-feed.md) | Social Feed | Fanout, cursor pagination, cache |
| [07](07-job-portal.md) | Job Portal | Search, indexing, applications |
| [08](08-payment-webhook.md) | Payment + Webhook | Idempotency, event handling |
| [09](09-rate-limiter.md) | Rate Limiter | Redis, atomic counter/token bucket |
| [10](10-analytics-pipeline.md) | Product Analytics | PostHog, event tracking, funnels |
| [11](11-payments-with-stripe-or-razorpay.md) | Payments with Stripe/Razorpay | Payments, refunds, webhooks, retries |
| [12](12-sentry-error-monitoring.md) | Sentry Error Monitoring | Errors, releases, source maps |
| [13](13-internationalization-and-currency.md) | i18n and Currency | Translation, locale, money display |
| [14](14-open-telemetry.md) | OpenTelemetry | Traces, spans, request flow |
| [15](15-frontend-performance-and-interviews.md) | Frontend Performance | DevTools, profiling, interview answers |
| [16](16-google-docs.md) | Google Docs | Real-time collaboration, OT/CRDT, WebSocket, snapshots |

## How to practise

1. Spend 5 minutes clarifying requirements.
2. Draw your design without reading the answer.
3. Explain data flow aloud.
4. Read the answer and compare trade-offs.

Do not memorize diagrams. Learn **why** each component appears.
