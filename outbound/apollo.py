"""Apollo.io: find prospects that match the ICP and enrich them."""
from __future__ import annotations

import os

import requests

BASE = "https://api.apollo.io/api/v1"


def _h():
    return {"X-Api-Key": os.environ["APOLLO_API_KEY"], "Content-Type": "application/json", "Cache-Control": "no-cache"}


def search_people(icp: dict, page: int = 1) -> list[dict]:
    keys = ["person_titles", "person_seniorities", "organization_locations",
            "organization_num_employees_ranges", "q_organization_keyword_tags"]
    body = {k: icp[k] for k in keys if icp.get(k)}
    body.update(page=page, per_page=icp.get("per_page", 25))
    r = requests.post(f"{BASE}/mixed_people/search", json=body, headers=_h(), timeout=60)
    r.raise_for_status()
    return r.json().get("people", [])


def enrich(person: dict) -> dict:
    """Reveal/verify the work email for one person (uses Apollo credits)."""
    body = {"id": person.get("id"), "reveal_personal_emails": False}
    r = requests.post(f"{BASE}/people/match", json=body, headers=_h(), timeout=60)
    r.raise_for_status()
    return r.json().get("person") or person
