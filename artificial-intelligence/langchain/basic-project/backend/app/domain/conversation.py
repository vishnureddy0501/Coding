"""Conversation entities and result objects used by the application service."""

from dataclasses import dataclass, field
from datetime import UTC, datetime

from langchain_core.messages import BaseMessage


@dataclass(slots=True)
class Conversation:
    """Hold compacted memory and recent messages for one conversation thread."""

    id: str
    summary: str = ""
    messages: list[BaseMessage] = field(default_factory=list)
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass(frozen=True, slots=True)
class ChatResult:
    """Return an assistant answer together with observable memory information."""

    conversation: Conversation
    answer: str
    memory_compacted: bool

