# X158-F2 study declaration: the continuous-dose MSM on the integral

Rev 1, 2026-12-07. Status: draft for study design review 1 (guide/studies.md step 2). Code:
cleverly-tmle branch `claude/x158-f2` (part A, implementation review running). Study:
`canonical-stratified-incremental-msm` (`tests/studies/canonical_stratified_incremental_msm.py`,
`tests/studies/stratified_incremental_msm_properties.py`), law L2 of
`tests/studies/stratified_alternating_law.py`.

## What moves and why

Part A changes the continuous-dose estimand from a trapezoid sum over `doses=` to the integral
over `[doses[0], doses[-1]]` ([plan.md](plan.md)). Two things follow for this study.

- **The L2 truths moved** (committed on the branch with a law test): the identity truths are
  unchanged to 1e-12 (the identity model is correctly specified inside each stratum); the logit
  truths move by up to 8e-4; `l2_efficiency_sd` moves under both links. The fast tier's
  `test_method_evidence.py::TestPropertyTruthsAreTheDeclaredLawsOwn` is red on the committed
  `continuous_logit_*` truths until they are regenerated.
- **The rows are uncalibrated.** X158-F1 (#1030) withdrew the interval on `T16.dose_*`: the
  only dose cells are bias-only robustness cells. A licensed interval needs calibration cells.

## Part 1: regenerate the existing dose cells (no declaration change)

`double_robustness/continuous_<link>_<scope>_<term>__outcome_correct`, both links, marginal and
the three strata, both terms: 16 cells, n = 2,000, R = 2,000, the declared seeds
(`stream_seed(STUDY, "property_sample", "double_robustness", "continuous_<link>", r)`), the
declared fit (`fit_dose`: in sample, `DoseInteraction(link)`, `logistic()` hazard, 6 density
bins, strata `V`), the declared union-model rule. Only the estimand and truths change.
`nodes_per_piece` is the default, 4.

## Part 2: the dose calibration family (new, declared now)

**Family** `interval_calibration`, configuration `dose_<link>_n<n>`, cells
`dose_<link>_<scope>_<term>__n<n>`:

- links `identity` (outcome `Yc`) and `logit` (outcome `Yd`); scopes `marginal`, `v0`, `v1`, `v2`;
  terms `intercept`, `a`: 16 cells per n;
- n = 2,000 and 8,000, R = 2,000 each: 32 cells, 4 configurations of one fit per replicate
  (every cell of a configuration reads that fit);
- seeds `stream_seed(STUDY, "property_sample", "interval_calibration", "dose_<link>_n<n>", r)`;
- the fit: in sample (`cross_fit=False`), the correct outcome regression `DoseInteraction(link)`
  (`(A, W, V, A V)`, linear or logistic), the registered dose study's sieve hazard
  `tests.studies.dose_response.hazard_learner(2)` on `(W, V)` with **default** density bins,
  strata `V`, `nodes_per_piece=4`, `max_iter=100`, `tol=1e-10`, `simultaneous=False`,
  `random_state=0`;
- readings and rules: the study's shared `calibration_verdicts` (coverage of the 95% Wald
  interval and the SE ratio, with the study's margins), exactly as the `msm_logit` calibration
  family reads them, and its controls through `calibration_controls`: the shrunken-SE control
  (`SHRUNKEN_SE_FACTOR`) and the noise control sized by `l2_efficiency_sd` (now the integral's).
- per-fit records: `result.extra["msm_quadrature"]["shift"]`; reading: the share of fits above
  0.05 (expected 0: one fit per configuration at seed 7 read 0.000), reported.

**Wrong-outcome robustness cells** (bias only, coverage not expected): family
`double_robustness`, configuration `dose_wrong_<link>`, cells
`dose_<link>_<scope>_a__treatment_correct`: the outcome regression on `(A, W)` only (omits `V`
and `A V`), the sieve hazard as above, n = 2,000, R = 1,200, the study's union-model bias rule.
It reads whether the density alone carries the slope.

## Pass probability and what each cell can show

- Coverage MCSE at R = 2,000 is about 0.005; the SE-ratio interval is about +-1.6%.
- The law: `A | W, V ~ N(0.5 W - 0.4 V, 1)` on the range `[-1.25, 1.25]`, so `1/g` at the
  range's ends is at most about 32 (`a = -1.25`, mean 1.0) and the clever covariate has all
  moments (a normal density bounded below on a bounded range). This is not A1's regime
  (unbounded `1/g` with an infinite fourth moment), which the design review should confirm.
- Known red risk: the logit slope in stratum 2 (about 400 rows at n = 2,000) under-reports
  its SE in the arm MSM family (`X8-logit-small-stratum`, owner named in the study's
  docstring); the dose family's `dose_logit_v2_a__n2000` may share it. At n = 8,000 the same
  stratum has about 1,600 rows, where the arm family calibrates.
- One fit per (link, n) at seed 7: max |z| over the 8 coefficients 2.37, 1.63, 2.13, 1.57;
  quadrature shift 0.000 everywhere.

**Licensing rule (declared now).** `T16.dose_identity` and `T16.dose_logit` regain a licensed
Wald interval only for a (link, scope, term) whose n = 8,000 and n = 2,000 calibration cells
both pass. A cell red at n = 2,000 only, with n = 8,000 passing, licenses the interval with a
minimum-n of 8,000 for that scope on the row. Anything else stays point-only (X158-F1), with the
red cell's owner named.

## Runtime

Measured on the branch (one core, idle): n = 2,000 about 2.0 to 2.2 s per fit (`K` = 576
arms), n = 8,000 about 12 s (identity) and 18 s (logit) (`K` = 828).

| part | fits | core-hours |
| --- | --- | --- |
| regenerate `continuous_*` (6 bins, n = 2,000) | 2 x 2,000 | about 2 |
| calibration n = 2,000 | 2 x 2,000 | about 2.5 |
| calibration n = 8,000 | 2 x 2,000 | about 17 |
| wrong-outcome, n = 2,000 | 2 x 1,200 | about 1.5 |

About 23 core-hours plus load: a cloud runner, hourly checkpoints pushed to the branch, resume
from checkpoints after a restart, foreground polling (project instructions).

## Questions for the design review

1. Is in-sample fitting right for a calibration claim with a parametric (sieve-logistic) hazard
   whose bin count grows with n, or should the family cross-fit, as the registered dose curve
   does?
2. Is the licensing rule (both n pass, or n = 8,000 with a minimum-n) consistent with how other
   rows state a minimum n?
