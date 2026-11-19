from datetime import UTC, date, datetime
from typing import Any

from bson import ObjectId
from pymongo import ASCENDING, DESCENDING, AsyncMongoClient, ReturnDocument
from pymongo.asynchronous.collection import AsyncCollection
from pymongo.asynchronous.database import AsyncDatabase

from app.core.config import Settings
from app.domain.entities import ApprovalRequest, ApprovalStatus, ConversationMessage, Task


class MongoDatabase:
    """Own the MongoDB client lifecycle and expose the selected database."""

    def __init__(self, settings: Settings) -> None:
        """Store settings without opening a connection during module import."""
        self.settings = settings
        self.client: AsyncMongoClient[dict[str, Any]] | None = None
        self.database: AsyncDatabase[dict[str, Any]] | None = None

    async def connect(self) -> None:
        """Create one pooled client, verify MongoDB, and prepare required indexes."""
        self.client = AsyncMongoClient(
            self.settings.mongodb_uri,
            minPoolSize=self.settings.mongodb_min_pool_size,
            maxPoolSize=self.settings.mongodb_max_pool_size,
            serverSelectionTimeoutMS=self.settings.mongodb_timeout_ms,
            connectTimeoutMS=self.settings.mongodb_timeout_ms,
            retryReads=True,
            retryWrites=True,
            tz_aware=True,
        )
        self.database = self.client[self.settings.mongodb_database]
        await self.database.command("ping")
        await self.ensure_indexes()

    async def ensure_indexes(self) -> None:
        """Create indexes needed by ownership filters and conversation history queries."""
        database = self.require_database()
        await database.tasks.create_index(
            [("user_id", ASCENDING), ("completed", ASCENDING), ("due_date", ASCENDING)],
            name="tasks_by_user_status_due_date",
        )
        await database.conversation_messages.create_index(
            [
                ("conversation_id", ASCENDING),
                ("user_id", ASCENDING),
                ("created_at", DESCENDING),
            ],
            name="recent_messages_by_conversation_and_user",
        )
        await database.approval_requests.create_index(
            [
                ("workspace_id", ASCENDING),
                ("status", ASCENDING),
                ("expires_at", ASCENDING),
                ("created_at", ASCENDING),
            ],
            name="pending_approvals_by_workspace",
        )

    async def ping(self) -> bool:
        """Check database readiness without exposing driver details to the API layer."""
        try:
            await self.require_database().command("ping")
            return True
        except Exception:  # noqa: BLE001 - readiness must convert all driver failures to False.
            return False

    async def close(self) -> None:
        """Release pooled connections cleanly during FastAPI shutdown."""
        if self.client is not None:
            await self.client.close()

    def require_database(self) -> AsyncDatabase[dict[str, Any]]:
        """Fail clearly if a repository is used before application startup completes."""
        if self.database is None:
            raise RuntimeError("MongoDB has not been initialized")
        return self.database


class MongoTaskRepository:
    """MongoDB implementation of the task repository contract."""

    def __init__(self, database: AsyncDatabase[dict[str, Any]]) -> None:
        """Keep a typed collection handle; the shared client owns connection pooling."""
        self.collection: AsyncCollection[dict[str, Any]] = database.tasks

    async def create(self, user_id: str, title: str, due_date: date | None) -> Task:
        """Insert one task document and convert it into a domain entity."""
        now = datetime.now(UTC)
        document: dict[str, Any] = {
            "user_id": user_id,
            "title": title,
            "due_date": due_date.isoformat() if due_date else None,
            "completed": False,
            "created_at": now,
            "updated_at": now,
        }
        result = await self.collection.insert_one(document)
        document["_id"] = result.inserted_id
        return _task_from_document(document)

    async def get(self, user_id: str, task_id: str) -> Task | None:
        """Find a task by ObjectId and user in one ownership-safe query."""
        object_id = _parse_object_id(task_id)
        if object_id is None:
            return None
        document = await self.collection.find_one({"_id": object_id, "user_id": user_id})
        return _task_from_document(document) if document else None

    async def list(self, user_id: str, status: str) -> list[Task]:
        """Query user tasks and apply the validated completion filter."""
        query: dict[str, Any] = {"user_id": user_id}
        if status == "open":
            query["completed"] = False
        elif status == "completed":
            query["completed"] = True
        cursor = self.collection.find(query).sort(
            [("completed", ASCENDING), ("due_date", ASCENDING), ("created_at", ASCENDING)]
        )
        documents = await cursor.to_list()
        return [_task_from_document(document) for document in documents]

    async def set_completed(self, user_id: str, task_id: str, completed: bool) -> Task | None:
        """Update and return one task atomically to avoid a read/write race."""
        object_id = _parse_object_id(task_id)
        if object_id is None:
            return None
        document = await self.collection.find_one_and_update(
            {"_id": object_id, "user_id": user_id},
            {"$set": {"completed": completed, "updated_at": datetime.now(UTC)}},
            return_document=ReturnDocument.AFTER,
        )
        return _task_from_document(document) if document else None

    async def update(
        self, user_id: str, task_id: str, changes: dict[str, Any]
    ) -> Task | None:
        """Apply validated task fields and return the new document atomically."""
        object_id = _parse_object_id(task_id)
        if object_id is None:
            return None
        stored_changes = dict(changes)
        if isinstance(stored_changes.get("due_date"), date):
            stored_changes["due_date"] = stored_changes["due_date"].isoformat()
        stored_changes["updated_at"] = datetime.now(UTC)
        document = await self.collection.find_one_and_update(
            {"_id": object_id, "user_id": user_id},
            {"$set": stored_changes},
            return_document=ReturnDocument.AFTER,
        )
        return _task_from_document(document) if document else None

    async def delete(self, user_id: str, task_id: str) -> bool:
        """Delete only when both task ID and trusted user ID match."""
        object_id = _parse_object_id(task_id)
        if object_id is None:
            return False
        result = await self.collection.delete_one({"_id": object_id, "user_id": user_id})
        return result.deleted_count == 1


class MongoConversationRepository:
    """MongoDB implementation of short-term conversation storage."""

    def __init__(self, database: AsyncDatabase[dict[str, Any]]) -> None:
        """Keep a collection handle while reusing the application's pooled client."""
        self.collection: AsyncCollection[dict[str, Any]] = database.conversation_messages

    async def add(self, message: ConversationMessage) -> None:
        """Persist only the fields needed to reconstruct future model context."""
        await self.collection.insert_one(
            {
                "conversation_id": message.conversation_id,
                "user_id": message.user_id,
                "role": message.role,
                "content": message.content,
                "created_at": message.created_at,
            }
        )

    async def recent(
        self, conversation_id: str, user_id: str, limit: int
    ) -> list[ConversationMessage]:
        """Load the newest bounded history, then restore chronological order."""
        cursor = (
            self.collection.find({"conversation_id": conversation_id, "user_id": user_id})
            .sort("created_at", DESCENDING)
            .limit(limit)
        )
        documents = await cursor.to_list(length=limit)
        documents.reverse()
        return [_message_from_document(document) for document in documents]


class MongoApprovalRepository:
    """MongoDB implementation of durable, compare-and-set approval storage."""

    def __init__(self, database: AsyncDatabase[dict[str, Any]]) -> None:
        """Keep a typed approval collection handle on the shared connection pool."""
        self.collection: AsyncCollection[dict[str, Any]] = database.approval_requests

    async def add(self, approval: ApprovalRequest) -> ApprovalRequest:
        """Insert the complete proposed action before any task mutation occurs."""
        await self.collection.insert_one(
            {
                "_id": approval.id,
                "workspace_id": approval.workspace_id,
                "requested_by": approval.requested_by,
                "action": approval.action,
                "status": approval.status,
                "payload": approval.payload,
                "preview": approval.preview,
                "created_at": approval.created_at,
                "updated_at": approval.updated_at,
                "expires_at": approval.expires_at,
                "resolved_by": approval.resolved_by,
                "error": approval.error,
                "result": approval.result,
            }
        )
        return approval

    async def get(self, workspace_id: str, approval_id: str) -> ApprovalRequest | None:
        """Load by both workspace and ID so IDs cannot cross authorization boundaries."""
        document = await self.collection.find_one(
            {"_id": approval_id, "workspace_id": workspace_id}
        )
        return _approval_from_document(document) if document else None

    async def list_pending(self, workspace_id: str) -> list[ApprovalRequest]:
        """Return only actionable approvals; expired records remain available for audit."""
        cursor = self.collection.find(
            {
                "workspace_id": workspace_id,
                "status": "pending",
                "expires_at": {"$gt": datetime.now(UTC)},
            }
        ).sort("created_at", ASCENDING)
        return [_approval_from_document(item) for item in await cursor.to_list()]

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
        """Update only the expected current state to prevent duplicate decisions."""
        updates: dict[str, Any] = {
            "status": next_status,
            "updated_at": datetime.now(UTC),
            "resolved_by": resolved_by,
        }
        if error is not None:
            updates["error"] = error
        if result is not None:
            updates["result"] = result
        document = await self.collection.find_one_and_update(
            {
                "_id": approval_id,
                "workspace_id": workspace_id,
                "status": expected_status,
            },
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )
        return _approval_from_document(document) if document else None


def _parse_object_id(value: str) -> ObjectId | None:
    """Turn an external string ID into ObjectId without leaking BSON errors upward."""
    return ObjectId(value) if ObjectId.is_valid(value) else None


def _task_from_document(document: dict[str, Any]) -> Task:
    """Map MongoDB's BSON document shape into the storage-independent Task entity."""
    due_date = date.fromisoformat(document["due_date"]) if document.get("due_date") else None
    return Task(
        id=str(document["_id"]),
        user_id=document["user_id"],
        title=document["title"],
        due_date=due_date,
        completed=document["completed"],
        created_at=document["created_at"],
        updated_at=document["updated_at"],
    )


def _message_from_document(document: dict[str, Any]) -> ConversationMessage:
    """Map a MongoDB message document into the domain conversation entity."""
    return ConversationMessage(
        conversation_id=document["conversation_id"],
        user_id=document["user_id"],
        role=document["role"],
        content=document["content"],
        created_at=document["created_at"],
    )


def _approval_from_document(document: dict[str, Any]) -> ApprovalRequest:
    """Map a durable approval document into the framework-independent entity."""
    return ApprovalRequest(
        id=str(document["_id"]),
        workspace_id=document["workspace_id"],
        requested_by=document["requested_by"],
        action=document["action"],
        status=document["status"],
        payload=document["payload"],
        preview=document["preview"],
        created_at=document["created_at"],
        updated_at=document["updated_at"],
        expires_at=document["expires_at"],
        resolved_by=document.get("resolved_by"),
        error=document.get("error"),
        result=document.get("result"),
    )
