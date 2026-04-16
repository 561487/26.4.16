"""Base class and registry for tools that agents can use."""

from abc import ABC, abstractmethod
from functools import wraps
import inspect
import logging
from typing import Any, Callable
from pydantic import BaseModel, Field


logger = logging.getLogger(__name__)


class ToolSchema(BaseModel):
    """Schema describing a tool's interface."""

    name: str
    description: str
    parameters: dict[str, Any]  # JSON Schema for parameters
    return_type: str | None = None


class BaseTool(ABC):
    """Abstract base class for all tools.

    Tools are functions that agents can call to perform actions
    or retrieve information. Each tool must have:
    - A clear name and description
    - Well-defined input parameters
    - Predictable output format
    """

    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description

    @abstractmethod
    async def execute(self, **kwargs: Any) -> Any:
        """Execute the tool with given arguments."""
        pass

    def get_schema(self) -> ToolSchema:
        """Get the tool's schema for function calling."""
        sig = inspect.signature(self.execute)
        params = {}

        for name, param in sig.parameters.items():
            if name != "self":
                params[name] = {
                    "type": "string",  # Default, can be enhanced
                    "description": f"{name} parameter",
                }

        return ToolSchema(
            name=self.name,
            description=self.description,
            parameters=params,
            return_type="Any",
        )

    async def __call__(self, **kwargs: Any) -> Any:
        """Allow tool to be called like a function."""
        return await self.execute(**kwargs)


def tool(name: str, description: str) -> Callable:
    """Decorator to create a tool from a simple function.

    Usage:
        @tool("search_web", "Search the web for information")
        async def search_web(query: str, max_results: int = 5) -> list[dict]:
            ...
    """

    def decorator(func: Callable) -> BaseTool:
        # Wrap the function in a tool class
        class FunctionTool(BaseTool):
            def __init__(self):
                super().__init__(name=name, description=description)
                self._func = func

            async def execute(self, **kwargs: Any) -> Any:
                if inspect.iscoroutinefunction(self._func):
                    return await self._func(**kwargs)
                return self._func(**kwargs)

        return FunctionTool()

    return decorator


class ToolRegistry:
    """Central registry for all available tools."""

    _instance: "ToolRegistry" = None
    _tools: dict[str, BaseTool]

    def __new__(cls) -> "ToolRegistry":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._tools = {}
        return cls._instance

    def register(self, tool: BaseTool) -> None:
        """Register a tool in the registry."""
        self._tools[tool.name] = tool
        logger.info(f"Registered tool: {tool.name}")

    def unregister(self, name: str) -> None:
        """Remove a tool from the registry."""
        if name in self._tools:
            del self._tools[name]
            logger.info(f"Unregistered tool: {name}")

    def get(self, name: str) -> BaseTool | None:
        """Get a tool by name."""
        return self._tools.get(name)

    def list_tools(self) -> list[ToolSchema]:
        """List all registered tools with their schemas."""
        return [tool.get_schema() for tool in self._tools.values()]

    def get_all_schemas(self) -> list[dict]:
        """Get all tool schemas in OpenAI-compatible format."""
        schemas = []
        for tool in self._tools.values():
            schema = tool.get_schema()
            schemas.append({
                "type": "function",
                "function": {
                    "name": schema.name,
                    "description": schema.description,
                    "parameters": {
                        "type": "object",
                        "properties": schema.parameters,
                    },
                },
            })
        return schemas
