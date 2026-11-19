from datetime import UTC, date, datetime, timedelta
from typing import Any, Literal
from uuid import uuid4

from app.application.errors import (
    ApprovalConflictError,
    ApprovalNotFoundError,
    PermissionDeniedError,
)
from app.application.task_service import TaskNotFoundError, TaskService
from app.domain.entities import Actor, ApprovalAction, ApprovalRequest, Task
from app.domain.repositories import ApprovalRepository, TaskRepository

ApprovalDecision = Literal["approve", "reject"]


class ApprovalService:
    """Create, review, and execute task mutations that require a human decision."""

    def __init__(
        self,
        task_repository: TaskRepository,
        approval_repository: ApprovalRepository,
        ttl_minutes: int,
    ) -> None:
        """Receive persistence contracts so the workflow can be tested without MongoDB."""
        self.tasks = TaskService(task_repository)
        self.approvals = approval_repository
        self.ttl_minutes = ttl_minutes

    async def request_create(
        self, actor: Actor, title: str, due_date: date | None
    ) -> ApprovalRequest:
        """Validate a proposed task and save it without creating the task yet."""
        self._require_admin(actor)
        clean_title = self.tasks.validate_title(title)
        payload = {
            "title": clean_title,
            "due_date": due_date.isoformat() if due_date else None,
        }
        return await self._create_request(
            actor=actor,
            action="create_task",
            payload=payload,
            preview={"after": {**payload, "completed": False}},
        )

    async def request_update(
        self, actor: Actor, task_id: str, changes: dict[str, Any]
    ) -> ApprovalRequest:
        """Save a validated before/after task edit for a human to compare."""
        self._require_admin(actor)
        current = await self.tasks.get_task(actor.workspace_id, task_id)
        normalized = self._normalize_changes(changes)
        if not normalized:
            raise ValueError("At least one task field must be changed")

        before = _task_preview(current)
        after = {**before, **normalized}
        return await self._create_request(
            actor=actor,
            action="update_task",
            payload={"task_id": task_id, "changes": normalized},
            preview={"before": before, "after": after},
        )

    async def request_delete(self, actor: Actor, task_id: str) -> ApprovalRequest:
        """Capture the exact task being deleted so the reviewer sees the real target."""
        self._require_admin(actor)
        current = await self.tasks.get_task(actor.workspace_id, task_id)
        return await self._create_request(
            actor=actor,
            action="delete_task",
            payload={"task_id": task_id},
            preview={"before": _task_preview(current)},
        )

    async def list_pending(self, actor: Actor) -> list[ApprovalRequest]:
        """Expose the approval queue only to administrators in the same workspace."""
        self._require_admin(actor)
        return await self.approvals.list_pending(actor.workspace_id)

    async def decide(
        self, actor: Actor, approval_id: str, decision: ApprovalDecision
    ) -> ApprovalRequest:
        """Atomically decide one request and execute its exact saved action when approved."""
        self._require_admin(actor)
        approval = await self.approvals.get(actor.workspace_id, approval_id)
        if approval is None:
            raise ApprovalNotFoundError(f"Approval {approval_id} was not found")
        if approval.status != "pending":
            raise ApprovalConflictError("This approval has already been decided")

        if approval.expires_at <= datetime.now(UTC):
            await self.approvals.transition(
                actor.workspace_id,
                approval.id,
                "pending",
                "expired",
                actor.id,
            )
            raise ApprovalConflictError("This approval has expired")

        if decision == "reject":
            rejected = await self.approvals.transition(
                actor.workspace_id,
                approval.id,
                "pending",
                "rejected",
                actor.id,
            )
            if rejected is None:
                raise ApprovalConflictError("Another decision was submitted first")
            return rejected

        claimed = await self.approvals.transition(
            actor.workspace_id,
            approval.id,
            "pending",
            "executing",
            actor.id,
        )
        if claimed is None:
            raise ApprovalConflictError("Another decision was submitted first")

        try:
            result = await self._execute(actor.workspace_id, claimed)
        except (TaskNotFoundError, ValueError) as error:
            failed = await self.approvals.transition(
                actor.workspace_id,
                claimed.id,
                "executing",
                "failed",
                actor.id,
                error=str(error),
            )
            if failed is None:
                raise ApprovalConflictError(
                    "Approval execution state changed unexpectedly"
                ) from error
            return failed

        approved = await self.approvals.transition(
            actor.workspace_id,
            claimed.id,
            "executing",
            "approved",
            actor.id,
            result=result,
        )
        if approved is None:
            raise ApprovalConflictError("Approval execution state changed unexpectedly")
        return approved

    async def _create_request(
        self,
        actor: Actor,
        action: ApprovalAction,
        payload: dict[str, Any],
        preview: dict[str, Any],
    ) -> ApprovalRequest:
        """Construct all approval records consistently with a short expiration time."""
        now = datetime.now(UTC)
        return await self.approvals.add(
            ApprovalRequest(
                id=str(uuid4()),
                workspace_id=actor.workspace_id,
                requested_by=actor.id,
                action=action,
                status="pending",
                payload=payload,
                preview=preview,
                created_at=now,
                updated_at=now,
                expires_at=now + timedelta(minutes=self.ttl_minutes),
            )
        )

    async def _execute(
        self, workspace_id: str, approval: ApprovalRequest
    ) -> dict[str, Any]:
        """Dispatch only the three allow-listed mutations stored by this service."""
        if approval.action == "create_task":
            raw_due_date = approval.payload.get("due_date")
            due_date = date.fromisoformat(raw_due_date) if raw_due_date else None
            task = await self.tasks.create_task(
                workspace_id,
                str(approval.payload["title"]),
                due_date,
            )
            return {"task": _task_preview(task)}

        task_id = str(approval.payload["task_id"])
        if approval.action == "update_task":
            changes = self._restore_changes(dict(approval.payload["changes"]))
            task = await self.tasks.update_task(workspace_id, task_id, changes)
            return {"task": _task_preview(task)}
        if approval.action == "delete_task":
            await self.tasks.delete_task(workspace_id, task_id)
            return {"deleted_task_id": task_id}
        raise ValueError(f"Unsupported approval action: {approval.action}")

    def _normalize_changes(self, changes: dict[str, Any]) -> dict[str, Any]:
        """Validate edit fields and serialize dates for durable JSON/BSON storage."""
        unsupported = set(changes) - {"title", "due_date", "completed"}
        if unsupported:
            raise ValueError(f"Unsupported task fields: {', '.join(sorted(unsupported))}")
        normalized = dict(changes)
        if "title" in normalized:
            normalized["title"] = self.tasks.validate_title(normalized["title"])
        if "due_date" in normalized:
            due_date = normalized["due_date"]
            if due_date is not None and not isinstance(due_date, date):
                raise ValueError("Due date must be a date or null")
            normalized["due_date"] = due_date.isoformat() if due_date else None
        if "completed" in normalized and not isinstance(normalized["completed"], bool):
            raise ValueError("Completed must be true or false")
        return normalized

    @staticmethod
    def _restore_changes(changes: dict[str, Any]) -> dict[str, Any]:
        """Convert the persisted date string back to the task service's domain value."""
        if changes.get("due_date"):
            changes["due_date"] = date.fromisoformat(changes["due_date"])
        return changes

    @staticmethod
    def _require_admin(actor: Actor) -> None:
        """Enforce authorization in application code, independently of the frontend."""
        if actor.role != "admin":
            raise PermissionDeniedError("Only administrators can change tasks")


def _task_preview(task: Task) -> dict[str, Any]:
    """Build a safe JSON-compatible task snapshot for review and execution results."""
    return {
        "id": task.id,
        "title": task.title,
        "due_date": task.due_date.isoformat() if task.due_date else None,
        "completed": task.completed,
    }
