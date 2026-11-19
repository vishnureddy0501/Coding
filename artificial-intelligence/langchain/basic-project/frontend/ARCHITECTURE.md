# Frontend Architecture

The frontend renders chat state and calls the backend. It contains no model, prompt, or memory
logic.

## Component Flow

```text
App
├── ChatHeader
│   ├── memory indicator
│   └── new-conversation action
├── MessageList
│   ├── empty state
│   ├── message bubbles
│   └── loading state
└── ChatComposer
    ├── message input
    ├── keyboard handling
    └── error feedback
```

## Data Flow

```text
ChatComposer
     │ user text
     ▼
useChat hook
     │
     ├── optimistic UI message
     ├── conversation ID in localStorage
     ├── loading and error state
     │
     ▼
chatApi service
     │ typed HTTP request
     ▼
FastAPI backend
     │ answer + memory metadata
     ▼
useChat → MessageList + ChatHeader
```

## Responsibilities

| Folder | Responsibility |
|---|---|
| `components` | Presentational chat UI |
| `hooks` | Conversation state and user actions |
| `services` | Typed backend HTTP calls and timeouts |
| `types` | API and UI data shapes |

The frontend stores only the conversation ID. The backend owns the actual recent history and
summary. Model output is rendered as plain text, preventing it from injecting HTML.

