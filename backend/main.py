import os
import uuid
import logging
from typing import Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import boto3
from dotenv import load_dotenv

from system_prompt import get_system_prompt

_here = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(_here, ".env"))
load_dotenv(os.path.join(_here, ".env.example"), override=False)  # fallback

app = FastAPI(title="Unacademy Chatbot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session store: session_id -> {messages: [], goal: str|None}
sessions: dict = {}

BEDROCK_REGION = os.getenv("AWS_REGION", "us-east-1")
MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "us.anthropic.claude-sonnet-4-6")
MAX_HISTORY = 20
logger.info(f"${MODEL_ID}")
bedrock = boto3.client(
    "bedrock-runtime",
    region_name=BEDROCK_REGION,
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
)

# Rule-based quick reply mapping
QUICK_REPLY_RULES = {
    "price": ["View Pricing", "Compare Plans", "Apply Coupon", "Talk to Counselor"],
    "cost": ["View Pricing", "EMI Options", "Scholarship Test", "Talk to Counselor"],
    "expensive": ["EMI Options", "Scholarship Test", "View Shorter Plans", "Talk to Counselor"],
    "plus": ["View Pricing", "Compare Plans", "Try Free Demo", "Talk to Counselor"],
    "iconic": ["Compare Plans", "View Pricing", "Talk to Counselor"],
    "discount": ["Apply Coupon", "Scholarship Test", "View Offers", "Talk to Counselor"],
    "coupon": ["Apply Coupon", "View Current Offers", "Talk to Counselor"],
    "buy": ["View Pricing", "Talk to Counselor", "Apply Coupon"],
    "purchase": ["View Pricing", "Talk to Counselor", "Apply Coupon"],
    "emi": ["View EMI Options", "View Pricing", "Talk to Counselor"],
    "refund": ["Refund Policy", "Talk to Counselor", "Raise Ticket"],
    "payment": ["Retry Payment", "Talk to Counselor", "Raise Ticket"],
    "failed": ["Raise Ticket", "Talk to Counselor", "Retry Payment"],
    "otp": ["Resend OTP", "Try WhatsApp OTP", "Raise Ticket"],
    "login": ["Resend OTP", "Reset Password", "Raise Ticket"],
    "buffering": ["Check Internet", "Lower Quality", "Download Class", "Raise Ticket"],
    "crash": ["Update App", "Clear Cache", "Raise Ticket"],
    "app": ["Update App", "Clear Cache", "Raise Ticket"],
    "notification": ["Check Permissions", "App Settings", "Raise Ticket"],
    "exam": ["Exam Dates", "Syllabus PDF", "Free Mock Test"],
    "syllabus": ["Download Syllabus", "Free Mock Test", "View Pricing"],
    "date": ["Exam Dates", "Free Mock Test", "View Schedule"],
    "cutoff": ["Previous Cutoffs", "Free Mock Test", "View Pricing"],
    "neet": ["NEET Dates", "NEET Plus Plans", "Free NEET Mock"],
    "jee": ["JEE Dates", "JEE Plus Plans", "Free JEE Mock"],
    "upsc": ["UPSC Dates", "UPSC Plus Plans", "Free UPSC Mock"],
    "ssc": ["SSC Dates", "SSC Plus Plans", "Free SSC Mock"],
    "gate": ["GATE Dates", "GATE Plus Plans", "Free GATE Mock"],
    "class": ["Today's Classes", "Free Tests", "View Schedule"],
    "free": ["Today's Free Classes", "Free Mock Test", "Browse Notes"],
    "notes": ["My Library", "Download Notes", "Today's Classes"],
    "test": ["Free Mock Test", "View Schedule", "View Pricing"],
    "mock": ["Free Mock Test", "View All Mocks", "View Pricing"],
    "educator": ["Top Educators", "Free Demo Class", "View Pricing"],
    "teacher": ["Top Educators", "Free Demo Class", "View Pricing"],
    "ticket": ["Check Ticket Status", "Talk to Counselor"],
    "complaint": ["Raise Ticket", "Talk to Counselor"],
    "invoice": ["Resend Invoice", "Talk to Counselor"],
    "receipt": ["Resend Invoice", "Talk to Counselor"],
    "cancel": ["Refund Policy", "Talk to Counselor"],
    "counselor": ["Schedule Callback", "Talk to Counselor Now"],
    "callback": ["Schedule Callback", "Talk to Counselor Now"],
}

DEFAULT_QUICK_REPLIES = ["View Plans", "Free Mock Test", "Today's Classes", "Talk to Counselor"]


def get_quick_replies(user_message: str, bot_reply: str) -> list[str]:
    """Rule-based quick reply extraction from message context."""
    combined = (user_message + " " + bot_reply).lower()
    seen = set()
    replies = []
    for keyword, chips in QUICK_REPLY_RULES.items():
        if keyword in combined:
            for chip in chips:
                if chip not in seen:
                    seen.add(chip)
                    replies.append(chip)
            if len(replies) >= 4:
                break
    return replies[:4] if replies else DEFAULT_QUICK_REPLIES


def detect_goal(text: str) -> Optional[str]:
    """Detect exam goal from user message."""
    text_lower = text.lower()
    goals = {
        "neet": ["neet", "mbbs", "medical", "aiims", "bds"],
        "jee": ["jee", "iit", "nit", "engineering entrance"],
        "upsc": ["upsc", "ias", "ips", "civil services", "ifs"],
        "ssc": ["ssc", "cgl", "chsl", "staff selection"],
        "gate": ["gate", "m.tech", "mtech", "psu"],
        "clat": ["clat", "law entrance", "nlsiu"],
        "ca": ["ca ", "chartered accountant", "icai"],
    }
    for goal, keywords in goals.items():
        if any(kw in text_lower for kw in keywords):
            return goal
    return None


class ChatRequest(BaseModel):
    message: str
    session_id: str
    goal: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str
    quick_replies: list[str]
    session_id: str


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    session_id = req.session_id or str(uuid.uuid4())

    # Initialize session
    if session_id not in sessions:
        sessions[session_id] = {"messages": [], "goal": None}

    session = sessions[session_id]

    # Update goal if provided or detected
    if req.goal:
        session["goal"] = req.goal
    elif not session["goal"]:
        detected = detect_goal(req.message)
        if detected:
            session["goal"] = detected

    # Add user message to history
    session["messages"].append({"role": "user", "content": [{"text": req.message}]})

    # Cap history
    if len(session["messages"]) > MAX_HISTORY:
        session["messages"] = session["messages"][-MAX_HISTORY:]

    system_prompt = get_system_prompt(session["goal"])

    try:
        response = bedrock.converse(
            modelId=MODEL_ID,
            system=[{"text": system_prompt}],
            messages=session["messages"],
            inferenceConfig={
                "maxTokens": 512,
                "temperature": 0.3,
            },
        )
        reply_text = response["output"]["message"]["content"][0]["text"]
    except Exception as e:
        logger.error("Bedrock call failed: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Bedrock error: {str(e)}")

    # Add assistant reply to history
    session["messages"].append({"role": "assistant", "content": [{"text": reply_text}]})

    quick_replies = get_quick_replies(req.message, reply_text)

    return ChatResponse(
        reply=reply_text,
        quick_replies=quick_replies,
        session_id=session_id,
    )
