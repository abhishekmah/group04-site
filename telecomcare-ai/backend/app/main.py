
import logging

from datetime import datetime, timezone
from uuid import uuid4
from typing import Literal

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .agent import run_telecom_agent
from .config import settings
from .store import (
    init_store,
    customer,
    add_ticket,
    tickets,
    save_chat
)

# -----------------------------------------
# LOGGING
# -----------------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# -----------------------------------------
# FASTAPI APPLICATION
# -----------------------------------------

app = FastAPI(
    title="TelecomCare AI API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        x.strip()
        for x in settings.cors_origins.split(",")
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# -----------------------------------------
# STARTUP
# -----------------------------------------

@app.on_event("startup")
def startup():
    init_store()
    logger.info("TelecomCare AI backend started")


# -----------------------------------------
# HELPER FUNCTIONS
# -----------------------------------------

def cid(header):
    return header or "CUST-1001"


def network():
    return {
        "checked_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "overall": "Operational",
        "services": [
            {
                "name": "Mobile 4G/5G",
                "status": "Operational",
                "area": "Demo Region"
            },
            {
                "name": "Fiber Broadband",
                "status": "Degraded",
                "area": "Sector 12 (simulated)"
            },
            {
                "name": "Voice",
                "status": "Operational",
                "area": "Demo Region"
            }
        ],
        "notice": (
            "Simulated network feed; "
            "not a real carrier outage check."
        )
    }


def plans():
    return [
        {
            "name": "Starter 399",
            "price": 399,
            "data": "75 GB",
            "voice": "Unlimited"
        },
        {
            "name": "Unlimited Plus",
            "price": 799,
            "data": "200 GB",
            "voice": "Unlimited"
        },
        {
            "name": "Family Max",
            "price": 1199,
            "data": "400 GB shared",
            "voice": "Unlimited"
        }
    ]


# -----------------------------------------
# REQUEST MODELS
# -----------------------------------------

class Chat(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    language: Literal["en", "hi"] = "en"
    customer_id: str = "CUST-1001"


class Ticket(BaseModel):
    category: str = "General"
    description: str = Field(min_length=5, max_length=2000)
    priority: Literal["low", "medium", "high"] = "medium"
    customer_id: str = "CUST-1001"


class Escalate(BaseModel):
    reason: str = Field(min_length=3, max_length=1000)
    customer_id: str = "CUST-1001"


# -----------------------------------------
# HEALTH
# -----------------------------------------

@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "service": "TelecomCare AI",
        "mode": "firebase-or-demo",
        "ai_provider": "Gemini"
    }


# -----------------------------------------
# DASHBOARD
# -----------------------------------------

@app.get("/api/dashboard")
def dashboard(
    x_demo_customer: str | None = Header(default=None)
):
    return {
        "customer": customer(cid(x_demo_customer)),
        "network": network(),
        "plans": plans()
    }


# -----------------------------------------
# NETWORK
# -----------------------------------------

@app.get("/api/network/status")
def network_status():
    return network()


@app.post("/api/network/diagnose")
def diagnose(payload: dict):

    q = str(payload.get("issue", "")).lower()

    if any(
        x in q
        for x in ("wifi", "fiber", "broadband")
    ):
        return {
            "diagnosis": "Possible broadband/router connectivity issue",
            "checks": [
                "Restart router for 30 seconds",
                "Check LOS/PON/Internet indicator",
                "Test another device",
                "Do not open electrical equipment"
            ],
            "simulated": True
        }

    return {
        "diagnosis": "Possible mobile device or coverage issue",
        "checks": [
            "Toggle Airplane Mode for 10 seconds",
            "Restart device",
            "Set network selection to Automatic",
            "Check whether nearby users are affected"
        ],
        "simulated": True
    }


# -----------------------------------------
# BILLING
# -----------------------------------------

@app.get("/api/billing")
def billing(
    x_demo_customer: str | None = Header(default=None)
):

    c = customer(cid(x_demo_customer))

    return {
        "amount": c["bill_amount"],
        "currency": "INR",
        "due_date": c["bill_due_date"],
        "monthly_rent": c["monthly_rent"],
        "status": "Unpaid (sample)",
        "line_items": [
            {
                "description": "Monthly plan rental",
                "amount": c["monthly_rent"]
            },
            {
                "description": "Taxes and adjustments (sample)",
                "amount": round(
                    c["bill_amount"] - c["monthly_rent"],
                    2
                )
            }
        ],
        "notice": "Synthetic sample billing data; no payment is collected."
    }


# -----------------------------------------
# DATA USAGE
# -----------------------------------------

@app.get("/api/usage")
def usage(
    x_demo_customer: str | None = Header(default=None)
):

    c = customer(cid(x_demo_customer))

    return {
        "used_gb": c["data_used_gb"],
        "limit_gb": c["data_limit_gb"],
        "remaining_gb": max(
            0,
            c["data_limit_gb"] - c["data_used_gb"]
        ),
        "simulated": True
    }


# -----------------------------------------
# PLANS
# -----------------------------------------

@app.get("/api/plans")
def get_plans():

    return {
        "plans": plans(),
        "notice": "Fictional sample plans."
    }


# -----------------------------------------
# AI CHAT - GEMINI
# -----------------------------------------

@app.post("/api/chat")
async def chat(req: Chat):

    try:

        logger.info(
            "Gemini chat request received for customer: %s",
            req.customer_id
        )

        reply_text = await run_telecom_agent(
            req.message,
            req.customer_id
        )

        if not isinstance(reply_text, str):
            reply_text = str(reply_text)

        if not reply_text.strip():
            raise RuntimeError("Gemini returned an empty reply.")

        save_chat({
            "customer_id": req.customer_id,
            "message": req.message,
            "reply": reply_text,
            "source": "gemini_agent",
            "created_at": datetime.now(
                timezone.utc
            ).isoformat()
        })

        return {
            "reply": reply_text,
            "source": "gemini_agent",
            "language": req.language
        }

    except Exception:

        logger.exception("Gemini chat endpoint failed")

        raise HTTPException(
            status_code=500,
            detail="Chat service failed. Check backend terminal logs."
        )


# -----------------------------------------
# CREATE TICKET
# -----------------------------------------

@app.post("/api/tickets")
def create_ticket(req: Ticket):

    customer(req.customer_id)

    ticket = {
        "ticket_id": "TC-" + uuid4().hex[:8].upper(),
        "customer_id": req.customer_id,
        "category": req.category,
        "description": req.description,
        "priority": req.priority,
        "status": "Open",
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "assigned_to": "Support Queue"
    }

    return add_ticket(ticket)


# -----------------------------------------
# GET TICKETS
# -----------------------------------------

@app.get("/api/tickets")
def get_tickets(
    x_demo_customer: str | None = Header(default=None)
):

    return {
        "tickets": tickets(cid(x_demo_customer))
    }


# -----------------------------------------
# HUMAN ESCALATION
# -----------------------------------------

@app.post("/api/escalate")
def escalate(req: Escalate):

    ticket = {
        "ticket_id": "TC-" + uuid4().hex[:8].upper(),
        "customer_id": req.customer_id,
        "category": "Human agent escalation",
        "description": req.reason,
        "priority": "high",
        "status": "Queued for human agent",
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "assigned_to": "Human Support Queue"
    }

    return add_ticket(ticket)
