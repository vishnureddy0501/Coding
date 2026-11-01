# Promises — Detailed Guide

## Definition

A Promise represents a value that may become available in the future.

Promise states:

```text
pending → fulfilled
        ↘ rejected
```

After a Promise settles, its state cannot change.

## Creating a Promise

```javascript
const promise = new Promise((resolve, reject) => {
  const success = true;

  if (success) resolve('Completed');
  else reject(new Error('Failed'));
});
```

The Promise executor runs immediately. Promise handlers run later as microtasks.

## Handling a Promise

```javascript
promise
  .then(value => console.log(value))
  .catch(error => console.error(error))
  .finally(() => console.log('Finished'));
```

## Promise chaining

Every `.then` returns a new Promise.

```javascript
getUser()
  .then(user => getOrders(user.id))
  .then(orders => getOrderDetails(orders[0].id))
  .catch(handleError);
```

Always return the next value or Promise.

```javascript
// Wrong: the chain cannot wait for getOrders.
getUser().then(user => {
  getOrders(user.id);
});

// Correct
getUser().then(user => getOrders(user.id));
```

## Promise combinators

### `Promise.all`

Use when every operation must succeed.

```javascript
const [user, orders] = await Promise.all([
  getUser(),
  getOrders()
]);
```

Rejects as soon as one input rejects.

### `Promise.allSettled`

Use when every result is needed, including failures.

```javascript
const results = await Promise.allSettled(requests);
```

Each result contains `status` and either `value` or `reason`.

### `Promise.race`

Returns the first settled Promise, whether fulfilled or rejected.

```javascript
await Promise.race([request, timeout]);
```

### `Promise.any`

Returns the first fulfilled Promise. It rejects only when every input rejects.

## Async and await

An `async` function always returns a Promise.

```javascript
async function loadDashboard() {
  try {
    const response = await fetch('/api/dashboard');

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    return await response.json();
  } catch (error) {
    console.error(error);
    throw error;
  }
}
```

Code after `await` continues as a microtask.

## Sequential versus parallel work

Sequential:

```javascript
const user = await getUser();
const orders = await getOrders(user.id);
```

Parallel:

```javascript
const [settings, notifications] = await Promise.all([
  getSettings(),
  getNotifications()
]);
```

Run operations in parallel only when they do not depend on each other.

## Promises in loops

`forEach` does not wait for async callbacks.

```javascript
// Sequential
for (const item of items) {
  await save(item);
}

// Parallel
await Promise.all(items.map(save));
```

For large lists, use limited concurrency rather than starting every request at once.

## Handling timeouts

```javascript
function timeout(ms) {
  return new Promise((_, reject) => {
    setTimeout(() => reject(new Error('Timed out')), ms);
  });
}

await Promise.race([fetchData(), timeout(5000)]);
```

A timeout does not automatically cancel the original request. Use `AbortController` when cancellation is required.

## Common mistakes

- Missing `return` in a `.then` chain
- Missing `await`
- Using async `forEach`
- Running independent operations sequentially
- Ignoring rejected Promises
- Catching an error without logging or rethrowing
- Starting an unlimited number of requests

## Interview summary

> A Promise represents a future asynchronous result. Promise handlers run as microtasks. Chaining works because every `.then` returns a new Promise. I use `Promise.all` for independent operations that must all succeed, `allSettled` when I need every outcome, `race` for the first settled result, and `any` for the first successful result.
