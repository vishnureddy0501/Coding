import pytest

from app.application.approval_service import ApprovalService
from app.application.errors import ApprovalConflictError, PermissionDeniedError
from app.application.task_service import TaskService
from app.domain.entities import Actor
from tests.fakes import InMemoryApprovalRepository, InMemoryTaskRepository


def build_service() -> tuple[ApprovalService, InMemoryTaskRepository]:
    """Build an isolated approval service and expose tasks for state assertions."""
    tasks = InMemoryTaskRepository()
    return ApprovalService(tasks, InMemoryApprovalRepository(), ttl_minutes=15), tasks


async def test_admin_create_waits_for_approval() -> None:
    """A create proposal must not change task state before a human approves it."""
    service, tasks = build_service()
    actor = Actor(id="admin-1", workspace_id="workspace-1", role="admin")

    approval = await service.request_create(actor, "Review changes", None)

    assert approval.status == "pending"
    assert await TaskService(tasks).list_tasks(actor.workspace_id) == []

    resolved = await service.decide(actor, approval.id, "approve")

    assert resolved.status == "approved"
    assert (await TaskService(tasks).list_tasks(actor.workspace_id))[0].title == "Review changes"


async def test_user_cannot_request_or_review_changes() -> None:
    """Read-only users must be rejected by application authorization, not only the UI."""
    service, _ = build_service()
    user = Actor(id="user-1", workspace_id="workspace-1", role="user")

    with pytest.raises(PermissionDeniedError):
        await service.request_create(user, "Forbidden task", None)

    with pytest.raises(PermissionDeniedError):
        await service.list_pending(user)


async def test_rejected_delete_does_not_remove_task() -> None:
    """Rejecting a destructive action must leave the exact reviewed task untouched."""
    service, tasks = build_service()
    actor = Actor(id="admin-1", workspace_id="workspace-1", role="admin")
    task = await TaskService(tasks).create_task(actor.workspace_id, "Keep me")
    approval = await service.request_delete(actor, task.id)

    resolved = await service.decide(actor, approval.id, "reject")

    assert resolved.status == "rejected"
    assert await TaskService(tasks).get_task(actor.workspace_id, task.id) == task


async def test_approval_can_only_be_decided_once() -> None:
    """Compare-and-set state prevents duplicate execution from retries or two tabs."""
    service, tasks = build_service()
    actor = Actor(id="admin-1", workspace_id="workspace-1", role="admin")
    approval = await service.request_create(actor, "Only once", None)

    await service.decide(actor, approval.id, "approve")

    with pytest.raises(ApprovalConflictError):
        await service.decide(actor, approval.id, "approve")
    assert len(await TaskService(tasks).list_tasks(actor.workspace_id)) == 1


async def test_update_preview_and_execution_use_same_values() -> None:
    """The reviewed before/after values must match the fields later executed."""
    service, tasks = build_service()
    actor = Actor(id="admin-1", workspace_id="workspace-1", role="admin")
    task = await TaskService(tasks).create_task(actor.workspace_id, "Old title")

    approval = await service.request_update(
        actor,
        task.id,
        {"title": "New title", "completed": True},
    )
    assert approval.preview["before"]["title"] == "Old title"
    assert approval.preview["after"]["title"] == "New title"

    await service.decide(actor, approval.id, "approve")

    updated = await TaskService(tasks).get_task(actor.workspace_id, task.id)
    assert updated.title == "New title"
    assert updated.completed is True
