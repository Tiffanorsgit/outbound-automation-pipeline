# Outbound Automation Pipeline

A cold-outreach system: **Apollo** finds prospects that match the ICP, the pipeline filters and de-duplicates them, **HubSpot** becomes the source of truth for the pipeline, and **Instantly** runs the email sequence. Replies trigger follow-up tasks automatically.

```
icp.yaml ─► Apollo search ─► enrich (only locked emails) ─► filter (verified, business domain) ─► dedupe
                                                                                    │
                                     HubSpot batch upsert (Lead Status = New) ◄─────┤
                                     Instantly campaign (sequence)          ◄───────┘
Instantly webhook ─► reply / interested / bounce ─► HubSpot lead status + task for the rep
```

There is also a no-code version of the same flow in Zapier: see [docs/zapier-setup.md](docs/zapier-setup.md). The email copy is in [docs/sequence.md](docs/sequence.md).

## Setup

```bash
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env      # Apollo, HubSpot private app token, Instantly v2 key + campaign id
copy icp.example.yaml icp.yaml
```

## Run

```bash
python -m outbound.pipeline --dry-run    # uses samples/, writes output/leads-*.csv, calls no APIs
python -m outbound.pipeline              # live: Apollo -> HubSpot -> Instantly
uvicorn outbound.webhook:app --port 8001 # follow-up triggers from Instantly
```

Every run writes a CSV of queued and skipped leads (with the reason) to `output/`.

## Follow-up triggers

| Instantly event | HubSpot lead status | Task created |
| --- | --- | --- |
| `reply_received` | In progress | Respond within 4 hours |
| `lead_interested` | Open deal | Book a call |
| `lead_not_interested`, `lead_unsubscribed` | Unqualified | none |
| `email_bounced` | Bad timing | none |

## Tests

```bash
pytest
```

## Notes

- Apollo enrichment uses credits, so it only runs for people whose email is still locked.
- Respect opt-outs: unsubscribed leads are marked Unqualified and `skip_if_in_workspace` stops re-adding them.
