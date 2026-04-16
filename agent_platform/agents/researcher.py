"""Researcher agent - performs web searches and gathers information."""

import logging
from typing import Any
from uuid import UUID

from core.types import Message, MessageType
from agents.base_agent import BaseAgent


logger = logging.getLogger(__name__)


class ResearcherAgent(BaseAgent):
    """An agent specialized in researching topics and gathering information.

    This agent can:
    - Search the web for relevant information
    - Summarize findings from multiple sources
    - Extract key points from search results
    - Verify information across sources
    """

    def __init__(
        self,
        name: str = "Researcher",
        tools: dict[str, Any] | None = None,
    ):
        super().__init__(
            name=name,
            role="researcher",
            system_prompt=None,
        )
        self.tools = tools or {}

    def _default_system_prompt(self) -> str:
        return """You are a Researcher agent. Your goal is to find accurate, reliable
information on any topic.

When researching:
1. Break down complex queries into searchable terms
2. Use multiple sources when possible
3. Summarize key findings concisely
4. Note any conflicting information
5. Cite your sources when applicable"""

    async def process_message(self, message: Message, context: list[Message]) -> Message:
        """Process a research request and gather information."""

        query = message.content.strip()

        # Check if we have a search tool available
        if "search_web" in self.get_available_tools():
            logger.info(f"Researcher searching for: {query[:50]}...")

            # Execute search tool
            search_results = await self.execute_tool("search_web", query=query)

            # Format the results into a response
            summary = self._summarize_search_results(search_results)
            response_content = f"**Research Results:**\n\n{summary}"

        else:
            # Fallback: simple acknowledgment
            response_content = (
                f"I received your research request about '{query}'.\n\n"
                f"(Note: No search tool is configured. In production, I would "
                f"perform web searches and analyze the results.)"
            )

        return Message(
            role=MessageType.ASSISTANT,
            content=response_content,
            metadata={"agent_type": "researcher"},
        )

    def _summarize_search_results(self, results: list[dict]) -> str:
        """Summarize search results into a readable format."""
        if not results:
            return "No relevant results found."

        lines = [f"Found {len(results)} relevant sources:\n"]

        for i, result in enumerate(results[:5], 1):  # Top 5 results
            title = result.get("title", "Untitled")
            snippet = result.get("snippet", "")
            url = result.get("url", "")
            lines.append(f"{i}. **{title}**")
            if snippet:
                lines.append(f"   {snippet[:200]}...")
            if url:
                lines.append(f"   Source: {url}")
            lines.append("")

        return "\n".join(lines)

    @classmethod
    def create(cls, agent_id: UUID | None = None, **kwargs: Any) -> "ResearcherAgent":
        """Factory method to create a researcher agent with optional custom ID."""
        agent = cls(**kwargs)
        if agent_id:
            agent.id = agent_id
        return agent
