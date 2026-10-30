# 01 — How to think in a system-design interview

System design is not “draw every AWS service.” It is explaining a reasonable solution for a given requirement.

## The order to follow every time

```text
Requirements → scale estimate → API/data model → simple architecture
→ bottlenecks → improvements and trade-offs
```

### 1. Clarify requirements

Ask what matters before designing.

For “design a notification system,” ask:

- Which channels: email, push, SMS, in-app?
- Must it be instant, or can it take seconds?
- Can duplicates happen?
- Do we need delivery history?
- How many notifications per day?

Separate requirements:

| Functional | Non-functional |
|---|---|
| User creates a notification | Low delay |
| Worker delivers it | Reliable delivery |
| User sees history | Scales with traffic |

### 2. Estimate only what changes the design

You do not need perfect maths.

```text
1 million requests/day ≈ 12 requests/second average
Peak may be 10x = 120 requests/second
```

Useful questions:

- Read-heavy or write-heavy?
- Small records or files/videos?
- Does order matter?
- How long is data retained?

### 3. Start simple

```text
Client → API service → PostgreSQL
```

Then add a component only for a reason:

```text
Slow repeated reads       → Redis cache
Slow background work      → queue + worker
Large file                → object storage
Too many reads            → read replica
Too many writes/data      → partition/shard
```

### 4. State trade-offs

Strong answers say both benefit and cost:

```text
Redis makes reads faster, but cached values can be stale.
Kafka handles high event volume, but adds operations and duplicate handling.
One SQL database is simple and transactional, but can become a write bottleneck.
```

## A useful drawing style

```text
User
  → Load balancer
  → API instances
  → PostgreSQL
       ↘ Redis (hot reads)
       ↘ Queue → Worker (slow work)
```

Arrows should answer: “who calls whom?”

## Check yourself

1. Why should requirements come before choosing Kafka?
2. When should you add Redis?
3. What makes an answer stronger than just naming services?

### Answers

1. Kafka may be unnecessary if work is small/simple; requirements decide the tool.
2. When repeated reads are expensive and slightly stale data is acceptable.
3. Explaining the reason, trade-off, failure case, and data flow.

## Practice: design a “like” button

**Question:** A user likes a post. Show a simple first design.

**Good answer:**

```text
Client → POST /posts/{id}/likes → API → likes table
                                      → increment like_count
```

Use a unique database constraint on `(post_id, user_id)` so a user cannot like twice. Start synchronously. If very high traffic later makes count updates expensive, publish an event and maintain an eventually consistent counter.
