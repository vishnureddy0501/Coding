# Backend Architecture

The backend owns model calls and conversation memory. The browser never talks directly to Ollama.

## Request Flow

```text
React
  │ POST /api/v1/chat
  ▼
FastAPI route
  │ validated request
  ▼
ChatService
  ├── loads conversation through repository
  ├── serializes concurrent turns for the same conversation
  ├── calls ChatAgent
  ├── compacts memory when thresholds are exceeded
  └── saves the updated conversation
          │
          ▼
ChatAgent
  ├── chat prompt → ChatOllama → text
  └── summary prompt → ChatOllama → compacted memory
```

## Memory Flow

```text
older summary + recent messages + new user message
                       │
                       ▼
                  answer model
                       │
                       ▼
             append user and AI messages
                       │
          threshold exceeded?
              │ no          │ yes
              ▼             ▼
             save    summarize older turns
                            │
                            ▼
                 keep summary + recent window
                            │
                            ▼
                           save
```

Compaction is triggered by message count or character count. It retains recent messages verbatim
and merges older messages into a short summary. If the optional summary call fails, the answer is
still returned and compaction is retried on a later turn.

## Boundaries

| Layer | Responsibility |
|---|---|
| `api` | HTTP validation and response mapping |
| `services` | Conversation use cases and memory policy |
| `agent` | Prompts and Ollama calls |
| `domain` | Framework-independent conversation objects |
| `repositories` | Conversation persistence boundary |
| `core` | Settings and logging |

## Deployment Note

The included repository stores conversations in one process. This keeps local learning simple.
Before running multiple backend workers, replace it with a durable shared adapter such as MongoDB
or PostgreSQL and use a distributed per-conversation lock. The service and agent layers do not
need to change.

