"""Typed environment configuration for the FastAPI and Ollama services."""

from functools import lru_cache

from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Load and validate all runtime settings from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Local Memory Chatbot"
    app_env: str = "development"
    log_level: str = "INFO"
    api_prefix: str = "/api/v1"
    backend_cors_origins: str = "http://127.0.0.1:5190,http://localhost:5190"

    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen3:4b-instruct"
    ollama_temperature: float = Field(default=0.2, ge=0, le=2)
    ollama_timeout_seconds: float = Field(default=120, gt=0)

    max_user_message_chars: int = Field(default=8000, ge=100, le=100_000)
    memory_compact_after_messages: int = Field(default=16, ge=4)
    memory_compact_after_chars: int = Field(default=16_000, ge=1000)
    memory_recent_messages: int = Field(default=8, ge=2)
    memory_summary_max_words: int = Field(default=220, ge=50, le=1000)

    @computed_field
    @property
    def cors_origins(self) -> list[str]:
        """Convert the comma-separated CORS setting into normalized origins."""
        return [origin.strip() for origin in self.backend_cors_origins.split(",") if origin.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Create one validated settings object for the process."""
    return Settings()

