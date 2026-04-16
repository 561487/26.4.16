"""HTTP client utilities."""

import httpx
from core.config import settings


async def get_http_client() -> httpx.AsyncClient:
    """Get a configured HTTP client."""
    headers = {"User-Agent": settings.app_name}
    if settings.llm_api_key:
        headers["Authorization"] = f"Bearer {settings.llm_api_key}"

    return httpx.AsyncClient(
        base_url=settings.llm_base_url,
        headers=headers,
        timeout=30.0,
    )
