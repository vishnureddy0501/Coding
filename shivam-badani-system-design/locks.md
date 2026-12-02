# Database locks

Imagine two people trying to book the last seat. Both see it as free before either finishes. If both bookings succeed, you’ve hit a **race condition**. A lock lets one transaction hold a resource while it finishes its work. [Original article](https://medium.com/@ajaygopiginka/how-locking-works-when-thousands-of-users-access-the-same-record-a-system-design-deep-dive-378ae265e41c)

| Concept | What happens |
| --- | --- |
| **Pessimistic locking** | Take a lock before checking and changing the data. A competing buyer waits, then checks the latest state. This helps when conflicts are likely. |
| **Optimistic locking** | Both buyers read version 1. The first save moves it to version 2. The second save fails because it still expects version 1. This works well when conflicts are rare and the user can refresh and try again. |
| **Row-level locking** | The lock covers a single database row. A1 can be locked while someone else books A2. |
| **Distributed locking** | Several app servers use a shared system such as Redis so only one can work on the same task at a time. The article’s Redis example uses an expiry so an abandoned lock can clear. |
| **Deadlock** | One transaction holds A1 and is waiting for A2. Another holds A2 and is waiting for A1. They’re stuck waiting for each other. |

A profile edit is a good fit for a version check because conflicting edits are rare. During a flash sale, buyers competing for the same item can still form a queue, so keep the locked work short.

## Pessimistic locking on a row or a table

**Pessimistic** describes when you lock. You lock before checking whether the seat is free. **Row-level** and **table-level** describe what you lock. Both are common ways to apply that strategy.

- **Row-level.** Lock A1 with `SELECT ... FOR UPDATE`. Another buyer can still book A2.
- **Table-level.** Lock the `seats` table against writes before checking A1. A buyer for A2 also has to wait. [PostgreSQL lock modes](https://www.postgresql.org/docs/current/explicit-locking.html)

## Who handles deadlocks in microservices?

- **All waits are in one PostgreSQL instance.** PostgreSQL detects the deadlock automatically, even when the transactions come from different services. It aborts one transaction with error `40P01`, so the others can continue. The app decides whether it’s safe to retry the aborted transaction. [PostgreSQL deadlocks](https://www.postgresql.org/docs/current/explicit-locking.html#LOCKING-DEADLOCKS) · [Error codes](https://www.postgresql.org/docs/current/errcodes-appendix.html)
- **A wait crosses into another database, Redis, or an HTTP call.** Each system sees only its part of the cycle. For example, Booking holds a seat lock while waiting for an HTTP reply from Inventory, which needs that same lock. PostgreSQL sees Inventory waiting for the row. The HTTP wait happens outside the database.

Take locks in a consistent order. Finish database transactions before waiting on network calls, and set timeouts on those calls.

## Express.js one-liners with PostgreSQL

Use the `pg` package. In an async route, get `client` with `await pool.connect()`. Use that same client for `BEGIN`, your queries, and `COMMIT` or `ROLLBACK`. Release it when done. [Node-postgres transactions](https://node-postgres.com/features/transactions)

**Pessimistic locking on one row.** `FOR UPDATE` locks the seat selected by `WHERE id = $1`. Check `rows[0]` and book the seat in the same transaction.

```js
const { rows } = await client.query('SELECT booked FROM seats WHERE id = $1 FOR UPDATE', [seatId]);
```

**Optimistic locking.** Send the version the buyer saw. If `rowCount` is `0`, return `409 Conflict` because the seat changed or is unavailable. [Node-postgres query results](https://node-postgres.com/apis/result)

```js
const { rowCount } = await client.query('UPDATE seats SET booked = true, version = version + 1 WHERE id = $1 AND version = $2 AND booked = false', [seatId, version]);
```

**Distributed locking.** When servers share PostgreSQL, use the same advisory lock key for the same task. Run the task only if `lock.rows[0].acquired` is `true`. The lock ends with the transaction. [PostgreSQL advisory lock functions](https://www.postgresql.org/docs/current/functions-admin.html#FUNCTIONS-ADVISORY-LOCKS)

```js
const lock = await client.query('SELECT pg_try_advisory_xact_lock($1::bigint) AS acquired', [taskId]);
```

**Deadlock.** In `catch`, check `err.code === '40P01'`. After `ROLLBACK`, retry the whole transaction if it’s safe, with a retry limit.
