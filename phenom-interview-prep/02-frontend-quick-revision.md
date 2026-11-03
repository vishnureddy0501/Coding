# Frontend Quick Revision

## JavaScript answers in one line

- **Closure:** A function remembers variables from its outer scope even after the outer function finishes.
- **Hoisting:** JavaScript processes declarations before executing the code; access rules differ for `var`, `let`, and `const`.
- **Event loop:** It moves completed asynchronous callbacks to the call stack when the stack is free.
- **Promise:** An object representing a future success or failure result.
- **Debounce:** Run only after calls stop for a specified time; useful for search and resize.
- **Throttle:** Run at most once per interval; useful for scroll and frequent events.
- **Shallow copy:** Copies only the first level; nested objects still share references.
- **Deep copy:** Copies nested data so it does not share references.
- **`===`:** Compares value and type without type conversion.

## Event-loop order

```text
Synchronous code
→ Promise callbacks (microtasks)
→ Timer callbacks (tasks)
→ Browser rendering between tasks when needed
```

## Frontend performance answer

If asked how you optimize a slow screen:

1. Measure first using Network, Performance, and Lighthouse.
2. Check large bundles and duplicate vendor packages.
3. Split code by route and lazy-load heavy features.
4. Cache versioned static files in the browser/CDN.
5. Avoid unnecessary component renders.
6. For large grids, use row virtualization and update only changed rows.
7. Debounce repeated resize, search, and filter events.
8. Compare the same user flow before and after the change.

## API handling in the UI

Always cover these states:

- Loading
- Success with data
- Success with no data
- Validation error
- Server/network error
- Retry or recovery
- Cancellation when the component is destroyed

## Security basics

- **XSS:** Untrusted content runs as script. Escape output and avoid unsafe HTML injection.
- **CSRF:** A malicious site sends a request using the user's session. Use secure cookies and CSRF protection.
- Do not store secrets in frontend code.
- Validate on both frontend and backend.

## Component design answer

For a reusable component:

1. Keep one clear responsibility.
2. Pass data through props/inputs.
3. Send actions through events/callbacks.
4. Keep business rules outside generic UI components.
5. Support loading, empty, error, and disabled states.
6. Add accessibility and tests.

