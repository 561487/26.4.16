"""Conversation router for agent interactions."""

from uuid import UUID
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from core.types import Message, MessageType
from agents import ResearcherAgent, WriterAgent
from tools import SearchTool, ToolRegistry


router = APIRouter()


# In-memory storage for active conversations (use Redis in production)
_active_conversations: dict[UUID, list[Message]] = {}


class ChatRequest(BaseModel):
    """Request model for chat endpoint."""

    message: str
    conversation_id: UUID | None = None
    use_agents: bool = True  # If False, just echo back


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""

    conversation_id: UUID
    response: str
    agent_used: str | None = None


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Send a message and get a response from the agent system.

    If use_agents=True, will route through Researcher -> Writer pipeline.
    Otherwise, returns a simple acknowledgment.
    """
    from uuid import uuid4

    # Get or create conversation
    if request.conversation_id:
        conv_id = request.conversation_id
        if conv_id not in _active_conversations:
            _active_conversations[conv_id] = []
    else:
        conv_id = uuid4()
        _active_conversations[conv_id] = []

    # Create user message
    user_msg = Message(
        role=MessageType.USER,
        content=request.message,
    )
    _active_conversations[conv_id].append(user_msg)

    try:
        if request.use_agents:
            # Route through agent pipeline
            response_msg, agent_name = await process_with_agents(
                user_msg, _active_conversations[conv_id]
            )
        else:
            # Simple response
            response_msg = Message(
                role=MessageType.ASSISTANT,
                content=f"Received: {request.message}",
            )
            agent_name = None

        _active_conversations[conv_id].append(response_msg)

        return ChatResponse(
            conversation_id=conv_id,
            response=response_msg.content,
            agent_used=agent_name,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


async def process_with_agents(
    message: Message, context: list[Message]
) -> tuple[Message, str]:
    """Process a message through the Researcher -> Writer pipeline."""

    # Initialize tools
    registry = ToolRegistry()
    search_tool = SearchTool()
    registry.register(search_tool)

    # Create agents with tools
    researcher = ResearcherAgent.create()
    researcher.register_tool("search_web", search_tool.execute)

    writer = WriterAgent.create()

    # Step 1: Researcher processes the query
    research_result = await researcher.process_message(message, context)

    # Step 2: Writer synthesizes the response
    final_response = await writer.process_message(research_result, context + [research_result])

    return final_response, "Researcher+Writer"


@router.get("/conversations/{conversation_id}", response_model=list[dict])
async def get_conversation(conversation_id: UUID):
    """Get the full conversation history."""
    if conversation_id not in _active_conversations:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return [
        {
            "role": msg.role.value,
            "content": msg.content,
            "created_at": msg.created_at.isoformat(),
        }
        for msg in _active_conversations[conversation_id]
    ]


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: UUID):
    """Delete a conversation."""
    if conversation_id not in _active_conversations:
        raise HTTPException(status_code=404, detail="Conversation not found")

    del _active_conversations[conversation_id]
    return {"status": "deleted", "conversation_id": str(conversation_id)}
