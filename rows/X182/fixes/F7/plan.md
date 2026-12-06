# X182-F7 fix plan: a narrow `nuisance_bound` reads experimental

Rev 1. Finding: [X182-F7](../../../../external-review/library-audit-2026-12-06/findings/X182-F7.md)
(major, confirmed by probe p15). Builds on the X182-F5 fix (cleverly-tmle PR #1010); branch from
main after it merges.

## Evidence

p15 (in-sample and cross-fitted TMLE, ATE, missing outcomes, correct GLMs, n = 2,000):
`nuisance_bound` of 0.01, 0.1 and 0.3 all read `supported` on T25 / T26.binary, and the ATE moves
from 0.132 to 0.125. Every registered study with a bounded missingness or intermediate mechanism
ran the default floor 0.01 (manifests of tmle_mar, tmle_mar_natural_course(_cvtmle),
tmle_mar_attributable, tmle_mar_arm_indexed_cvtmle, drtmle_mar, drtmle_mar_multi_arm,
drtmle_composite, drtmle_oat_per_arm_strata_missing, tmle_cde; the study modules' `NUISANCE_BOUND`
constants agree).

## Rule

Same remainder as F5: a floor above the smallest true probability of an estimated mechanism the
clever covariate divides by (`P(Delta = 1 | A, W)`, `P(Delta_A = 1 | W)`, the intermediate
mechanism) leaves `E[(Pi - Pi_b) / Pi_b (Q_hat - Q)]`, first order and outside the influence curve.
A point fit reads experimental when it has missing outcomes, missing treatments or an intermediate
and its effective `nuisance_bound` is above the studied floor 0.01 (relative tolerance 1e-9).
There is no `"auto"` floor and no row studied a higher one, so no per-row table.

## Mechanism

- A second condition with its own opening, `NUISANCE_TRUNCATION_OPENING` ("The missingness or
  intermediate mechanism is bounded below at nuisance_bound=..."), built in `point_truncation`
  beside the F5 condition; `is_truncation_condition` names both, so the strip-and-replace of F5
  covers it.
- `classify` / `classify_point_fit` take `nuisance_bound=None` (the estimator's when `None`);
  `TMLE.retarget` passes its override, so the positivity sweep's `mechanism=True` rows are labelled
  by their own floor.
- Exempt: a fit with none of the three mechanisms (the floor moves nothing), and the natural-course
  missing-outcome fit only if it does not divide by the floored mechanism (checked in
  implementation against `_missing_data_route`).

## Tests

`tests/unit/test_truncation_label.py`: a missing-outcome fit in sample (T25) and cross-fitted
(T26.binary) at 0.1 and 0.3 reads experimental with its row kept, at 0.01 and 0.005 supported; a
complete-data fit at 0.3 unaffected; a retarget with saved conditions has one sentence; the
`mechanism=True` sweep labels its 0.3 row experimental and the fitted row as the fit; a deliberate
mutation of the floor rule drops the label. Existing tests that assert `supported` at a raised
floor are fixed and listed in the PR.

## Docs

The `nuisance_bound` rows of the point-treatment options table and the settings page state the
rule. No study runs.
