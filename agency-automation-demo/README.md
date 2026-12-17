# Agency lead intake and weekly reporting

An AI-assisted application exercise for digital marketing agencies, using synthetic data. Python HTTP service, SQLite deduplication, mock classification and CRM delivery, weekly lead operations reporting, and n8n workflow JSON.

## Run locally
Python 3.9+, standard library only.

- Run `python -m unittest -v` (13 tests passed in the local preparation environment).
- Run `python server.py` (localhost:8765).
- POST a JSON object with id, email and message to /lead, e.g. {"id":"demo-1","email":"demo@example.com","message":"Need Google Ads management","simulate":"429_once"}.
- Repeat the event ID to check deduplication. Use a fresh ID with simulate=503_always to check the failure response. Use an ambiguous message to demonstrate manual review.
- GET /weekly-report for last-seven-day intake and review counts by service team.

## n8n
Import agency_workflow.n8n.json into a local n8n instance, start the Python server, and test each webhook using the editor's test URL. Docker/remote instances require appropriate private-network service URLs instead of localhost. n8n import and execution have not been verified in the preparation environment.

## Reliability and scope
The classifier and CRM delivery are local stand-ins, not live LLM/CRM integrations. Retry delays are simulated in HTTP requests; unit tests exercise backoff. Alerts appear in responses rather than a real notification channel. SQLite deduplicates intake, not guaranteed exactly-once downstream delivery. No credentials or client data included. Do not expose endpoints publicly. Production requires authenticated webhooks, a durable outbox, persistent retry outcomes, Retry-After support, human approval of follow-ups, approved LLM integration and alert monitoring.

Review and customise this AI-assisted project before presenting it as personally authored work.