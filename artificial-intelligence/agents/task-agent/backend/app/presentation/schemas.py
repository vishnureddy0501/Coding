from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from app.domain.entities import AgentResult, ApprovalRequest, Task


class TaskCreateRequest(BaseModel):
    """Validated JSON body accepted when a user creates a task."""

    title: str = Field(min_length=1, max_length=200)
    due_date: date | None = None


class TaskUpdateRequest(BaseModel):
    """Validated partial task edit; omitted fields remain unchanged."""

    title: str | None = Field(default=None, min_length=1, max_length=200)
    due_date: date | None = None
    completed: bool | None = None

    def changes(self) -> dict[str, Any]:
        """Preserve explicitly supplied null dates while dropping omitted fields."""
        return self.model_dump(exclude_unset=True)


class TaskResponse(BaseModel):
    """Stable public task shape returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    due_date: date | None
    completed: bool
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_entity(cls, task: Task) -> "TaskResponse":
        """Map the domain entity without exposing its internal user identifier."""
        return cls.model_validate(task)


class AgentRequest(BaseModel):
    """Validated user message and optional continuing conversation ID."""

    message: str = Field(min_length=1, max_length=2000)
    conversation_id: str | None = Field(default=None, min_length=36, max_length=36)


class ToolActivityResponse(BaseModel):
    """Public summary of one tool selected by the agent."""

    name: str
    ok: bool


class AgentResponse(BaseModel):
    """Public response returned after the complete agent loop finishes."""

    conversation_id: str
    answer: str
    tools_used: list[ToolActivityResponse]

    @classmethod
    def from_result(cls, result: AgentResult) -> "AgentResponse":
        """Translate the application result into an explicit HTTP response model."""
        return cls(
            conversation_id=result.conversation_id,
            answer=result.answer,
            tools_used=[
                ToolActivityResponse(name=activity.name, ok=activity.ok)
                for activity in result.tools_used
            ],
        )


class ApprovalResponse(BaseModel):
    """Public, schema-driven description of one protected task mutation."""

    id: str
    action: Literal["create_task", "update_task", "delete_task"]
    status: Literal["pending", "executing", "approved", "rejected", "failed", "expired"]
    payload: dict[str, Any]
    preview: dict[str, Any]
    requested_by: str
    created_at: datetime
    expires_at: datetime
    resolved_by: str | None
    error: str | None
    result: dict[str, Any] | None

    @classmethod
    def from_entity(cls, approval: ApprovalRequest) -> "ApprovalResponse":
        """Expose review data without leaking internal workspace identifiers."""
        return cls(
            id=approval.id,
            action=approval.action,
            status=approval.status,
            payload=approval.payload,
            preview=approval.preview,
            requested_by=approval.requested_by,
            created_at=approval.created_at,
            expires_at=approval.expires_at,
            resolved_by=approval.resolved_by,
            error=approval.error,
            result=approval.result,
        )


class ApprovalDecisionRequest(BaseModel):
    """Explicit human decision accepted by the approval endpoint."""

    decision: Literal["approve", "reject"]


class HealthResponse(BaseModel):
    """Readiness state for MongoDB, Ollama, and the selected model."""

    status: str
    database: str
    ollama: str
    model: str
