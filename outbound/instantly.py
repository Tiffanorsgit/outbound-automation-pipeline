"""Instantly API v2: add leads to a campaign sequence."""
from __future__ import annotations

import os

import requests

BASE = "https://api.instantly.ai/api/v2"


def _h():
    return {"Authorization": f"Bearer {os.environ['INSTANTLY_API_KEY']}", "Content-Type": "application/json"}


def add_leads(leads: list[dict], campaign_id: str, custom: dict[str, dict] | None = None) -> int:
    """Add leads one by one so a single bad row does not fail the batch. Returns count added."""
    added = 0
    for l in leads:
        body = {
            "campaign": campaign_id,
            "email": l["email"],
            "first_name": l["first_name"],
            "last_name": l["last_name"],
            "company_name": l["company"],
            "website": l["website"],
            "personalization": (custom or {}).get(l["email"], {}).get("personalization", ""),
            "custom_variables": {"title": l["title"], "city": l["city"],
                                 **{k: v for k, v in (custom or {}).get(l["email"], {}).items() if k != "personalization"}},
            "skip_if_in_workspace": True,
        }
        r = requests.post(f"{BASE}/leads", json=body, headers=_h(), timeout=30)
        added += r.ok
    return added


def campaign_analytics(campaign_id: str) -> dict:
    r = requests.get(f"{BASE}/campaigns/analytics", params={"id": campaign_id}, headers=_h(), timeout=30)
    r.raise_for_status()
    data = r.json()
    return data[0] if isinstance(data, list) and data else data
