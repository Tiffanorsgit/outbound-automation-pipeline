"""Apollo (source) -> filter + dedupe -> HubSpot (CRM) -> Instantly (sequence).

python -m outbound.pipeline --dry-run          uses samples/apollo_people.json, calls nothing
python -m outbound.pipeline                    live run
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
from pathlib import Path

import yaml
from dotenv import load_dotenv

from . import apollo, hubspot, instantly
from .transform import dedupe, qualifies, to_lead


def load_icp() -> dict:
    p = Path("icp.yaml") if Path("icp.yaml").exists() else Path("icp.example.yaml")
    return yaml.safe_load(p.read_text(encoding="utf-8"))


def source(icp: dict, dry_run: bool) -> list[dict]:
    if dry_run:
        return json.loads(Path("samples/apollo_people.json").read_text(encoding="utf-8"))
    people = []
    for page in range(1, icp.get("max_pages", 1) + 1):
        batch = apollo.search_people(icp, page)
        people += batch
        if len(batch) < icp.get("per_page", 25):
            break
    # Enrich only people whose email Apollo has not unlocked yet
    return [apollo.enrich(p) if not p.get("email") or "not_unlocked" in (p.get("email") or "") else p for p in people]


def run(dry_run: bool = False) -> dict:
    icp = load_icp()
    raw = source(icp, dry_run)
    leads, skipped = [], []
    for p in raw:
        lead = to_lead(p)
        ok, why = qualifies(lead, icp)
        (leads if ok else skipped).append((lead, why))
    good = dedupe([l for l, _ in leads])

    out_dir = Path("output")
    out_dir.mkdir(exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M")
    with open(out_dir / f"leads-{stamp}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(good[0].to_dict()) + ["status"] if good else ["email"])
        w.writeheader()
        for l in good:
            w.writerow({**l.to_dict(), "status": "queued"})
        for l, why in skipped:
            w.writerow({**l.to_dict(), "status": f"skipped: {why}"})

    summary = {"sourced": len(raw), "qualified": len(good), "skipped": len(skipped), "hubspot": 0, "instantly": 0}
    if not dry_run and good:
        rows = [l.to_dict() for l in good]
        summary["hubspot"] = len(hubspot.upsert_contacts(rows))
        summary["instantly"] = instantly.add_leads(rows, os.environ["INSTANTLY_CAMPAIGN_ID"])
    return summary


if __name__ == "__main__":
    load_dotenv()
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    print(run(ap.parse_args().dry_run))
