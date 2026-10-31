# 1. How a FastAPI Request Works

Think of ordering food:

```text
You → waiter → kitchen → waiter → you
```

For an API:

```text
Client → Uvicorn → FastAPI → your function → response
```

- **Uvicorn** receives the request.
- **FastAPI** finds the correct function.
- **Pydantic** checks the input.
- Your function does the work.
- FastAPI returns JSON.

```python
@app.get("/users/{user_id}")
async def get_user(user_id: int):
    return {"id": user_id}
```

For `/users/10`, FastAPI converts `"10"` into integer `10`, runs `get_user(10)`, and returns `{"id": 10}`.

**Interview answer:** “Uvicorn receives the request. FastAPI matches the route, validates inputs, resolves dependencies, runs the endpoint, and returns the response.”
