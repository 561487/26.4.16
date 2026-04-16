"""Web search tool with Tavily API integration."""

import logging
import os
from typing import Any, Optional

from tools.base import BaseTool


logger = logging.getLogger(__name__)


class SearchTool(BaseTool):
    """Tool for searching the web using Tavily API.

    Tavily is a developer-friendly search API with free tier:
    https://tavily.com/

    To use, set TAVILY_API_KEY in environment or .env file.
    """

    def __init__(self, api_key: Optional[str] = None):
        super().__init__(
            name="search_web",
            description="Search the web for relevant information about a topic",
        )
        self.api_key = api_key or os.getenv("TAVILY_API_KEY")
        self.base_url = "https://api.tavily.com/search"

        if not self.api_key:
            logger.warning(
                "TAVILY_API_KEY not set. Search will return mock results. "
                "Get a free API key at https://tavily.com/"
            )

    async def execute(
        self,
        query: str,
        max_results: int = 5,
        search_depth: str = "basic",  # or "advanced"
        include_images: bool = False,
    ) -> list[dict[str, Any]]:
        """
        Execute a web search using Tavily API.

        Args:
            query: The search query string
            max_results: Maximum number of results to return (default: 5, max: 10)
            search_depth: "basic" for speed, "advanced" for thoroughness
            include_images: Whether to include images in results

        Returns:
            List of search results with title, snippet, url, score, and raw content
        """
        if not self.api_key:
            logger.info("No TAVILY_API_KEY, using mock search results")
            return self._mock_search_results(query, max_results)

        logger.info(f"Searching Tavily for: {query[:50]}...")

        import httpx

        try:
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(
                    self.base_url,
                    json={
                        "api_key": self.api_key,
                        "query": query,
                        "max_results": min(max_results, 10),
                        "search_depth": search_depth,
                        "include_answer": False,
                        "include_images": include_images,
                    },
                )

                response.raise_for_status()
                data = response.json()

                # Extract results
                results = []
                for result in data.get("results", []):
                    results.append({
                        "title": result.get("title", ""),
                        "snippet": result.get("content", ""),
                        "url": result.get("url", ""),
                        "score": result.get("score", 0.0),
                        "raw_content": result.get("raw_content", ""),
                    })

                logger.info(f"Found {len(results)} results for query: {query[:50]}")
                return results

        except Exception as e:
            logger.error(f"Tavily search failed: {e}. Using mock results.")
            return self._mock_search_results(query, max_results)

    def _mock_search_results(self, query: str, count: int) -> list[dict[str, Any]]:
        """Generate mock search results for demonstration."""
        results = []
        keywords = query.split()[:3]

        mock_data = [
            {
                "title": f"What is {' '.join(keywords)}? - Complete Guide",
                "snippet": f"Comprehensive guide to understanding {' '.join(keywords)}. Learn the fundamentals, best practices, and common use cases.",
                "url": f"https://example.com/guide/{query.replace(' ', '-')}",
                "score": 0.95,
            },
            {
                "title": f"{' '.join(keywords)} Tutorial for Beginners",
                "snippet": f"Step-by-step tutorial covering all the basics of {' '.join(keywords)}. Perfect for those just starting out.",
                "url": f"https://example.com/tutorial/{query.replace(' ', '-')}",
                "score": 0.89,
            },
            {
                "title": f"Advanced {' '.join(keywords)} Techniques",
                "snippet": f"Dive deep into advanced concepts and optimization strategies for {' '.join(keywords)}. Boost your skills with expert tips.",
                "url": f"https://example.com/advanced/{query.replace(' ', '-')}",
                "score": 0.82,
            },
            {
                "title": f"{' '.join([word.capitalize() for word in keywords])} Best Practices",
                "snippet": f"Learn industry-standard best practices and patterns for working with {' '.join(keywords)}. Avoid common pitfalls and write better code.",
                "url": f"https://example.com/best-practices/{query.replace(' ', '-')}",
                "score": 0.78,
            },
            {
                "title": f"{' '.join(keywords)} vs Alternatives - Comparison",
                "snippet": f"Compare {' '.join(keywords)} with other approaches. Understand the trade-offs, advantages, and when to use each solution.",
                "url": f"https://example.com/comparison/{query.replace(' ', '-')}",
                "score": 0.75,
            },
        ]

        return mock_data[:count]
