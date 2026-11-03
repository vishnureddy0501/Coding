# Database Transactions — Interview Notes

## 1. What is a transaction?

A transaction is a group of database operations treated as one unit.

Either **all operations succeed** or **all operations are cancelled**.

```text
Transfer ₹1,000:

1. Remove ₹1,000 from Account A
2. Add ₹1,000 to Account B

Both succeed → COMMIT
Any one fails → ROLLBACK
```

Without a transaction, money could be removed from A but never added to B.

## 2. Basic flow

```sql
BEGIN;

UPDATE accounts SET balance = balance - 1000 WHERE id = 'A';
UPDATE accounts SET balance = balance + 1000 WHERE id = 'B';

COMMIT;
```

- **BEGIN:** Start the transaction.
- **COMMIT:** Permanently save all changes.
- **ROLLBACK:** Cancel all changes made by it.

## 3. ACID properties

Remember: **All Changes Isolated and Durable**.

### Atomicity — all or nothing

All operations succeed together or fail together.

```text
Debit succeeds + Credit fails → Roll back debit
```

### Consistency — data remains valid

The transaction must follow database rules.

- Balance cannot become negative.
- Email must remain unique.
- Order must reference an existing customer.

### Isolation — concurrent transactions remain safe

Transactions running at the same time should not produce incorrect results.

```text
Two users try to buy the final product
→ Only one purchase should succeed
```

### Durability — committed data remains saved

After commit succeeds, the change should survive an application or database restart.

## 4. When should we use transactions?

Use one when related changes must stay consistent:

- Transfer money between accounts.
- Create an order and its items.
- Reduce stock and create a purchase.
- Update a deal and add audit history.
- Apply an event and save its processed `event_id`.

## 5. Concurrency problems

### Why does this concept exist?

A backend receives many requests at the same time.

```text
User A updates a deal ─┐
                      ├→ Same database record
User B updates a deal ─┘
```

Running requests one by one would be too slow. Databases therefore allow transactions to run concurrently.

Concurrency improves performance, but two transactions may read or change the same data. This can produce the following problems.

### Dirty read

A transaction reads a change that has not been committed yet.

```text
Transaction A changes balance from ₹1,000 to ₹500
Transaction A has not committed
Transaction B reads ₹500
Transaction A fails and rolls back to ₹1,000
```

Transaction B used ₹500 even though that value never became permanent. This is called a dirty read.

### Non-repeatable read

One transaction reads the same row twice but gets different values.

It is called **non-repeatable** because repeating the same read does not return the same value.

```text
Transaction A reads deal amount = ₹10,000
Transaction B changes it to ₹20,000 and commits
Transaction A reads again = ₹20,000
```

The row changed while Transaction A was still working.

### Phantom read

One transaction runs the same search twice but gets a different set of rows.

```text
Transaction A searches for open deals → 5 rows
Transaction B creates another open deal and commits
Transaction A searches again → 6 rows
```

The newly appearing row is called a phantom row.

### Lost update

Two requests read the same value and then update it. One update is accidentally lost.

```text
Stock = 10

Request A reads 10 and writes 9
Request B reads 10 and writes 9

Final stock = 9, but it should be 8
```

Both requests calculated using the old value `10`. The second write overwrote the result of the first.

### What solves these problems?

Databases provide:

- Isolation levels to control what transactions can see.
- Locks or versions to protect concurrent updates.

## 6. Isolation levels

An isolation level controls how much one transaction can see changes made by other transactions.

### Why do we need it?

We need a balance between:

```text
More safety ←────────────→ More parallel processing
```

Blocking every transaction would be safe but slow. Allowing everything concurrently would be fast but could produce incorrect data.

An isolation level tells the database how strongly one transaction must be separated from others.

### 1. Read Uncommitted

```text
Transaction B can read changes made by Transaction A
even before Transaction A commits.
```

- Fastest but least safe.
- Dirty reads are possible.
- Rarely used for important business data.

### 2. Read Committed

```text
Transaction B can read only changes that Transaction A committed.
```

- Prevents dirty reads.
- Reading the same row again may return a new committed value.
- Common choice for normal API operations.

### 3. Repeatable Read

```text
If Transaction A reads a row once,
reading it again returns the same value during that transaction.
```

- Prevents dirty and non-repeatable reads.
- Useful when one transaction performs multiple calculations using the same data.
- Other transactions may have to wait or the database may use an older row version.

### 4. Serializable

```text
Transactions behave as if they ran one after another.
```

- Strongest isolation.
- Prevents dirty reads, non-repeatable reads and phantom reads.
- Safest, but transactions may wait or fail and need a retry.

### Simple comparison

| Level | What can I see? | Main risk |
|---|---|---|
| Read Uncommitted | Even uncommitted changes | Dirty reads |
| Read Committed | Only committed changes | Value may change when read again |
| Repeatable Read | Same previously read values | Less concurrency |
| Serializable | Works like one transaction at a time | More waiting or retries |

### Which one should we use?

- Normal CRUD: commonly **Read Committed**.
- Repeated calculation using the same rows: consider **Repeatable Read**.
- Highly critical conflicting operation: consider **Serializable** or an explicit lock.
- Exact behavior and defaults depend on the database.

### Interview answer

> I choose the lowest isolation level that safely meets the business requirement instead of using Serializable everywhere.

## 7. Locks

### Why do we need locks?

Locks stop two transactions from changing the same data at the same time.

#### Without a lock

```text
Stock = 1

User A reads stock = 1
User B reads stock = 1

User A buys it and changes stock to 0
User B also buys it and changes stock to 0

Result: Two users bought one product
```

#### With a lock

```text
User A locks the product row
→ User A reads stock = 1
→ User A changes stock to 0
→ User A commits and releases the lock

User B can now continue
→ User B reads stock = 0
→ Purchase is rejected
```

The lock makes User B wait until User A finishes. This prevents the lost update and keeps stock correct.

### Simple definition

> A lock temporarily reserves database data for one transaction so another transaction cannot make a conflicting change.

The database normally manages locks automatically.

### Common lock types

There are two separate ideas:

```text
1. Permission → Shared or Exclusive
2. Lock size  → Row or Table
```

#### Shared lock — read lock

Used when reading data.

```text
User A reads Product 101
User B can also read Product 101
```

Multiple transactions can hold a shared lock because reading does not change the value. A conflicting write may need to wait.

#### Exclusive lock — write lock

Used when changing data.

```text
User A is updating Product 101
User B cannot update the same locked product until User A finishes
```

Only one transaction can hold the conflicting write lock.

#### Row lock — how much data is locked?

Only the required row is locked.

```text
Product 101 → Locked
Product 102 → Still available
```

This allows other transactions to update different rows.

#### Table lock — how much data is locked?

The complete table is locked.

```text
Products table → Locked
All product rows may be blocked
```

It is simple but blocks more work than a row lock.

### Easy memory

```text
Shared    = Many can read
Exclusive = One can change
Row       = Lock one record
Table     = Lock all records in the table
```

Locks are normally released after commit or rollback.

Locks protect data, but waiting reduces performance. Therefore, keep transactions short.

## 8. Optimistic vs pessimistic locking

Both approaches prevent one user's update from incorrectly overwriting another user's update.

The main difference is:

```text
Pessimistic → Lock first, then update
Optimistic  → Update without waiting, but check before saving
```

### Pessimistic locking

“Pessimistic” means we expect another request may update the same row, so we lock it first.

#### Example: last product

```text
Stock = 1

User A locks the product row
User B must wait
User A changes stock to 0 and commits
User B continues and sees stock = 0
```

The database lock prevents both users from buying the final product.

```sql
SELECT * FROM inventory
WHERE product_id = 101
FOR UPDATE;
```

`FOR UPDATE` reads the row and locks it for an update until commit or rollback.

Use it when:

- Conflicts are likely.
- The operation is critical, such as stock or financial data.

Disadvantage: waiting can reduce performance and create deadlocks.

### Optimistic locking

“Optimistic” means we expect conflicts to be rare, so we do not lock the row while the user is working.

We store a version number with the row.

```text
Deal amount = ₹10,000
Version = 3
```

#### Example: two users edit the same deal

```text
User A reads amount ₹10,000, version 3
User B reads amount ₹10,000, version 3

User A saves first
→ Amount becomes ₹15,000
→ Version becomes 4

User B tries to save using version 3
→ Database finds current version is 4
→ User B's update is rejected
```

User B must reload the latest data and try again. This prevents User B from silently overwriting User A's change.

```sql
UPDATE deals
SET amount = 20000, version = version + 1
WHERE id = 50 AND version = 3;
```

If the version is still `3`, the update succeeds. If another user already changed it to `4`, zero rows are updated.

Use it when:

- Conflicts are uncommon.
- We do not want users or requests to wait while editing.

Disadvantage: the application must detect the failed version check and ask for a retry.

### Simple comparison

| Pessimistic | Optimistic |
|---|---|
| Uses a database lock | Uses a version check |
| Other request waits | Other request can continue |
| Conflict prevented before update | Conflict detected while saving |
| Good when conflicts are common | Good when conflicts are rare |

### Interview answer

> Pessimistic locking locks the row before changing it, so other transactions wait. Optimistic locking does not lock while reading; it checks a version during the update and rejects the save if someone already changed the row.

## 9. Deadlock

### Why can locking create another problem?

Transactions may lock multiple rows. If they lock them in different orders, they can wait for each other forever.

```text
Transaction A locks Row 1 and waits for Row 2
Transaction B locks Row 2 and waits for Row 1
```

The database detects it and cancels one transaction.

The cancelled transaction should be retried safely. This is expected database behavior, not database corruption.

Reduce deadlocks by:

- Updating rows in the same order.
- Keeping transactions short.
- Avoiding unnecessary locks.
- Adding useful indexes.
- Retrying the cancelled transaction with a small backoff.

## 10. FastAPI transaction example

The database controls the transaction, but the FastAPI service decides where the business operation begins, commits or rolls back.

```python
def transfer_money(db, from_id, to_id, amount):
    try:
        debit_account(db, from_id, amount)
        credit_account(db, to_id, amount)
        db.commit()
    except Exception:
        db.rollback()
        raise
```

Important points:

- Use one database session for related operations.
- Commit only after every operation succeeds.
- Roll back when an exception occurs.
- Close the session after the request.
- Keep transaction logic in the service/repository layer.

## 11. Avoid external calls inside a transaction

### Why is this important?

Database transactions should finish quickly. A CRM or payment API may be slow or unavailable.

Bad flow:

```text
Start transaction → Update DB → Wait for CRM API → Commit
```

The transaction remains open and holds locks while waiting.

Other requests may then wait for those locks, database connections remain occupied, and overall API performance drops.

Better flow:

```text
Short database transaction → Commit → Process external work
```

Use an outbox event when the external work must not be missed.

## 12. Transactional outbox

### Why did this pattern come up?

A database transaction cannot directly include Kafka as part of the same normal commit.

Problem:

```text
Database update succeeds → App crashes → Kafka event is not published
```

Solution:

```text
One database transaction
  ├── Update business data
  └── Insert event into outbox table

Outbox worker → Kafka
```

The worker retries pending events. Consumers still need idempotency because an event may be published twice.

The outbox makes sure the database change and the intention to publish the event are saved together.

## 13. Transactions across microservices

### Why is a normal transaction not enough?

Each microservice may own a separate database.

```text
Order Service → Inventory Service → Payment Service
```

The Order database cannot run `ROLLBACK` inside the Inventory or Payment databases. Network calls may also fail after an earlier service has already committed.

### Saga pattern

A Saga solves this by using a separate local transaction in each service.

```text
1. Create order
2. Reserve stock
3. Take payment
```

If payment fails, run compensating actions:

```text
Release stock → Cancel order
```

A compensating action logically reverses an earlier completed step.

Compensation is a new business operation; it is not a database rollback across all services.

## 14. Transaction vs idempotency

### Why do we need both?

A transaction protects one processing attempt. It does not stop the client, Kafka or a retry mechanism from sending the same operation again.

They solve different problems:

- **Transaction:** Keeps related database changes consistent.
- **Idempotency:** Prevents repeated requests/events from creating duplicate results.

We often need both:

```text
One transaction
  ├── Apply business update
  └── Save processed event_id
```

## 15. Best practices

- Keep transactions short.
- Read and update only required rows.
- Add suitable indexes.
- Avoid network calls and user input while a transaction is open.
- Use the required isolation level, not always the highest.
- Update records in a consistent order.
- Monitor lock waits, deadlocks and long-running transactions.

## 16. Common interview questions

### What is a transaction?

A group of operations that all commit or all roll back.

### What are ACID properties?

Atomicity, Consistency, Isolation and Durability.

### Commit vs rollback?

Commit saves changes permanently. Rollback cancels them.

### Optimistic vs pessimistic locking?

Optimistic locking checks a version during update. Pessimistic locking locks data before update.

### What is a deadlock?

Transactions hold locks and wait for each other. The database cancels one.

### Why not always use Serializable?

It is safe but reduces concurrency and may make transactions wait or retry.

### Can one transaction cover multiple microservices?

Usually not. Use local transactions with patterns such as Saga and transactional outbox.

### Should an external API call happen inside a transaction?

Normally no. It keeps database locks open while waiting for the network.

## 17. Interview answer

> A transaction groups related database operations so they all commit or all roll back. It follows ACID properties. For concurrent updates, I select a suitable isolation level and use optimistic or pessimistic locking depending on the likelihood of conflicts. I keep transactions short and avoid external API calls while holding locks. Across microservices, I use local transactions with Saga for compensating actions and transactional outbox for reliable event publishing.

## Memory flow

```text
BEGIN → Operations → COMMIT
                 └→ Failure: ROLLBACK
```

```text
One database       → Transaction
Concurrent updates → Isolation and locking
Multiple services  → Saga
Database + Kafka   → Transactional outbox
Repeated request   → Idempotency
```

