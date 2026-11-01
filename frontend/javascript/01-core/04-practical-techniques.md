# Practical JavaScript Techniques

## 1. Debouncing

Debouncing runs a function only after calls stop for a given delay.

Use it for search input, validation, and resize completion.

```javascript
function debounce(fn, delay) {
  let timer;

  return function (...args) {
    clearTimeout(timer);
    timer = setTimeout(() => fn.apply(this, args), delay);
  };
}
```

## 2. Throttling

Throttling limits a function to at most once per time interval.

Use it for scrolling, mouse movement, and continuous resize events.

```javascript
function throttle(fn, delay) {
  let waiting = false;

  return function (...args) {
    if (waiting) return;

    fn.apply(this, args);
    waiting = true;
    setTimeout(() => { waiting = false; }, delay);
  };
}
```

## 3. Memoization

Memoization caches a function result for repeated inputs.

```javascript
function memoize(fn) {
  const cache = new Map();

  return function (value) {
    if (cache.has(value)) return cache.get(value);
    const result = fn(value);
    cache.set(value, result);
    return result;
  };
}
```

Use bounded caches for applications with many possible keys.

## 4. Immutability

Create new values instead of mutating shared state.

```javascript
const updatedUser = { ...user, name: 'New name' };
const updatedItems = items.map(item =>
  item.id === changed.id ? changed : item
);
```

Immutability makes state changes predictable and easier to debug.

## 5. Optional cancellation

Cancel stale requests with `AbortController`.

```javascript
const controller = new AbortController();

fetch('/api/search', { signal: controller.signal });
controller.abort();
```

This is useful when search text or routes change before a request completes.

## 6. Browser storage summary

| Storage | Lifetime | Sent to server automatically? |
|---|---|---:|
| `localStorage` | Until cleared | No |
| `sessionStorage` | Tab session | No |
| Cookie | Configurable | Usually yes |
| IndexedDB | Until cleared | No |

Do not store sensitive access tokens in browser storage when secure HTTP-only cookies are available.

## 7. Performance habits

- Avoid unnecessary DOM work.
- Batch state changes.
- Lazy-load heavy features.
- Cancel stale requests.
- Use pagination or virtualization for large lists.
- Measure before optimizing.
- Remove event listeners and timers during cleanup.
