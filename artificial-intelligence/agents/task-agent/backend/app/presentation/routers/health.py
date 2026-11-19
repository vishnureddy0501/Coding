from fastapi import APIRouter

from app.presentation.dependencies import ContainerDependency
from app.presentation.schemas import HealthResponse

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/live")
async def live() -> dict[str, str]:
    """Confirm that the HTTP process is alive without checking dependencies."""
    return {"status": "ok"}


@router.get("/ready", response_model=HealthResponse)
async def ready(container: ContainerDependency) -> HealthResponse:
    """Check MongoDB and Ollama so operators know whether requests can succeed."""
    database_status = "ok" if await container.mongodb.ping() else "unavailable"
    ollama_status = await container.model_client.health()
    overall = "ok" if database_status == "ok" and ollama_status == "ok" else "degraded"
    return HealthResponse(
        status=overall,
        database=database_status,
        ollama=ollama_status,
        model=container.settings.ollama_model,
    )
