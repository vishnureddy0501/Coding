# 10 — Observability and deployment

If a production API is slow, you need evidence—not guesses.

## Three signals

| Signal | Answers |
|---|---|
| Logs | What happened to this request? |
| Metrics | How often/how much is happening? |
| Traces | Which service/database call was slow? |

Useful API metrics:

```text
Request count
Error rate (5xx)
Latency: p50, p95, p99
CPU/memory
DB connection usage
Queue depth and failed jobs
```

Never log passwords, tokens, database URLs, or complete sensitive request bodies.

## Health endpoints

| Endpoint | Meaning |
|---|---|
| `/health/live` | Process is alive; restart if not |
| `/health/ready` | Can accept traffic; dependencies needed to serve are available |

For a basic app, one `/health` is enough. As systems grow, split them.

## Safe deployment idea

```text
Commit → tests → build immutable Docker image → deploy → health check
```

An immutable image tag (Git SHA) lets you identify and roll back to a known version.

| Deployment | Meaning |
|---|---|
| Rolling | Replace instances gradually |
| Blue-green | Switch all traffic from old environment to new |
| Canary | Send a small percentage to new version first |

Single EC2 can restart briefly during deployment. Multiple healthy instances plus load balancing enable no-downtime rollouts.

## Check yourself

1. Why is p95 latency more useful than average alone?
2. What is the difference between liveness and readiness?
3. Why tag images with a Git SHA?

### Answers

1. Average hides slow experiences of the worst 5% of users.
2. Liveness asks “is process alive?”; readiness asks “should traffic be sent?”
3. It identifies the exact deployed version and makes rollback possible.

## Practice: API suddenly has 10% 500 errors

**Question:** What do you inspect first?

**Answer:** Check error-rate and latency dashboard, inspect structured logs using request ID, compare recent deployment/version, check dependency/database health and connection pool metrics. Roll back only when evidence points to the release or user impact requires it.
