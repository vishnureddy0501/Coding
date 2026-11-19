from fastapi import APIRouter, HTTPException, Query, status

from app.application.errors import PermissionDeniedError
from app.application.task_service import TaskNotFoundError
from app.presentation.dependencies import (
    ApprovalServiceDependency,
    CurrentActor,
    TaskServiceDependency,
)
from app.presentation.schemas import (
    ApprovalResponse,
    TaskCreateRequest,
    TaskResponse,
    TaskUpdateRequest,
)

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=list[TaskResponse])
async def list_tasks(
    service: TaskServiceDependency,
    actor: CurrentActor,
    task_status: str = Query(default="all", alias="status", pattern="^(open|completed|all)$"),
) -> list[TaskResponse]:
    """Let both roles read tasks from their shared local workspace."""
    tasks = await service.list_tasks(actor.workspace_id, task_status)
    return [TaskResponse.from_entity(task) for task in tasks]


@router.post("", response_model=ApprovalResponse, status_code=status.HTTP_202_ACCEPTED)
async def create_task(
    payload: TaskCreateRequest,
    service: ApprovalServiceDependency,
    actor: CurrentActor,
) -> ApprovalResponse:
    """Create an admin-only approval request instead of mutating task state."""
    try:
        approval = await service.request_create(actor, payload.title, payload.due_date)
    except PermissionDeniedError as error:
        raise HTTPException(status_code=403, detail=str(error)) from error
    return ApprovalResponse.from_entity(approval)


@router.patch(
    "/{task_id}", response_model=ApprovalResponse, status_code=status.HTTP_202_ACCEPTED
)
async def update_task(
    task_id: str,
    payload: TaskUpdateRequest,
    service: ApprovalServiceDependency,
    actor: CurrentActor,
) -> ApprovalResponse:
    """Create an admin-only review request containing a before/after preview."""
    try:
        approval = await service.request_update(actor, task_id, payload.changes())
    except PermissionDeniedError as error:
        raise HTTPException(status_code=403, detail=str(error)) from error
    except TaskNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return ApprovalResponse.from_entity(approval)


@router.delete(
    "/{task_id}", response_model=ApprovalResponse, status_code=status.HTTP_202_ACCEPTED
)
async def delete_task(
    task_id: str,
    service: ApprovalServiceDependency,
    actor: CurrentActor,
) -> ApprovalResponse:
    """Create an admin-only destructive-action request without deleting immediately."""
    try:
        approval = await service.request_delete(actor, task_id)
    except PermissionDeniedError as error:
        raise HTTPException(status_code=403, detail=str(error)) from error
    except TaskNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return ApprovalResponse.from_entity(approval)
