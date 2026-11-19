from datetime import date
from typing import Any

from app.domain.entities import Task
from app.domain.repositories import TaskRepository


class TaskNotFoundError(Exception):
    """Raised when a task is absent or belongs to a different user."""


class TaskService:
    """Task use cases shared by REST endpoints and AI-agent tools."""

    def __init__(self, repository: TaskRepository) -> None:
        """Receive a repository contract so business logic is storage-independent."""
        self.repository = repository

    async def create_task(self, user_id: str, title: str, due_date: date | None = None) -> Task:
        """Normalize a title and create a valid user-owned task."""
        clean_title = self.validate_title(title)
        return await self.repository.create(user_id, clean_title, due_date)

    async def get_task(self, user_id: str, task_id: str) -> Task:
        """Load one workspace task or return the same safe not-found error used by writes."""
        task = await self.repository.get(user_id, task_id)
        if task is None:
            raise TaskNotFoundError(f"Task {task_id} was not found")
        return task

    async def list_tasks(self, user_id: str, status: str = "all") -> list[Task]:
        """Validate the filter before asking storage for a user's tasks."""
        if status not in {"open", "completed", "all"}:
            raise ValueError("Status must be open, completed, or all")
        return await self.repository.list(user_id, status)

    async def set_completed(self, user_id: str, task_id: str, completed: bool) -> Task:
        """Change completion state or raise one consistent not-found error."""
        task = await self.repository.set_completed(user_id, task_id, completed)
        if task is None:
            raise TaskNotFoundError(f"Task {task_id} was not found")
        return task

    async def update_task(
        self, user_id: str, task_id: str, changes: dict[str, Any]
    ) -> Task:
        """Validate a partial task edit and apply only supported business fields."""
        if not changes:
            raise ValueError("At least one task field must be changed")
        unsupported = set(changes) - {"title", "due_date", "completed"}
        if unsupported:
            raise ValueError(f"Unsupported task fields: {', '.join(sorted(unsupported))}")

        normalized = dict(changes)
        if "title" in normalized:
            normalized["title"] = self.validate_title(normalized["title"])
        if (
            "due_date" in normalized
            and normalized["due_date"] is not None
            and not isinstance(normalized["due_date"], date)
        ):
            raise ValueError("Due date must be a date or null")
        if "completed" in normalized and not isinstance(normalized["completed"], bool):
            raise ValueError("Completed must be true or false")

        task = await self.repository.update(user_id, task_id, normalized)
        if task is None:
            raise TaskNotFoundError(f"Task {task_id} was not found")
        return task

    async def delete_task(self, user_id: str, task_id: str) -> None:
        """Delete a task while hiding storage-specific result objects from callers."""
        deleted = await self.repository.delete(user_id, task_id)
        if not deleted:
            raise TaskNotFoundError(f"Task {task_id} was not found")

    @staticmethod
    def validate_title(title: Any) -> str:
        """Return a normalized title so proposals and direct execution share one rule."""
        if not isinstance(title, str):
            raise ValueError("Task title must be text")
        clean_title = title.strip()
        if not clean_title:
            raise ValueError("Task title cannot be empty")
        if len(clean_title) > 200:
            raise ValueError("Task title cannot exceed 200 characters")
        return clean_title
