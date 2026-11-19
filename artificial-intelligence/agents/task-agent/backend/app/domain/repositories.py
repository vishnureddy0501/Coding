from datetime import date
from typing import Any, Protocol

from app.domain.entities import ApprovalRequest, ApprovalStatus, ConversationMessage, Task


class TaskRepository(Protocol):
    """Storage operations required by task business logic."""

    async def create(self, user_id: str, title: str, due_date: date | None) -> Task:
        """Persist a new task and return the stored business entity."""
        ...

    async def get(self, user_id: str, task_id: str) -> Task | None:
        """Load one task while enforcing ownership in the database query."""
        ...

    async def list(self, user_id: str, status: str) -> list[Task]:
        """Load a user's tasks with an optional completion-status filter."""
        ...

    async def set_completed(self, user_id: str, task_id: str, completed: bool) -> Task | None:
        """Atomically update completion state and return the updated task."""
        ...

    async def update(self, user_id: str, task_id: str, changes: dict[str, Any]) -> Task | None:
        """Atomically apply validated task fields and return the updated task."""
        ...

    async def delete(self, user_id: str, task_id: str) -> bool:
        """Delete a user-owned task and report whether a document was removed."""
        ...


class ConversationRepository(Protocol):
    """Storage operations needed for short-term agent conversation history."""

    async def add(self, message: ConversationMessage) -> None:
        """Persist one message so a later turn can understand references."""
        ...

    async def recent(
        self, conversation_id: str, user_id: str, limit: int
    ) -> list[ConversationMessage]:
        """Return recent messages in chronological order for one user conversation."""
        ...


class ApprovalRepository(Protocol):
    """Persistence operations required by the human-approval workflow."""

    async def add(self, approval: ApprovalRequest) -> ApprovalRequest:
        """Store a new immutable action proposal in pending state."""
        ...

    async def get(self, workspace_id: str, approval_id: str) -> ApprovalRequest | None:
        """Load one approval without crossing a workspace boundary."""
        ...

    async def list_pending(self, workspace_id: str) -> list[ApprovalRequest]:
        """Return unexpired pending approvals in creation order."""
        ...

    async def transition(
        self,
        workspace_id: str,
        approval_id: str,
        expected_status: ApprovalStatus,
        next_status: ApprovalStatus,
        resolved_by: str,
        *,
        error: str | None = None,
        result: dict[str, Any] | None = None,
    ) -> ApprovalRequest | None:
        """Compare-and-set one state transition so two decisions cannot both win."""
        ...

class ModelClient(Protocol):
    """The model capability required by the agent use case."""

    async def chat(
        self, messages: list[dict[str, Any]], tools: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """Return the model's next assistant message or tool requests."""
        ...

    async def health(self) -> str:
        """Report whether the model service and configured model are ready."""
        ...
