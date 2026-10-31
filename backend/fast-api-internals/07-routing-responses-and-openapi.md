# 7. Routing, Responses, and OpenAPI

## Route registration

This decorator runs when the application starts:

```python
@app.get("/users/{user_id}")
async def get_user(user_id: int):
    ...
```

FastAPI stores the path, HTTP method, function, parameters, dependencies, and response model in a route table.

When a request arrives, it finds the matching path and method. The wrong method returns `405 Method Not Allowed`.

## How FastAPI finds parameter values

FastAPI inspects the function signature:

```python
async def search(
    user_id: int,                 # path, if present in URL
    limit: int = 10,              # query parameter
    token: str = Header(),        # header
    body: UserCreate = Body(),    # request body
    user=Depends(current_user),   # dependency
):
    ...
```

## Response flow

```text
Endpoint returns Python data
        ↓
Response model validates and filters it
        ↓
FastAPI converts it to JSON-safe data
        ↓
Starlette creates the HTTP response
```

A response model prevents private fields from being returned accidentally.

## OpenAPI

1. **What is `/openapi.json`?** It contains information about your API routes, inputs, and outputs.
2. **When is it created?** FastAPI normally creates it when `/openapi.json` is requested for the first time.
3. **How is it generated?** FastAPI reads your routes and Pydantic models and builds the JSON automatically.
4. **Where is it stored?** It is kept in the running application's memory, not as a file in your project.
5. **How does Swagger use it?** Swagger reads `/openapi.json` and shows that information on the `/docs` page.

## Interview answer

“At startup, FastAPI inspects endpoint signatures and builds route and dependency information. During a request, it matches the route, gets values from the correct locations, validates them, runs the endpoint, and serializes the response. The same metadata generates OpenAPI.”
