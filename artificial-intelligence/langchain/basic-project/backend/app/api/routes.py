"""FastAPI routes that translate HTTP calls into conversation use cases."""

from typing import Annotated

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from langchain_core.messages import AIMessage, HumanMessage

from app.api.models import (
    ChatRequest,
    ChatResponse,
    ConversationMessage,
    ConversationResponse,
    HealthResponse,
    MemoryInfo,
)
from app.core.config import Settings
from app.services.chat_service import (
    ChatService,
    ChatUnavailableError,
    ConversationNotFoundError,
)

router = APIRouter()


def get_chat_service(request: Request) -> ChatService:
    """Read the application-scoped chat service created during startup."""
    return request.app.state.chat_service


def get_runtime_settings(request: Request) -> Settings:
    """Read validated application settings created during startup."""
    return request.app.state.settings


ChatServiceDependency = Annotated[ChatService, Depends(get_chat_service)]
SettingsDependency = Annotated[Settings, Depends(get_runtime_settings)]


@router.get("/health/live", response_model=HealthResponse, tags=["health"])
async def liveness(settings: SettingsDependency) -> HealthResponse:
    """Confirm that the FastAPI process is running."""
    return HealthResponse(status="ok", service=settings.app_name)


@router.get(
    "/health/ready",
    response_model=HealthResponse,
    responses={503: {"model": HealthResponse}},
    tags=["health"],
)
async def readiness(settings: SettingsDependency) -> HealthResponse:
    """Confirm that Ollama responds and the configured model is installed."""
    try:
        async with httpx.AsyncClient(timeout=3) as client:
            response = await client.get(f"{settings.ollama_base_url.rstrip('/')}/api/tags")
            response.raise_for_status()
            installed_names = {
                model.get("name", "") for model in response.json().get("models", [])
            }
            model_ready = any(
                name == settings.ollama_model or name.startswith(f"{settings.ollama_model}:")
                for name in installed_names
            )
    except (httpx.HTTPError, ValueError):
        model_ready = False

    if not model_ready:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Ollama is unavailable or the configured model is not installed: "
                f"{settings.ollama_model}"
            ),
        )
    return HealthResponse(
        status="ok",
        service=settings.app_name,
        model=settings.ollama_model,
    )


@router.post("/chat", response_model=ChatResponse, tags=["chat"])
async def chat(payload: ChatRequest, service: ChatServiceDependency) -> ChatResponse:
    """Answer one message and persist bounded memory under its conversation ID."""
    try:
        result = await service.chat(
            user_message=payload.message,
            conversation_id=str(payload.conversation_id) if payload.conversation_id else None,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except ChatUnavailableError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc

    return ChatResponse(
        conversation_id=result.conversation.id,
        answer=result.answer,
        memory=MemoryInfo(
            summary_available=bool(result.conversation.summary),
            recent_message_count=len(result.conversation.messages),
            compacted_this_turn=result.memory_compacted,
        ),
    )


@router.get(
    "/conversations/{conversation_id}",
    response_model=ConversationResponse,
    tags=["conversations"],
)
async def get_conversation(
    conversation_id: str,
    service: ChatServiceDependency,
) -> ConversationResponse:
    """Return the recent verbatim window used by an existing conversation."""
    try:
        conversation = await service.get_conversation(conversation_id)
    except (ValueError, ConversationNotFoundError) as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    messages = [
        ConversationMessage(
            role="user" if isinstance(message, HumanMessage) else "assistant",
            content=str(message.content),
        )
        for message in conversation.messages
        if isinstance(message, (HumanMessage, AIMessage))
    ]
    return ConversationResponse(
        conversation_id=conversation.id,
        messages=messages,
        summary_available=bool(conversation.summary),
        updated_at=conversation.updated_at,
    )


@router.delete(
    "/conversations/{conversation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["conversations"],
)
async def delete_conversation(
    conversation_id: str,
    service: ChatServiceDependency,
) -> Response:
    """Delete recent messages and the compacted summary for one conversation."""
    try:
        deleted = await service.delete_conversation(conversation_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation was not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)

