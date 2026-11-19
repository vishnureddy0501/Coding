from dataclasses import dataclass
from datetime import date, datetime
from typing import Any, Literal

UserRole = Literal["admin", "user"]
ApprovalAction = Literal["create_task", "update_task", "delete_task"]
ApprovalStatus = Literal["pending", "executing", "approved", "rejected", "failed", "expired"]


@dataclass(frozen=True, slots=True)
class Actor:
    """Authenticated application identity and its authorization role."""

    id: str
    workspace_id: str
    role: UserRole


@dataclass(frozen=True, slots=True)
class Task:
    """A task as understood by the business, independent of MongoDB and FastAPI."""

    id: str
    user_id: str
    title: str
    due_date: date | None
    completed: bool
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True, slots=True)
class ApprovalRequest:
    """Durable request to review one exact task mutation before it executes."""

    id: str
    workspace_id: str
    requested_by: str
    action: ApprovalAction
    status: ApprovalStatus
    payload: dict[str, Any]
    preview: dict[str, Any]
    created_at: datetime
    updated_at: datetime
    expires_at: datetime
    resolved_by: str | None = None
    error: str | None = None
    result: dict[str, Any] | None = None


@dataclass(frozen=True, slots=True)
class ConversationMessage:
    """One user or assistant message retained for short-term conversation context."""

    conversation_id: str
    user_id: str
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime


@dataclass(frozen=True, slots=True)
class ToolActivity:
    """A safe summary of one tool execution returned to the frontend."""

    name: str
    ok: bool


@dataclass(frozen=True, slots=True)
class AgentResult:
    """The application-level result of running one complete agent turn."""

    conversation_id: str
    answer: str
    tools_used: list[ToolActivity]
