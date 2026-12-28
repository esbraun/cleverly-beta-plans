# X348 — Declare the target of each point study cell
Rev 1, 2026-12-27

Build a test-only inventory. At cleverly-tmle `9055fced`, 242 of 251 point
rows have `targets is None`. Filling that field changes labels
(`src/cleverly/_support.py:4458`).

## Recount

Python counted distinct (slug, property, cell) from registered studies cited
in any row's evidence. Filter properties.csv to positive interval_calibration
with passed=True. Try each citing row's cells, stripping a registered slug
prefix only for that study. Of 1,207 passes, 615 are point.

| What matches | Unnamed | Point among them | Point outside POINT_SCORED |
| --- | ---: | ---: | ---: |
| Exact property/cell only | 901 | 529 | 473 |
| Strict, exact property/cell or exact bare cell | 813 | 445 | 389 |
| Scope reproduced, exact property/cell or bare cell starts with citation | 485 | 224 | 171 |
| Citation test, exact or prefix ending before `_` or `/` on either form | 310 | 193 | 140 |

Loose accepts 328 more, e.g. `binary_steep` covers pooled and stratum cells.
The citation test also expands `interval_calibration/logit`. Of the scope's
224, **53 already resolve** by exact slug and property/cell in
`tests/unit/test_measured_target_inventory.py:1116` (51 composite targets,
one composite missing, one fold-targeted).

Count point-cited studies, splitting mixed ones per
`tests/end_of_study_targets.py:642–692`. Keep `point_*` in vector-mtp and
categorical-incremental, `sw_*` in known-mechanism-sample-weights and only
`boot_ate_point_tmle` in full-refit. Five strict misses route to point via
ELSEWHERE without naming a target (384 if routing counts). All five
CALIBRATION_FAMILIES give 1,235 passes, 833 strict misses, 392 unresolved point.

## What a label can cover

The family set describes the whole fit (`_support.py:2421–2504`). ATE and RR
separate. Within families the following distinctions remain. Cell names
below omit `__correctly_specified` where applicable.

| Family | Can an unmeasured target read supported? |
| --- | --- |
| P1 means and differences | Yes, T52 below. T04 and stacked T53/T54 already restrict to ATE. |
| P2 RR and OR | No new derived gap found. `_support_rows.py:222` checks ratio, pair and reference, including RR-only RZ01. Case-control also checks named intervals. Custom contrasts do not inherit ATE. |
| P3 ATT and ATC | Both scored on T55.stacked. A reader can get the wrong citation for either, as below. No missing binary target found there. |
| P4 observed mean, PAR, PAF | Yes, T13 below. |
| P5 deterministic, P6 stochastic | Yes. T48 known_z0__declared scores a rule value only (coverage .9518), yet covers contrasts. T20 binary_known_stochastic scores tilt and never and their difference, yet another known density fits the same key. |
| P7 policy means and contrasts | Yes for other shift amounts on T-two-phase-tmle.shift.declared, whose augmented_declared_shift__gated scores the +0.5 mean. T21 separately checks shift pairs, grid and target. |
| P8 | No registered point row. |
| P9 incremental means and contrasts | Yes, T35 below. A tilt bound cannot identify a stratum. |
| P10 MSM | Yes for other terms. T18 bounded_continuous_projection scores intercept, a and W. The key omits the design columns. |
| P11 learned, P12 optimal | Yes within comparator classes. T44.fold_evaluated non_exceptional and T57.known_regimes contrast_1__declared cover dynamic comparators though the studies tested static arms. Both state the extension, as does T48. |
| P13 CATE, P14 log CRR | Yes for other bases. T49.strata and T50.strata score pooled and stratum coefficients separately (strata_4k_W1_S0__strata and strata_crr_4k_intercept_S0__strata_crr). The rows disclose the wider scope. |

### Report separately, leave labels alone

These fits read supported. Numbers are coverage and SE ratio of the cited
target, with no such numbers for the extra target. Joint bands do not
establish individual coverage.

- T52.scaled_var.one_step.binary, binary_sv_one_step__widened, ATE
  .9545 / 1.0058. Primary scores ATE and EY1. EY0 (.38092 on seed 712,
  n=2,000) also reads supported despite no EY0 score.
- T13 v0_par .9492 / .9810, yet PAF[V=0] (.18731) reads supported.
  T14 v0_ate_crossfit .9546 / .9940, yet pooled ATE (.17811) does too.
  Both use `canonical_stratified_tmle.fit_cleverly`, same n and seed.
  The shared stratified_binary primary is in sample and stratum only.
- T35.strata point_stratified_t_a_v1 .9489 / .9984 for T_a versus natural
  in V=1. The same fit labels all 15 estimates supported, including T_b's
  V=0 mean (3.09491, law_p calibration draw 0, n=4,000).

## Smallest change

1. Add `tests/point_targets.py:scored`. Join StudyRecord.scenarios to
   cleverly performance-tests.csv by scenario, implementation and estimand.
   Respect gates. Join property_cells to positive properties.csv by slug and
   full cell, including failures. `record.properties().declared_cells()`
   supplies estimands for 241/615 passing point cells. Verify defaults.
   For 374 others read scorer maps such as
   `ctmle_oat_per_arm_parametric_properties.CELLS` and
   `two_phase_tmle_properties._placement` with `law.ESTIMAND`.
   Hand-map only opaque names. Check repeated truths on the scored scale.
2. In `placed`, use study settings and support_cases to separate estimators
   and folds sharing a scenario. Keep statistic, arms/reference, intervention,
   stratum or pooled, term and interval. Reuse POINT_SCORED, ratio, band and
   longitudinal checks. A fit can return more than its scorer reads.
3. Add `test_point_placements` to `test_measured_target_inventory.py`.
   Compare scores with explicit citations and reachable labels both ways.
   Pin existing differences by row, target, kind, evidence and reason.
   Place each pass once, including repeats, or list its exact key and reason
   in `UNLICENSED`. Examples are two-phase-tmle
   `reweighted_declared_{shift,case_cohort}__gated` (augmented rows only)
   and known-score-att `{att,atc}_arm_mean_in_sample__correctly_specified`
   (comparison fits). Require evidence for no matching configuration,
   separate assessment or a failed companion gate. Reject stale exceptions
   and promotion of failed cells.

In memory I added P4 to T52.scaled_var.one_step.binary. PAR went from
experimental at classification to supported on `_option_stopping_laws.fit_point`
(seed 712), though `canonical_option_stopping_point.py:181–196,304–305`
scores no PAR. I also replaced T55.stacked's ATC citation with in-sample ATT
(stacked truths .36290 vs 1.66314, `known_score_att_properties.py:135–140`).
All 42 targeted checks passed with both plants. The full suite was out of scope.
Require both to fail, plus T35 V=1 changed to pooled, PAR to PAF, a
bootstrap cell called Wald, and a dropped or twice placed pass.

No production, label, study, artifact or threshold changes. No rerun.
Review the reported extensions separately before deciding whether to narrow them.
