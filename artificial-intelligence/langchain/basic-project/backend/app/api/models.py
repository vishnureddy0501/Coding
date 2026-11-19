"""Validated request and response contracts exposed by FastAPI."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):
    """Accept a message and an optional existing conversation ID."""

    model_config = ConfigDict(str_strip_whitespace=True)

    # The service applies the environment-specific limit; this is the absolute API safety cap.
    message: str = Field(min_length=1, max_length=100_000)
    conversation_id: UUID | None = None


class MemoryInfo(BaseModel):
    """Explain the current bounded-memory state without exposing hidden prompts."""

    summary_available: bool
    recent_message_count: int
    compacted_this_turn: bool


class ChatResponse(BaseModel):
    """Return the answer and stable conversation information to the frontend."""

    conversation_id: UUID
    answer: str
    memory: MemoryInfo


class ConversationMessage(BaseModel):
    """Represent one recent user or assistant message in the public API."""

    role: Literal["user", "assistant"]
    content: str


class ConversationResponse(BaseModel):
    """Return recent visible history after older turns have been summarized."""

    conversation_id: UUID
    messages: list[ConversationMessage]
    summary_available: bool
    updated_at: datetime


class HealthResponse(BaseModel):
    """Describe liveness or readiness in a stable response shape."""

    status: Literal["ok", "not_ready"]
    service: str
    model: str | None = None

