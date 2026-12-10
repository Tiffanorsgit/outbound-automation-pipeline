# No-code version with Zapier

The Python pipeline and the Zaps below do the same job. The Zaps are easier for a sales team to own; the code is easier to version and test. I used both: Zapier for the always-on triggers, Python for bulk sourcing.

## Zap 1: new Apollo contact → enrich → HubSpot → Instantly

| Step | App | Action | Settings |
| --- | --- | --- | --- |
| 1 | Apollo | **New Contact** (in a saved list, e.g. "ICP – Chennai D2C") | |
| 2 | Filter by Zapier | Continue only if | `Email Status` = `verified` AND `Email` does not contain `gmail.com` |
| 3 | Apollo | **Enrich Person** | Email from step 1 |
| 4 | HubSpot | **Create or Update Contact** | email, first/last name, job title, company, website, city; Lead Status = `New` |
| 5 | Instantly | **Add Lead to Campaign** | Campaign = current outbound campaign; map first name, company, website |
| 6 | Google Sheets (optional) | **Create Row** | Log every lead with timestamp for weekly reporting |

## Zap 2: reply in Instantly → HubSpot follow-up

| Step | App | Action | Settings |
| --- | --- | --- | --- |
| 1 | Webhooks by Zapier | **Catch Hook** | Paste the hook URL in Instantly → Settings → Webhooks, event `reply_received` |
| 2 | HubSpot | **Find Contact** | by `lead_email` |
| 3 | HubSpot | **Update Contact** | Lead Status = `In Progress` |
| 4 | HubSpot | **Create Task** | "Reply received: respond within 4 hours", due now + 4h, associated to contact |
| 5 | Slack / Email | **Send Message** | Notify the owner with the reply snippet |

## Zap 3: no reply after the sequence ends → nurture

| Step | App | Action |
| --- | --- | --- |
| 1 | Instantly | Webhook `campaign_completed` (lead finished sequence with no reply) |
| 2 | HubSpot | Update Lead Status = `Attempted to contact`; add to "Nurture – 60 days" static list |

## Naming and hygiene

- One Instantly campaign per segment and offer (e.g. `D2C-Chennai-Audit-Offer-2026Q3`), so reply rates compare cleanly.
- Never re-add a contact whose HubSpot Lead Status is `Unqualified` or who unsubscribed.
- Check Zap history weekly for failed runs.
