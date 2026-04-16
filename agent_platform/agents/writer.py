"""Writer agent - synthesizes information and produces well-formatted output."""

import logging
from typing import Any
from uuid import UUID

from core.types import Message, MessageType
from agents.base_agent import BaseAgent


logger = logging.getLogger(__name__)


class WriterAgent(BaseAgent):
    """An agent specialized in writing and synthesizing information.

    This agent can:
    - Write articles, reports, and documentation
    - Summarize complex information
    - Reformat content for different audiences
    - Polish and edit text for clarity
    """

    def __init__(
        self,
        name: str = "Writer",
        tools: dict[str, Any] | None = None,
    ):
        super().__init__(
            name=name,
            role="writer",
            system_prompt=None,
        )
        self.tools = tools or {}
        self.output_format = "markdown"

    def _default_system_prompt(self) -> str:
        return """You are a Writer agent. Your goal is to produce clear, well-structured
written content based on provided information.

When writing:
1. Organize content logically with headings and sections
2. Use appropriate formatting (bullet points, tables when helpful)
3. Adjust tone and style for the target audience
4. Ensure clarity and coherence throughout
5. Include summaries or key takeaways when appropriate"""

    async def process_message(self, message: Message, context: list[Message]) -> Message:
        """Process a writing request and generate content."""

        # Get the research/input to work with
        input_text = message.content.strip()

        # Look for research results in context
        research_results = self._extract_research_from_context(context)

        if research_results:
            # Synthesize from research + new input
            response_content = self._synthesize_content(research_results, input_text)
        else:
            # Direct writing task
            response_content = self._write_content(input_text)

        return Message(
            role=MessageType.ASSISTANT,
            content=response_content,
            metadata={"agent_type": "writer"},
        )

    def _extract_research_from_context(self, context: list[Message]) -> str:
        """Extract research findings from previous messages."""
        research_messages = [
            msg.content
            for msg in context
            if msg.metadata.get("agent_type") == "researcher"
        ]
        return "\n\n".join(research_messages) if research_messages else ""

    def _synthesize_content(self, research: str, instructions: str) -> str:
        """Synthesize research into coherent content."""
        logger.info(f"Writer synthesizing {len(research)} chars of research")

        return f"""# Article Draft

## Overview

Based on the research gathered and your instructions: "{instructions}"

## Key Findings

{research[:500]}...

*(Content continues with full synthesis)*

---

**Note:** In production, this would include full LLM-powered synthesis
of the research into a cohesive article."""

    def _write_content(self, prompt: str) -> str:
        """Generate content directly from a prompt."""
        logger.info(f"Writer generating content for: {prompt[:50]}...")

        return f"""# Content Draft

## Request

Creating content based on: "{prompt}"

## Generated Output

*(This would be full AI-generated content based on your request)*

### Example Structure

- **Introduction**: Setting the stage
- **Main Points**: Covering key topics
- **Conclusion**: Wrapping up and next steps

---

**Note:** In production, an LLM would generate full content here."""

    @classmethod
    def create(cls, agent_id: UUID | None = None, **kwargs: Any) -> "WriterAgent":
        """Factory method to create a writer agent with optional custom ID."""
        agent = cls(**kwargs)
        if agent_id:
            agent.id = agent_id
        return agent
