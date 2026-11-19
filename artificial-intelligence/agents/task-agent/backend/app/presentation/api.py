from fastapi import APIRouter

from app.presentation.routers import agent, approvals, health, tasks


def build_api_router() -> APIRouter:
    """Compose all version-one routers in one explicit public API tree."""
    router = APIRouter(prefix="/api/v1")
    router.include_router(tasks.router)
    router.include_router(approvals.router)
    router.include_router(agent.router)
    router.include_router(health.router)
    return router
