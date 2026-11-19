from datetime import UTC, date, datetime
from typing import Any

from app.domain.entities import ApprovalRequest, ApprovalStatus, ConversationMessage, Task


class InMemoryTaskRepository:
    """Fast repository fake used to test business logic without MongoDB."""

    def __init__(self) -> None:
        """Start each test with isolated task state and a deterministic ID counter."""
        self.tasks: dict[str, Task] = {}
        self.next_id = 1

    async def create(self, user_id: str, title: str, due_date: date | None) -> Task:
        """Create a domain task while behaving like the real repository contract."""
        now = datetime.now(UTC)
        task_id = f"{self.next_id:024x}"
        self.next_id += 1
        task = Task(task_id, user_id, title, due_date, False, now, now)
        self.tasks[task.id] = task
        return task

    async def get(self, user_id: str, task_id: str) -> Task | None:
        """Return a task only when ownership matches the requested user."""
        task = self.tasks.get(task_id)
        return task if task and task.user_id == user_id else None

    async def list(self, user_id: str, status: str) -> list[Task]:
        """Filter in-memory tasks with the same behavior as MongoDB storage."""
        tasks = [task for task in self.tasks.values() if task.user_id == user_id]
        if status == "open":
            tasks = [task for task in tasks if not task.completed]
        elif status == "completed":
            tasks = [task for task in tasks if task.completed]
        return tasks

    async def set_completed(self, user_id: str, task_id: str, completed: bool) -> Task | None:
        """Replace an immutable task entity with an updated copy for tests."""
        task = await self.get(user_id, task_id)
        if task is None:
            return None
        updated = Task(
            task.id,
            task.user_id,
            task.title,
            task.due_date,
            completed,
            task.created_at,
            datetime.now(UTC),
        )
        self.tasks[task_id] = updated
        return updated

    async def update(
        self, user_id: str, task_id: str, changes: dict[str, Any]
    ) -> Task | None:
        """Apply partial changes while preserving immutable task identity and creation time."""
        task = await self.get(user_id, task_id)
        if task is None:
            return None
        updated = Task(
            task.id,
            task.user_id,
            changes.get("title", task.title),
            changes.get("due_date", task.due_date),
            changes.get("completed", task.completed),
            task.created_at,
            datetime.now(UTC),
        )
        self.tasks[task_id] = updated
        return updated

    async def delete(self, user_id: str, task_id: str) -> bool:
        """Remove only a user-owned task and report the result."""
        if await self.get(user_id, task_id) is None:
            return False
        del self.tasks[task_id]
        return True


class InMemoryConversationRepository:
    """Conversation fake that preserves ordering without a database."""

    def __init__(self) -> None:
        """Start each test with no retained messages."""
        self.messages: list[ConversationMessage] = []

    async def add(self, message: ConversationMessage) -> None:
        """Append a message exactly as the application supplied it."""
        self.messages.append(message)

    async def recent(
        self, conversation_id: str, user_id: str, limit: int
    ) -> list[ConversationMessage]:
        """Return the same bounded chronological history promised by MongoDB."""
        matching = [
            message
            for message in self.messages
            if message.conversation_id == conversation_id and message.user_id == user_id
        ]
        return matching[-limit:]


class InMemoryApprovalRepository:
    """Approval fake with the same compare-and-set behavior as MongoDB."""

    def __init__(self) -> None:
        """Start every test with an isolated approval queue."""
        self.approvals: dict[str, ApprovalRequest] = {}

    async def add(self, approval: ApprovalRequest) -> ApprovalRequest:
        """Store and return one proposed action."""
        self.approvals[approval.id] = approval
        return approval

    async def get(self, workspace_id: str, approval_id: str) -> ApprovalRequest | None:
        """Return an approval only when its workspace matches."""
        approval = self.approvals.get(approval_id)
        return approval if approval and approval.workspace_id == workspace_id else None

    async def list_pending(self, workspace_id: str) -> list[ApprovalRequest]:
        """Return the unexpired pending queue in creation order."""
        now = datetime.now(UTC)
        return sorted(
            (
                item
                for item in self.approvals.values()
                if item.workspace_id == workspace_id
                and item.status == "pending"
                and item.expires_at > now
            ),
            key=lambda item: item.created_at,
        )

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
        """Replace one entity only when its current state matches the caller's expectation."""
        current = await self.get(workspace_id, approval_id)
        if current is None or current.status != expected_status:
            return None
        updated = ApprovalRequest(
            id=current.id,
            workspace_id=current.workspace_id,
            requested_by=current.requested_by,
            action=current.action,
            status=next_status,
            payload=current.payload,
            preview=current.preview,
            created_at=current.created_at,
            updated_at=datetime.now(UTC),
            expires_at=current.expires_at,
            resolved_by=resolved_by,
            error=error,
            result=result,
        )
        self.approvals[current.id] = updated
        return updated


class FakeModelClient:
    """Deterministic model fake that first requests a tool and then answers."""

    def __init__(self) -> None:
        """Track calls so the fake can return a two-step agent sequence."""
        self.calls = 0

    async def chat(
        self, messages: list[dict[str, Any]], tools: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """Request create_task once, then return a stable final answer."""
        self.calls += 1
        if self.calls == 1:
            return {
                "message": {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [
                        {
                            "type": "function",
                            "function": {
                                "name": "create_task",
                                "arguments": {"title": "Write tests", "due_date": None},
                            },
                        }
                    ],
                }
            }
        return {"message": {"role": "assistant", "content": "Sent the task for approval."}}

    async def health(self) -> str:
        """Report ready so health-oriented tests can use this fake."""
        return "ok"
