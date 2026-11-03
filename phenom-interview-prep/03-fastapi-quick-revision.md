# FastAPI Quick Revision

## What is FastAPI?

FastAPI is a Python framework for building APIs. It provides type-based validation, automatic API documentation, dependency injection, and async support.

## Request flow

```text
Client request
→ Middleware
→ Route matching
→ Dependency checks
→ Pydantic validation
→ Business/service logic
→ Database or external service
→ Response serialization
→ Client response
```

## Frequently asked concepts

### Pydantic

- Defines request and response shapes.
- Validates types and required fields.
- Returns clear validation errors.
- Prevents unchecked input from reaching business logic.

### Dependency injection

- FastAPI supplies shared dependencies to a route.
- Common uses: database session, logged-in user, permissions, and configuration.
- It reduces duplication and makes testing easier.

### `async def` vs `def`

- Use `async def` with awaitable, non-blocking libraries.
- Use `def` for blocking code or libraries without async support.
- Writing `async def` does not make blocking work asynchronous.

### Authentication and authorization

- Authentication answers: “Who is this user?”
- Authorization answers: “What can this user do?”
- Validate the token, expiry, user, role, and resource permission.
- Return `401` for invalid/missing identity and `403` for insufficient permission.

### Error handling

- Validate input early.
- Raise meaningful HTTP exceptions.
- Use global handlers for a consistent error shape.
- Log internal details with a request ID.
- Do not expose stack traces or secrets to clients.

### Idempotency and retries

- Accept or generate an idempotency/event key.
- Store the key with processing status.
- Reject or return the stored result for duplicates.
- Retry only temporary failures with backoff.
- Send permanent failures for review or notification.

### Pagination

- Offset pagination is simple but can become slow or inconsistent on changing data.
- Cursor pagination is better for large, frequently changing datasets.
- Always apply a stable sort order.

### Improving a slow API

1. Measure endpoint and database time.
2. Fix slow queries and missing indexes.
3. Avoid fetching unnecessary fields or rows.
4. Paginate large results.
5. Cache safe, frequently read data.
6. Move long work to a background worker.
7. Add timeouts to external calls.

## Testing answer

- Unit-test business logic.
- Test endpoints with FastAPI's test client.
- Override dependencies for test database/authentication.
- Cover success, validation, unauthorized, forbidden, not found, and server-error cases.
- Verify database changes and response schema.

## If the interviewer asks Java/Spring

Say politely:

> My primary backend stack is Python and FastAPI rather than Java. I understand the underlying API concept, and I can explain its FastAPI implementation.

Do not pretend to know Java syntax. Move the discussion to APIs, validation, authentication, databases, reliability, and testing.

