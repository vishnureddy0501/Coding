# Backend Architecture Guide

This document explains how the Task Agent backend works, why each layer exists, how requests move through the system, how MongoDB is used, and why every important function is present.

The backend is intentionally small, but its boundaries are suitable for a production service. FastAPI handles HTTP, application services implement use cases, domain types describe the business, and infrastructure adapters talk to MongoDB and Ollama.

## 1. What the Backend Does

The backend provides three related interfaces:

1. A task API where both roles can list tasks and admins can propose changes.
2. An approval API where admins approve or reject exact pending actions.
3. An AI-agent endpoint that lets local Ollama read tasks or propose protected actions.

```text
React browser
    │
    │ HTTP + JSON
    ▼
FastAPI presentation layer
    │
    ▼
Application services
    │
    ├── task service ──────────► task repository ─────► local MongoDB
    ├── approval service ──────► approval repository ─► local MongoDB
    └── agent service ─────────► Ollama adapter ──────► local Ollama
```

MongoDB is the source of truth. The model never connects to MongoDB directly. An admin
agent receives four allow-listed tools:

- `create_task`
- `list_tasks`
- `complete_task`
- `delete_task`

`list_tasks` executes immediately. The other three create a durable approval request and
do not change task data until an admin approves them. A read-only user agent receives only
`list_tasks`. Application authorization is checked again even if a model invents a hidden tool.

## 2. Why This Architecture

The code follows a simple layered architecture:

```text
Presentation → Application → Domain ← Infrastructure
                       ↑
                 Composition root
```

The dependency direction is important:

- Presentation knows about HTTP and calls application services.
- Application knows the use cases and depends on abstract contracts.
- Domain contains plain business data and contracts. It does not import FastAPI, PyMongo, or HTTPX.
- Infrastructure implements the contracts using MongoDB and Ollama.
- `main.py` creates the real objects and connects the layers.

This separation gives us three benefits:

1. Business rules can be tested without starting MongoDB or Ollama.
2. MongoDB or Ollama can be replaced without rewriting HTTP routes.
3. HTTP details do not leak into database code.

The project does not use an ODM. PyMongo is explicit, has fewer hidden behaviors, and makes it easy to see where BSON documents become domain entities.

## 3. Folder Structure

```text
backend/
├── .env.example
├── pyproject.toml
├── uv.lock
├── README.md
├── app/
│   ├── main.py                         # Application factory and lifecycle
│   ├── container.py                    # Shared dependency container
│   ├── core/
│   │   └── config.py                   # Validated environment settings
│   ├── domain/
│   │   ├── entities.py                 # Business data structures
│   │   └── repositories.py             # Abstract storage/model contracts
│   ├── application/
│   │   ├── errors.py                   # Application-level errors
│   │   ├── approval_service.py         # Human review workflow
│   │   ├── task_service.py             # Task use cases
│   │   └── agent_service.py            # Agent and tool-calling loop
│   ├── infrastructure/
│   │   ├── mongodb.py                  # Async MongoDB adapters
│   │   └── ollama.py                   # Ollama HTTP adapter
│   └── presentation/
│       ├── api.py                       # Versioned router composition
│       ├── dependencies.py              # FastAPI dependency injection
│       ├── schemas.py                   # Public request/response models
│       └── routers/
│           ├── tasks.py                 # Task endpoints
│           ├── approvals.py             # Approval queue and decisions
│           ├── agent.py                 # Agent endpoint
│           └── health.py                # Health endpoints
└── tests/
    ├── fakes.py                         # In-memory repository/model adapters
    ├── test_approval_service.py         # Authorization and approval tests
    ├── test_task_service.py             # Task business-rule tests
    └── test_agent_service.py            # Agent-loop test
```

## 4. Startup and Shutdown

Uvicorn imports `app.main:app`. At the bottom of `main.py`, `app = create_app()` builds FastAPI.

FastAPI then enters the lifespan created by `build_lifespan()`:

```text
1. Read validated settings.
2. Create MongoDatabase.
3. Create the reusable Ollama HTTP client.
4. Connect to MongoDB and send ping.
5. Create MongoDB indexes.
6. Create concrete repositories.
7. Store all shared objects in ApplicationContainer.
8. Accept HTTP traffic.
9. On shutdown, close Ollama and MongoDB connection pools.
```

The server does not accept traffic if MongoDB cannot be reached during startup. This fail-fast behavior prevents an apparently healthy API from serving requests it cannot complete.

One `AsyncMongoClient` is created per application process. PyMongo manages its connection pool. Creating a client for every request would add latency and waste connections.

## 5. Configuration

`app/core/config.py` contains `Settings`, which uses `pydantic-settings` to read and validate `backend/.env`.

```env
APP_ENV=development
LOG_LEVEL=INFO
CORS_ORIGINS=http://127.0.0.1:5173,http://localhost:5173
LOCAL_USER_ID=local-user
LOCAL_DEFAULT_ROLE=admin
APPROVAL_TTL_MINUTES=15
APP_TIMEZONE=Asia/Kolkata

MONGODB_URI=mongodb://127.0.0.1:27017/?directConnection=true
MONGODB_DATABASE=task_agent
MONGODB_MIN_POOL_SIZE=1
MONGODB_MAX_POOL_SIZE=20
MONGODB_TIMEOUT_MS=5000

OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=qwen3:4b-instruct
OLLAMA_TIMEOUT_SECONDS=120
MAX_TOOL_CALLS=5
CONVERSATION_HISTORY_LIMIT=12
```

Never commit the real `.env`. The repository contains `.env.example` as documentation.

`LOCAL_DEFAULT_ROLE` is the fallback local role. In development only, the React demo sends
`X-Local-Role: admin` or `X-Local-Role: user`. This is intentionally a teaching boundary,
not real authentication. A deployed service must derive identity, workspace, and role from
a verified session or identity-provider token. `APPROVAL_TTL_MINUTES` limits how long a
pending action can be accepted.

### MongoDB settings

- `MONGODB_URI`: connection string. Local development uses the loopback MongoDB server.
- `MONGODB_DATABASE`: database selected after connecting.
- `MONGODB_MIN_POOL_SIZE`: minimum retained database connections.
- `MONGODB_MAX_POOL_SIZE`: upper connection bound for one API process.
- `MONGODB_TIMEOUT_MS`: connection and server-selection timeout.

### Agent settings

- `OLLAMA_BASE_URL`: local Ollama HTTP server.
- `OLLAMA_MODEL`: installed model used for tool selection and answers.
- `OLLAMA_TIMEOUT_SECONDS`: maximum time for one model HTTP call.
- `MAX_TOOL_CALLS`: hard safety bound for one user request.
- `CONVERSATION_HISTORY_LIMIT`: maximum recent messages sent back to the model.

## 6. MongoDB Data Model

The database uses three collections.

### `tasks`

```javascript
{
  _id: ObjectId("..."),
  user_id: "local-user",
  title: "Review architecture",
  due_date: "2026-11-16", // null or YYYY-MM-DD
  completed: false,
  created_at: ISODate("..."),
  updated_at: ISODate("...")
}
```

Why these choices:

- `_id` uses MongoDB's normal `ObjectId`; the API converts it to a string.
- Every ownership query includes `user_id`.
- `due_date` is a calendar date, so it is stored as `YYYY-MM-DD` without timezone conversion.
- Audit timestamps use UTC BSON datetimes.

Index:

```text
user_id + completed + due_date
```

This supports the main query: list one user's tasks, filtered by completion, ordered by due date.

### `conversation_messages`

```javascript
{
  _id: ObjectId("..."),
  conversation_id: "UUID string",
  user_id: "local-user",
  role: "user", // or "assistant"
  content: "Show my open tasks",
  created_at: ISODate("...")
}
```

Index:

```text
conversation_id + user_id + created_at descending
```

The `user_id` is part of both the index and query, so one user's conversation cannot load another user's messages.

Tool-result messages are temporary model context and are not stored. Only user and final assistant messages are retained.

### `approval_requests`

```javascript
{
  _id: "approval UUID",
  workspace_id: "local-user",
  requested_by: "local-admin",
  action: "update_task", // create_task | update_task | delete_task
  status: "pending",     // executing | approved | rejected | failed | expired
  payload: {
    task_id: "ObjectId string",
    changes: { completed: true }
  },
  preview: {
    before: { title: "Review architecture", completed: false },
    after: { title: "Review architecture", completed: true }
  },
  expires_at: ISODate("..."),
  created_at: ISODate("..."),
  updated_at: ISODate("..."),
  resolved_by: null,
  error: null,
  result: null
}
```

The saved payload is the action that will execute. The preview lets React show a create
summary, update diff, or destructive-delete warning without asking the model to describe it.
The compound index on workspace, status, expiration, and creation time supports the pending
queue. Approval records are retained for audit instead of being deleted when they expire.

## 7. Domain Layer

The domain layer has no database, HTTP, or model SDK imports.

### `entities.py`

- `Task`: the business representation of a task.
- `Actor`: authenticated identity, shared workspace, and `admin` or `user` role.
- `ApprovalRequest`: one exact mutation and its review lifecycle.
- `ConversationMessage`: one retained conversation entry.
- `ToolActivity`: safe record of a tool name and success state.
- `AgentResult`: final application result returned by the agent use case.

These are frozen dataclasses. Immutability makes data flow predictable and avoids an infrastructure adapter silently changing business objects.

### `repositories.py`

Protocols describe what the application needs, not how it is implemented.

#### `TaskRepository`

- `create()`: required to store a new task.
- `get()`: required to load one user-owned task.
- `list()`: required to retrieve filtered user tasks.
- `set_completed()`: required for an atomic completion update.
- `update()`: required for validated partial title, date, or status changes.
- `delete()`: required to remove a user-owned task.

#### `ConversationRepository`

- `add()`: required to retain a user or assistant message.
- `recent()`: required to rebuild bounded conversation context.

#### `ApprovalRepository`

- `add()`: stores a proposal before any task side effect.
- `get()`: loads an approval inside one workspace.
- `list_pending()`: returns only unexpired pending records.
- `transition()`: atomically compares the expected status and writes the next status.

#### `ModelClient`

- `chat()`: required for one model step in the agent loop.
- `health()`: required by the readiness endpoint.

Python protocols use structural typing: a class satisfies the contract when it implements the required methods. It does not need to inherit from the protocol.

## 8. Application Layer

The application layer contains the actual use cases.

### `TaskService`

`TaskService` is used by both REST routes and agent tools. This is important: the AI path cannot bypass normal business rules.

- `__init__()`: receives a repository instead of constructing MongoDB itself. This enables unit tests and inversion of control.
- `create_task()`: trims and validates the title, then asks the repository to store it.
- `get_task()`: loads one workspace task with a consistent not-found error.
- `list_tasks()`: validates the status vocabulary before querying storage.
- `set_completed()`: updates a task and converts a missing result into `TaskNotFoundError`.
- `update_task()`: validates and applies a partial title, due-date, or completion edit.
- `delete_task()`: deletes a task and uses the same consistent not-found error.
- `validate_title()`: shares title normalization between proposals and final execution.

`TaskNotFoundError` intentionally represents both “does not exist” and “belongs to another user.” Returning different errors would reveal whether another user's task exists.

### `ApprovalService`

`ApprovalService` is the only application service allowed to coordinate protected writes.

- `request_create()`: validates fields and stores a create preview without creating a task.
- `request_update()`: loads the task and stores trusted before/after values.
- `request_delete()`: captures the exact task that would be permanently removed.
- `list_pending()`: exposes the workspace queue to admins only.
- `decide()`: rejects safely or atomically claims an approval before execution.
- `_execute()`: dispatches only the three known mutation actions.
- `_require_admin()`: enforces the role in application code, not in React.

Approval follows `pending → executing → approved|failed` or `pending → rejected|expired`.
The repository transition is compare-and-set, so two tabs cannot both approve one request.

### `AgentService`

`AgentService` coordinates model calls, tools, task business logic, and conversation history.

- `__init__()`: receives repository and model contracts, then builds the shared `TaskService`.
- `run()`: executes one complete, bounded agent turn.
- `_instructions()`: creates the system prompt with today's local date and behavior rules.
- `_normalize_arguments()`: handles either JSON objects or JSON strings returned by Ollama.
- `_available_tools()`: exposes only `list_tasks` to a read-only actor.
- `_execute_tool()`: validates model arguments; reads execute and mutations create approvals.
- `_save_message()`: persists only valid user/assistant messages.
- `_serialize_task()`: turns a domain task into JSON-safe evidence for the model.

Pydantic argument classes validate model output:

- `CreateTaskArguments`
- `ListTasksArguments`
- `CompleteTaskArguments`
- `DeleteTaskArguments`

The model is not trusted merely because it returned a structured tool call.

## 9. The Agent Loop

For a request such as:

```text
Create “prepare slides” for tomorrow and show my open tasks.
```

`AgentService.run()` performs this sequence:

```text
1. Create or reuse a conversation UUID.
2. Load recent messages for that conversation and user.
3. Add system instructions and the new user message.
4. Save the user message in MongoDB.
5. Call Ollama with messages and tool definitions.
6. If Ollama requests create_task:
   a. Validate title and date with Pydantic.
   b. Call ApprovalService.request_create().
   c. Store the proposal in approval_requests without changing tasks.
   d. Return pending_approval and the approval ID as tool evidence.
7. Call Ollama again with the tool result.
8. If Ollama requests list_tasks, validate and execute it.
9. When Ollama returns no tool calls, treat its content as the final answer.
10. Save the final assistant answer in MongoDB.
11. Return answer, conversation ID, and tool activity to React.
```

The model must describe mutation results as pending review. React loads the approval queue.
After an admin approves, `ApprovalService.decide()` executes the saved payload through
`TaskService`; this approval decision is an HTTP workflow and does not require another model call.

The loop stops when:

- the model returns a final answer;
- the tool-call limit is reached; or
- a model infrastructure failure becomes `AgentUnavailableError`.

Unsupported tools and invalid arguments are returned to the model as failed tool results. They are never executed dynamically by function name.

## 10. Infrastructure Layer

### `MongoDatabase`

- `__init__()`: retains settings but deliberately does not connect during import.
- `connect()`: creates `AsyncMongoClient`, selects the database, pings it, and creates indexes.
- `ensure_indexes()`: makes required query indexes idempotently at startup.
- `ping()`: converts any database failure into a readiness boolean.
- `close()`: releases the driver's connection pool during shutdown.
- `require_database()`: prevents repositories from being built before startup succeeds.

### `MongoTaskRepository`

- `__init__()`: stores the `tasks` collection handle.
- `create()`: inserts a BSON document and returns a domain `Task`.
- `get()`: validates the string ObjectId and queries by both `_id` and `user_id`.
- `list()`: applies ownership and completion filters in MongoDB.
- `set_completed()`: uses `find_one_and_update(..., AFTER)` so update and returned data are atomic.
- `update()`: applies validated partial fields and returns the new document atomically.
- `delete()`: deletes only a matching task/user pair.

### `MongoApprovalRepository`

- `add()`: inserts the complete proposal before execution.
- `get()`: queries by both approval ID and workspace.
- `list_pending()`: filters by workspace, status, and expiration.
- `transition()`: uses one `find_one_and_update` filter containing the expected status.

### `MongoConversationRepository`

- `__init__()`: stores the conversation collection handle.
- `add()`: inserts one message document.
- `recent()`: queries newest-first with a database limit, then reverses results for the model.

### MongoDB mapping helpers

- `_parse_object_id()`: safely converts an API string into BSON `ObjectId`.
- `_task_from_document()`: maps storage fields into a domain `Task`.
- `_message_from_document()`: maps storage fields into `ConversationMessage`.
- `_approval_from_document()`: maps the durable workflow record into `ApprovalRequest`.

Mapping helpers keep BSON-specific details out of services and routes.

### `OllamaClient`

- `__init__()`: creates one reusable `httpx.AsyncClient` for local connection pooling.
- `chat()`: sends the model, messages, tools, safety-friendly temperature, and timeout.
- `health()`: checks Ollama and confirms the selected model is installed.
- `close()`: closes HTTP connections at application shutdown.

Connection, timeout, and HTTP-status failures become `AgentUnavailableError`. The presentation layer converts that error into HTTP 503.

## 11. Presentation Layer

The presentation layer is the only layer that knows about FastAPI request handling.

### Schemas

- `TaskCreateRequest`: request body for creating a task.
- `TaskUpdateRequest`: partial title, due-date, or completion edit.
- `TaskResponse`: stable public task JSON without internal `user_id`.
- `TaskResponse.from_entity()`: explicit domain-to-HTTP mapping.
- `ApprovalResponse`: exact action, preview, status, timestamps, and safe result.
- `ApprovalDecisionRequest`: explicit `approve` or `reject` command.
- `AgentRequest`: user message and optional conversation ID.
- `ToolActivityResponse`: public tool activity item.
- `AgentResponse`: final agent JSON.
- `AgentResponse.from_result()`: explicit application-to-HTTP mapping.
- `HealthResponse`: readiness response.

API schemas are intentionally separate from MongoDB documents. A database refactor should not accidentally change the public API.

### Dependencies

- `get_container()`: gets the initialized shared objects from `app.state`.
- `get_current_actor()`: creates the local demo actor and is the authentication replacement point.
- `get_task_service()`: creates a cheap per-request application service.
- `get_approval_service()`: assembles the human-review use case.
- `get_agent_service()`: assembles the agent use case from shared adapters.

For internet deployment, replace `get_current_actor()` with verified authentication. Never
accept a client-selected admin role outside local development. Repositories already require
the trusted workspace ID in every query.

### Task routes

- `list_tasks()`: `GET /api/v1/tasks`
- `create_task()`: `POST /api/v1/tasks`
- `update_task()`: `PATCH /api/v1/tasks/{task_id}`
- `delete_task()`: `DELETE /api/v1/tasks/{task_id}`

Routes validate HTTP, call one use case, and map results. They contain no MongoDB query logic.
The three write routes return HTTP 202 with an `ApprovalResponse`; they do not return a
changed task because the mutation has not happened yet.

### Approval routes

- `list_pending_approvals()`: `GET /api/v1/approvals`; admin-only pending queue.
- `decide_approval()`: `POST /api/v1/approvals/{id}/decisions`; approve or reject once.

### Agent route

- `send_agent_message()`: `POST /api/v1/agent/messages`; runs the agent and maps model outages to HTTP 503.

### Health routes

- `live()`: `GET /api/v1/health/live`; confirms only that the process responds.
- `ready()`: `GET /api/v1/health/ready`; checks MongoDB, Ollama, and the configured model.

Liveness and readiness are separate because restarting a healthy process does not fix a temporary dependency outage.

### Router composition

- `build_api_router()`: combines task, approval, agent, and health routers under `/api/v1`.

## 12. Application Composition and Middleware

`main.py` is the composition root. It is allowed to import every concrete adapter because its job is wiring.

- `configure_logging()`: applies one log level and format.
- `development_origin_regex()`: allows loopback origins on configurable ports only in development.
- `build_lifespan()`: owns startup and shutdown resources.
- nested `lifespan()`: connects adapters and places `ApplicationContainer` on FastAPI state.
- `create_app()`: builds FastAPI, CORS, middleware, and routes; accepting settings makes it testable.
- `request_context()`: attaches request IDs, timing logs, safe 500 responses, and `nosniff` headers.

Production does not use the flexible local CORS regex. It accepts only `CORS_ORIGINS`.

## 13. HTTP API

### List tasks

```http
GET /api/v1/tasks?status=open
```

Valid status values: `open`, `completed`, `all`.

### Create a task

```http
POST /api/v1/tasks
Content-Type: application/json

{
  "title": "Review backend architecture",
  "due_date": "2026-11-16"
}
```

### Update completion

```http
PATCH /api/v1/tasks/6af94d0919cbcf05454f20b9
Content-Type: application/json

{
  "completed": true
}
```

### Delete a task

```http
DELETE /api/v1/tasks/6af94d0919cbcf05454f20b9
```

### Message the agent

```http
POST /api/v1/agent/messages
Content-Type: application/json

{
  "message": "Show my open tasks",
  "conversation_id": null
}
```

## 14. Error Handling

| Situation | Result |
|---|---|
| Invalid request body | FastAPI returns 422 |
| Invalid status query | FastAPI returns 422 |
| Missing or unauthorized task | Route returns 404 |
| Ollama unavailable or timed out | Agent route returns 503 |
| Invalid model tool arguments | Tool returns `{ok: false}`; no action runs |
| Unsupported model tool | Tool returns `{ok: false}`; no action runs |
| Unknown unhandled failure | Middleware logs it and returns safe 500 |
| MongoDB unavailable at startup | Process fails fast |

Internal exception details are logged, not exposed to browser users.

## 15. Testing Strategy

Tests use in-memory adapters from `tests/fakes.py`.

This tests business behavior without network calls:

```text
Test → TaskService → InMemoryTaskRepository
Test → AgentService → fake repositories + FakeModelClient
```

The fakes implement the same protocols as production adapters.

Functions in `fakes.py` exist to mirror each production contract:

- task `create`, `get`, `list`, `set_completed`, and `delete`;
- conversation `add` and `recent`;
- model `chat` and `health`.

Run checks:

```bash
.venv/bin/ruff check .
.venv/bin/pytest
```

Unit tests never require a live LLM. A separate manual smoke test verifies real MongoDB and Ollama integration.

## 16. Run Locally

Start local services:

```bash
brew services start mongodb-community
brew services start ollama
ollama pull qwen3:4b-instruct
```

Install and run:

```bash
uv sync --all-groups
cd ..
make dev
```

Check MongoDB directly:

```bash
mongosh mongodb://127.0.0.1:27017/task_agent
```

Useful MongoDB commands:

```javascript
show collections
db.tasks.find().pretty()
db.conversation_messages.find().pretty()
db.tasks.getIndexes()
db.conversation_messages.getIndexes()
```

## 17. Production Checklist

The code structure is production-ready, but local defaults are deliberately simple. Before exposing it to the internet:

- Replace local user identity with verified authentication.
- Enable MongoDB authentication and TLS.
- Use a MongoDB replica set for availability and retryable writes.
- Store the connection URI in a secret manager.
- Set `APP_ENV=production`.
- Set an exact production `CORS_ORIGINS` list.
- Run multiple API workers based on measured load.
- Size MongoDB pools per worker and total server connection limits.
- Put HTTPS and request-size limits at a trusted reverse proxy.
- Add rate limits for the agent endpoint.
- Add centralized structured logs, metrics, and tracing.
- Back up MongoDB and test restoration.
- Add integration tests against an isolated MongoDB database.
- Add a retention policy for conversation messages.

## 18. Design Rules to Preserve

When extending the backend:

1. Do not put MongoDB calls in routes.
2. Do not import FastAPI in the domain or application layers.
3. Do not give the model direct database access.
4. Add a repository method only when a real use case needs it.
5. Keep API schemas separate from MongoDB documents.
6. Put business validation in services, even if HTTP already validates it.
7. Include trusted `user_id` in every user-owned database query.
8. Keep every agent loop bounded.
9. Test services with fakes before testing external adapters.
10. Explain why each new function exists in its docstring.

## 19. Primary References

- [MongoDB FastAPI integration](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/integrations/fastapi-integration/)
- [PyMongo Async migration guide](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/reference/migration/)
- [MongoDB connection pools](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/connect/connection-options/connection-pools/)
- [MongoDB index management](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/indexes/)
- [Ollama tool calling](https://docs.ollama.com/capabilities/tool-calling)

