from fastapi import APIRouter, HTTPException

from app.application.errors import AgentUnavailableError
from app.presentation.dependencies import AgentServiceDependency, CurrentActor
from app.presentation.schemas import AgentRequest, AgentResponse

router = APIRouter(prefix="/agent", tags=["agent"])


@router.post("/messages", response_model=AgentResponse)
async def send_agent_message(
    payload: AgentRequest,
    service: AgentServiceDependency,
    actor: CurrentActor,
) -> AgentResponse:
    """Run one safe agent turn and convert model outages into HTTP 503."""
    try:
        result = await service.run(actor, payload.message, payload.conversation_id)
    except AgentUnavailableError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    return AgentResponse.from_result(result)
