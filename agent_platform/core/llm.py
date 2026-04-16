"""LLM client integration with Anthropic Claude."""

import logging
from typing import Optional

import httpx
from anthropic import AsyncAnthropic


logger = logging.getLogger(__name__)


class LLMClient:
    """Anthropic Claude LLM client wrapper."""

    def __init__(
        self,
        api_key: str,
        base_url: Optional[str] = None,
        model: str = "claude-3-5-sonnet-20241022",
        timeout: int = 30,
    ):
        self.model = model
        self.timeout = timeout

        self.client = AsyncAnthropic(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
        )

        logger.info(f"LLM client initialized with model: {model}")

    async def generate(
        self,
        system_prompt: str,
        messages: list[dict],
        max_tokens: int = 4096,
        temperature: float = 0.7,
    ) -> str:
        """
        Generate a response from Claude.

        Args:
            system_prompt: System message defining the agent's role
            messages: List of messages in the format:
                {"role": "user"|"assistant", "content": "..."}
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature (0.0 to 1.0)

        Returns:
            Generated response text
        """
        logger.debug(f"Generating response with {len(messages)} messages")

        try:
            response = await self.client.messages.create(
                model=self.model,
                system=system_prompt,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
            )

            content = response.content[0].text if response.content else ""
            logger.info(f"Generated response ({len(content)} chars)")
            return content

        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            raise

    async def close(self):
        """Close the LLM client."""
        await self.client.close()
        logger.info("LLM client closed")

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()


# Global LLM client instance
_llm_client: Optional[LLMClient] = None


def init_llm_client(
    api_key: str,
    base_url: Optional[str] = None,
    model: str = "claude-3-5-sonnet-20241022",
) -> LLMClient:
    """Initialize the global LLM client."""
    global _llm_client
    _llm_client = LLMClient(api_key=api_key, base_url=base_url, model=model)
    return _llm_client


def get_llm_client() -> LLMClient:
    """Get the global LLM client."""
    if _llm_client is None:
        raise RuntimeError("LLM client not initialized. Call init_llm_client first.")
    return _llm_client
