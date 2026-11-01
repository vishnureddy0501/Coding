# Asynchronous JavaScript

## 1. Event loop

JavaScript executes one call stack at a time. The browser handles timers, network requests, and DOM events outside the stack.

```text
Call stack
    ↕
Event loop
    ↕
Microtask queue and task queue
```

The event loop moves queued work to the call stack only when the stack is empty.

## 2. Tasks and microtasks

### Microtasks

- Promise handlers
- `queueMicrotask`
- Code after `await`

### Tasks

- `setTimeout`
- `setInterval`
- DOM events
- Message events

After the current stack finishes, JavaScript drains microtasks before running the next task.

```javascript
console.log('A');

setTimeout(() => console.log('B'), 0);
Promise.resolve().then(() => console.log('C'));

console.log('D');

// A, D, C, B
```

## 3. Timers

```javascript
const timeoutId = setTimeout(callback, 1000);
clearTimeout(timeoutId);

const intervalId = setInterval(callback, 1000);
clearInterval(intervalId);
```

The delay is a minimum wait, not an exact execution time.

## 4. Promises

A Promise represents the future result of an asynchronous operation.

States:

- Pending
- Fulfilled
- Rejected

```javascript
fetchUser()
  .then(user => fetchOrders(user.id))
  .then(orders => console.log(orders))
  .catch(error => console.error(error))
  .finally(() => hideLoader());
```

Always return the next Promise from a `.then` handler.

## 5. Promise combinators

| Method | Behavior |
|---|---|
| `Promise.all` | Fails when any Promise rejects |
| `Promise.allSettled` | Waits for every result |
| `Promise.race` | Returns the first settled result |
| `Promise.any` | Returns the first fulfilled result |

## 6. Async and await

`async/await` is syntax built on Promises.

```javascript
async function loadData() {
  try {
    const response = await fetch('/api/data');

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

Use `Promise.all` for independent operations that can run in parallel.

## 7. Error handling

```javascript
try {
  riskyOperation();
} catch (error) {
  console.error(error.message);
} finally {
  cleanup();
}
```

Use `throw` to stop the current flow and pass an error to the nearest handler.

```javascript
if (!user) {
  throw new Error('User is required');
}
```

### Custom errors

```javascript
class ValidationError extends Error {
  constructor(message) {
    super(message);
    this.name = 'ValidationError';
  }
}
```

## 8. Common mistakes

- Forgetting to `await` or return a Promise
- Using `forEach` with async callbacks
- Catching an error and silently ignoring it
- Running independent operations sequentially
- Creating an infinite microtask chain
- Forgetting to clear timers when components are destroyed

Use this for sequential async loops:

```javascript
for (const item of items) {
  await processItem(item);
}
```

Use this for parallel work:

```javascript
await Promise.all(items.map(processItem));
```
