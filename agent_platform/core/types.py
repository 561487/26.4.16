"""Core types and data models for the Multi-Agent Platform."""

from datetime import datetime
from enum import Enum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class MessageType(str, Enum):
    """Message types in agent communication."""

    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    TOOL_CALL = "tool_call"
    TOOL_RESULT = "tool_result"
    THINKING = "thinking"


class Message(BaseModel):
    """A message in the conversation."""

    id: UUID = Field(default_factory=uuid4)
    role: MessageType
    content: str
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # For tool-related messages
    tool_name: str | None = None
    tool_arguments: dict[str, Any] | None = None
    tool_result: Any | None = None


class AgentState(str, Enum):
    """Possible states of an agent."""

    IDLE = "idle"
    RUNNING = "running"
    WAITING = "waiting"
    BLOCKED = "blocked"
    COMPLETED = "completed"
    FAILED = "failed"


class AgentInfo(BaseModel):
    """Information about an agent's current state."""

    id: UUID
    name: str
    role: str
    state: AgentState
    current_task: str | None = None
    messages_processed: int = 0
    tokens_consumed: int = 0
    started_at: datetime | None = None
    completed_at: datetime | None = None


class WorkflowState(str, Enum):
    """Workflow execution states."""

    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class WorkflowExecution(BaseModel):
    """Represents a running workflow execution."""

    id: UUID = Field(default_factory=uuid4)
    name: str
    state: WorkflowState = WorkflowState.PENDING
    agents_involved: list[UUID] = []
    current_step: int = 0
    total_steps: int = 0
    results: dict[str, Any] = Field(default_factory=dict)
    error_message: str | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
