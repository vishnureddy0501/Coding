from fastapi import APIRouter, HTTPException

from app.application.errors import (
    ApprovalConflictError,
    ApprovalNotFoundError,
    PermissionDeniedError,
)
from app.presentation.dependencies import ApprovalServiceDependency, CurrentActor
from app.presentation.schemas import ApprovalDecisionRequest, ApprovalResponse

router = APIRouter(prefix="/approvals", tags=["approvals"])


@router.get("", response_model=list[ApprovalResponse])
async def list_pending_approvals(
    service: ApprovalServiceDependency, actor: CurrentActor
) -> list[ApprovalResponse]:
    """Return the current workspace's pending queue to administrators only."""
    try:
        approvals = await service.list_pending(actor)
    except PermissionDeniedError as error:
        raise HTTPException(status_code=403, detail=str(error)) from error
    return [ApprovalResponse.from_entity(item) for item in approvals]


@router.post("/{approval_id}/decisions", response_model=ApprovalResponse)
async def decide_approval(
    approval_id: str,
    payload: ApprovalDecisionRequest,
    service: ApprovalServiceDependency,
    actor: CurrentActor,
) -> ApprovalResponse:
    """Apply one explicit decision and execute the saved action only after approval."""
    try:
        approval = await service.decide(actor, approval_id, payload.decision)
    except PermissionDeniedError as error:
        raise HTTPException(status_code=403, detail=str(error)) from error
    except ApprovalNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ApprovalConflictError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    return ApprovalResponse.from_entity(approval)
