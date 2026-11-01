# JavaScript Interview Quick Reference

## What is JavaScript?

JavaScript is a high-level programming language used to add behavior to web pages and build browser, server, mobile, and desktop applications.

## Is JavaScript single-threaded?

JavaScript executes one call stack at a time. Browser and Node.js runtimes provide asynchronous APIs, while the event loop schedules callbacks.

## `undefined` versus `null`

- `undefined`: a value has not been assigned.
- `null`: absence of a value was assigned intentionally.

## Primitive versus reference values

- Primitives are copied by value.
- Objects are copied by reference.

## `==` versus `===`

- `==` performs type coercion.
- `===` compares type and value directly.

Prefer `===`.

## `map` versus `forEach`

- `map` returns a transformed array.
- `forEach` returns `undefined` and is used for side effects.

## `slice` versus `splice`

- `slice` returns a copy and does not mutate.
- `splice` changes the original array.

## Shallow versus deep copy

- A shallow copy shares nested references.
- A deep copy creates independent nested values.

## What is a closure?

A closure is a function that remembers variables from the scope where it was created.

## What is hoisting?

Hoisting is JavaScript processing declarations before code execution. Initialization behavior depends on the declaration type.

## What is the event loop?

The event loop moves queued callbacks to the call stack when the stack is empty. Microtasks run before the next task.

## What is a Promise?

A Promise represents the future success or failure of an asynchronous operation.

## Debounce versus throttle

- Debounce waits until calls stop.
- Throttle limits how often a function runs.

## `localStorage` versus `sessionStorage`

- `localStorage` remains until cleared.
- `sessionStorage` lasts for the current tab session.

## What is event delegation?

Event delegation adds one listener to a parent and handles child events using bubbling.

## What is prototypal inheritance?

Objects can inherit properties and methods from another object through the prototype chain.

## What is currying?

Currying converts a function with multiple arguments into chained functions that take one argument at a time.

## What is memoization?

Memoization stores previous function results and reuses them for repeated inputs.

## What causes memory leaks in frontend applications?

- Unremoved event listeners
- Uncleared timers
- Long-lived closures holding large objects
- Unbounded caches
- Detached DOM references
- Subscriptions that are never cleaned up
