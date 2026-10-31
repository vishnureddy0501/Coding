# 5. Database Sessions and Lifespan

Do not open a brand-new database engine for every request.

```text
App starts → create connection pool
Request    → borrow one connection
Response   → return connection
App stops  → close connection pool
```

A connection pool is a small collection of reusable connections.

```python
async def get_db():
    async with session_factory() as session:
        yield session
```

Important rules:

- Give each request its own session.
- Keep transactions short.
- Always return or close the session.
- Limit the pool so the database is not overloaded.

Use FastAPI **lifespan** to create shared resources when the app starts and close them when it stops.

**Interview answer:** “The app owns the connection pool. Each request borrows a session and returns it afterward.”
