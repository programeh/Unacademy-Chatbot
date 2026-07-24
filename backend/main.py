import asyncio
import logging
import os
import uuid
from contextlib import asynccontextmanager
from typing import Optional

import boto3
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from db.postgres import close_pool, get_pool
from db.redis_client import close_redis, get_redis
from services.config_service import (
    detect_goal,
    detect_goal_switch,
    get_goal_confirmation,
    get_quick_replies,
    warm_cache,
)
from services.prompt_service import get_active_prompt
from services.session_service import get_session, save_session

_here = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(_here, ".env"))
load_dotenv(os.path.join(_here, ".env.example"), override=False)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BEDROCK_REGION = os.getenv("AWS_REGION", "us-east-1")
MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "us.anthropic.claude-sonnet-4-6")
MAX_HISTORY = 20
RATE_LIMIT_RPM = int(os.getenv("RATE_LIMIT_RPM", "60"))  # requests per minute per session

logger.info("Model: %s", MODEL_ID)

# boto3 is synchronous; we run it in a thread pool so it doesn't block the event loop.
_bedrock = boto3.client(
    "bedrock-runtime",
    region_name=BEDROCK_REGION,
    aws_access_key_id=os.getenv("BEDROCK_AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("BEDROCK_AWS_SECRET_ACCESS_KEY"),
)


def _call_bedrock(model_id: str, system_prompt: str, messages: list) -> str:
    response = _bedrock.converse(
        modelId=model_id,
        system=[{"text": system_prompt}],
        messages=messages,
        inferenceConfig={"maxTokens": 512, "temperature": 0.3},
    )
    return response["output"]["message"]["content"][0]["text"]


VALID_GOALS = {"neet", "jee", "upsc", "ssc", "gate", "clat", "ca"}


# ── Rate limiter ──────────────────────────────────────────────

async def check_rate_limit(session_id: str) -> bool:
    """Sliding-window rate limit: RATE_LIMIT_RPM requests per 60 s per session."""
    redis = await get_redis()
    key = f"rl:{session_id}"
    pipe = redis.pipeline()
    pipe.incr(key)
    pipe.expire(key, 60)
    results = await pipe.execute()
    count = results[0]
    return count <= RATE_LIMIT_RPM


# ── Lifespan ──────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(_: FastAPI):
    # Startup
    await get_pool()           # open PG pool
    await get_redis()          # open Redis pool
    await warm_cache()         # pre-load config into Redis
    yield
    # Shutdown
    await close_pool()
    await close_redis()


app = FastAPI(title="Unacademy Chatbot API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request / Response models ─────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    session_id: str
    goal: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str
    quick_replies: list[str]
    session_id: str
    goal: Optional[str] = None


class GoalUpdateRequest(BaseModel):
    session_id: str
    goal: str


# ── Routes ────────────────────────────────────────────────────

@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    session_id = req.session_id or str(uuid.uuid4())

    # Rate limit
    if not await check_rate_limit(session_id):
        raise HTTPException(status_code=429, detail="Too many requests. Please slow down.")

    session = await get_session(session_id)

    # 1. Explicit goal from client (dropdown / URL param) — highest priority
    if req.goal and req.goal in VALID_GOALS:
        session["goal"] = req.goal

    # 2. Natural-language goal switch — skip Bedrock, return scripted reply
    if not req.goal:
        switch_goal = await detect_goal_switch(req.message)
        if switch_goal and switch_goal != session["goal"]:
            session["goal"] = switch_goal
            reply_text = await get_goal_confirmation(switch_goal)
            session["messages"].append({"role": "user", "content": [{"text": req.message}]})
            session["messages"].append({"role": "assistant", "content": [{"text": reply_text}]})
            await save_session(session_id, session)
            return ChatResponse(
                reply=reply_text,
                quick_replies=await get_quick_replies(req.message, reply_text),
                session_id=session_id,
                goal=switch_goal,
            )

    # 3. First-time keyword goal detection
    if not session["goal"]:
        detected = await detect_goal(req.message)
        if detected:
            session["goal"] = detected

    # Append user message
    session["messages"].append({"role": "user", "content": [{"text": req.message}]})
    if len(session["messages"]) > MAX_HISTORY:
        session["messages"] = session["messages"][-MAX_HISTORY:]

    system_prompt = await get_active_prompt(session["goal"])

    try:
        loop = asyncio.get_event_loop()
        reply_text = await loop.run_in_executor(
            None, _call_bedrock, MODEL_ID, system_prompt, session["messages"]
        )
    except Exception as e:
        logger.error("Bedrock call failed: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Bedrock error: {str(e)}")

    session["messages"].append({"role": "assistant", "content": [{"text": reply_text}]})
    await save_session(session_id, session)

    return ChatResponse(
        reply=reply_text,
        quick_replies=await get_quick_replies(req.message, reply_text),
        session_id=session_id,
        goal=session["goal"],
    )


@app.patch("/api/session/goal")
async def update_session_goal(req: GoalUpdateRequest):
    goal = req.goal.lower()
    if goal not in VALID_GOALS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid goal '{goal}'. Valid: {', '.join(sorted(VALID_GOALS))}",
        )
    session = await get_session(req.session_id)
    session["goal"] = goal
    await save_session(req.session_id, session)
    confirmation = await get_goal_confirmation(goal)
    return {"session_id": req.session_id, "goal": goal, "message": confirmation}
