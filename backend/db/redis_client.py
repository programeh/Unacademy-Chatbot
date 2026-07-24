"""
Redis async connection pool — shared across the FastAPI process.

Responsibilities:
  - Session cache   (key: session:{id}  TTL: 1800s)
  - Prompt cache    (key: prompt:{goal} TTL: no expiry, invalidated on deploy)
  - Config cache    (key: cfg:*         TTL: 3600s)
  - Rate limiter    (key: rl:{id}       TTL: sliding 60s window)
"""

import os
from typing import Optional
import redis.asyncio as aioredis

_redis: Optional[aioredis.Redis] = None


async def get_redis() -> aioredis.Redis:
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(
            os.environ["REDIS_URL"],
            encoding="utf-8",
            decode_responses=True,
            max_connections=50,
        )
    return _redis


async def close_redis() -> None:
    global _redis
    if _redis:
        await _redis.aclose()
        _redis = None
