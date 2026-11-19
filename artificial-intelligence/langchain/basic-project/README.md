# Local Memory Chatbot

A small full-stack chatbot that answers general questions with a local Ollama model and remembers
the current conversation. When history becomes long, the backend summarizes older turns and keeps
a recent verbatim window.

No paid API key is required.

## Stack

```text
React + TypeScript + Vite
          ↓ HTTP
FastAPI application service
          ↓ LangChain
Local Ollama model
```

## Important Behavior

- the backend owns prompts and conversation memory;
- each chat receives a UUID conversation ID;
- the browser stores only that ID;
- recent messages are sent verbatim to the model;
- older messages are compacted into a concise summary;
- the summary and recent messages are used for future answers;
- a new conversation deletes its backend memory;
- message text is not written to application logs.

## Structure

```text
basic-project/
├── backend/
│   ├── app/
│   │   ├── agent/          # prompts, Ollama, summarization
│   │   ├── api/            # FastAPI contracts and routes
│   │   ├── core/           # settings and logging
│   │   ├── domain/         # conversation entities
│   │   ├── repositories/   # replaceable memory storage
│   │   └── services/       # conversation and compaction policy
│   ├── .env
│   ├── ARCHITECTURE.md
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── services/
│   │   └── types/
│   ├── .env
│   └── ARCHITECTURE.md
├── scripts/dev.sh
└── Makefile
```

Read the [backend architecture](./backend/ARCHITECTURE.md) and
[frontend architecture](./frontend/ARCHITECTURE.md) for the detailed flows.

## Requirements

- Python 3.11 or newer;
- [uv](https://docs.astral.sh/uv/);
- Node.js 22.12 or newer;
- [Ollama](https://ollama.com/).

## Setup

Start Ollama and pull the configured local model:

```bash
ollama serve
ollama pull qwen3:4b-instruct
```

In a different terminal:

```bash
make install
make dev
```

Open [http://127.0.0.1:5190](http://127.0.0.1:5190).

The API documentation is available at
[http://127.0.0.1:8020/docs](http://127.0.0.1:8020/docs).

## Environment Configuration

Backend settings are in `backend/.env`; documented defaults are in `backend/.env.example`.
Frontend settings are in `frontend/.env`; documented defaults are in `frontend/.env.example`.

Important memory settings:

```env
MEMORY_COMPACT_AFTER_MESSAGES=16
MEMORY_COMPACT_AFTER_CHARS=16000
MEMORY_RECENT_MESSAGES=8
MEMORY_SUMMARY_MAX_WORDS=220
```

Compaction runs when either threshold is exceeded. It merges the existing summary with older
turns and preserves the configured number of recent messages.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/v1/health/live` | FastAPI liveness |
| `GET` | `/api/v1/health/ready` | Ollama and model readiness |
| `POST` | `/api/v1/chat` | Send one conversation turn |
| `GET` | `/api/v1/conversations/{id}` | Restore recent visible history |
| `DELETE` | `/api/v1/conversations/{id}` | Forget a conversation |

Example request:

```bash
curl -X POST http://127.0.0.1:8020/api/v1/chat \
  -H 'Content-Type: application/json' \
  -d '{"message":"My name is Vishnu. Remember it."}'
```

Send the returned `conversation_id` with the next message:

```json
{
  "conversation_id": "returned-uuid",
  "message": "What is my name?"
}
```

## Deployment Boundary

The architecture is deployable, but the included repository is intentionally in memory. One local
process remembers conversations until it restarts. Before horizontal scaling or durable
production use:

1. implement the existing repository protocol with MongoDB or PostgreSQL;
2. add a distributed per-conversation lock;
3. configure production CORS origins;
4. place the backend behind HTTPS and authentication;
5. deploy Ollama on suitable private compute or replace only the agent adapter;
6. set retention and deletion policies for conversation data.

