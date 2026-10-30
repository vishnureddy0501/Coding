# Round 2 — System Design

## 1. A 45–60 minute framework

### Minutes 0–5: Clarify requirements

Ask about users, core actions, scale, latency, consistency, availability, retention, geography, privacy, and what is out of scope. Select two or three critical flows.

### Minutes 5–10: Estimate scale

Approximate daily active users, requests per second, peak multiplier, object size, storage growth, and bandwidth. Round numbers are fine; state assumptions.

```text
10 million requests/day ÷ 86,400 ≈ 116 requests/second average
At 10× peak ≈ 1,200 requests/second
```

### Minutes 10–15: Define API and data model

Show the principal endpoints/events and main entities. This forces ambiguous behavior into explicit contracts.

### Minutes 15–25: Draw the high-level design

Start simple: clients → load balancer/API → services → database/cache/object storage. Add a queue or search index only when a requirement needs it.

### Minutes 25–45: Deep dive

Choose the hardest one or two areas: partitioning, ranking, consistency, real-time delivery, workflow execution, search, or multi-tenancy.

### Final minutes: Reliability and summary

Cover failures, retries, idempotency, monitoring, security, cost, bottlenecks, and evolution. End by restating the main trade-offs.

## 2. Requirements

Functional requirements describe behavior. Non-functional requirements constrain quality:

- Latency and throughput
- Availability and durability
- Consistency
- Security and privacy
- Recovery targets
- Cost

Avoid saying “highly scalable” without a number or workload shape.

## 3. APIs and data modeling

Define resource identity, pagination, error semantics, authentication, idempotency, and versioning. Choose storage from access patterns:

- Relational DB: transactions, joins, strong constraints
- Key-value/document DB: flexible records and key-based scale
- Search engine: full-text, filtering, ranking
- Object storage: large immutable blobs
- Time-series store: metric/event windows

Do not choose a database because it is fashionable. Explain the query and consistency need it serves.

## 4. Scaling building blocks

- **Load balancing:** distribute requests and remove unhealthy instances
- **Stateless services:** make horizontal scaling and replacement easier
- **Caching:** reduce latency/load; define key, TTL, invalidation, and stampede protection
- **Replication:** improve reads and availability; accept lag where appropriate
- **Partitioning:** distribute data; choose a key that avoids hotspots
- **Queues/streams:** decouple producers, absorb bursts, and enable async work
- **CDN:** serve static/cacheable data near users
- **Indexes:** speed reads at the cost of storage and write overhead

## 5. Consistency and correctness

Discuss consistency per operation, not for the whole system. A job application submission may require strong correctness, while analytics can be eventually consistent.

Know:

- Transactions and isolation
- Optimistic versus pessimistic locking
- Idempotency keys
- At-least-once delivery and deduplication
- Outbox pattern for database change plus event publication
- Saga/compensation for distributed workflows

Exactly-once behavior is usually created at the application level through idempotency and deduplication, not assumed from the network.

## 6. Reliability

For every dependency ask: what happens if it is slow, unavailable, or returns a partial result?

Use timeouts, bounded retries with jitter, circuit breakers, bulkheads, dead-letter queues, health checks, and graceful degradation. Retries require idempotent operations and a retry budget.

## 7. Observability and security

Observability:

- Metrics: rate, errors, latency, saturation
- Structured logs with correlation IDs
- Distributed traces across service boundaries
- Business metrics such as completed applications
- SLOs and actionable alerts

Security:

- Authentication and authorization
- Tenant isolation and least privilege
- Encryption in transit and at rest
- Secrets management
- Audit logs
- Data minimization and retention/deletion controls
- Rate limiting and abuse prevention

## 8. What AI tools change in this round

Use AI as a fast reviewer, not as the owner of the design. Good prompts ask it to challenge assumptions, calculate estimates, list failure modes, or compare two named options. You must validate its claims and be ready to defend every component.

Example:

```text
Review this job-matching design. Given my stated scale and requirement for
tenant isolation, identify the three highest-risk bottlenecks. Do not redesign
everything; challenge specific assumptions and explain each trade-off.
```

## Checkpoint questions

1. When should a workflow be asynchronous?
2. How do you prevent duplicate processing?
3. How do you choose a partition key?
4. What happens when the cache is unavailable?
5. How would you isolate enterprise tenants?
6. Which operations need strong consistency, and why?
