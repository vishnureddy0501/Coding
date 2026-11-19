# Local Task Agent

A production-shaped learning project that turns a normal task app into an AI agent. The stack runs locally:

- React + TypeScript + Vite
- FastAPI + native async PyMongo + MongoDB
- Ollama + `qwen3:4b-instruct`
- Pytest, Ruff, ESLint, and Vitest

No paid API or cloud account is required. Ollama keeps prompts and task data on your machine.

## Architecture

```text
React UI
   │ HTTP
   ▼
FastAPI ──► task service ──► MongoDB
   │
   ├──────► approval service ──► pending human review ──► task service
   │
   └──────► agent loop ──► local Ollama ──► approval requests
```

Both roles can read tasks. Only administrators can propose task creation, editing,
completion, or deletion. Every mutation is stored as a pending MongoDB approval and
executes only after an administrator explicitly approves its dedicated review card.
The agent follows the same rule: its mutation tools create approval requests instead
of changing task data directly.

The role switch in the local UI is a development demonstration. The backend still
enforces the selected role on every endpoint. Replace this local header boundary with
your real identity provider before exposing the app to a network.

## Requirements

- Python 3.11+
- Node.js 20+
- MongoDB Community Server
- [Ollama](https://ollama.com/)
- `uv` (recommended Python package manager)

## First Run

```bash
ollama serve
ollama pull qwen3:4b-instruct
brew services start mongodb-community
make install
make dev
```

Open <http://127.0.0.1:5173>. API documentation is at <http://127.0.0.1:8011/docs>.

The first model download is about 2.5 GB. Later runs are fully local.

## Environment Files

Working local `.env` files are included but ignored by Git. Templates are committed:

- `backend/.env.example`
- `frontend/.env.example`

Change the model without changing code:

```env
OLLAMA_MODEL=qwen3:4b-instruct
```

For a lower-memory fallback, use `llama3.2:3b` after running `ollama pull llama3.2:3b`.

## Commands

```bash
make dev       # start backend and frontend
make test      # backend and frontend tests
make lint      # Python and TypeScript linting
make backend   # backend only
make frontend  # frontend only
```

Run `make dev` only once. If both development servers are already active, it prints their URLs and exits successfully. If another application owns either required port, it reports the conflicting port clearly. Change `BACKEND_PORT` or `FRONTEND_PORT` in the root `.env` when you need different ports.

In development, FastAPI accepts browser requests from loopback addresses (`localhost`, `127.0.0.1`, and `::1`) on configurable ports. Production mode disables this convenience and uses only `CORS_ORIGINS` from `backend/.env`.

## Production-Grade Boundaries

This local version includes strict settings, request IDs, structured logging, explicit CORS, health checks, pooled MongoDB connections, typed schemas, tool limits, layered service/repository separation, and deterministic tests.

It intentionally uses one configured local user. Before internet deployment, replace `get_current_user_id` with real authentication, enable MongoDB authentication and TLS, use a replica set, terminate HTTP TLS at a trusted proxy, and store secrets in a managed secret system.

For a detailed explanation of every backend layer and request flow, read [Backend Architecture](./backend/README.md).

