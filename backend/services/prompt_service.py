"""
Versioned prompt loading.

Active prompt is cached in Redis indefinitely until explicitly invalidated
(via deploy_prompt.py which calls invalidate_prompt_cache).

Cache keys:
  prompt:base          → base system prompt (goal=NULL row)
  prompt:goal:{goal}   → goal-specific context suffix (if row exists)
"""

import logging
from typing import Optional

from db.postgres import get_pool
from db.redis_client import get_redis

logger = logging.getLogger(__name__)

_BASE_KEY = "prompt:base"
_GOAL_KEY = "prompt:goal:{goal}"


async def get_active_prompt(goal: Optional[str] = None) -> str:
    """
    Return the full system prompt for a given goal.
    = base prompt + optional goal-specific context suffix.
    """
    base = await _load(None)

    if goal:
        goal_row = await _load(goal)
        if goal_row:
            return base + goal_row
        # Fallback: inline goal context (same as old behavior)
        return (
            base
            + f"\n\n## CURRENT USER CONTEXT\n"
            f"User's exam goal: **{goal.upper()}**. "
            f"All responses must be tailored to {goal.upper()} specifically. "
            f"Do not ask for their goal again.\n"
        )
    return base


async def _load(goal: Optional[str]) -> str:
    redis = await get_redis()
    cache_key = _BASE_KEY if goal is None else _GOAL_KEY.format(goal=goal)

    cached = await redis.get(cache_key)
    if cached:
        return cached

    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            SELECT content FROM prompt_versions
            WHERE is_active = TRUE
              AND (goal = $1 OR ($1 IS NULL AND goal IS NULL))
            """,
            goal,
        )

    if row is None:
        logger.warning("No active prompt found for goal=%s", goal)
        return ""

    content = row["content"]
    await redis.set(cache_key, content)   # no TTL — invalidated explicitly
    return content


async def invalidate_prompt_cache(goal: Optional[str] = None) -> None:
    """Call this after deploying a new prompt version."""
    redis = await get_redis()
    if goal is None:
        await redis.delete(_BASE_KEY)
    else:
        await redis.delete(_GOAL_KEY.format(goal=goal))
    logger.info("Prompt cache invalidated for goal=%s", goal)


async def list_versions(goal: Optional[str] = None) -> list[dict]:
    """Return all versions for a given goal slot (for CLI inspection)."""
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT id, goal, version, is_active, notes, created_by, created_at
            FROM prompt_versions
            WHERE (goal = $1 OR ($1 IS NULL AND goal IS NULL))
            ORDER BY version DESC
            """,
            goal,
        )
    return [dict(r) for r in rows]
