# X202 progress

## Current state

2026-12-23. Claim #2205, plan revisions #2206, #2216 and #2219, and review #2223 merged. [Rev 3](plan.md) implemented. [Repeat review](implementation-review2.md) found no remaining issues after [remediation](implementation-review.md). No open design decisions.

- Plans branch `codex/x202-verification` @ a58ebfaf4a02. Library `codex/x202-routing` @ 5e81771c724. No library PR yet.
- All three project slots occupied at the first attempt. Quota refused the insert and the runner confirmed no VM or disk. GCP runner monitoring for a free slot. Check capacity and the launcher ledger before resuming. Never duplicate a live job. No study or local queue entry.
- Next, verify the pushed library head on one Spot VM via guide/study-vm.md, using the locked 3.13 dev and docs environment. Run Ruff check and format across the tree, mypy, prose, nox docs, and the targeted modules below. Return exit codes and failures to the row, verify cleanup and rerun docs impact with the final [draft](pr-body.md). Request full-ci for dependency coverage. Wait for green checks before merge and check main before closure.

## Verification

The repeated-split matrix covers unit, unequal, clustered, combined and known sample-law fits. Seven public checks, 24 fitting checks and 12 worker checks passed in focused runs. The 31 initial preflight and ensemble cases passed. Three new checks failed before the explicit scorer fix. All 14 targeted remediation checks passed afterward. Docs impact passed at 5e81771c724 with both waivers. No statistical claim changed.

GCP test selection in Bash

```bash
pytest -q -n 4 --dist loadgroup --tb=short tests/unit/test_{fit_routing,parallel_routing,treatment_pipeline_routing,treatment_route_validation,learners,parallel_budget,parallel_invariance,known_mechanism_weights,super_learner_refit_and_simplex,ctmle_argument_checks,sweep_coverage,plotting_result_matrix}.py
```

Scratch: x202-oracle-src under local temp contains the baseline archive. Automatic approval review rejected removal. No results are stored there.

## Study applicability

The fixed 12-row reproduction failed before producing a result. Static inspection found no screen or routing configuration among registered study callers. Weighted examples inspected include canonical_weighted_tmle.py (named oracle), canonical_learned_weighted_tmle.py (bare logistic and a deliberate omission control), conditional_projection.py (bare or flat members) and sparse_arm_support_laws.py (flat or defaults). This inventory does not prove dynamic dispatch in every cell. Recheck generated learner changes against existing defaults before merge.
