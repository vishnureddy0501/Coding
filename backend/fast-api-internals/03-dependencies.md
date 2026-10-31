# 3. Dependency Injection

A dependency is a helper FastAPI runs before your endpoint.

Think of office security:

```text
Security checks your ID → then you enter
```

```python
def get_current_user():
    return {"id": 1, "name": "Aman"}


@app.get("/profile")
async def profile(user=Depends(get_current_user)):
    return user
```

FastAPI calls `get_current_user()` and gives its result to `profile()`.

Use dependencies for login, permissions, database sessions, and common headers.

Dependencies can depend on other dependencies. FastAPI builds a graph and runs them in order. By default, it reuses a dependency's result within the same request.

## Cleanup with `yield`

`yield` gives a resource to the endpoint temporarily.

```python
async def get_db():
    session = create_session()       # 1. Open database session
    try:
        yield session                # 2. Give it to the endpoint
    finally:
        await session.close()        # 4. Close it after the endpoint


@app.get("/users")
async def users(db=Depends(get_db)):
    return await db.get_users()      # 3. Use the session
```

The order is:

```text
Open session
    ↓
yield gives session to endpoint
    ↓
Endpoint finishes
    ↓
Code after yield closes session
```

The `finally` block also runs when the endpoint fails, so the database session is still closed.

Remember: **`yield` means “use this now; I will clean it up afterward.”**

**Interview answer:** “A yield dependency gives a resource to the endpoint and cleans it up after the request finishes.”
