# 11. Handling Heavy Tasks

First ask: is the task waiting or calculating?

```text
Database or API wait → async/await
Blocking old library → thread pool
Heavy calculation    → process pool
Long important job   → job queue
```

## Small blocking task

Move it to a thread:

```python
result = await asyncio.to_thread(blocking_function)
```

## CPU-heavy task

Examples are image processing, PDF conversion, and large calculations. Move them to a process pool or separate worker so they do not block API requests.

## Long or important task

Put it in a queue:

```text
FastAPI → Queue → Worker → Database
```

FastAPI quickly returns a job ID. A separate worker completes the job.

Use a queue when the job:

- takes a long time;
- needs retries;
- must not be lost if FastAPI restarts.

FastAPI `BackgroundTasks` is only for small, non-critical work. It runs inside the API process and can be lost during a crash.

**Interview answer:** “I use async for I/O waiting, threads for blocking I/O, processes for CPU work, and a durable queue for long or critical jobs.”
