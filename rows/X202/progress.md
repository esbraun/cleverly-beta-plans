# X202 progress

## Current state

2026-12-23. Claim #2205, plan revisions #2206, #2216 and #2219, review #2223 and implementation review #2227 merged. The [repeat](implementation-review2.md) cleared the scorer fix. The [last review](implementation-review3.md) found one minor issue in the type correction. Both descriptor tests failed before remediation and passed after. No open decisions.

- Plans branch `codex/x202-ci-review` @ c11d528ddb6a. Library `codex/x202-routing` @ 92487664471. [PR 1297](https://github.com/esbraun/cleverly-tmle/pull/1297) assigned, full CI run 51432017777 queued. No study or cloud job remains.
- Next, check every current-head job and Red main issues, fix failures, merge with a merge commit on green. Verify the merge and main CI. Close with tools/plans.py close-row X202.

## CI follow-up

The initial verification handoff merged in #2254. Python 3.12 shard 1 of run 51420345771 failed both known_sample_law counting checks and the replicate_brr_refit parity check. The counters accepted arbitrary keywords and masked the originals. All three failed before wraps and passed after it. [Independent review](implementation-review4.md) and the final docs impact check passed. No library source changed after GCP verification.

## GCP results

At 5e81771c724 all 1,909 tests below passed with 376 warnings in 122.42 s. Ruff, prose and nox docs passed. Mypy found one optional attribute passed to signature. The final head fa4324426d4 passed both Ruff checks, mypy (371 files), prose and 26 focused tests in test_fit_routing.py and TestFittingHelpers. No new prose findings. Verified snapshots, deleted the VM and confirmed no row instances or disks. Docs impact passed locally on the [submitted body](pr-body.md).

## Verification

The repeated-split matrix covers unit, unequal, clustered, combined and known sample-law fits. Seven public checks, 24 fitting checks and 12 worker checks passed in focused runs. The 31 initial preflight and ensemble cases passed. Three new checks failed before the explicit scorer fix. All 14 targeted remediation checks passed afterward. Docs impact passed at 5e81771c724 with both waivers. No statistical claim changed.

GCP test selection in Bash

```bash
pytest -q -n 4 --dist loadgroup --tb=short tests/unit/test_{fit_routing,parallel_routing,treatment_pipeline_routing,treatment_route_validation,learners,parallel_budget,parallel_invariance,known_mechanism_weights,super_learner_refit_and_simplex,ctmle_argument_checks,sweep_coverage,plotting_result_matrix}.py
```

Scratch: x202-oracle-src under local temp contains the baseline archive. Automatic approval review rejected removal. No results are stored there.

## Study applicability

The fixed 12-row reproduction failed before producing a result. Static inspection found no screen or routing configuration among registered study callers. Weighted examples inspected include canonical_weighted_tmle.py (named oracle), canonical_learned_weighted_tmle.py (bare logistic and a deliberate omission control), conditional_projection.py (bare or flat members) and sparse_arm_support_laws.py (flat or defaults). This inventory does not prove dynamic dispatch in every cell. Recheck generated learner changes against existing defaults before merge.
