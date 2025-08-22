from typing import Optional
from redis.asyncio import Redis

_redis: Optional[Redis] = None

async def init_redis(url: str) -> None:
    global _redis
    _redis = Redis.from_url(url, decode_responses=True)

async def get_redis() -> Redis:
    assert _redis is not None, "Redis is not initialized"
    return _redis

async def close_redis() -> None:
    global _redis
    if _redis is not None:
        await _redis.aclose()
        _redis = None
