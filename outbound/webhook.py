"""Follow-up triggers. Instantly calls this on reply / bounce / unsubscribe events.

uvicorn outbound.webhook:app --port 8001
Instantly > Settings > Webhooks: URL https://<host>/instantly?secret=<WEBHOOK_SECRET>
"""
from __future__ import annotations

import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request

from . import hubspot

load_dotenv()
app = FastAPI(title="Outbound follow-up triggers")

# Instantly event -> (HubSpot lead status, task subject or None)
ACTIONS = {
    "reply_received": ("IN_PROGRESS", "Reply received: respond within 4 hours"),
    "lead_interested": ("OPEN_DEAL", "Interested lead: book a call"),
    "lead_meeting_booked": ("OPEN_DEAL", None),
    "lead_not_interested": ("UNQUALIFIED", None),
    "email_bounced": ("BAD_TIMING", None),
    "lead_unsubscribed": ("UNQUALIFIED", None),
}


def decide(event: dict) -> tuple[str, str | None] | None:
    return ACTIONS.get(event.get("event_type", ""))


@app.post("/instantly")
async def instantly_event(request: Request):
    if request.query_params.get("secret") != os.getenv("WEBHOOK_SECRET"):
        raise HTTPException(403)
    event = await request.json()
    action = decide(event)
    email = event.get("lead_email") or event.get("email")
    if not action or not email:
        return {"ignored": True}
    status, task = action
    contact_id = hubspot.find_contact_id(email)
    if not contact_id:
        return {"ignored": True, "reason": "contact not in HubSpot"}
    hubspot.set_lead_status(contact_id, status)
    if task:
        snippet = (event.get("reply_text_snippet") or event.get("reply_text") or "")[:500]
        hubspot.create_task(contact_id, task, f"Campaign: {event.get('campaign_name', '')}\n\n{snippet}")
    return {"ok": True, "status": status, "task": bool(task)}
