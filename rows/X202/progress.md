# X202 progress

## Current state

2026-12-23. Claim #2205 and plan revisions #2206, #2216 and #2219 merged. The [third review](plan-review3.md) cleared [rev 3](plan.md). Implementation is split between shared routing and worker settings, preflight and ensembles, and public fold controls.

- Plans branch `codex/x202-build` @ a7629a71a097. Library branch `codex/x202-routing` starts at 6a08da3dad9.
- No open row PRs at handoff. No study or compute jobs. No open decisions.
- Next, collect the implementation commits, verify the plan's direct controls and run a fresh implementation review. Use GCP for expensive checks. The library PR waits for review, documentation and verification.

## Study applicability

The fixed 12-row reproduction failed before producing a result. Static inspection found no screen or routing configuration among registered study callers. Weighted examples inspected include canonical_weighted_tmle.py (named oracle), canonical_learned_weighted_tmle.py (bare logistic and a deliberate omission control), conditional_projection.py (bare or flat members) and sparse_arm_support_laws.py (flat or defaults). This inventory does not prove dynamic dispatch in every cell. Recheck generated learner changes against existing defaults before merge.
