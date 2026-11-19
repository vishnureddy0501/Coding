from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Validated configuration loaded from environment variables and `.env`."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    app_timezone: str = "Asia/Kolkata"
    log_level: str = "INFO"
    cors_origins: str = "http://127.0.0.1:5173,http://localhost:5173"
    local_user_id: str = "local-user"
    local_default_role: Literal["admin", "user"] = "user"
    approval_ttl_minutes: int = Field(default=15, ge=1, le=1440)

    mongodb_uri: str = "mongodb://127.0.0.1:27017/?directConnection=true"
    mongodb_database: str = "task_agent"
    mongodb_min_pool_size: int = Field(default=1, ge=0, le=20)
    mongodb_max_pool_size: int = Field(default=20, ge=1, le=200)
    mongodb_timeout_ms: int = Field(default=5000, ge=500, le=60000)

    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen3:4b-instruct"
    ollama_timeout_seconds: float = Field(default=120, gt=0, le=600)
    max_tool_calls: int = Field(default=5, ge=1, le=10)
    conversation_history_limit: int = Field(default=12, ge=2, le=50)

    @property
    def allowed_origins(self) -> list[str]:
        """Convert the comma-separated CORS setting into the list FastAPI expects."""
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    """Create settings once so every request uses the same validated configuration."""
    return Settings()
