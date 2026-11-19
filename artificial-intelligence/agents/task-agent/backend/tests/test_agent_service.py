from app.application.agent_service import AgentService
from app.application.task_service import TaskService
from app.core.config import Settings
from app.domain.entities import Actor
from tests.fakes import (
    FakeModelClient,
    InMemoryApprovalRepository,
    InMemoryConversationRepository,
    InMemoryTaskRepository,
)


async def test_agent_executes_allow_listed_tool() -> None:
    """The loop should execute a valid model tool call before returning its answer."""
    tasks = InMemoryTaskRepository()
    conversations = InMemoryConversationRepository()
    agent = AgentService(
        task_repository=tasks,
        approval_repository=InMemoryApprovalRepository(),
        conversation_repository=conversations,
        model_client=FakeModelClient(),
        settings=Settings(_env_file=None, max_tool_calls=3),
    )

    response = await agent.run(
        Actor(id="admin-1", workspace_id="local-user", role="admin"),
        "Add write tests",
        None,
    )

    assert response.answer == "Sent the task for approval."
    assert response.tools_used[0].name == "create_task"
    assert await TaskService(tasks).list_tasks("local-user") == []
    assert [message.role for message in conversations.messages] == ["user", "assistant"]
