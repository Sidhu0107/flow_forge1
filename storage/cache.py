"""FlowForge Cache (Redis) (Section 9)."""

import logging
from typing import Optional

import aioredis

from config import settings

logger = logging.getLogger(__name__)


class AsyncRedisCache:
    """Async Redis client."""

    def __init__(self):
        self.client: Optional[aioredis.Redis] = None

    async def connect(self):
        """Connect to Redis."""
        if not settings.redis_url:
            logger.warning("REDIS_URL not set, skipping Redis")
            return

        self.client = await aioredis.create_redis_pool(settings.redis_url)
        logger.info("Connected to Redis")

    async def close(self):
        """Close Redis."""
        if self.client:
            self.client.close()

    async def get(self, key: str) -> Optional[str]:
        """Get value."""
        if not self.client:
            return None
        return await self.client.get(key)

    async def set(self, key: str, value: str, ttl: int = 3600):
        """Set value."""
        if not self.client:
            return
        await self.client.set(key, value, expire=ttl)

    async def delete(self, key: str):
        """Delete key."""
        if not self.client:
            return
        await self.client.delete(key)

    async def publish(self, channel: str, message: str):
        """Publish message."""
        if not self.client:
            return
        await self.client.publish(channel, message)


# Singleton
cache = AsyncRedisCache()


__all__ = ["AsyncRedisCache", "cache"]