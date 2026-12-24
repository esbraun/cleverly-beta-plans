## What this changes

Start with `src/cleverly/inference/results.py`. Callers of derived inference helpers must supply `cluster=result.data.cluster` when a selected estimate records fewer clusters than rows. Otherwise the helper can compute variance over rows, lose the cluster count or use the wrong acceleration for a BCa interval. The new error identifies the missing argument. Result methods already supply their codes.

## Evidence

On a fixed 384-row fixture with 48 clusters, direct calls without codes changed variances on in-sample and stacked fits. Fold-evaluated contrasts could retain the variance yet report 384 clusters. Removing the guard made 73 of 83 regression cases fail. Across the three fit modes, 42 explicit-code and 42 independent calls returned byte-identical serialized outputs against f24f89524055.

The shared jackknife and replicate-weight tests now supply codes to keep checking the mixed-variance refusal and scaled median matrix. New assertions cover the direct missing-code calls, variance records and cluster counts. No exemptions or thresholds changed.

All registered studies are unaffected. The fit methods already forward the design, independent rows need no codes and no registered study relies on the rejected direct calls. No artifact changed.

## Docs

Updated the inference reference and helper docstrings.

Docs-waiver: docs/user-guide/results-assessment.md: This page covers fitted summaries, stored results and provenance. Result methods pass the design through and the saved format and reported fields are unchanged.

## Checks

- [x] Targeted missing-code tests and mutation control
- [x] Valid-call comparison against the base
- [x] 83 focused regression cases and six targeted shared cases
- [x] 506 tests passed across seven related modules on Python 3.13
- [x] Targeted Ruff, mypy and inference prose checks
- [x] `nox -s docs` with Sphinx warnings treated as errors
- [x] `python -m tests.docs_impact --worktree` with this body
