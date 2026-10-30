# 03 — Databases, data modelling, and indexes

## Choose by access pattern

Ask: “What queries will the application make most often?”

| Need | Good starting choice |
|---|---|
| Relationships, transactions | PostgreSQL/MySQL |
| Flexible nested document | MongoDB |
| Very fast temporary lookup/cache | Redis |
| Full-text search | Elasticsearch/OpenSearch |
| Large files | S3/object storage |

Do not choose a database because it is fashionable.

## SQL modelling example

```text
users(id, email, name)
jobs(id, company_id, title, created_at)
applications(id, job_id, user_id, status, created_at)
```

Use foreign keys and unique constraints for important correctness rules:

```text
users.email unique
applications(job_id, user_id) unique
```

## Indexes

An index is a lookup structure that avoids scanning every row.

```sql
SELECT * FROM jobs
WHERE company_id = ?
ORDER BY created_at DESC
LIMIT 20;
```

Good index:

```text
(company_id, created_at DESC)
```

Index column order matters. Put equality filters first, then range/order columns.

Indexes improve reads but make writes slower and use storage. Do not index every column.

## Transactions and concurrency

Use a transaction when related writes must succeed or fail together.

```text
Create order
Decrease inventory
Create payment record
```

For a low-stock item, avoid overselling with one of these:

- Atomic conditional update: decrement only when stock > 0.
- Row lock for short critical work.
- Optimistic locking with a version column and retry.

## Replicas, partitioning, sharding

```text
Primary DB: writes
Read replica: extra read traffic
```

Replication can cause replica lag: immediately after a write, a replica may not show the new value.

- **Partitioning:** split one database table by date/region.
- **Sharding:** split data across separate database servers. Use only after simpler options fail.

## Check yourself

1. Why is `(company_id, created_at)` better than two separate indexes for the example query?
2. What problem does a unique constraint solve that application code alone does not?
3. Why can a read replica show old data?

### Answers

1. It supports filtering and ordering together.
2. Concurrent requests cannot bypass a database-enforced rule.
3. Replication is asynchronous in many setups.
