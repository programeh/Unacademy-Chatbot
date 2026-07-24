"""
Session management — Redis only.

Sessions are ephemeral: a dead Redis means users start fresh, which is
acceptable for a chat widget. No Postgres involved here.

Key:  session:{session_id}  →  JSON {goal, messages}
TTL:  30 minutes of inactivity (reset on every write)

Storage estimate at 50k DAU:
  50k sessions × 20 msgs × ~300 bytes ≈ 300 MB  →  fine for Redis
"""

import json
import logging
from typing import Optional

from db.redis_client import get_redis

logger = logging.getLogger(__name__)

SESSION_TTL = 1800    # 30 minutes
MAX_HISTORY = 20
_PFX = "session:"


def _key(session_id: str) -> str:
    return f"{_PFX}{session_id}"


async def get_session(session_id: str) -> dict:
    """Return {goal, messages}.  Creates an empty session if not found."""
    redis = await get_redis()
    raw = await redis.get(_key(session_id))
    if raw:
        return json.loads(raw)
    return {"goal": None, "messages": []}


async def save_session(session_id: str, data: dict) -> None:
    """Persist session to Redis, trimming history to MAX_HISTORY."""
    if len(data["messages"]) > MAX_HISTORY:
        data["messages"] = data["messages"][-MAX_HISTORY:]
    redis = await get_redis()
    await redis.setex(_key(session_id), SESSION_TTL, json.dumps(data))
