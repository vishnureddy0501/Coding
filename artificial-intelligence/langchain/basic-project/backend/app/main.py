"""FastAPI application factory and process lifecycle for the chatbot backend."""

import logging
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.agent.chat_agent import ChatAgent
from app.api.routes import router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.repositories.conversations import InMemoryConversationRepository
from app.services.chat_service import ChatService

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Construct long-lived dependencies once and release them on shutdown."""
    settings = get_settings()
    configure_logging(settings.log_level)

    repository = InMemoryConversationRepository()
    agent = ChatAgent.from_settings(settings)
    app.state.settings = settings
    app.state.chat_service = ChatService(repository, agent, settings)

    logger.info("application_started model=%s environment=%s", settings.ollama_model, settings.app_env)
    yield
    logger.info("application_stopped")


def create_app() -> FastAPI:
    """Create the FastAPI application with routes, CORS, and request diagnostics."""
    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        lifespan=lifespan,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "X-Request-ID"],
    )
    application.include_router(router, prefix=settings.api_prefix)

    @application.middleware("http")
    async def request_logging(request: Request, call_next):
        """Attach a request ID and log metadata without recording private chat text."""
        request_id = request.headers.get("X-Request-ID", str(uuid4()))
        started_at = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            duration_ms = (time.perf_counter() - started_at) * 1000
            logger.exception(
                "request_failed method=%s path=%s duration_ms=%.2f request_id=%s",
                request.method,
                request.url.path,
                duration_ms,
                request_id,
            )
            raise
        duration_ms = (time.perf_counter() - started_at) * 1000
        response.headers["X-Request-ID"] = request_id
        logger.info(
            "request_complete method=%s path=%s status=%s duration_ms=%.2f request_id=%s",
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
            request_id,
        )
        return response

    return application


app = create_app()

