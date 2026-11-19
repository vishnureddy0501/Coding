from typing import Any

import httpx

from app.application.errors import AgentUnavailableError
from app.core.config import Settings


class OllamaClient:
    """Small HTTP adapter around Ollama's local chat API."""

    def __init__(self, settings: Settings) -> None:
        """Create one reusable HTTP client to pool local Ollama connections."""
        self.settings = settings
        self.http = httpx.AsyncClient(
            base_url=settings.ollama_base_url,
            timeout=settings.ollama_timeout_seconds,
        )

    async def chat(
        self, messages: list[dict[str, Any]], tools: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """Ask the model for either a final answer or structured tool calls."""
        payload = {
            "model": self.settings.ollama_model,
            "messages": messages,
            "tools": tools,
            "stream": False,
            "think": False,
            "keep_alive": "10m",
            "options": {"temperature": 0.1},
        }
        try:
            response = await self.http.post("/api/chat", json=payload)
            response.raise_for_status()
            return response.json()
        except httpx.ConnectError as error:
            raise AgentUnavailableError(
                "Ollama is not running. Start it with `ollama serve`."
            ) from error
        except httpx.TimeoutException as error:
            raise AgentUnavailableError("The local model took too long to answer.") from error
        except httpx.HTTPStatusError as error:
            raise AgentUnavailableError(
                "The configured Ollama model is unavailable. Pull it and try again."
            ) from error

    async def health(self) -> str:
        """Report whether Ollama is reachable and the configured model is installed."""
        try:
            response = await self.http.get("/api/tags", timeout=2)
            response.raise_for_status()
            names = {model.get("name") for model in response.json().get("models", [])}
            return "ok" if self.settings.ollama_model in names else "model_missing"
        except httpx.HTTPError:
            return "unavailable"

    async def close(self) -> None:
        """Close pooled HTTP connections during application shutdown."""
        await self.http.aclose()
