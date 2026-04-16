"""Base agent implementation with message handling and state management."""

from abc import ABC, abstractmethod
import asyncio
import logging
from datetime import datetime
from typing import Any
from uuid import UUID

from core.types import AgentInfo, AgentState, Message, MessageType


logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Abstract base class for all agents in the platform.

    This class provides the core functionality for agent behavior:
    - State management
    - Message processing
    - Tool execution interface
    - Response generation

    Subclasses must implement:
    - `process_message()`: Core logic to handle incoming messages
    - `get_response()`: Generate response based on processed input
    """

    def __init__(self, name: str, role: str, system_prompt: str | None = None):
        self.id = UUID()  # Will be set by orchestrator
        self.name = name
        self.role = role
        self.system_prompt = system_prompt or self._default_system_prompt()

        self.state = AgentState.IDLE
        self.current_task: str | None = None
        self.messages_processed = 0
        self.tokens_consumed = 0
        self.started_at: datetime | None = None
        self.completed_at: datetime | None = None

        # Registered tools
        self._tools: dict[str, Any] = {}
        # Conversation history (short-term memory)
        self._context: list[Message] = []

    @abstractmethod
    async def process_message(self, message: Message, context: list[Message]) -> Message:
        """Process an incoming message and generate a response.

        Args:
            message: The incoming message to process
            context: Previous conversation history

        Returns:
            A new message as response
        """
        pass

    @abstractmethod
    def _default_system_prompt(self) -> str:
        """Return the default system prompt for this agent type."""
        pass

    def register_tool(self, name: str, tool: Any) -> None:
        """Register a tool that this agent can use."""
        self._tools[name] = tool
        logger.info(f"Agent '{self.name}' registered tool: {name}")

    async def execute_tool(self, tool_name: str, **kwargs: Any) -> Any:
        """Execute a registered tool with the given arguments."""
        if tool_name not in self._tools:
            raise ValueError(f"Unknown tool: {tool_name}")

        logger.debug(f"Agent '{self.name}' executing tool '{tool_name}' with args: {kwargs}")
        return await self._tools[tool_name](**kwargs)

    def get_available_tools(self) -> list[str]:
        """Get list of available tool names."""
        return list(self._tools.keys())

    def update_context(self, message: Message) -> None:
        """Add a message to the agent's context/history."""
        self._context.append(message)

    def get_context(self, limit: int | None = None) -> list[Message]:
        """Get the conversation context, optionally limited to recent messages."""
        if limit is None:
            return self._context.copy()
        return self._context[-limit:]

    def reset_context(self) -> None:
        """Clear the conversation history."""
        self._context.clear()

    def get_info(self) -> AgentInfo:
        """Get current agent state information."""
        return AgentInfo(
            id=self.id,
            name=self.name,
            role=self.role,
            state=self.state,
            current_task=self.current_task,
            messages_processed=self.messages_processed,
            tokens_consumed=self.tokens_consumed,
            started_at=self.started_at,
            completed_at=self.completed_at,
        )

    async def start(self) -> None:
        """Prepare the agent for execution."""
        self.state = AgentState.RUNNING
        self.started_at = datetime.utcnow()
        logger.info(f"Agent '{self.name}' started")

    async def stop(self, success: bool = True) -> None:
        """Stop the agent execution."""
        self.completed_at = datetime.utcnow()
        if success:
            self.state = AgentState.COMPLETED
        else:
            self.state = AgentState.FAILED
        logger.info(f"Agent '{self.name}' stopped - state: {self.state}")

    async def __call__(self, message: Message) -> Message:
        """Allow agent to be called like a function."""
        self.state = AgentState.RUNNING
        try:
            response = await self.process_message(message, self.get_context())
            self.messages_processed += 1
            self.update_context(response)
            return response
        except Exception as e:
            logger.error(f"Agent '{self.name}' failed: {e}")
            raise
