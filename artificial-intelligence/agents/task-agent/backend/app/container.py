from dataclasses import dataclass

from app.core.config import Settings
from app.domain.repositories import (
    ApprovalRepository,
    ConversationRepository,
    ModelClient,
    TaskRepository,
)
from app.infrastructure.mongodb import MongoDatabase


@dataclass(frozen=True, slots=True)
class ApplicationContainer:
    """Hold long-lived adapters that FastAPI dependencies share across requests."""

    settings: Settings
    mongodb: MongoDatabase
    task_repository: TaskRepository
    approval_repository: ApprovalRepository
    conversation_repository: ConversationRepository
    model_client: ModelClient
