## What this changes

A five-visit survival fit used to label the visit-4 restricted mean difference as supported by a visit-5 experiment. Read the restricted mean checks in `src/cleverly/longitudinal/estimator.py` first. Computed, stored and replayed means now check the measured arms, horizon, grid and interval. Other valid sums retain their estimates and intervals with experimental support.

## Evidence

On a single fit, the visit-4 difference was 0.151706 and the visit-5 difference was 0.261188. Only the second uses the four risk differences in the measured sum. The visit-4 regression failed before the change. The tests also check a populated simultaneous band, risk records, reversed arms and the single-arm estimate.

The registered point-treatment survival and full-refit bootstrap and derived contrasts studies are unaffected. The change classifies sums after estimation. It preserves the fitted arrays, bootstrap draws, study targets and verdicts. No study or artifact changed.

The shared restricted mean test module now checks both horizons on one fit and passes integer nodes to its wide-grid helper. The mixed-node test registers the new treatment-level reader `LongitudinalResult._static_arm`. This helper requires a static regimen before reading levels. Mixed nodes require a joint policy. Four mixed survival policies now exercise the rejection directly. The existing check rejects a stale registry entry. No threshold changed. An in-memory substitution of design length for the requested horizon failed the new witness.

Local pytest checks covered 1,462 estimator and support cases, 1,653 sweep and plot cases and 7,676 documentation link cases across runs. Missing tracked fixtures were restored in the lean checkout. The first combined sweep and plot run failed 83 plot cases. All 83 passed separately, and the original combined command then passed all 1,653 cases without changes to the tests or plotting code. CI covers the broader suite and packaging.

## Docs

Updated the survival guide, longitudinal reference, evidence overview and index, point-treatment survival and full-refit bootstrap evidence pages, and restricted mean docstrings.

Docs-waiver: docs/user-guide/longitudinal-estimators.md: The estimator choices and targeting procedures are unchanged. This page makes no restricted mean support claim.
Docs-waiver: docs/user-guide/longitudinal-plans.md: The intervention definitions and policy syntax remain unchanged. The new check classifies the resulting sums.
Docs-waiver: docs/user-guide/longitudinal.md: This page describes data layout and ordering. The fit still accepts the same inputs.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] Full suite delegated to CI
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass

No evidence regeneration or roadmap change applies to this support correction.
