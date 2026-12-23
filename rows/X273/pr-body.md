## What this changes

Start with `src/cleverly/_support_rows.py` and the five C10 rows. A match on the fit used to give evidence to estimates the study never scored. The binary designs measured the ATE. With three arms the study scored the second encoded arm minus the first (1 vs 0), even when the fit also returned 2 vs 0.

The fit now identifies the eligible difference in its own arm order. Adding risks or ratios preserves the eligible difference's evidence while those extra estimates remain experimental. The usual 95% pointwise interval can qualify on the completed main result or an equivalent corrected truncation sweep. Individual draws and direct retargets lack that interval evidence. The sparse-arm check still applies to either arm, independently of the study's scope.

## Evidence

The [property results](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/method-evidence/ctmle-derivative.md#theory-properties) distinguish the three-arm calibration check from the bias and standard error check. The R comparison addresses binary scenarios only.

- **Unaffected** for `ctmle-derivative`. Only the attribution of evidence changes. Fitted arrays, estimates, standard errors and interval limits cannot move. The existing [recorded-before note](https://github.com/esbraun/cleverly-tmle/blob/main/tests/canonical/recorded-before.md) still applies to earlier changes to the interval. The archived coverage supplies no fresh measurement of today's procedure.
- **Unaffected** for all other studies using the shared support, leverage or sensitivity paths. The new restriction applies only to C10. No reruns, artifact edits or verdict changes.

## Shared tests and review

- `tests/unit/test_support_rows.py` replaces the broad C10 positives with checks against the five declared study cells, including a measured point estimate, missing or unmeasured targets and provisional intervals. It removes the expectation of automatic derived support on three arms.
- `tests/tiers.py` lists `ctmle_derivative_support` in `EVERY_WITH_STUDY_IMPORTS` because the new tests exercise library behavior on study laws. The module covers both APIs, mixed requests, sparse arms, interval completion, reporting, persistence and numerical invariance. No floor or threshold changes.
- In `tests/unit/test_arm_leverage_derived.py`, the shared concentration-note spy forwards the new `completed` keyword to the original helper. All assertions are unchanged.
- Updated the collaborative TMLE reference and the guide to reading output. Reviewed the seven routed pages and optional references.

## Checks

- GCP `mypy` passed on 369 source files. Both negative controls failed as expected when the reference check was removed and when the eligibility checks were widened. The restored source hash matched the original.
- Passed `python -m tests.docs_impact --worktree --body-file <draft>` with the seven waivers below.

- [x] GCP Ruff lint and formatting passed across 3,657 files. The prose check passed after splitting the flagged paragraph. The strict nox docs build passed.
- [x] Targeted checks passed on GCP. The derivative and registry group passed 716 tests. The repaired arm leverage module passed 27. A temporary merge with 0ebd1067c77 passed all 2,732 checks across 13 modules including arm label invariance, sweep coverage and the plot result matrix. Counts overlap.
- [x] Independent implementation and statistical reviews are complete, including review of the shared tests and the X302 merge.
- [ ] CI runs the full PR test profile and package checks. No regenerated artifacts or roadmap entry apply to this audit correction.

## Docs

Updated the collaborative TMLE technical reference and the guide to reading output.

Docs-waiver: docs/development/pull-requests.md: The existing CI jobs, profiles and shard rules stay the same.
Docs-waiver: docs/development/testing-strategy.md: The new test uses the documented every-tier rule for library checks borrowing study helpers.
Docs-waiver: docs/technical-reference/index.md: The collaborative TMLE entry links the same derivative study and R fixture without attributing coverage to additional targets.
Docs-waiver: docs/technical-reference/inference.md: The inference statuses, leverage formula, count floors and interval construction are unchanged.
Docs-waiver: docs/technical-reference/point-treatment-tmle.md: The derivative submodel bound and separate significance level remain as described. The linked collaborative reference covers the narrower evidence.
Docs-waiver: docs/user-guide/assessment.md: The truncation diagnostic keeps its arguments, availability and fitted values. The examples make no derivative coverage claim.
Docs-waiver: docs/user-guide/sensitivity.md: Passing the requested ratio through the correction step changes no sensitivity calculation or example, and the guide promises no derivative ratio support.
