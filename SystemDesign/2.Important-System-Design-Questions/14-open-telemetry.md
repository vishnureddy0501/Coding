# 14 — OpenTelemetry (OTel) in Simple Terms ★★★

OpenTelemetry helps you answer:

> “Why was this user request slow or failing across multiple services?”

It is an open standard for collecting **traces, metrics, and logs**. It sends that data to another tool for viewing; OpenTelemetry itself is not the dashboard/storage product. [What is OpenTelemetry?](https://opentelemetry.io/docs/what-is-opentelemetry/)

## 1. The main thing to learn first: traces

A **trace** follows one user request through your system.

```text
User clicks “Create action item”
    ↓
Frontend calls FastAPI
    ↓
FastAPI validates request
    ↓
FastAPI writes MongoDB
    ↓
FastAPI calls another service
    ↓
Response returns to user
```

OpenTelemetry puts this complete flow under one `trace_id`.

Each individual step is called a **span**:

```text
Trace: create action item (850 ms total)
├── HTTP request to FastAPI       850 ms
├── validate input                  5 ms
├── MongoDB insert                 40 ms
└── external API call             760 ms  ← slow part
```

Now you know the request was slow because of the external API, not MongoDB or Vue.

## 2. Traces, metrics, and logs

| Signal | Simple meaning | Example question |
| --- | --- | --- |
| Trace | One request’s journey | Why was this request slow? |
| Metric | A number over time | How many requests fail per minute? |
| Log | A detailed record/message | What input/state did the service report? |

Start with **traces**. Add metrics and logs only when you need them.

## 3. Low-level architecture

```text
Vue browser
   │ trace context in HTTP headers
   ▼
FastAPI ── MongoDB
   │
   └── another internal/external service

FastAPI OTel SDK
   │ creates spans and exports telemetry
   ▼
OpenTelemetry Collector (optional at first)
   │ batches / filters / routes telemetry
   ▼
Observability backend
Datadog / Grafana Tempo / Jaeger / New Relic / Sentry
```

### What is “trace context”?

When FastAPI calls another service, it includes the current trace ID in request headers. The next service reads it and adds its spans to the same trace.

```text
Service A trace_id = abc123
    ↓ passes abc123 in HTTP header
Service B continues trace_id = abc123
```

This is called **context propagation**. It is the reason one trace can cross service boundaries.

## 4. What does OpenTelemetry instrument automatically?

With the right library/integration, OTel can create spans automatically for common work:

```text
incoming FastAPI request
outgoing HTTP request
database query
Redis call
message queue publish/consume
```

This is called **automatic instrumentation**. You do not manually add a span for every API route or database query. OTel supports both automatic and code-based instrumentation. [OTel instrumentation](https://opentelemetry.io/docs/concepts/instrumentation/)

Add a manual span only around meaningful business work that automatic instrumentation cannot name clearly:

```text
generate_forecast
calculate_health_score
sync_crm_account
```

## 5. What is the Collector?

For one simple app, your SDK can send traces directly to an observability backend.

For production with several services, use an **OpenTelemetry Collector**:

```text
Services → Collector → observability backend(s)
```

The Collector is a middle service. It can batch data, remove sensitive fields, sample noisy traces, and route the same data to different tools. [OTel components](https://opentelemetry.io/docs/concepts/components/)

You do not need to set up a Collector while first learning one FastAPI app.

## 6. OpenTelemetry vs Sentry

| Sentry | OpenTelemetry |
| --- | --- |
| Best starting point for frontend errors | Best for request flow across services |
| “This Vue component crashed here” | “This request spent 760 ms in service B” |
| Issues, stack traces, replay | Traces, spans, metrics, correlated logs |

They can work together. Sentry helps debug a browser crash; OTel helps investigate a slow or failing backend flow.

## 7. What you need to do in a real application

Start in this order:

```text
1. Add OTel SDK/instrumentation to FastAPI.
2. Give service a name: action-items-api.
3. Export traces to one backend.
4. Verify one API request shows route + database spans.
5. Add trace propagation to calls between your services.
6. Add manual spans only for important business operations.
7. Add a Collector later when multiple services need it.
```

Always attach safe attributes only:

```text
Good: route, HTTP status, service name, tenant ID, operation name
Avoid: token, password, full request body, CRM/customer data, raw prompts
```

## 8. One-minute revision

> OpenTelemetry is not a dashboard. It is a standard way for applications to emit traces, metrics, and logs. A trace follows one request; spans show the individual steps and their time. Context propagation keeps the same trace ID across services. Start with automatic FastAPI tracing, then add manual spans only for important business operations.

## Quick check

**What does a trace show?**  
The complete journey of one request through services and dependencies.

**What does a span show?**  
One step inside that journey, such as a MongoDB query or external API call.

**Is OpenTelemetry itself a dashboard?**  
No. It produces/exports telemetry; another backend stores and displays it.
