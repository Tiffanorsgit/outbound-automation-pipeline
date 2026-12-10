"""HubSpot CRM: upsert contacts, set lead status and create follow-up tasks."""
from __future__ import annotations

import datetime as dt
import os

import requests

BASE = "https://api.hubapi.com"


def _h():
    return {"Authorization": f"Bearer {os.environ['HUBSPOT_TOKEN']}", "Content-Type": "application/json"}


def upsert_contacts(leads: list[dict]) -> list[dict]:
    """Batch upsert by email (100 per call). Returns HubSpot results with ids."""
    results = []
    for i in range(0, len(leads), 100):
        inputs = [{
            "idProperty": "email",
            "id": l["email"],
            "properties": {
                "email": l["email"], "firstname": l["first_name"], "lastname": l["last_name"],
                "jobtitle": l["title"], "company": l["company"], "website": l["website"],
                "city": l["city"], "country": l["country"], "industry": l["industry"],
                "hs_lead_status": "NEW", "lifecyclestage": "lead",
            },
        } for l in leads[i:i + 100]]
        r = requests.post(f"{BASE}/crm/v3/objects/contacts/batch/upsert", json={"inputs": inputs}, headers=_h(), timeout=60)
        r.raise_for_status()
        results += r.json().get("results", [])
    return results


def find_contact_id(email: str) -> str | None:
    body = {"filterGroups": [{"filters": [{"propertyName": "email", "operator": "EQ", "value": email}]}], "limit": 1}
    r = requests.post(f"{BASE}/crm/v3/objects/contacts/search", json=body, headers=_h(), timeout=30)
    r.raise_for_status()
    res = r.json().get("results", [])
    return res[0]["id"] if res else None


def set_lead_status(contact_id: str, status: str):
    r = requests.patch(f"{BASE}/crm/v3/objects/contacts/{contact_id}",
                       json={"properties": {"hs_lead_status": status}}, headers=_h(), timeout=30)
    r.raise_for_status()


def create_task(contact_id: str, subject: str, body: str, due_in_hours: int = 4):
    due = dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=due_in_hours)
    payload = {
        "properties": {"hs_task_subject": subject, "hs_task_body": body, "hs_task_status": "NOT_STARTED",
                       "hs_task_priority": "HIGH", "hs_timestamp": due.isoformat()},
        "associations": [{"to": {"id": contact_id},
                          "types": [{"associationCategory": "HUBSPOT_DEFINED", "associationTypeId": 204}]}],
    }
    r = requests.post(f"{BASE}/crm/v3/objects/tasks", json=payload, headers=_h(), timeout=30)
    r.raise_for_status()
    return r.json()
