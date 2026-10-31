# 12. FastAPI Internals — Interview Cheat Sheet

## What is FastAPI?

A Python framework for building APIs. It uses Starlette for web features and Pydantic for data validation.

## Is FastAPI a server?

No. Uvicorn is the server that runs the FastAPI app.

## What is ASGI?

The rules Uvicorn and FastAPI use to pass requests and responses.

## What happens to a request?

```text
Uvicorn → middleware → route → dependencies → validation
        → endpoint → response validation → Uvicorn
```

## Type hints vs Pydantic?

Type hints say what type you expect. Pydantic checks the actual value.

## What is dependency injection?

FastAPI runs a helper and gives its result to an endpoint. Common examples are the current user and database session.

## What does `yield` do in a dependency?

It gives a resource to the endpoint, then cleans it up after the request.

## Middleware vs dependency?

Middleware runs for every request. A dependency runs only on routes that use it.

## What is lifespan?

Code that runs when the app starts and stops. Use it for database pools and shared HTTP clients.

## What is async programming?

It lets the app handle other work while waiting for I/O.

## Does `await` create a thread?

No. It pauses the current coroutine and gives control to the event loop.

## Coroutine vs task?

A coroutine is async work. A task schedules that work on the event loop.

## Concurrency vs parallelism?

Concurrency is one chef switching between dishes. Parallelism is many chefs working at the same time.

## What happens to a normal `def` endpoint?

FastAPI runs it in a thread pool.

## Thread pool vs process pool?

A thread pool is for blocking work that waits. A process pool is for heavy CPU work.

## Why use a pool?

It reuses a limited number of workers instead of creating unlimited workers.

## How should heavy work be handled?

```text
I/O waiting       → async
Blocking I/O      → thread
CPU-heavy work    → process
Long critical job → queue
```

## Is `BackgroundTasks` a job queue?

No. It runs inside FastAPI and may lose work if the process crashes.

## Do multiple workers share memory?

No. Each worker is a separate process. Shared data belongs in PostgreSQL, Redis, or another external system.

## What is `/openapi.json`?

FastAPI-generated information about routes, inputs, and outputs. Swagger reads it to build `/docs`.

## Final answer to practise

“Uvicorn runs the FastAPI application. A request passes through middleware, routing, dependencies, validation, and the endpoint. Async handles I/O waiting. FastAPI moves normal `def` routes to a thread pool. I use processes for CPU-heavy work and a queue for long, important jobs.”
