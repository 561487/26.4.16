"""Redis cache client for session storage and rate limiting."""

import logging
import json
from typing import Any, Optional
from datetime import timedelta

import redis.asyncio as redis


logger = logging.getLogger(__name__)


class CacheClient:
    """Async Redis client wrapper for caching."""

    def __init__(
        self,
        redis_url: str = "redis://localhost:6379/0",
        prefix: str = "agent:",
    ):
        self.prefix = prefix
        self.client = redis.from_url(redis_url, decode_responses=True)
        logger.info(f"Cache client initialized with prefix: {prefix}")

    async def get(self, key: str) -> Optional[Any]:
        """Get a value from cache."""
        full_key = f"{self.prefix}{key}"
        value = await self.client.get(full_key)
        if value is None:
            return None

        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value

    async def set(
        self,
        key: str,
        value: Any,
        expire: Optional[timedelta | int] = None,
    ) -> bool:
        """Set a value in cache."""
        full_key = f"{self.prefix}{key}"

        # Convert value to JSON if it's not a string
        if not isinstance(value, str):
            value = json.dumps(value, default=str)

        kwargs = {}
        if expire is not None:
            if isinstance(expire, timedelta):
                kwargs["ex"] = int(expire.total_seconds())
            else:
                kwargs["ex"] = expire

        return await self.client.set(full_key, value, **kwargs)

    async def delete(self, key: str) -> int:
        """Delete a key from cache."""
        full_key = f"{self.prefix}{key}"
        return await self.client.delete(full_key)

    async def exists(self, key: str) -> bool:
        """Check if a key exists."""
        full_key = f"{self.prefix}{key}"
        return await self.client.exists(full_key) > 0

    async def incr(self, key: str) -> int:
        """Increment a counter."""
        full_key = f"{self.prefix}{key}"
        return await self.client.incr(full_key)

    async def expire(
        self,
        key: str,
        time: timedelta | int,
    ) -> bool:
        """Set expiration on a key."""
        full_key = f"{self.prefix}{key}"
        if isinstance(time, timedelta):
            time = int(time.total_seconds())
        return await self.client.expire(full_key, time)

    async def keys(self, pattern: str = "*") -> list[str]:
        """Get all keys matching pattern."""
        full_pattern = f"{self.prefix}{pattern}"
        keys = await self.client.keys(full_pattern)
        # Remove prefix from returned keys
        return [key[len(self.prefix):] for key in keys]

    async def clear(self) -> None:
        """Clear all keys with our prefix."""
        keys = await self.keys("*")
        if keys:
            full_keys = [f"{self.prefix}{key}" for key in keys]
            await self.client.delete(*full_keys)
            logger.info(f"Cleared {len(keys)} cache entries")

    async def close(self):
        """Close the Redis connection."""
        await self.client.close()
        logger.info("Cache client closed")

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()


# Global cache client instance
_cache_client: Optional[CacheClient] = None


def init_cache_client(
    redis_url: str = "redis://localhost:6379/0",
    prefix: str = "agent:",
) -> CacheClient:
    """Initialize the global cache client."""
    global _cache_client
    _cache_client = CacheClient(redis_url=redis_url, prefix=prefix)
    return _cache_client


def get_cache_client() -> CacheClient:
    """Get the global cache client."""
    if _cache_client is None:
        raise RuntimeError("Cache client not initialized. Call init_cache_client first.")
    return _cache_client
