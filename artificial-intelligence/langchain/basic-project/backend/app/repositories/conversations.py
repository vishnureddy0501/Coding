"""Conversation persistence boundary with a simple in-memory implementation."""

import asyncio
from copy import deepcopy
from typing import Protocol

from app.domain.conversation import Conversation


class ConversationRepository(Protocol):
    """Define storage operations required by the conversation service."""

    async def get(self, conversation_id: str) -> Conversation | None:
        """Return a conversation or `None` when it does not exist."""
        ...

    async def save(self, conversation: Conversation) -> None:
        """Create or replace one conversation."""
        ...

    async def delete(self, conversation_id: str) -> bool:
        """Delete one conversation and report whether it existed."""
        ...


class InMemoryConversationRepository:
    """Store conversations locally behind a replaceable repository boundary.

    This adapter keeps the learning project dependency-free. A deployed multi-worker service
    should replace it with durable shared storage while keeping the same protocol.
    """

    def __init__(self) -> None:
        """Create empty storage protected by an asynchronous lock."""
        self._conversations: dict[str, Conversation] = {}
        self._lock = asyncio.Lock()

    async def get(self, conversation_id: str) -> Conversation | None:
        """Return a defensive copy so callers cannot mutate stored state accidentally."""
        async with self._lock:
            conversation = self._conversations.get(conversation_id)
            return deepcopy(conversation) if conversation else None

    async def save(self, conversation: Conversation) -> None:
        """Persist a defensive copy of the latest conversation state."""
        async with self._lock:
            self._conversations[conversation.id] = deepcopy(conversation)

    async def delete(self, conversation_id: str) -> bool:
        """Remove one conversation while making repeated deletes safe."""
        async with self._lock:
            return self._conversations.pop(conversation_id, None) is not None

