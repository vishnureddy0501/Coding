import pytest

from app.application.task_service import TaskNotFoundError, TaskService
from tests.fakes import InMemoryTaskRepository


async def test_tasks_are_scoped_to_user() -> None:
    """A user must never see another user's task through the service."""
    repository = InMemoryTaskRepository()
    service = TaskService(repository)
    own = await service.create_task("user-a", "Write tests")
    await service.create_task("user-b", "Private task")

    tasks = await service.list_tasks("user-a")

    assert [task.id for task in tasks] == [own.id]


async def test_user_cannot_complete_another_users_task() -> None:
    """Ownership mismatches must look like missing tasks to avoid data leaks."""
    repository = InMemoryTaskRepository()
    service = TaskService(repository)
    task = await service.create_task("user-a", "Write tests")

    with pytest.raises(TaskNotFoundError):
        await service.set_completed("user-b", task.id, True)


async def test_empty_title_is_rejected_before_storage() -> None:
    """Business validation must run even when the service is called outside HTTP."""
    service = TaskService(InMemoryTaskRepository())

    with pytest.raises(ValueError, match="cannot be empty"):
        await service.create_task("user-a", "   ")
