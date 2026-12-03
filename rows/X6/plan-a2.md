# X6 (a2) plan: a corrected interval at the first quartile

Rev 7, 2026-12-02 (rev 6 added 4.6: changes from the design review, declared before any run; rev 7 adds 4.6 item 10, the changes after the pilot and before any primary fit).

Planner: cloud thread "Continue X6 part (a2)" (h3vi15). Code cited at cleverly-tmle `3950cfd5`
(main after #974). This file is the plan of part (a2) only; `rows/X6/plan.md` (rev 8) holds the
rest of X6 and its diagnosis of part (a) (2.1.2 to 2.1.6), which this plan does not repeat.
**[derivation]** marks this plan's own reasoning.

## Summary

The default interval of a `ContinuousSurvivalTMLE` risk and risk difference becomes a Student t
interval on its shipped scale (logit for a risk, identity for a difference), at the moment degrees
of freedom of the estimate's own influence curve, $\nu = \max(\texttt{small\_sample\_df}, 5) =
\max(2/r^2, 5)$ with $r$ = `variance_rel_sd`. The standard error does not change (still the
switched variance). Ratios and restricted means take it only if the new study's readings on their
rows pass (1.1).

The t is an empirical widening indexed by sparsity: $\nu$ is small where few observations carry the
estimate's variance, and the interval widens there. The committed fits do not establish a mechanism
for it (2.3). What they show is that it beats any single widening factor of the same width. Over
every risk and difference row outside heavy weights, at all three times, mean
$|\mathrm{cov} - 0.95|$ is 0.0059 for the t against 0.0075 for the best global factor (1.03). About
half of the gain is that the t widens early more than late: a factor per quartile, fitted on these
same fits, gets 0.0009 of the 0.0017, and the t's gain beyond time is the other 0.0008 (99%
interval 0.0001 to 0.0014) (2.2). The claim is therefore "beats a constant widening"; a factor per
quartile is not a rule a user could apply, because how much to widen at each time depends on the
law, which the t reads from the data. Those fits chose the candidate, so a new study on held-out
laws decides whether it ships, against a comparator of the same width on the same rows and a
placebo with the same widths and no allocation.

| step | what | where it runs |
| --- | --- | --- |
| PR A2 code | the t reference on a continuous-survival estimate, its propagation through derived estimates, and every reporting site | cloud |
| study | new `continuous-survival-early-interval`: held-out laws, the 4,000-unit cell, ship rule against a width-matched comparator, share-floor read | after the pilot, per `guide/studies.md` |
| records | the variance study's readings recomputed from its committed rows (floors frozen); the records that store no $r$ regenerated; both audit screens refreshed (5) | local queue for `continuous-time-survival`, cloud for the rest |

## 0. Sources and evidence read

- Code (first-hand at `3950cfd5`): `src/cleverly/inference/influence.py` (`satterthwaite_df`
  902-950, `_small_sample_df` 1388-1395, `effective_df` 1406-1420, `interval_scale` 1423-1440,
  `_range_scale` 1442-1465, `_interval_limits` 1751-1790, `_plugin_wald_test` policy and range
  branches 1868-1885, `to_frame` `effective_df` 2174, `interval_reference` 2544 and 2733-2755,
  `make_estimate` 2802 (its construction at 3094) and `median_estimates` 3248 (built at 3395)); `src/cleverly/inference/results.py` 763, 915,
  1497 (generic combinators); `src/cleverly/inference/_summaries.py:104, 259, 283` and
  `src/cleverly/_summary/_estimates.py:164, 201-211` (reporting keyed on `"skew_t"`);
  `src/cleverly/inference/sparse.py` 1-50; `src/cleverly/inference/delta.py:420-480`;
  `src/cleverly/survival/result.py` (`build_estimates` 947, `build` 1027-1049, `_TargetedRisks`
  1165, `_derive` 1238-1279, stored-RMST negation 1884); `src/cleverly/survival/longitudinal_result.py:29, 361`
  (`ContinuousLongitudinalResult` inherits `_TargetedRisks`).
- Docs: `docs/technical-reference/continuous-time-survival.md` 186-292;
  `docs/technical-reference/inference.md` 39-220;
  `docs/technical-reference/method-evidence/continuous-survival-variance.md` 155-245;
  `docs/roadmap.md:779` (X6 (a2)).
- Committed data: `tests/canonical/continuous_survival_variance/variance-rows.csv.gz` (per fit:
  estimate, IC, PV and oracle SEs, `variance_rel_sd`; 5 cells, 6,000 fits each; risks and
  differences only, 6 targets at 3 times); `continuous_survival_bootstrap/early-time.csv`;
  `continuous_survival_bootstrap_cross_fitted/calibration.csv`;
  `tests/canonical/interval-audit-screen.csv` and `asymmetric-audit-screen.csv`.
- Literature, as `docs/references.md` records it (read first-hand by earlier threads; not re-read
  here): Fay and Graubard (2001) Appendix A (the moment df `small_sample_df` computes); Kauermann
  and Carroll (2000, SFB 386 DP 189) Theorem 2 (the normal interval's coverage loss from the noise
  of a sandwich variance); Brown, Cai and DasGupta (2001); DiCiccio and Efron (1996) display 6.6.
  References.md states that no source derives the moment df for an influence-curve estimator.
  None of these sources covers an estimate whose SE is correlated with it, which is the case here
  (2.1); the t is not claimed from them (2.3).

Exploratory scripts and outputs: `rows/X6/exploratory/a2/` (run against a cleverly-tmle checkout
at `3950cfd5`; `pip install scipy pyarrow`); the plan review's checks are in `review/`. Every t
in them applies the floor of 5.

## 1. Scope

### 1.1 What ships, if the study's ship rule passes (4.2)

- Every risk and risk difference of a `ContinuousSurvivalTMLE` result, and `contrast()` of them,
  takes the t reference at $\nu = \max(\texttt{small\_sample\_df}, 5)$ of its own curve, on the
  scale it uses today: logit for a risk (inside $(0, 1)$ as now), identity for a difference.
- Ratios (log scale) and restricted means (range-logit), stored or from `ratio()`, `rmtl()` and
  `rmst()`, take it only if the study's clause on their rows passes with its declared power (4.2);
  otherwise they keep the normal reference, and the docs say why.
- `std_error`, `variance_source`, the switched variance and the support inputs do not change.
  `effective_df` reports $\nu$, `to_frame()` carries it, `summary()` prints the df column, and the
  interval wording names the t (3.1).
- The test inverts the interval, as on every asymmetric interval.
- `variance="influence_curve"` takes the same t, for one rule per estimator. On the committed fits
  the IC SE with the t meets the coverage clause at 13 of 24 non-V2 first-quartile rows; the study
  reports that variant (4.1), and the docs state that the influence-curve path's first quartile
  has no calibration evidence.
- A bootstrap interval (`bootstrap_interval=`) is unchanged.
- The share floor falls from 0.40 to 0.25, and no lower, only under 4.3 (predicted not to).

### 1.2 Out of scope

- The heavy-weight shortfall (V2): the switched SE ratio there is 0.84 to 0.86 and the oracle SE
  covers 0.95 to 0.98, a standard-error problem that no reference distribution repairs. The t
  lifts V2's first-quartile rows by 0.02 to 0.04 and leaves three near 0.88 to 0.91. The study
  measures it again on a held-out heavy-weight cell (W5, reported); the roadmap entry keeps it open
  with the new number. No label detects heavy weights.
- `ContinuousLongitudinalTMLE` and the discrete-grid survival fits: bit-identical (3.1, 6).
- The band: unchanged (3.3).

## 2. Theory and the screen

### 2.1 What the committed fits show

On the 6,000 fits per cell of `continuous-survival-variance`, at treated cause 2 at the first
quartile (about 9.5 to 16 expected events), with the switched SE $s$ (`explore2.out`,
`explore3.out`, `review/check1.py`, `review/check2.py`):

- With the true SD in place of $s$, the identity Wald interval covers 0.949 to 0.952 in every cell
  but V2; the logit interval at the true SD covers 0.914 to 0.932. The estimate's law is close to
  normal on the identity scale, and the logit map misfits it.
- With $s$, the identity interval covers 0.870 to 0.903 with one-sided misses (estimate too low
  0.08 to 0.11, too high 0.02 to 0.05). Estimate and SE correlate at 0.68 to 0.77: a draw with few
  early events has a low risk and a low SE.
- The shipped logit interval covers 0.920 to 0.931. The predictable variation is the reported SE
  in 64% to 72% of these fits.

### 2.2 Candidates screened on the committed fits

Under the variance study's calibration rule (SE ratio's 99% interval inside (0.93, 1.07),
coverage's inside (0.92, 0.98)), with a t interval's SE ratio read at its effective width
$q_\nu s / z$ in the first two count columns (`explore5.out`); the third column reads the coverage
clause alone (the t leaves $s$ and so the SE-ratio clause unchanged):

| candidate | first-quartile rows passing, excluding V2 (24) | passing, all 30 | coverage clause alone, excluding V2 | median/upper rows passing (60) |
| --- | ---: | ---: | ---: | ---: |
| shipped (switched SE, logit risks, identity differences) | 19 | 21 | 21 | 54 |
| influence-curve SE, shipped scales | 10 | 10 | | 37 |
| switched SE + t($\nu$), shipped scales (**chosen**) | 9 at effective width | 10 | **24** | 47 at effective width; 57 on the coverage clause |
| influence-curve SE + t($\nu$) | 8 | 10 | 13 | 47 |

Against one global factor on the shipped interval, over the 24 first-quartile and 48 later rows
outside V2 (`explore7.out`; mean width relative to the shipped interval):

| interval | first quartile: min coverage, mean $\lvert c - 0.95\rvert$, width | later rows: min coverage, mean $\lvert c - 0.95\rvert$, width |
| --- | --- | --- |
| shipped | 0.920, 0.0148, 1.000 | 0.932, 0.0063, 1.000 |
| t($\nu$) | 0.934, **0.0090**, 1.061 | 0.940, **0.0044**, 1.026 |
| global 1.038 (the t's mean critical value) | 0.929, 0.0113, 1.038 | 0.938, 0.0057, 1.038 |
| global 1.06 | 0.936, 0.0098, 1.060 | 0.943, 0.0083, 1.060 |
| global 1.10 | 0.944, 0.0118, 1.100 | 0.952, 0.0147, 1.100 |

A finer scan (`review/c1.py` of the repeat review, kept in `exploratory/a2/review2/`) reaches 0.0095
on the first-quartile family at factors 1.07 to 1.08, against the t's 0.0090, a gap 6,000 fits per
cell does not resolve. Over every row at all three times the t reads 0.0059 against the best global
factor's 0.0075 (1.03), and the clause matched on those rows passes on the committed fits
(difference 0.0017, 99% interval 0.0010 to 0.0022). A placebo that permutes the fits' critical
values across fits and rows reads 0.0112 to 0.0116 on the first-quartile family, against the t's
0.0090.

Readings that decide the choice:

- **Chosen: switched SE + t.** Treated cause 2 at the first quartile covers 0.943 to 0.954
  (shipped 0.920 to 0.931; 0.943 to 0.955 in `review2/c1.py`), where the global factor of the same mean width reads 0.929 to 0.940.
  Every other first-quartile row outside V2 covers 0.934 to 0.972. Mean risk-scale width rises 13%
  to 23% at treated cause 2 (`explore4.out`, `review/check4.py`), 3% to 10% at most other
  first-quartile rows, 1% to 6% at later rows, and by at most 3.8% where an estimate reads
  supported today ($r \le 0.2458$, $\nu \ge 33$).
- Within one row a constant factor of the t's mean width covers as well as the t
  (`review/check1.py`). Within the first quartile so does a constant; at the median quartile the
  t does slightly better (0.0014, 99% interval 0.0002 to 0.0019) (`review3/c4.py`). A factor per
  quartile with the t's mean width gets about half of the t's gain over one global factor (0.0009,
  99% interval 0.0003 to 0.0013); the other half, 0.0008 (0.0001 to 0.0014), is the t's gain beyond
  time. The t's mean factor at the first quartile ranges from 1.048 to 1.080 across cells, so a
  factor per quartile would have to be fitted for each law.
  The t needs no tuning: it widens where the curve is sparse, which on these laws is mostly early,
  while a factor per quartile would have to be fitted for each law.
- Over-coverage: the highest row reads 0.972 (V3 control cause 2, 0.963 shipped), inside the 0.98
  ceiling. It is width without benefit, and the study reports it (4.1).
- The t is needed on the logit scale: on the identity scale treated cause 2 covers 0.906 to 0.929
  (`explore6.out`).
- Wilson inversion at an effective sample size $\hat F(1-\hat F)/s^2$ moves the misses to the other
  side (treated cause 2 0.908 to 0.927); MOVER differences from it read 0.896 to 0.934
  (`explore3.out`). Rejected.
- The skew-widened t (acceleration on top of the t) needs each fit's curve; it is a reported
  variant in the study, and enters only if it beats the t under the same rule.
- A df for the switched variance itself would track the reported SE better (2.1: PV in 64% to 72%
  of fits), but the predictable variation has no moment df in the library or in a source read; not
  pursued.
- The full-refit BCa interval (part (d)) covers treated cause 2 at 0.950 in sample and
  cross-fitted, but 0.927 to 0.931 at control cause 2 and the cause-2 difference cross-fitted, at
  500 refits a fit; a bootstrap-t is the second-order candidate, also at refit cost. Neither can be
  the default without refits; both stay the experimental options of part (d).

### 2.3 What is claimed

Asymptotic validity is unchanged: $\nu$ grows like $n$, so the t interval approaches the Wald
interval. The finite-sample claim is the study's measured coverage on held-out laws and the label
it sets, nothing more. The moment df models the noise of a variance estimate independent of the
estimate (Fay and Graubard; Kauermann and Carroll); here the two are correlated (2.1), part of the
t's gain repairs the logit map's misfit (2.1, first point), and under the influence-curve path the
t meets the coverage clause at only 13 of 24 rows. So no mechanism is claimed: the docs describe
the t as a widening that grows as fewer observations carry the estimate, with the measured
coverage.

## 3. Code (PR A2)

### 3.1 The reference and its propagation

`_range_scale` returns `None` when `reference_df` is set (`influence.py:1461`), and
`_interval_limits` passes `df=None` on the range-logit path (1767-1773), so a t on a risk needs a
change in the shared core. Every other estimator stays bit-identical:

- A frozen field on `ParameterEstimate`, `curve_t_reference: bool = False` (name settled in the
  implementation review). When true:
  - `effective_df` returns `max(small_sample_df, 5)`, `None` when the curve is missing;
  - `_interval_limits` passes that df on the range-logit, identity, log-ratio and transform paths;
    `_range_scale` keeps the range-logit scale;
  - `_plugin_wald_test` passes it in the policy branch (1868-1876) and the range branch
    (1878-1885), and the p-value inverts the interval as `skew_t` does (the branch at 1868 keys on
    `_mover_arms` or `_skew_reference`; the t joins it);
  - `interval_reference` returns the t df on `range_logit` (2752-2755, docstring 2544).
- `interval_scale` keeps its names (`"range_logit"`, `"identity"`, `"log"`) so the band and
  containment rules that key on them do not change. The reporting sites read the flag (or
  `effective_df` on an unclustered estimate) instead of `interval_scale == "skew_t"`:
  `_summary/_estimates.py:164, 201-211` (df cell and column), `inference/_summaries.py:104, 259,
  283` (interval and test wording), `influence.py:2174` (`to_frame` `effective_df`).
- **Setting.** `make_estimate` (2802) gains the keyword. `build` (1027-1049) sets it by target, not
  by scale (restricted means are built as `"level"` and `"difference"` too): on every risk and risk
  difference ($q < K$), and on the restricted-mean targets ($q \ge K$) and stored ratios only when
  the module constant `CURVE_T_FUNCTIONALS` is true, which PR A2 sets from the study's 4.2
  reading. The stored-RMST negation (1884-1896) copies it from `stored`. `_ratio` (around
  `result.py:1436-1446`, after `_derive`) and `rmtl()`/`rmst()` clear it on their output unless
  `CURVE_T_FUNCTIONALS`.
- **Copying.** Each combinator passes "every input carries it": `smooth_contrast`
  (`inference/results.py:668`, built at 763), `transform_estimate` (842, built at 915),
  `ratio_contrast` (1383, built at 1497) and `median_estimates` (`influence.py:3248`, built at
  3395); `_difference_of_means` (`results.py:772-797`) uses `replace` and keeps it. `_derive`'s
  switched rebuild (`survival/result.py:1261-1279`) forwards `derived`'s value, as it forwards
  `outcome_family`. Nothing is set in `_derive`, which `ContinuousLongitudinalResult` inherits
  through `_TargetedRisks`, so a longitudinal result never gets it. A derived ratio or restricted
  mean clears it unless `CURVE_T_FUNCTIONALS`.
- **The test object.** `WaldTest` gains the df of the t it inverts; `_plugin_wald_test` fills it
  (`influence.py:1897-1907`) and `to_dict` (616-618) emits it, and `_summaries.py:255-260, 280-285`
  read it, so the wording names the t.

### 3.2 Support and floors

No change to `support()` in PR A2. `MEASURED_REL_SD` (0.2458), `SHARE_FLOOR_DEFAULT` (0.40) and
`MEASURED_N` (500) stay frozen: the variance study's readings are recomputed under the t for its
record (5), but a floor moves only through the held-out study's rule in 4.3, declared before it
runs. A floor read again on the fits that chose the t would be a post-data change of a gate.

### 3.3 The band

The band's critical value $\hat c$ and half-widths stay. Its slice contains the pointwise interval
only when $\hat c \ge q_\nu$; at the sparsest first-quartile rows $q_\nu$ reaches $t_{0.975,9}
= 2.26$. `continuous-time-survival.md` states the non-nesting, as `inference.md` does for `skew_t`
members (1196-1212).

### 3.4 Plots, assessment and operations

| operation | effect | test |
| --- | --- | --- |
| `curve()`, the curve and forest plots, anything reading `ci` | wider early intervals | the exact-law test (6) through `curve()`; plot matrix entries unchanged |
| `summary()`, `to_frame()`, `to_dict()` | df column, `effective_df`, interval wording | reporting tests (6) |
| test and p-value, `CoverageStudy` (`_plugin_wald_test`) | inverts the t interval | p-value inversion test (6) |
| `interval_reference`, sensitivity limits | read the t at their end point | a sensitivity-limit test at no confounding equals `ci` |
| E-value of a ratio | reads its `ci`; changes only if ratios take the t; `evalue-limit-coverage` has no continuous-survival row, so the limit keeps its descriptive sentence | the E-value test reads the shipped `ci` |
| placebo and subset refuters | read `psi` and SE: unchanged | none needed; stated in the docs |
| negative-control refit's Wald test (`refute.py:6882`) | moves with the test | the refuter-calibration regeneration's primary phase (5) |
| band | unchanged; non-nesting stated (3.3) | existing band tests |
| assessment notes | unchanged | none |

## 4. Study `continuous-survival-early-interval` (new)

A sketch for the plan review; the declaration and its design review follow the implementation, as
for every study (`guide/studies.md`).

### 4.1 Cells, declared before any fit on them

None of V1 to V7 is reused: they chose the candidate.

| cell | law | why | role |
| --- | --- | --- | --- |
| W1 | base law with cause 1 rare (cause-1 intercept lowered so the treated cause-1 count by the first quartile is about 10), times re-read as that law's quartiles | a sparse cell in the other cause, and the other arm's weights | gated |
| W2 | base law with a steeper early hazard (Weibull shape change) and heavier administrative censoring | another sparsity profile over time | gated |
| W3 | base law at 4,000 units (plan.md rev 4's V6) | the gain should shrink as $\nu$ grows, with no harm | gated |
| W4 | W1's law at 500 units | the size floor | gated |
| W5 | a held-out heavy-weight law (treatment probability nearer the bound than V2's) | the out-of-scope shortfall, measured again | reported |

Each fit is the default cross-fitted fit, with restricted horizons at all three target times, so
every cell reads at each of its three times every risk, every difference, the risk ratio, the RMST
and the RMTL. Nuisances: the laws are built so a declared member of the default library holds each
hazard and the treatment model (Cox for W2's Weibull change, logistic for W5's propensity), which
makes the default fit the correctly specified arm that gates (`guide/studies.md`, "Nuisances in
estimator studies"); the record reports the nuisance error. No label reads a learner.

Variants read on the same fits:

- **t** (the candidate): switched SE, t($\nu$), shipped scales.
- **shipped**: switched SE, normal reference.
- **width-matched comparator**: the shipped interval at one global factor equal to the t's mean
  $q_\nu / z$ over the fits and rows of the benefit family (every gated risk and difference at all
  three times), fixed from the pilot and written into the declaration before the run.
- **placebo**: the t's critical values permuted across the fits and rows of that family, with a
  declared seed: the same widths, no allocation.
- reported: a time-indexed comparator (the t's mean $q_\nu / z$ per quartile); IC SE with t;
  skew-widened t; for each row, the mean width ratio of the t to the shipped interval.

### 4.2 Ship rule

All clauses read the gated cells W1 to W4. $E(\cdot)$ is the mean of $|\mathrm{cov} - 0.95|$ over
a family's rows, on each target's inference scale; paired 99% intervals resample fits, all rows of
a fit together. The pilot computes every power at the run's size (the resampled $E$ is slightly
biased near 0.95, so power read at another size would mislead).

- **Benefit against the comparator:** over every gated risk and difference row at all three times
  (the family the comparator's width is matched on), the paired 99% interval of
  $E(\text{comparator}) - E(t)$ lies above 0. A widening of the same width spread evenly cannot
  pass it. A factor per quartile would pass it too on the committed fits (2.2); it is reported,
  not gated, because it is fitted per law and is not a rule a user can apply.
- **Benefit against the shipped interval:** over the first-quartile risks and differences, the
  paired 99% interval of $E(\text{shipped}) - E(t)$ lies above 0.
- **Harm:** at no row, at any time, of a risk, difference, ratio, RMST or RMTL does the t
  interval's 99% coverage interval lie wholly above 0.98 while the shipped one's does not; and over
  the median and upper-quartile risks and differences the 99% upper bound of
  $E(t) - E(\text{shipped})$ is at most 0.005.
- **Ratios and restricted means:** they ship the t (`CURVE_T_FUNCTIONALS`) only if their rows pass
  the harm clause and, over their rows at all three times, the 99% upper bound of
  $E(t) - E(\text{shipped})$ is at most 0.005, with power at least 0.90 at the run's size when the
  true difference is 0. Below that power they keep the normal reference.

Controls (each must behave so, or the run is void). Where a control must fire, the pilot computes
its power at the run's size and the declaration states it (at least 0.90; if it falls short, the
size rises):

- **Placebo control:** the benefit-against-the-comparator clause, with the placebo in place of the
  t, must fail, and the t must beat the placebo: the paired 99% interval of
  $E(\text{placebo}) - E(t)$ over the same family lies above 0, with power 0.90. On the committed
  fits, over every row at all three times, the placebo reads 0.0075, the comparator 0.0076 and the
  t 0.0059; $E(\text{placebo}) - E(t)$ is 0.0016 (0.0009 to 0.0022).
- **Coverage control:** the t at $0.85\,s$ must fail the coverage clause at treated cause 1 at the
  first quartile in W1 (the sparse cause) and at treated cause 2 at the first quartile in W2 (the
  base law's sparsest cell).
- **Harm controls:** a per-row factor that puts the pilot's coverage at 0.995 at the row with the
  highest shipped coverage must fire the first harm part there; its power is computed at the
  pilot's lower 90% bound on that coverage, not at the point estimate. Global factor 1.10 reads the later-row part (0.0147 against the shipped 0.0063
  on the committed fits); it is an instrument check that the clause computes, not a power
  statement.

### 4.3 The share floor

Declared before the run: if every first-quartile risk and difference of W1 to W4 passes the
calibration rule, with the coverage clause read on the t interval and the SE-ratio clause read on
$s$ (the variance study's clauses, no margin changed), `SHARE_FLOOR_DEFAULT` falls to 0.25 and no
lower. Otherwise it stays at 0.40. A row conservative on coverage (above 0.98 by its 99% bound)
counts as failing, and red rows gate nothing (`guide/studies.md`, "Red cells"). The plan predicts
it stays at 0.40: on the committed fits the SE-ratio clause fails at treated cause 2 in three cells
(switched SE ratio 0.933 to 0.947, 99% lower bounds below 0.93).

### 4.4 Sizing and cost

A pilot of 1,000 fits per cell fixes the comparator factor and sizes the run: the smallest multiple
of 400 at which each benefit clause, the functionals clause and each control reaches power 0.90,
and the share-floor family 0.95 family-wise, as in the variance study. The variance study ran 6,000 fits per cell at about 90
CPU-h for five 1,000-unit cells; W3's 4,000 units cost 4 to 5 times a 1,000-unit fit, and the
three restricted horizons add to the functionals study's cost per fit. Estimate before the pilot: 150 to 300
CPU-h. Where it runs follows `guide/studies.md` once the pilot measures it.

### 4.5 Linear remainder

The estimator and its influence curve are unchanged; the remainder statement is the shipped
estimator's (plan.md 2.7).

### 4.6 Rev 6: changes from the design review, declared before any run

The implementation and the design review (`design-review-a2.md`, `impl-review-a2.md`) changed the
study as follows. Each is declared in `regenerate.py` and the readings module before any pilot or
primary fit, and supersedes the text above where they differ.

1. **Placebo roles.** The placebo permutes the t's critical values within each cell's benefit
   family (a permutation across cells credited the t for widening by sample size). "The placebo
   fails the benefit-against-the-comparator clause" is reported, not a control: random widths of
   the same mean cover a little closer to 0.95 than one constant width (Jensen), so a large run can
   resolve the placebo past the comparator. "The t beats the placebo" moves into the ship rule:
   a df-shuffled candidate passes the comparator clause, and only this clause stops it. A
   permutation within cell and target time is reported.
2. **Global factor 1.10** is reported (an instrument reading of the later-row clause), not a
   control.
3. **Harm split.** The harm clauses on ratios and restricted means sit in the functionals rule, so
   a harm there keeps them on the normal reference without blocking the risks.
4. **Laws.** W1's cause-1 intercept falls by 1.8 (not 2.4; times 0.7, 1.77, 3.75). W4 reads its
   own law, intercept 1.0 lower (times 0.63, 1.57, 3.25), at 500 units. Every arm and cause of
   every cell expects at least 7 observed events by the first quartile (a design test). A 40-draw
   smoke pilot on the rev 5 laws lost about 2.5% of W1 and W4 fits to an arm without an early
   cause-1 event.
5. **Clause statistic.** The clauses that need a gain above 0 (both benefits, the t beating the
   placebo) read the debiased mean squared deviation
   $D = \text{mean}[(\hat c - 0.95)^2 - \hat c(1-\hat c)/(R-1)]$ by its point and $z_{0.995}$
   bootstrap standard errors; the harm margins keep $E$ and its percentile interval. $E$ of a row
   at 0.95 is about $\sigma_R\sqrt{2/\pi}$, the size of the gains tested, so its intervals,
   level and power move with the count and with how rows sit around 0.95; $D$ targets the same
   value at every count. On the selection fits both give the same signal (comparator minus t:
   $z$ 5.9 for each). The claim becomes a gain in $D$, which weights the worst rows; on the
   selection fits $D(\text{comparator}) - D(t) = 2.9\times10^{-5}$, placebo $3.0\times10^{-5}$,
   shipped at the first quartile $1.6\times10^{-4}$. The same clauses on $E$ are reported. With
   no true gain the clause passes with probability about 0.008, not 0.005 (design review 2,
   round 3: 5,400 simulated runs), which the declaration states.
6. **Sizing.** Pseudo-runs of each count, resampled from the pilot on one seed (2,000 per count),
   give each clause's spread and the joint pass. Each rule clause is shifted to its declared gain,
   the one-sided 90% lower bound on the selection fits (2.3e-5, 2.4e-5 and 1.3e-4 in $D$; their
   99% bounds would need more than the cap); the pilot gives the spread, not the gain. The count
   is the smallest multiple of 400 from 1,200 at which the three rule clauses and the later-row
   harm clause pass jointly with probability 0.90 by two Monte Carlo standard errors, with the
   harm-row clause read on the same pseudo-runs (item 10), the two controls fire with 0.975 (void at most about 0.05), the
   share-floor family passes with 0.95, and the shared primary rule holds; cap 8,000. Each
   clause's detectable gain and its power at the pilot's point are reported.
7. **Controls.** The coverage control shrinks the SE to 0.70, not 0.85: at 0.85 a correct t's
   shrunken coverage (0.904 to 0.914) sits within the pilot's noise of the clause's 0.92 edge and
   its power falls with the count. Its W1 row is control cause 1, the sparse arm under the new
   law (not treated cause 1). The harm control's row is the gated later row whose shipped pilot
   coverage is nearest 0.95, not the highest (whose own shipped coverage can near 0.98).
8. **Skew-widened t dropped.** The curve's t on the shipped scale is the only candidate; the skew
   variant of 4.1 is not read.
9. **Instrument checks added.** The run stops if any shipped interval differs from the one
   rebuilt from the recorded statistic by more than 1e-9 (a NaN counts as a difference); the
   variants carry the oracle SD, spread over oracle and the plug-in standardized bias; risks gain
   their own flag `CURVE_T_RISKS`, which the design test ties to the committed `ships` verdict as
   it ties `CURVE_T_FUNCTIONALS` to `functionals`.

10. **After the pilot, before any primary fit** (`design-review-a2-3.md`: run as declared). The
    failure check reads the allowance at the count it checks (60 of 6,000), not the record's
    pending count of 0, which refused every cell. The harm-row clause's pass in the sizing is
    read jointly on the rule's pseudo-runs at the pilot's coverages, not as a 72-row union bound at
    90% upper coverages: three rows (W2 control cause 2 at 0.12 and 0.36, W4 treated cause 1 at
    0.63) have pilot t coverage 0.978 to 0.980, so every reading that holds rows at their upper
    bounds falls with the count and measures the chance of catching a real harm, not power. Each
    row at min(upper, 0.98) gives `ships` 0.924 at 6,000 (plug-in 0.931); 5,600 fails either way,
    so the count is 6,000, where the shared primary rule's floor also binds. Declared from the
    pilot: `COMPARATOR_FACTOR` 1.0433, harm control at W2 treated cause 1 at 0.77 (factor 1.475),
    `FUNCTIONAL_POWER_OK` true, 6,000 fits per cell, run as four replicate shards
    (`tests/canonical/primary_shards.py`). Outlook stated before the run: at the pilot's own
    first-quartile gain over shipped (about 4e-5 in $D$), `benefit_shipped` passes with
    probability about 0.26 and a harm row may fire (up to about 0.29), so a no-ship is likely
    and informative (99% half-width about 5e-5 against the declared 1.3e-4).

## 5. Records that read the default interval

The t changes the default interval of every continuous-survival risk and difference, by at most
3.8% where it reads supported. Regenerated records gain an `effective_df` column in
`replicates.parquet`, so later screens can recompute them.

| record | action | cost |
| --- | --- | --- |
| `continuous-survival-variance` | recompute readings under the t from `variance-rows.csv.gz` (it stores $r$), for the record only; floors frozen (3.2) | minutes |
| `continuous-time-survival` | regenerate (same law, cells, seeds) | about 100 CPU-h, local queue (plan.md 5.2) |
| `continuous-survival-causes` | regenerate | measured in the brief; cloud or local |
| `continuous-survival-functionals` | regenerate; it carries the ratio and restricted-mean rows if those ship the t | about 16 CPU-h, cloud |
| `continuous-survival-concrete` | regenerate the Python side; it reads `estimate.ci` (`tests/studies/continuous_survival_concrete.py:458-474`) | small, cloud |
| `refuter-calibration-continuous-survival` | regenerate the primary phase only: its rows read `ci`; the placebo and subset cells read `psi` and SE | small, cloud |
| `continuous-survival-bootstrap`, `-cross-fitted` | gated rows are bootstrap intervals; their Wald rows are reported and take the note "under the normal reference"; no rerun | none |
| `interval-audit-screen.csv`, `asymmetric-audit-screen.csv` | the screen's t applies only where a row carries `effective_df` (the regenerated records) or $r$ (the variance study's `variance-rows.csv.gz`); the two bootstrap records' Wald rows stay screened under the normal reference with a `SCREEN_REASONS` entry ("reported Wald rows, no curve stored; the gated rows are bootstrap intervals") | minutes |

Each regeneration is a result-determining change and follows the study rules; its design review
confirms the interval is the only change.

## 6. Tests (fast tier)

- Exact law: on an exact continuous-survival law, the reported interval equals the range-logit
  interval at $t_\nu$ with $\nu = \max(2m/(\hat\kappa - 1), 5)$ from the stored curve, for a risk
  and a difference (and a ratio and restricted mean if they ship it), to $10^{-12}$.
- Nonzero witness: a fit with $\nu < 30$ at one target and $\nu > 10^4$ at another; the first
  interval is wider than the normal one by the hand ratio, the second equal to 6 decimals.
  Mutation: `df=None` on the range-logit path fails it.
- Floor of 5: a hand curve with $\nu < 5$ reads $t_5$.
- Propagation: `contrast()` and `ratio()` carry the t under both `variance="switched"` and
  `variance="influence_curve"`; mutations that drop the forward at `result.py:1261` and the
  combinators' copy each fail it. With `CURVE_T_FUNCTIONALS` false, stored and derived ratios and
  restricted means read the normal reference.
- Bit-identical goldens before and after: a `TMLE` binary mean, a clustered mean, a `skew_t`
  estimate, a `ContinuousLongitudinalTMLE` risk and `contrast()`, and a discrete-grid survival
  risk.
- p-value inverts the interval in both test branches; `WaldTest` carries the df and `to_dict` emits
  it; `interval_reference` returns the t; `effective_df` in `to_frame()`; the `summary()` df column
  and the estimate and test wording.
- Shared tests expected to move: goldens of a continuous-survival `ci` or p-value; the design tests
  of each regenerated record; the audit-screen tests. Each edit is listed in the PR body with its
  reason.

## 7. Docs and the roadmap

- `docs/technical-reference/continuous-time-survival.md`: "Inference" states the t, its df, that it
  widens where few observations carry the estimate, the measured coverage and that no mechanism is
  claimed (2.3); the influence-curve path's first quartile has no calibration evidence; heavy
  weights stay short; the band's non-nesting.
- `docs/technical-reference/inference.md`, "Small-sample scale": the continuous-survival case.
- New method-evidence page for the study; the pages of every regenerated or annotated record
  (`continuous-time-survival`, `-causes`, `-functionals`, `-variance`, both bootstrap pages,
  `-concrete`, `refuter-calibration-continuous-survival`); `index.md`, `evidence.md`,
  `validation-grid.md`, `red-cells.md`.
- Reader pages: `docs/user-guide/survival-exact-times.md` (it quotes the regenerated coverages and
  the 0.246 floor, 70-101), `docs/user-guide/inference.md`, and `docs/examples/plots.ipynb` (it
  fits `ContinuousSurvivalTMLE`).
- Roadmap: X6 (a2)'s row is replaced by the result. If the share floor stays at 0.40 (predicted),
  the remaining text is the first-quartile SE shortfall at the sparsest cell and the heavy-weight
  shortfall; X6 then becomes its own roadmap item, as plan.md section 6 says.
- `scope-and-refusals.md` and `validation-methods.md` mention the estimator; `python -m
  tests.docs_impact` before the PR lists the rest.

## 8. Open questions

| # | question | answer | whose call |
| --- | --- | --- | --- |
| 8.1 | Should support at the first quartile read the coverage clause alone for a t interval? | No. The calibration rule was declared with both clauses; the SE shortfall at treated cause 2 (about 5%) is real and enters every derived SE | settled (plan review agreed) |
| 8.2 | Should the band take $\max(\hat c, q_{\nu,j})$ per row? | Not in this part: it changes the band's level, which `continuous-survival-functionals` gates; the non-nesting is stated | settled (plan review agreed) |
| 8.3 | The t everywhere, or only where the switch fires ($r > 0.125$)? | Everywhere: later rows' mean $\lvert c - 0.95\rvert$ falls from 0.0063 to 0.0044, and a threshold would put a jump in the interval | settled (plan review agreed) |
| 8.4 | Regenerate `continuous-time-survival` (about 100 CPU-h, local) and the other records in section 5 in this part? | Yes; without it the registered records describe an interval the library no longer reports | Eric (local queue time) |
