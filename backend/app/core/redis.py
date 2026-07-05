from collections.abc import AsyncGenerator
from typing import Any

import redis.asyncio as aioredis

from app.core.config import settings

_redis_client: aioredis.Redis | None = None


async def get_redis() -> aioredis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = aioredis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
        )
    return _redis_client


async def close_redis() -> None:
    global _redis_client
    if _redis_client is not None:
        await _redis_client.aclose()
        _redis_client = None


async def redis_dependency() -> AsyncGenerator[aioredis.Redis, None]:
    yield await get_redis()


class RedisService:
    def __init__(self, client: aioredis.Redis) -> None:
        self._client = client

    async def get(self, key: str) -> str | None:
        value: str | None = await self._client.get(key)
        return value

    async def set(
        self,
        key: str,
        value: str,
        expire_seconds: int | None = None,
    ) -> None:
        await self._client.set(key, value, ex=expire_seconds)

    async def delete(self, key: str) -> None:
        await self._client.delete(key)

    async def exists(self, key: str) -> bool:
        result: int = await self._client.exists(key)
        return result > 0

    async def incr_with_ttl(self, key: str, ttl_seconds: int) -> int:
        count: int = await self._client.incr(key)
        if count == 1:
            await self._client.expire(key, ttl_seconds)
        return count

    async def cache_get(self, key: str) -> Any | None:
        import json

        raw = await self.get(key)
        if raw is None:
            return None
        return json.loads(raw)

    async def cache_set(
        self,
        key: str,
        value: Any,
        expire_seconds: int = 300,
    ) -> None:
        import json

        await self.set(key, json.dumps(value), expire_seconds)
