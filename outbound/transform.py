"""Turn raw Apollo people into clean leads and decide who goes into the sequence."""
from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass
class Lead:
    email: str
    first_name: str
    last_name: str
    title: str
    company: str
    website: str
    linkedin_url: str
    city: str
    country: str
    industry: str
    employees: int | None
    email_status: str
    apollo_id: str

    def to_dict(self):
        return asdict(self)


def to_lead(p: dict) -> Lead:
    org = p.get("organization") or {}
    return Lead(
        email=(p.get("email") or "").lower(),
        first_name=p.get("first_name") or "",
        last_name=p.get("last_name") or "",
        title=p.get("title") or "",
        company=org.get("name") or "",
        website=org.get("website_url") or "",
        linkedin_url=p.get("linkedin_url") or "",
        city=p.get("city") or "",
        country=p.get("country") or "",
        industry=org.get("industry") or "",
        employees=org.get("estimated_num_employees"),
        email_status=p.get("email_status") or "",
        apollo_id=p.get("id") or "",
    )


def qualifies(lead: Lead, icp: dict) -> tuple[bool, str]:
    if not lead.email or "@" not in lead.email or "email_not_unlocked" in lead.email:
        return False, "no email"
    if icp.get("require_verified_email", True) and lead.email_status != "verified":
        return False, f"email {lead.email_status or 'unknown'}"
    if lead.email.split("@")[1] in set(icp.get("exclude_domains", [])):
        return False, "personal domain"
    return True, "ok"


def dedupe(leads: list[Lead]) -> list[Lead]:
    seen, out = set(), []
    for l in leads:
        if l.email not in seen:
            seen.add(l.email)
            out.append(l)
    return out
