# 10. Threads, Processes, and Pools

## Thread

A thread is a worker inside a process. Threads share the same memory.

Use a thread for synchronous code that blocks while waiting:

```python
result = await asyncio.to_thread(blocking_api_call)
```

## Process

A process is a separate running program with its own Python memory.

Use another process for heavy calculations such as image resizing or large data processing.

## What is a pool?

A pool is a fixed group of reusable workers.

```text
Tasks waiting
    ↓
Pool
├── Worker 1
├── Worker 2
└── Worker 3
```

When all workers are busy, new tasks wait. A pool prevents the app from creating unlimited threads or processes.

## Thread pool vs process pool

```text
Thread pool  = blocking work that mostly waits
Process pool = heavy work that keeps the CPU busy
```

FastAPI runs normal `def` endpoints in a thread pool:

```python
@app.get("/old-api")
def old_api():
    return blocking_library.call()
```

Do not create a new pool for every request. Create it once and reuse it.

**Interview answer:** “Threads are useful for blocking I/O. Processes are useful for CPU-heavy work. A pool keeps a limited number of reusable workers.”
