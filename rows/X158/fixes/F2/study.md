# X158-F2 study declaration: the continuous-dose MSM on the integral

Rev 3, 2026-12-07 (design review 1 and the two pilots folded in). Status: draft for study
design review 2 (guide/studies.md step 2). Code:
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
`dose_<link>_n<n>_<scope>_<term>__cell_cubic_density` (the `__` suffix is the kind
`calibration_verdicts` reads, passed as `positive_suffix`; `correctly_specified` would be false,
because the hazard does not contain the binned normal location family):

- links `identity` (outcome `Yc`) and `logit` (outcome `Yd`); scopes `marginal`, `v0`, `v1`, `v2`;
  terms `intercept`, `a`: 16 cells per n;
- n = 8,000, R = 3,200: 16 gating cells (the licence reads these alone);
- n = 2,000, R = 2,000: 16 cells in `DIAGNOSTIC_ROLE` (`property_verdicts.py:2200`), read and
  reported in the row's `limits`, never gating;
- 4 configurations of one fit per replicate (every cell of a configuration reads that fit);
- seeds `stream_seed(STUDY, "property_sample", "interval_calibration", "dose_<link>_n<n>", r)`;
- the fit: in sample (`cross_fit=False`), the correct outcome regression `DoseInteraction(link)`
  (`(A, W, V, A V)`, linear or logistic), the hazard `cell_hazard_learner()` on `(W, V)` with
  **default** density bins (the pooled bin indicators plus, per `(W, V)` cell seen in the fit,
  a cubic in the bin index `b / K`; then `StandardScaler` and `LogisticRegression(C=100,
  max_iter=5000)`; added to `stratified_incremental_msm_properties.py`; why below),
  strata `V`, `nodes_per_piece=4`, `max_iter=100`, `tol=1e-10`, `simultaneous=False`,
  `random_state=0`;
- readings and rules: the study's shared `calibration_verdicts` (coverage of the 95% Wald
  interval and the SE ratio, with the study's margins), exactly as the `msm_logit` calibration
  family reads them, and its controls through `calibration_controls`: the shrunken-SE control
  (`SHRUNKEN_SE_FACTOR`) and the noise control sized by `l2_efficiency_sd` (now the integral's),
  called once per n with that n as `calibration_n`, so the two sizes' controls have their own
  names and seeds.
- per-fit records: `result.extra["msm_quadrature"]["shift"]`; reading: the share of fits above
  0.05 (expected 0: one fit per configuration at seed 7 read 0.000), reported.

**Wrong-outcome robustness cells** (bias only, coverage not expected): family
`double_robustness`, configuration `dose_wrong_<link>`, cells
`dose_<link>_<scope>_a__cell_cubic_density_only`: the outcome regression on `(A, W)` only (omits
`V` and `A V`), the hazard as above, n = 2,000, R = 1,200, the study's union-model bias rule.
It reads whether the density alone carries the slope. The hazard is misspecified, so a
doubly-robust remainder that does not shrink with n is expected; the pilot (about 200 fits)
states the expected bias before the run. **Its control:** the untargeted initial projection
(`initial_projection`, `stratified_incremental_msm_properties.py:586`) on the same fits must fail
the bias rule (the outcome regression omits `V`, so it moves strongly); fit-free.

## Pass probability and what each cell can show

- Coverage MCSE is about 0.005 at R = 2,000 and 0.004 at R = 3,200. The SE ratio's SD is about
  1.6% at R = 2,000; its 99% half-width is about 4.1%, and about 3.2% at R = 3,200.
- Pass probability (normal approximation, about 12 effectively independent cells): a perfectly
  calibrated cell passes with probability 0.936 at R = 2,000, so all 16 pass with about 0.45;
  at R = 3,200 the row passes with about 0.96 at a true SE ratio of 1.00 and 0.89 at 0.99.
- **The TMLE substitution gap is present here, with finite moments** (review 1, oracle-nuisance
  sims): at n = 2,000 the TMLE's SE ratio is 1.5 to 3% below the paired one-step on every slope
  cell and the v2 intercept (identity v2 slope 0.969 against 0.999); at n = 8,000 the cost is 0.5%
  or less. It is A1's mechanism without A1's heavy tail, and it vanishes as 1/sqrt(n). That is why
  n = 2,000 is diagnostic.
- The law: `A | W, V ~ N(0.5 W - 0.4 V, 1)` on the range `[-1.25, 1.25]`, so `1/g` at the
  range's ends is at most about 32 (`a = -1.25`, mean 1.0) and the clever covariate has all
  moments (a normal density bounded below on a bounded range). This is not A1's regime
  (unbounded `1/g` with an infinite fourth moment), which the design review should confirm.
- **The logit pilot (review 1, 85 fits) departed at n = 2,000; extended, it was mostly noise.**
  188 paired draws at n = 2,000 with the registered sieve hazard `hazard_learner(2)` and with the
  true density on the same draws: slope SE ratios 0.96 to 0.97 (was 0.85 to 0.91), pooled SD of z
  1.034; the empirical SDs of the two arms agree within 2% in every cell, and an influence
  curve corrected for the outcome regression's estimation moves the SE by under 0.015. What
  remains: (a) the small TMLE substitution gap above; (b) **the sieve inflates the reported SE in
  V = 2** by 9 to 13% at n = 2,000 and 13 to 19% at n = 8,000 (it underestimates `g` by up to
  40% in V = 2's low tail, and this does not shrink with n). That would read a "conservative" red
  at R = 3,200.
- **So the family uses a hazard whose error shrinks with n** (pilot, paired with the true-density
  arm on the same draws). The per-cell cubic `cell_hazard_learner()`: at n = 8,000 (logit,
  R = 50) the mean reported SE is within 1 to 2% of the true-density arm in every cell (sieve:
  +13 to +18% in V = 2, -5 to -8% in V = 0) and the empirical SDs match within 2%; pooled
  coverage 0.958. At n = 2,000 (logit R = 150, identity R = 60) the SE is within 0.5 to 3.7%
  of the true-density arm's. Its 1/g-weighted mean |log ratio| falls with n in every stratum
  (V = 2: 0.13 to 0.07; sieve 0.13 to 0.10). A saturated cell-by-bin hazard, which contains the
  binned truth, was unstable (pooled coverage 0.889 at n = 2,000, 3 to 8 rows per bin in the
  smallest cell), and a smoothed saturated one was slower and noisier.
- **Its n = 2,000 limit.** In 7 of 150 logit fits at n = 2,000 the cell (W = 0, V = 2) (about 90
  rows) has no dose above about 0.9, and the cubic's density collapses at the top doses (node
  ratio down to 0.003). The cells' aggregate readings are unaffected (SE and SD within 1 to 3% of
  the true-density arm); none of 50 fits at n = 8,000 fall below a ratio of 0.3. Another reason
  n = 2,000 is diagnostic.
- One fit per (link, n) at seed 7: max |z| over the 8 coefficients 2.37, 1.63, 2.13, 1.57;
  quadrature shift 0.000 everywhere.

**Licensing rule (declared now).** Rows key neither n nor coefficient, and one red cell in a
row's configuration makes its whole Wald kind experimental (`SHORTFALLS`,
`_support_rows.py:2727-2737`). So per link: `T16.dose_<link>` regains a licensed Wald interval
only if all 16 of its n = 8,000 cells and their controls pass. The row then says "calibrated at
n = 8,000", as T39 does (`_support_rows.py:880-882`), with a `limits` sentence giving the
n = 2,000 readings. Any n = 8,000 red leaves the row point-only (X158-F1), with the red cell's
owner named.

**Finite-sample-red reading (declared now).** An n = 2,000 cell whose SE ratio or coverage falls
outside the rule while its n = 8,000 cell passes reads as the finite-sample substitution gap
above, and is reported in the row's `limits`. An n = 8,000 cell whose coverage exceeds the upper
margin with an SE ratio above one reads conservative: it still fails the rule and is reported as
such.

## Runtime

Measured on the branch with the sieve (one core, idle): n = 2,000 about 2.0 to 2.2 s per fit
(`K` = 576 arms), n = 8,000 about 12 s (identity) and 18 s (logit) (`K` = 828). Under load the
cubic hazard took 0.7 times the sieve's time (3.1 s against 4.5 s at n = 2,000; 20 s against
31 s at n = 8,000), so the table's sieve figures bound the calibration rows.

| part | fits | core-hours |
| --- | --- | --- |
| regenerate `continuous_*` (6 bins, n = 2,000) | 2 x 2,000 | about 2 |
| calibration n = 2,000 | 2 x 2,000 | about 2.5 |
| calibration n = 8,000 | 2 x 3,200 | about 27 |
| wrong-outcome, n = 2,000 | 2 x 1,200 | about 1.5 |

About 33 core-hours plus load: a cloud runner, hourly checkpoints pushed to the branch, resume
from checkpoints after a restart, foreground polling (project instructions).

**Implementation note.** The study's dispatch (`_draw`, `_cells_of`, `_fit_replication`,
`stratified_incremental_msm_properties.py:644-700`) keys L2 on the `continuous` prefix; the
`dose_*` configurations join it.

## Settled in design review 1

- In-sample fitting is right: `point_row` keys `splitting=("in_sample",)`, `Q` is a fixed
  parametric model, and the hazard is fit without `Y`, so its overfitting enters only through a
  conditionally mean-zero term. The caveat is that the sieve does not converge to `g`; the pilot
  reports its error.
- Law and truths: `1/g` is at most 31.5 on the range and every moment of the weights is finite.
  Population Kish of `1/g` per stratum: 570, 391, 255 at n = 2,000; 2,279, 1,564, 1,018 at
  n = 8,000.

## Questions for design review 2

1. Is the per-cell cubic hazard the right choice for a calibration claim on this law, given it
   is not `correctly_specified` and has a known n = 2,000 limit?
2. Do the regenerated `continuous_*` cells (part 1, still the sieve with 6 bins, as registered)
   and the new family (the cubic hazard) sit together coherently in one study?
