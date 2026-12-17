# Trucking QA samples — Dipankar Bagade
Independent simulation; no production access or claim of trucking employment.

[Run the Python regression suite](regression.py): `python regression.py`. Expected baseline: 8 passed, 3 failed; open defects intentionally retained.

## Risk-based test plan
Validate dispatch state, offline sync, assignment, safety workflows, document integrity and billing. Automated cases run on the synthetic model; manual cases require staging and confirmed business rules.

| ID | Scenario / action | Expected | Status |
|---|---|---|---|
| A01 | Assigned driver arrives at pickup | AT_PICKUP, one notification | Pass |
| A02 | Replay identical event | No duplicate notification | Pass |
| A03 | Replay older offline GPS event | Reject stale update | Pass |
| A04 | Wrong driver arrives | Reject | Pass |
| A05 | Outside geofence | No transition | Pass |
| A06 | Delivery before pickup | Reject transition | Pass |
| A07 | In-transit driver reaches delivery | AT_DELIVERY, not DELIVERED | Pass |
| A08 | GPS event under manual lock | Manual review | Pass |
| A09 | Blank event ID | Reject without mutation | Fail |
| A10 | NaN timestamp | Reject without mutation | Fail |
| A11 | Reuse ID with conflicting driver and stop | Flag conflict | Fail |
| M12 | Standard property carrier exceeds 11 driving hours after 10 hours off | Flag breach for review | Not run |
| M13 | Continue driving after 8 cumulative driving hours without qualifying 30-minute interruption | Flag break requirement | Not run |
| M14 | ELD malfunction and missing logs | Surface gap, support notification and reconstruction | Not run |
| M15 | Unresolved brake defect in DVIR before dispatch | Block or escalate per safety policy | Not run |
| M16 | Upload signed POD offline, retry twice on reconnect | One attachment, visible sync status | Not run |
| M17 | Complete delivery without required POD | Hold or audited authorized exception | Not run |
| M18 | Repeat invoice request after POD approval | One invoice per billing key | Not run |

## Bug reports (synthetic model)
**B01 — Blank event ID accepted; High, open.** Initialize Load(); call event('', 'D-17', 100, 'pickup'). Expected invalid_event_id, ASSIGNED, no history or notification. Actual accepted, AT_PICKUP, one history and notification. Impact: identity and deduplication compromised. Fix: validate nonblank ID before mutation.

**B02 — Nonfinite timestamp accepted; High, open.** Initialize Load(); call event('E2','D-17',float('nan'),'pickup'). Expected invalid_timestamp, no mutation. Actual accepted, AT_PICKUP, one history and notification. Impact: NaN bypasses stale comparison. Fix: validate finite timestamps.

**B03 — Conflicting replay silently ignored; High, open.** Accept event('E1','D-17',100,'pickup'), then submit event('E1','D-99',101,'delivery'). Expected event_conflict, unchanged state and counts. Actual duplicate, unchanged state and counts; conflict hidden. Fix: compare canonical payload fingerprint for reused IDs.

## Dispatcher workflow
Booking (rate, appointment, load identity) → planning (driver availability, HOS, safety) → dispatch (assignment and acknowledgement) → pickup (BOL, GPS) → transit (ETA, offline events) → delivery (POD) → billing (rates, duplicate invoice prevention).

## QA PR checklist
Compare Git diff with Agile acceptance criteria; inspect React offline/loading states, Django API validation and atomic writes, GCP retries and monitoring assumptions; verify SQL audit consistency. Require critical safety checks and regression sign-off before release. This is a review plan, not a review of Spotter's code.

## References
[FMCSA HOS](https://www.fmcsa.dot.gov/regulations/hours-service/summary-hours-service-regulations) · [ELD guidance](https://www.fmcsa.dot.gov/hours-service/elds) · [DVIR regulation](https://www.ecfr.gov/current/title-49/section-396.11). Safety cases assume standard property-carrier rules; exceptions require separate validation.
