from outbound.pipeline import run
from outbound.transform import qualifies, to_lead
from outbound.webhook import decide


def test_dry_run_filters_and_dedupes():
    s = run(dry_run=True)
    # 5 sample people: 1 duplicate, 1 locked email, 1 gmail -> 2 qualified
    assert s == {"sourced": 5, "qualified": 2, "skipped": 2, "hubspot": 0, "instantly": 0}


def test_personal_domains_rejected():
    lead = to_lead({"email": "a@gmail.com", "email_status": "verified"})
    assert qualifies(lead, {"exclude_domains": ["gmail.com"]}) == (False, "personal domain")


def test_reply_creates_task():
    assert decide({"event_type": "reply_received"}) == ("IN_PROGRESS", "Reply received: respond within 4 hours")
    assert decide({"event_type": "email_opened"}) is None
