import logging
import time
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.container import ApplicationContainer
from app.core.config import Settings, get_settings
from app.infrastructure.mongodb import (
    MongoApprovalRepository,
    MongoConversationRepository,
    MongoDatabase,
    MongoTaskRepository,
)
from app.infrastructure.ollama import OllamaClient
from app.presentation.api import build_api_router

logger = logging.getLogger(__name__)


def configure_logging(settings: Settings) -> None:
    """Configure one consistent log format before the application serves requests."""
    logging.basicConfig(
        level=settings.log_level,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )


def development_origin_regex(settings: Settings) -> str | None:
    """Permit configurable loopback ports only in the local development environment."""
    if settings.app_env != "development":
        return None
    return r"^https?://(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$"


def build_lifespan(
    settings: Settings,
) -> Callable[[FastAPI], AbstractAsyncContextManager[None]]:
    """Create the startup/shutdown manager that owns database and HTTP connection pools."""

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        """Connect adapters, publish the container, then close resources on shutdown."""
        mongodb = MongoDatabase(settings)
        ollama = OllamaClient(settings)
        await mongodb.connect()
        database = mongodb.require_database()
        app.state.container = ApplicationContainer(
            settings=settings,
            mongodb=mongodb,
            task_repository=MongoTaskRepository(database),
            approval_repository=MongoApprovalRepository(database),
            conversation_repository=MongoConversationRepository(database),
            model_client=ollama,
        )
        try:
            yield
        finally:
            await ollama.close()
            await mongodb.close()

    return lifespan


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build the FastAPI application explicitly so tests can supply configuration."""
    active_settings = settings or get_settings()
    configure_logging(active_settings)
    application = FastAPI(
        title="Local Task Agent API",
        version="0.2.0",
        docs_url="/docs" if active_settings.app_env != "production" else None,
        redoc_url=None,
        lifespan=build_lifespan(active_settings),
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=active_settings.allowed_origins,
        allow_origin_regex=development_origin_regex(active_settings),
        allow_credentials=False,
        allow_methods=["GET", "POST", "PATCH", "DELETE"],
        allow_headers=["Content-Type", "X-Request-ID", "X-Local-Role"],
    )
    application.middleware("http")(request_context)
    application.include_router(build_api_router())
    return application


async def request_context(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    """Add request IDs, timing, safe error handling, and security headers to every response."""
    request_id = request.headers.get("X-Request-ID", str(uuid4()))[:100]
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:  # noqa: BLE001 - this is the final safety boundary for unknown failures.
        logger.exception("unhandled_request_error request_id=%s", request_id)
        response = JSONResponse(status_code=500, content={"detail": "Internal server error"})
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Content-Type-Options"] = "nosniff"
    elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
    logger.info(
        "request_complete path=%s method=%s status=%s duration_ms=%s request_id=%s",
        request.url.path,
        request.method,
        response.status_code,
        elapsed_ms,
        request_id,
    )
    return response


app = create_app()
