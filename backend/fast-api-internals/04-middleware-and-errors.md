# 4. Middleware and Errors

## Middleware vs dependency

### Middleware

**Definition:** Middleware is a function that runs for every request before and after the endpoint.

```text
Request arrives
    ↓
Middleware runs before endpoint
    ↓
Endpoint runs
    ↓
Middleware continues after endpoint
    ↓
Response is sent
```

In the example below:

- code before `call_next(request)` runs before the endpoint;
- `call_next(request)` runs the endpoint;
- code after `call_next(request)` runs after the endpoint.

This middleware measures how long **every request** takes:

```python
import time


@app.middleware("http")
async def add_process_time(request, call_next):
    start_time = time.perf_counter()  # Before endpoint

    response = await call_next(request)  # Run endpoint

    # After endpoint
    process_time = time.perf_counter() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response
```

For every endpoint, it:

```text
1. Starts a timer.
2. Runs the endpoint using call_next(request).
3. Stops the timer.
4. Adds the time to the response header.
```

This is useful for finding slow API requests. The client receives a header such as:

```text
X-Process-Time: 0.025
```

### Dependency

This dependency checks for a token:

```python
def check_login(token: str = Header()):
    if token != "secret":
        raise HTTPException(status_code=401)
    return {"name": "Aman"}


@app.get("/profile")
def profile(user=Depends(check_login)):
    return user


@app.get("/hello")
def hello():
    return {"message": "Hello"}
```

`check_login` runs for `/profile` because that endpoint uses `Depends(check_login)`. It does not run for `/hello`.

```text
Middleware example → measure every request
Dependency example → check login only where needed
```

## Errors

```python
if user is None:
    raise HTTPException(status_code=404, detail="User not found")
```

Remember:

```text
400 = bad request
401 = not logged in
403 = logged in, but not allowed
404 = not found
500 = unexpected server error
```

**Interview answer:** “Middleware handles common work for all requests. A dependency runs for selected routes and can provide values such as the current user or database session.”
