# 6. Workers and Background Jobs

One FastAPI worker is one process with one event loop.

```text
Load balancer
├── Worker 1
├── Worker 2
└── Worker 3
```

Workers do not share Python memory. Put shared data in PostgreSQL, Redis, or another external system—not a global dictionary.

## Background work

FastAPI `BackgroundTasks` is okay for small, unimportant work. The job can be lost if the process crashes.

Use a queue and separate worker for long or important jobs:

```text
API → queue → job worker → result
```

Use this when jobs need retries or must not be lost.

**Interview answer:** “Workers are separate processes. I use a durable queue for long or critical jobs.”
