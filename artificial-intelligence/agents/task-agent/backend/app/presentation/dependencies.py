from typing import Annotated

from fastapi import Depends, Header, HTTPException, Request

from app.application.agent_service import AgentService
from app.application.approval_service import ApprovalService
from app.application.task_service import TaskService
from app.container import ApplicationContainer
from app.domain.entities import Actor


def get_container(request: Request) -> ApplicationContainer:
    """Read the initialized application container from FastAPI state."""
    return request.app.state.container


def get_current_actor(
    container: Annotated[ApplicationContainer, Depends(get_container)],
    x_local_role: Annotated[str | None, Header(alias="X-Local-Role")] = None,
) -> Actor:
    """Build the local demo actor; production must replace this with real authentication."""
    role = container.settings.local_default_role
    if container.settings.app_env == "development" and x_local_role is not None:
        if x_local_role not in {"admin", "user"}:
            raise HTTPException(status_code=400, detail="X-Local-Role must be admin or user")
        role = x_local_role
    return Actor(
        id=f"local-{role}",
        workspace_id=container.settings.local_user_id,
        role=role,
    )


def get_task_service(
    container: Annotated[ApplicationContainer, Depends(get_container)],
) -> TaskService:
    """Build a lightweight task use-case service around the shared repository."""
    return TaskService(container.task_repository)


def get_agent_service(
    container: Annotated[ApplicationContainer, Depends(get_container)],
) -> AgentService:
    """Assemble the agent use case from repository and model interfaces."""
    return AgentService(
        task_repository=container.task_repository,
        approval_repository=container.approval_repository,
        conversation_repository=container.conversation_repository,
        model_client=container.model_client,
        settings=container.settings,
    )


def get_approval_service(
    container: Annotated[ApplicationContainer, Depends(get_container)],
) -> ApprovalService:
    """Assemble the approval use case around shared task and approval repositories."""
    return ApprovalService(
        task_repository=container.task_repository,
        approval_repository=container.approval_repository,
        ttl_minutes=container.settings.approval_ttl_minutes,
    )


ContainerDependency = Annotated[ApplicationContainer, Depends(get_container)]
CurrentActor = Annotated[Actor, Depends(get_current_actor)]
TaskServiceDependency = Annotated[TaskService, Depends(get_task_service)]
AgentServiceDependency = Annotated[AgentService, Depends(get_agent_service)]
ApprovalServiceDependency = Annotated[ApprovalService, Depends(get_approval_service)]
