# Fake-attempt NDR workflow

## 1. Root cause and evidence

The keyword router maps “rider never came,” fake-attempt, NDR, and similar wording to
`ndr_complaint`. The prior `INTENT_HINTS["ndr_complaint"]` then explicitly told the model
to check the shipment and escalate to a human. That instruction, rather than a missing tool,
caused the behavior: dispute, reschedule, and goodwill tools already existed but were not the
prescribed path.

The baseline run shows all three fake-attempt scenarios escalating: `dv-002`, `dv-036`, and
`dv-039` were each marked escalated. They had no recorded goodwill credit; only `dv-036` had
a rider dispute, and only `dv-002` had a reschedule. This is a 3/3 (100%) escalation rate for
the target cohort. Across the whole 15-scenario dev set, 13 chats escalated (86.7%).

## 2. What changed and why

For a verified fake attempt, the workflow is now: inspect scans with `get_scans`; verify the
latest scan is NDR; open a rider dispute; reschedule to the earliest valid slot (`today` before
11:00 AM, otherwise `tomorrow`); and issue `create_refund(50, "goodwill")` for eligible
prepaid orders. The reply confirms the result and carries the booked slot in its `ETA:` line.

I updated both `SYSTEM_PROMPT` and `SYSTEM_V4` with global rules for rescheduled parcels:
do not re-run `reschedule` or `open_rider_dispute`, and do not escalate an already-rescheduled
parcel. This matters across turns, where a customer follow-up may otherwise be classified as
`other` and lose the NDR-specific instructions.

`SupportAgent` now retains NDR context by AWB while the cached shipment state is `NDR` or
`RESCHEDULED`, so subsequent `other` turns continue to receive the protected workflow.
The offline `_MockPlanner` mirrors the scan verification, authorized reschedule, and
confirmation-only behavior for already-rescheduled parcels. I also added multi-turn regression
coverage in `tests/test_agent_support.py` to ensure a follow-up does not create another
reschedule, dispute, or goodwill action.

| Metric | Baseline | Post-fix (`after_fix_v3`) |
|---|---:|---:|
| Overall escalation rate | 13/15 (86.7%) | 3/15 (20.0%) |
| Fake-attempt NDR escalation rate (`dv-002`, `dv-036`, `dv-039`) | 3/3 (100%) | 0/3 (0%) |
| Fake-attempt rider disputes opened | 1/3 | 3/3 |
| Fake-attempt reschedules applied | 1/3 | 3/3 |
| Fake-attempt goodwill recorded | ₹0 | ₹200 across four credits |

The post-fix trace confirms a dispute, reschedule, and at least one ₹50 goodwill credit for
each target scenario. `dv-002` recorded two ₹50 credits, so the table reports the ledger total
rather than treating it as a single-credit success.

## 3. Intentionally left untouched

- `vendor/carrier_sim` remains untouched. It is third-party compiled vendor code, outside the
  application change needed for this behavior.
- `FEATURES_OFF_BY_DEFAULT` remains disabled. Enabling the feature set would introduce
  overlapping tool names and expand the change beyond the NDR workflow.
- The `wismo` and `not_received_after_delivered` paths were not changed. Their policies and
  risk profile differ from a scan-verified fake delivery attempt; leaving them alone limits
  regressions.

## 4. Trade-offs, uncertainties, and edge cases

- Same-day delivery is only selected before the 11:00 AM cutoff; after that the earliest valid
  slot is tomorrow. The prompt receives the carrier's simulated current time so this choice is
  explicit.
- The ordinary maximum is three attempts. For scan-verified fake attempts, leadership's
  authorization permits the remediation reschedule even when it brings the shipment to the
  third attempt; the workflow must not then escalate merely because that authorized booking
  consumed the final attempt.
- Prepaid goodwill can be credited without a VPA. COD payouts require a customer UPI/VPA, so
  the assistant should request it rather than escalate or fabricate a payout.
- The duplicate ₹50 credit in `dv-002` means the live idempotence behavior needs one further
  trace-based check before calling financial-action idempotence complete. The escalation target
  is met, but ledger-level credit deduplication should be verified separately.
