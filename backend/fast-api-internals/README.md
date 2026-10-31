# FastAPI Walk-In Interview Guide

Focus on the topics below. You do not need to memorize FastAPI source code.

## Priority 1 — Must know

### 1. FastAPI layers and request flow

Know the role of Uvicorn, ASGI, Starlette, FastAPI, and Pydantic.

- [Framework layers](00-framework-layers.md)
- [Request flow](01-request-flow.md)

Be able to explain:

```text
Client → Uvicorn → middleware → route → dependencies
       → validation → endpoint → response
```

### 2. Async programming

This is the most important internal topic.

- [Async programming, cores, processes, threads, and requests](08-asynchronous-programming.md)
- [Coroutines, tasks, and event loop](09-coroutines-tasks-and-event-loop.md)

Know:

- what `async` and `await` do;
- how the event loop handles many requests;
- concurrency versus parallelism;
- why blocking code is dangerous inside `async def`;
- that a request is not a process or thread.

### 3. `async def` versus normal `def`

```text
async def → runs on the event loop
def       → FastAPI runs it in a thread pool
```

Use `async def` with async database and HTTP libraries. Do not put blocking or CPU-heavy work directly inside it.

### 4. Threads, processes, pools, and heavy work

- [Threads, processes, and pools](10-threads-processes-and-pools.md)
- [Handling heavy tasks](11-handling-heavy-tasks.md)

Remember:

```text
I/O waiting       → async/await
Blocking I/O      → thread pool
CPU-heavy work    → process pool
Long critical job → job queue
```

### 5. Validation

- [Type hints and Pydantic](02-validation.md)

```text
Type hint = says what type you expect
Pydantic  = checks the actual value
```

Know request models, response models, and why response models prevent private fields from leaking.

### 6. Dependency injection

- [Dependencies and `yield`](03-dependencies.md)

Know how `Depends` provides login users or database sessions. Know that `yield` gives a resource to the endpoint and cleans it afterward.

### 7. Database sessions and lifespan

- [Database sessions and lifespan](05-database-and-lifespan.md)

Know:

- connection pool belongs to the application;
- each request gets its own session;
- sessions must be closed;
- lifespan creates resources at startup and closes them at shutdown.

## Priority 2 — Common questions

### 8. Middleware and dependencies

- [Middleware and errors](04-middleware-and-errors.md)

```text
Middleware = common work for every request
Dependency = work for selected routes
```

### 9. Routing, responses, and OpenAPI

- [Routing, responses, and OpenAPI](07-routing-responses-and-openapi.md)

Know path, query, header, and body parameters. Know that FastAPI generates `/openapi.json`, and Swagger uses it for `/docs`.

### 10. Workers and background jobs

- [Workers and background jobs](06-workers-and-background-jobs.md)

Know that workers are separate processes and do not share memory. `BackgroundTasks` is not a durable job queue.

### 11. Errors and status codes

Know these common codes:

```text
200 = success
201 = created
400 = bad request
401 = not logged in
403 = not allowed
404 = not found
422 = validation failed
500 = unexpected server error
```

## Final revision

Read [the interview cheat sheet](12-internal-interview-cheat-sheet.md) last and answer every question aloud.

Before the interview, make sure you can clearly answer these five questions:

1. What happens when a request reaches FastAPI?
2. How does `async` handle many requests without creating a thread for each one?
3. When do you use async, a thread, a process, or a queue?
4. How do `Depends` and `yield` work?
5. How do multiple FastAPI workers handle traffic and shared data?
