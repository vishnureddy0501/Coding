# Final Preparation Checklist

## Round 1 readiness

- [ ] I can reproduce and minimize a bug before changing code.
- [ ] I can read stack traces and use my debugger/test runner offline.
- [ ] I can inspect Git history and diffs without internet.
- [ ] I recognize boundary, state, concurrency, time, and integration bugs.
- [ ] I add a regression test and check adjacent behavior.
- [ ] I explain hypotheses and evidence while working.

## Round 2 readiness

- [ ] I clarify requirements before drawing components.
- [ ] I can estimate QPS, storage, and bandwidth.
- [ ] I define APIs and a data model from access patterns.
- [ ] I can explain caching, partitioning, queues, and indexes.
- [ ] I discuss consistency per operation.
- [ ] I cover reliability, observability, security, privacy, and cost.
- [ ] I can finish one complete design in 45–60 minutes.
- [ ] I verify AI-generated suggestions and can defend every choice.

## Round 3 readiness

- [ ] I can explain workflow versus agent versus RAG.
- [ ] I design narrow typed tools with code-enforced authorization.
- [ ] I use structured decisions and validate every action.
- [ ] I handle timeouts, retries, idempotency, and loop limits.
- [ ] I can defend against prompt injection and unsafe writes.
- [ ] I have deterministic tests and model-based evaluations.
- [ ] I measure task quality, safety, latency, and cost.
- [ ] I have implemented one working agent end to end.

## Three final mocks

### Mock 1 — 60 minutes

Debug an unfamiliar repository with the network disabled. Spend the last five minutes explaining the root cause, fix, tests, and remaining risk.

### Mock 2 — 60 minutes

Design a candidate–job matching platform. Have a friend interrupt with changing scale, a failed dependency, and a tenant-isolation question.

### Mock 3 — 90 minutes

Implement the recruiting research agent. Demonstrate a happy path, a tool failure, malicious retrieved content, an unauthorized request, and loop termination.

## Interview-day reminders

- Restate the goal and constraints.
- Make assumptions explicit.
- Prefer a correct simple baseline, then evolve it.
- Use evidence when debugging and numbers when designing.
- Never hide uncertainty; convert it into a test or trade-off.
- Reserve time to verify and summarize.
