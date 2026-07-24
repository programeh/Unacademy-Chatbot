"""
Config service — goal detection, quick replies, goal-switch logic.

All data lives in Postgres; cached in Redis with a 1-hour TTL.
Call warm_cache() at app startup to pre-populate.
"""

import json
import logging
from typing import Optional

from db.postgres import get_pool
from db.redis_client import get_redis

logger = logging.getLogger(__name__)

_CFG_TTL = 3600   # 1 hour


# ── Goal detection ────────────────────────────────────────────

async def detect_goal(text: str) -> Optional[str]:
    keywords = await _get_goal_keywords()
    text_lower = text.lower()
    for goal, kws in keywords.items():
        if any(kw in text_lower for kw in kws):
            return goal
    return None


async def detect_goal_switch(text: str) -> Optional[str]:
    phrases = await _get_switch_phrases()
    text_lower = text.lower()
    if any(p in text_lower for p in phrases):
        return await detect_goal(text)
    return None


async def get_goal_confirmation(goal: str) -> str:
    confirmations = await _get_confirmations()
    return confirmations.get(
        goal,
        f"Done! Your goal is now **{goal.upper()}**. What would you like to know?",
    )


# ── Quick replies ─────────────────────────────────────────────

async def get_quick_replies(user_message: str, bot_reply: str) -> list[str]:
    rules = await _get_quick_reply_rules()
    combined = (user_message + " " + bot_reply).lower()
    seen: set[str] = set()
    replies: list[str] = []
    for keyword, chips in rules.items():
        if keyword in combined:
            for chip in chips:
                if chip not in seen:
                    seen.add(chip)
                    replies.append(chip)
            if len(replies) >= 4:
                break
    if replies:
        return replies[:4]
    return await _get_default_quick_replies()


# ── Internal loaders (Redis-cached) ──────────────────────────

async def _get_goal_keywords() -> dict[str, list[str]]:
    redis = await get_redis()
    cached = await redis.get("cfg:goal_keywords")
    if cached:
        return json.loads(cached)

    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch("SELECT goal, keyword FROM goal_keywords")

    result: dict[str, list[str]] = {}
    for r in rows:
        result.setdefault(r["goal"], []).append(r["keyword"])

    await redis.setex("cfg:goal_keywords", _CFG_TTL, json.dumps(result))
    return result


async def _get_switch_phrases() -> list[str]:
    redis = await get_redis()
    cached = await redis.get("cfg:switch_phrases")
    if cached:
        return json.loads(cached)

    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch("SELECT phrase FROM goal_switch_phrases")

    phrases = [r["phrase"] for r in rows]
    await redis.setex("cfg:switch_phrases", _CFG_TTL, json.dumps(phrases))
    return phrases


async def _get_confirmations() -> dict[str, str]:
    redis = await get_redis()
    cached = await redis.get("cfg:confirmations")
    if cached:
        return json.loads(cached)

    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch("SELECT goal, message FROM goal_confirmations")

    data = {r["goal"]: r["message"] for r in rows}
    await redis.setex("cfg:confirmations", _CFG_TTL, json.dumps(data))
    return data


async def _get_quick_reply_rules() -> dict[str, list[str]]:
    redis = await get_redis()
    cached = await redis.get("cfg:quick_reply_rules")
    if cached:
        return json.loads(cached)

    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch("SELECT keyword, chips FROM quick_reply_rules")

    data = {r["keyword"]: list(r["chips"]) for r in rows}
    await redis.setex("cfg:quick_reply_rules", _CFG_TTL, json.dumps(data))
    return data


async def _get_default_quick_replies() -> list[str]:
    redis = await get_redis()
    cached = await redis.get("cfg:default_qr")
    if cached:
        return json.loads(cached)

    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT value FROM config WHERE key = 'default_quick_replies'"
        )

    data = json.loads(row["value"]) if row else ["View Plans", "Free Mock Test", "Today's Classes", "Talk to Counselor"]
    await redis.setex("cfg:default_qr", _CFG_TTL, json.dumps(data))
    return data


async def warm_cache() -> None:
    """Pre-populate all config caches at startup."""
    await _get_goal_keywords()
    await _get_switch_phrases()
    await _get_confirmations()
    await _get_quick_reply_rules()
    await _get_default_quick_replies()
    logger.info("Config cache warmed")
