# X182-F7 fix plan: a narrow `nuisance_bound` reads experimental

Rev 2 (plan review 1 remediated: [review-1.md](review-1.md)). Finding: [X182-F7](../../../../external-review/library-audit-2026-12-06/findings/X182-F7.md)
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

- Its own condition, separate from F5's: `NUISANCE_FLOOR_OPENING` ("The missingness or
  intermediate mechanism is bounded below at nuisance_bound=..."), its own predicate
  `is_nuisance_floor_condition`, its own strip-and-replace `_with_nuisance_floor` and its own
  advice ("Keep nuisance_bound at 0.01 or below"). `without_truncation` (the policy drop) stays
  g-only: a policy fit with missing outcomes still divides by the floored mechanism.
- Computed from the data flags `has_missing_outcome`, `has_missing_treatment`,
  `has_intermediate` (the same test as `TMLEConfig.bounded_mechanisms`), before and independent
  of the g-groups early return in `point_truncation`, so the natural course (divides by `1/pi`),
  IPSI and a declared treatment mechanism with an estimated missingness are covered. The sentence
  names the mechanisms that are present.
- Exempt: a fit with none of the three mechanisms, and a direct Riesz representer (fits no
  missingness mechanism, `riesz/engine.py:316`). No point dataset declares a missingness or
  intermediate mechanism, so there is no declared exemption.
- `classify` / `classify_point_fit` take `nuisance_bound=None` (the estimator's when `None`);
  `TMLE.retarget` passes its override, so the positivity sweep's `mechanism=True` rows are labelled
  by their own floor, and saved conditions of both kinds are replaced.

## Tests

`tests/unit/test_truncation_label.py`: a missing-outcome fit in sample (T25) and cross-fitted
(T26.binary) at 0.1 and 0.3 reads experimental with its row kept, at 0.01 and 0.005 supported; a
complete-data fit at 0.3 unaffected; the natural course and a declared treatment mechanism with
missing outcomes at 0.3 read the condition; a fit at both a narrow `g_bounds` and a raised floor
carries both sentences once each, each with its own advice; a retarget with saved conditions has
one sentence; the `mechanism=True` sweep labels its 0.3 row experimental, and on a fit made at 0.3
its 0.01 row drops the condition; a deliberate mutation of the floor rule drops the label. Existing tests that assert `supported` at a raised
floor are fixed and listed in the PR.

## Docs

The `nuisance_bound` rows of the point-treatment options table and the settings page state the
rule. No study runs.
