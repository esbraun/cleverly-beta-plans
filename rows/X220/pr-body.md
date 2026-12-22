## What this changes

A five-visit survival fit used to label the visit-4 restricted mean difference as supported by a visit-5 experiment. Read the restricted mean checks in `src/cleverly/longitudinal/estimator.py` first. Computed, stored and replayed means now check the measured arms, horizon, grid and interval. Other valid sums retain their estimates and intervals with experimental support.

## Evidence

On a single fit, the visit-4 difference was 0.151706 and the visit-5 difference was 0.261188. Only the second uses the four risk differences in the measured sum. The visit-4 regression failed before the change. The tests also check a populated simultaneous band, risk records, reversed arms and the single-arm estimate.

The registered point-treatment survival and full-refit bootstrap and derived contrasts studies are unaffected. The change classifies sums after estimation. It preserves the fitted arrays, bootstrap draws, study targets and verdicts. No study or artifact changed.

## Docs

Updated the survival guide, longitudinal reference, evidence overview and index, point-treatment survival and full-refit bootstrap evidence pages, and restricted mean docstrings.

Docs-waiver: docs/user-guide/longitudinal-estimators.md: The estimator choices and targeting procedures are unchanged. This page makes no restricted mean support claim.
Docs-waiver: docs/user-guide/longitudinal-plans.md: The intervention definitions and policy syntax remain unchanged. The new check classifies the resulting sums.
Docs-waiver: docs/user-guide/longitudinal.md: This page describes data layout and ordering. The fit still accepts the same inputs.

## Checks

- [ ] `ruff check .` and `ruff format --check .` pass
- [ ] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes
- [ ] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [ ] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [ ] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass
- [ ] regenerated artifacts carry matching manifest hashes and line-feed endings
- [ ] `docs/roadmap.md` is updated: a delivered item leaves it with a row in `docs/roadmap-delivered.md`, and a new item takes a topic row and a tier
