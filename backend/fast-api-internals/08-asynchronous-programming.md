# 8. Asynchronous Programming

## What is it?

Async programming lets the app do other work while it is waiting.

```text
Request A waits for database
        ↓
App works on Request B
        ↓
Database finishes
        ↓
App continues Request A
```

It is similar to JavaScript async/await.

```javascript
const user = await getUser();
```

```python
user = await get_user()
```

## When should we use it?

Use async when waiting for:

- a database;
- another API;
- Redis;
- network data.

```python
@app.get("/users")
async def users():
    return await database.get_users()
```

`await` does not create a thread. It pauses this work and lets the event loop run other work.

## Who takes care of the paused work?

The **event loop** remembers the paused coroutine and where it stopped. Its local variables are also kept safe.

The event loop does not perform the database or Redis work itself:

| Operation | Who performs the work? |
| --- | --- |
| Database query | The database server, such as PostgreSQL |
| API call | The other API's server |
| Redis command | The Redis server |

Your async library sends the request through a network connection. The operating system watches that connection while Python does other work.

## How does the result come back?

For a database query:

```text
1. Python sends query to database.
2. Database server runs the query.
3. Python coroutine pauses at await.
4. Event loop runs another request.
5. Database sends the result back through the network.
6. Operating system sees data on the connection.
7. Event loop wakes the paused coroutine.
8. Python continues from the line after await.
```

The same flow is used for another API or Redis. Only the remote server changes.

```text
Paused Python work → remembered by event loop
Actual operation   → done by database/API/Redis server
Network waiting    → watched by operating system
Result is ready    → event loop continues the coroutine
```

## What if the other API is in the same service?

No new thread is automatically created.

### Calling a Python function directly

```python
@app.get("/users")
async def users():
    return await get_orders()
```

`users()` and `get_orders()` run on the same event loop. No new thread is created.

## Concurrency vs parallelism

```text
Concurrency = one chef works on many dishes by switching
Parallelism = different chefs work on different dishes at the same time
```

### Concurrency in Python

Multiple tasks make progress by taking turns. One event loop switches tasks when one reaches `await`.

```text
Task A runs → Task A waits → Task B runs → Task A continues
```

### Parallelism in Python

Multiple tasks run at exactly the same time, usually in separate processes on different CPU cores.

```text
CPU core 1 → Process A runs
CPU core 2 → Process B runs at the same time
```

Remember:

```text
Async/event loop  → concurrency
Processes/cores   → parallelism
```

## Core, process, thread, and request in a backend

Suppose your app is in `main.py`:

```python
app = FastAPI()


@app.get("/users")
async def users():
    return await database.get_users()
```

You run two workers:

```bash
uvicorn main:app --workers 2
```

### Worker and process

For this command, each worker is a separate process running its own copy of your FastAPI app.

```text
Worker 1 = Process 1 = one running copy of your app
Worker 2 = Process 2 = another running copy of your app
```

Each worker has its own memory, event loop, database pool, and threads. Worker 1 cannot directly read Worker 2's Python variables.

### Request

A request is not a process or thread. It is simply work sent to one existing worker.

```text
GET /users → one available worker handles it
```

One worker can handle many async requests. FastAPI does not create a process or thread for every request.

### Thread

Each worker has one main thread that runs the event loop.

An `async def` endpoint runs on this main thread:

```python
@app.get("/users")
async def users():
    return await database.get_users()
```

A normal `def` endpoint is synchronous code. It does not use `async` or `await`, so FastAPI does not run it on the main event-loop thread. A thread from the thread pool runs it instead:

```python
@app.get("/reports")
def reports():
    return blocking_library.get_report()
```

The function is still synchronous. It runs from start to finish on that thread.

```text
Synchronous = no await; the function waits until its work finishes
Thread      = where the function runs
```

These are different ideas. Synchronous code can run on the main thread or another thread.

FastAPI chooses another thread for normal `def` endpoints because many Python libraries are blocking. This prevents one blocking function from freezing all async requests on the main event loop.

### How this differs from JavaScript

In normal Node.js, synchronous code runs on the main event-loop thread and blocks it:

```javascript
function reports() {
  return blockingWork(); // Blocks the Node.js event loop.
}
```

FastAPI/Starlette makes a different framework choice:

```text
Node.js synchronous function → normally runs on main thread
FastAPI normal def endpoint  → automatically runs in thread pool
```

Python itself does not move `def` functions to another thread. FastAPI does this specifically for endpoint functions and dependencies.

FastAPI keeps several reusable threads together. This group is called the **thread pool**.

```text
async def → main thread and event loop
normal def → one thread from the thread pool
```

Important: blocking code written directly inside `async def` is not moved automatically. It will block the main thread.

```mermaid
flowchart TB
    Code[Your main.py code] --> Command[uvicorn main:app --workers 2]

    Command --> W1[Worker 1 - Process 1]
    Command --> W2[Worker 2 - Process 2]

    W1 --> M1[Main thread and event loop]
    M1 --> A[Async Request A]
    M1 --> B[Async Request B]
    W1 --> TP1[Thread pool for blocking def work]

    W2 --> M2[Main thread and event loop]
    M2 --> C[Async Request C]
    M2 --> D[Async Request D]
    W2 --> TP2[Thread pool for blocking def work]
```

### CPU core

A CPU core is the hardware that actually executes a thread.

The operating system decides which core runs which thread. A worker is not permanently attached to one core.

```mermaid
flowchart LR
    T1[Worker 1 main thread] --> OS[Operating system]
    T2[Worker 1 pool thread] --> OS
    T3[Worker 2 main thread] --> OS

    OS --> C1[CPU Core 1]
    OS --> C2[CPU Core 2]
```

With one core, the operating system switches between threads quickly. With multiple cores, different threads can run at the same time.

### Remember

```text
Worker = one running copy of your FastAPI app
Process = a running program with its own memory
Thread = one flow of code inside a process
Core = the physical CPU part that runs that flow of code
Request = one API call handled by a worker
```

```text
Thread = work to be run
Core = hardware that runs the work
```

**Interview answer:** “One FastAPI worker is one running process. It can handle many requests. When an async request waits at `await`, the event loop works on another request. `await` does not create a thread.”
