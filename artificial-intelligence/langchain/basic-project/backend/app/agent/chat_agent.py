"""Local Ollama adapter for chat responses and conversation summarization."""

from langchain_core.messages import BaseMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import Runnable
from langchain_ollama import ChatOllama

from app.agent.prompts import CHAT_PROMPT, SUMMARY_PROMPT
from app.core.config import Settings


class ChatAgent:
    """Generate answers and compact memory through two focused LangChain chains."""

    def __init__(
        self,
        answer_chain: Runnable,
        summary_chain: Runnable,
        summary_max_words: int,
    ) -> None:
        """Accept constructed chains so orchestration stays easy to replace and inspect."""
        self._answer_chain = answer_chain
        self._summary_chain = summary_chain
        self._summary_max_words = summary_max_words

    @classmethod
    def from_settings(cls, settings: Settings) -> "ChatAgent":
        """Build the local Ollama model and the two prompt pipelines from settings."""
        model = ChatOllama(
            model=settings.ollama_model,
            base_url=settings.ollama_base_url,
            temperature=settings.ollama_temperature,
            client_kwargs={"timeout": settings.ollama_timeout_seconds},
        )
        parser = StrOutputParser()
        return cls(
            answer_chain=CHAT_PROMPT | model | parser,
            summary_chain=SUMMARY_PROMPT | model | parser,
            summary_max_words=settings.memory_summary_max_words,
        )

    async def answer(
        self,
        user_message: str,
        memory_summary: str,
        recent_history: list[BaseMessage],
    ) -> str:
        """Answer one message using the compacted summary and recent turns."""
        answer = await self._answer_chain.ainvoke(
            {
                "user_message": user_message,
                "memory_summary": memory_summary or "No older conversation summary yet.",
                "recent_history": recent_history,
            }
        )
        return answer.strip()

    async def summarize(
        self,
        existing_summary: str,
        messages: list[BaseMessage],
    ) -> str:
        """Merge older messages into a concise summary for future prompts."""
        transcript = self._format_transcript(messages)
        summary = await self._summary_chain.ainvoke(
            {
                "existing_summary": existing_summary or "No existing summary.",
                "turns_to_compact": transcript,
                "max_words": self._summary_max_words,
            }
        )
        return summary.strip()

    @staticmethod
    def _format_transcript(messages: list[BaseMessage]) -> str:
        """Convert typed messages into clear role-labelled text for summarization."""
        return "\n".join(
            f"{message.type.upper()}: {message.content}" for message in messages
        )

