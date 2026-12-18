
import os
import json
import asyncio
import logging

from datetime import datetime, timezone
from uuid import uuid4

from dotenv import load_dotenv
from pathlib import Path
from google import genai
from google.genai import types

from .store import customer, add_ticket, tickets

ENV_PATH = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(dotenv_path=ENV_PATH)

# -----------------------------------------
# GEMINI CONFIGURATION
# -----------------------------------------

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

if not GEMINI_API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is missing from backend/.env"
    )

client = genai.Client(api_key=GEMINI_API_KEY)


# -----------------------------------------
# TELECOMCARE SYSTEM PROMPT
# -----------------------------------------

SYSTEM_PROMPT = """
You are TelecomCare AI, an intelligent telecom customer support agent.

LANGUAGE:
- Support English, Hindi and Hinglish.
- Respond in the same language as the customer.
- Use simple, polite and professional language.

YOUR RESPONSIBILITIES:
1. Broadband and Wi-Fi troubleshooting.
2. Mobile network troubleshooting.
3. Customer billing enquiries.
4. Data usage enquiries.
5. Complaint registration.
6. Complaint tracking.
7. Network status enquiries.
8. Human support escalation.

IMPORTANT RULES:
- Use backend tools for customer account information.
- Never invent customer bills or data usage.
- Never invent complaint IDs or complaint statuses.
- Never claim a complaint is registered unless the tool confirms success.
- Network status is simulated demo data.
- Never claim to check a real telecom network.
- Never request passwords, OTPs or PINs.
- Ask one relevant question at a time.
- Escalate unresolved issues when requested.

CUSTOMER EXPERIENCE:
- Greet customers politely.
- Understand their problem.
- Give step-by-step solutions.
- Explain results in simple language.
- Keep responses clear and helpful.
"""


# -----------------------------------------
# CREATE CUSTOMER SUPPORT TOOLS
# -----------------------------------------

def create_telecom_tools(customer_id: str):

    def get_customer_account() -> str:
        """Retrieve current customer billing and data usage."""

        try:
            c = customer(customer_id)

            return json.dumps({
                "success": True,
                "monthly_rent": c["monthly_rent"],
                "bill_amount": c["bill_amount"],
                "bill_due_date": c["bill_due_date"],
                "data_used_gb": c["data_used_gb"],
                "data_limit_gb": c["data_limit_gb"],
                "remaining_data_gb": max(
                    0,
                    c["data_limit_gb"] - c["data_used_gb"]
                )
            }, default=str)

        except Exception:
            logging.exception("Customer account tool failed")

            return json.dumps({
                "success": False,
                "message": "Customer account information unavailable."
            })

    def register_complaint(issue: str) -> str:
        """Register a support complaint for the customer."""

        try:
            customer(customer_id)

            ticket = {
                "ticket_id": "TC-" + uuid4().hex[:8].upper(),
                "customer_id": customer_id,
                "category": "AI Agent Support",
                "description": issue,
                "priority": "medium",
                "status": "Open",
                "created_at": datetime.now(
                    timezone.utc
                ).isoformat(),
                "assigned_to": "Support Queue"
            }

            result = add_ticket(ticket)

            return json.dumps({
                "success": True,
                "ticket": result
            }, default=str)

        except Exception:
            logging.exception("Complaint registration failed")

            return json.dumps({
                "success": False,
                "message": "Complaint registration failed."
            })

    def track_customer_complaints() -> str:
        """Retrieve customer support tickets."""

        try:
            result = tickets(customer_id)

            return json.dumps({
                "success": True,
                "tickets": result
            }, default=str)

        except Exception:
            logging.exception("Complaint tracking failed")

            return json.dumps({
                "success": False,
                "message": "Unable to retrieve complaint records."
            })

    def check_network_status(area: str) -> str:
        """Check simulated network status."""

        return json.dumps({
            "success": True,
            "area": area,
            "status": "Operational",
            "source": "SIMULATED_DEMO_DATA",
            "notice": (
                "This is simulated information, "
                "not a real carrier network check."
            )
        })

    def escalate_to_human(reason: str) -> str:
        """Create a high-priority human support ticket."""

        try:
            customer(customer_id)

            ticket = {
                "ticket_id": "TC-" + uuid4().hex[:8].upper(),
                "customer_id": customer_id,
                "category": "Human Agent Escalation",
                "description": reason,
                "priority": "high",
                "status": "Queued for human agent",
                "created_at": datetime.now(
                    timezone.utc
                ).isoformat(),
                "assigned_to": "Human Support Queue"
            }

            result = add_ticket(ticket)

            return json.dumps({
                "success": True,
                "ticket": result,
                "message": "Escalation ticket created."
            }, default=str)

        except Exception:
            logging.exception("Human escalation failed")

            return json.dumps({
                "success": False,
                "message": "Human support escalation failed."
            })

    return [
        get_customer_account,
        register_complaint,
        track_customer_complaints,
        check_network_status,
        escalate_to_human
    ]


# -----------------------------------------
# GEMINI RESPONSE GENERATION
# -----------------------------------------

def generate_gemini_response(
    message: str,
    customer_id: str
):

    telecom_tools = create_telecom_tools(customer_id)

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=message,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=telecom_tools,
            temperature=0.3
        )
    )

    if response.text:
        return response.text

    raise RuntimeError(
        "Gemini returned an empty response."
    )


# -----------------------------------------
# ASYNC FUNCTION FOR FASTAPI
# -----------------------------------------

async def run_telecom_agent(
    message: str,
    customer_id: str
):

    try:
        return await asyncio.to_thread(
            generate_gemini_response,
            message,
            customer_id
        )

    except Exception:
        logging.exception("Gemini agent execution failed")
        raise
