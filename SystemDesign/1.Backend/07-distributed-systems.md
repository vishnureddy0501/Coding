# 07 — Distributed systems essentials

Distributed systems are multiple machines that communicate over an unreliable network.

## Replication and consistency

```text
Primary database → replica A
                 → replica B
```

Replication improves read capacity and availability, but replicas may lag.

For a newly created payment/order, read from the primary when the user must immediately see the latest state. For a feed or analytics page, eventual consistency is often fine.

## CAP in practical words

During a network partition, a distributed system cannot guarantee both:

- every node returns the newest value (**consistency**), and
- every request receives a response (**availability**).

This does not mean “SQL is CP and NoSQL is AP.” The choice is made per system/operation during failure.

## Distributed lock

Think of a **distributed lock** as one shared “busy” flag that all servers can see.

Example: three worker servers wake up at 9 AM. You want only one of them to generate the daily sales report.

```text
Worker A: "Is daily-report lock free?"
Redis:    "Yes. Worker A owns it for 5 minutes."

Worker B: "Is daily-report lock free?"
Redis:    "No. Worker A owns it. Do not generate the report."
```

Worker A generates the report, then removes the lock. A lock is usually stored in Redis because every worker can read the same Redis value.

### Why TTL is needed

What if Worker A crashes after taking the lock?

```text
Worker A crashes
       ↓
Lock remains forever
       ↓
Workers B and C can never generate the report
```

So the lock has a **TTL** (expiry time), for example 5 minutes. If Worker A dies, Redis automatically removes the lock after 5 minutes and another worker can continue.

```text
SET daily-report-lock worker-a NX EX 300
```

`NX` means “set this only if it does not already exist.” `EX 300` means “delete it automatically after 300 seconds.”

### Important caution

If the report takes longer than 5 minutes, the lock can expire while Worker A is still working. Then Worker B may start the same job. Locks are useful for coordination, but they are not the best first choice for important business correctness.

For a rule such as “create only one report for this date” or “one user can apply once,” prefer a database unique constraint or atomic update. The database gives a clearer final guarantee.

## Consistent hashing

When many cache nodes exist, map a key to a position on a hash ring.

Adding/removing one node moves only part of the keys, not all keys. Used in distributed caches and partitions.

## Idempotency is a distributed-systems tool

Network timeout does not tell a client whether the server completed work. Retrying is necessary; idempotency makes retry safe.

## Check yourself

1. Why can a replica return old data?
2. When is a DB constraint safer than a distributed lock?
3. What does consistent hashing reduce?

### Answers

1. The primary write may not have reached it yet.
2. When the rule is about one row/resource, such as one application per user/job.
3. The number of keys remapped when nodes change.

## Practice: one scheduled report per day

**Question:** You run three worker instances but want exactly one daily report.

**Answer:** Prefer a scheduler that records `report_date` in a DB table with a unique constraint. Each worker attempts insert; one succeeds and produces the report. This is easier to reason about than a long-lived distributed lock.
