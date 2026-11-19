"""Conversation use cases and bounded-memory policy for the chatbot."""

import asyncio
import logging
from collections import defaultdict
from datetime import UTC, datetime
from uuid import UUID, uuid4

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage

from app.agent.chat_agent import ChatAgent
from app.core.config import Settings
from app.domain.conversation import ChatResult, Conversation
from app.repositories.conversations import ConversationRepository

logger = logging.getLogger(__name__)


class ChatUnavailableError(RuntimeError):
    """Report that the local model could not complete the request."""


class ConversationNotFoundError(LookupError):
    """Report a request for a conversation that does not exist."""


class ChatService:
    """Coordinate thread-safe chat, storage, and automatic memory compaction."""

    def __init__(
        self,
        repository: ConversationRepository,
        agent: ChatAgent,
        settings: Settings,
    ) -> None:
        """Configure dependencies and the bounded-memory thresholds."""
        self._repository = repository
        self._agent = agent
        self._max_user_message_chars = settings.max_user_message_chars
        self._compact_after_messages = settings.memory_compact_after_messages
        self._compact_after_chars = settings.memory_compact_after_chars
        self._recent_messages = settings.memory_recent_messages
        self._conversation_locks: defaultdict[str, asyncio.Lock] = defaultdict(asyncio.Lock)

    async def chat(self, user_message: str, conversation_id: str | None = None) -> ChatResult:
        """Answer one user turn and compact old memory when configured limits are reached."""
        clean_message = user_message.strip()
        if not clean_message:
            raise ValueError("Message cannot be empty")
        if len(clean_message) > self._max_user_message_chars:
            raise ValueError(
                f"Message exceeds the {self._max_user_message_chars}-character limit"
            )

        normalized_id = self._normalize_or_create_id(conversation_id)
        async with self._conversation_locks[normalized_id]:
            conversation = await self._repository.get(normalized_id)
            if conversation is None:
                conversation = Conversation(id=normalized_id)

            # A hard recent window prevents a failed summarization from creating an unbounded prompt.
            prompt_history = conversation.messages[-self._compact_after_messages :]
            try:
                answer = await self._agent.answer(
                    user_message=clean_message,
                    memory_summary=conversation.summary,
                    recent_history=prompt_history,
                )
            except Exception as exc:
                logger.exception("ollama_chat_failed conversation_id=%s", normalized_id)
                raise ChatUnavailableError(
                    "The local model is unavailable. Confirm that Ollama is running and the model is installed."
                ) from exc

            conversation.messages.extend(
                [
                    HumanMessage(content=clean_message),
                    AIMessage(content=answer),
                ]
            )
            conversation.updated_at = datetime.now(UTC)
            compacted = await self._compact_if_needed(conversation)
            await self._repository.save(conversation)

            return ChatResult(
                conversation=conversation,
                answer=answer,
                memory_compacted=compacted,
            )

    async def get_conversation(self, conversation_id: str) -> Conversation:
        """Load one conversation for restoring the visible frontend history."""
        normalized_id = self._normalize_existing_id(conversation_id)
        conversation = await self._repository.get(normalized_id)
        if conversation is None:
            raise ConversationNotFoundError("Conversation was not found")
        return conversation

    async def delete_conversation(self, conversation_id: str) -> bool:
        """Forget a conversation and its compacted memory."""
        normalized_id = self._normalize_existing_id(conversation_id)
        async with self._conversation_locks[normalized_id]:
            deleted = await self._repository.delete(normalized_id)
            self._conversation_locks.pop(normalized_id, None)
            return deleted

    async def _compact_if_needed(self, conversation: Conversation) -> bool:
        """Summarize older turns while retaining a recent verbatim window."""
        if not self._should_compact(conversation.messages):
            return False

        split_at = max(0, len(conversation.messages) - self._recent_messages)
        older_messages = conversation.messages[:split_at]
        if not older_messages:
            return False

        try:
            conversation.summary = await self._agent.summarize(
                existing_summary=conversation.summary,
                messages=older_messages,
            )
            conversation.messages = conversation.messages[split_at:]
            return True
        except Exception:
            # The answer remains useful even if an optional compaction call temporarily fails.
            logger.exception("memory_compaction_failed conversation_id=%s", conversation.id)
            return False

    def _should_compact(self, messages: list[BaseMessage]) -> bool:
        """Trigger compaction by message count or approximate prompt size."""
        total_characters = sum(len(str(message.content)) for message in messages)
        return (
            len(messages) > self._compact_after_messages
            or total_characters > self._compact_after_chars
        )

    @staticmethod
    def _normalize_or_create_id(conversation_id: str | None) -> str:
        """Create a new UUID or normalize a client-provided UUID."""
        return str(uuid4()) if conversation_id is None else str(UUID(conversation_id))

    @staticmethod
    def _normalize_existing_id(conversation_id: str) -> str:
        """Validate and normalize an existing conversation UUID."""
        return str(UUID(conversation_id))

