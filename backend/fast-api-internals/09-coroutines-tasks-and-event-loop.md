# 9. Coroutines, Tasks, and Event Loop

## Normal async usage

Most of the time, write this:

```python
async def get_user():
    return await database.get_user()


user = await get_user()
```

`await get_user()` runs the async function and waits for its result.

## What is a coroutine?

An `async def` function is an async function.

Calling it without `await` does not run it immediately:

```python
coroutine = get_user()
```

`coroutine` only represents work that can run later. Usually, you do not need to write code this way. Use:

```python
user = await get_user()
```

Remember:

```text
get_user()       = creates the async work
await get_user() = runs it and gets the result
```

## What is a task?

A task tells the event loop to start a coroutine and manage it.

```python
task = asyncio.create_task(get_user())

# Other Python code can run here.

user = await task
```

Why use a task? To start independent async work without waiting for it immediately.

Example—start two operations together:

```python
user_task = asyncio.create_task(get_user())
orders_task = asyncio.create_task(get_orders())

user = await user_task
orders = await orders_task
```

The simpler version is:

```python
user, orders = await asyncio.gather(
    get_user(),
    get_orders(),
)
```

Use this only when the operations do not depend on each other.

## What is the event loop?

The event loop manages async work:

```text
Run user task
User task waits for database
Run orders task
Database result arrives
Continue user task
```

FastAPI already runs your `async def` endpoint using the event loop. You do not need to create a task for the endpoint yourself.

## Simple definitions

```text
Coroutine = async work created by calling an async function
Task = coroutine scheduled to run
Event loop = manager that runs and switches async tasks
```

## Interview answer

“Calling an async function creates a coroutine. Awaiting it runs the work and gets the result. A task schedules a coroutine to run, and the event loop manages the tasks.”
