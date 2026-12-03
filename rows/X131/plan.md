# X131 plan, Part A: censored PIT of the continuous-time survival and censoring curves

Rev 8, 2026-12-02 (rev 6: P0 oracle outcome, Q5 settled; rev 7: review of rev 6, chi-square reference kept, stop-rule override stated, Q6; rev 8: study design review, primary sanity row and its reading, realistic family-wise figure)

Code anchors are at cleverly-tmle main `86ae852d`. Scope: `rows/X131/scope.md`. Sources:
`rows/X131/sources.md` (Haider et al., read first-hand), `rows/X131/sources-2.md` (Austin, Harrell
and van Klaveren 2020 and Andres et al. 2018 read; Graf et al. 1999 not obtained),
`rows/X131/sources-3.md` (Gerds and Schumacher 2006: abstract only; its weights read first-hand in
Mogensen, Ishwaran and Gerds 2012). Parts B and C get
their own plans after Part A merges.

## 0. Sources read

| source | locator (published version) | what it gives this part |
| --- | --- | --- |
| Haider, Hoehn, Davis and Greiner, JMLR 21(85), 2020 | Section 3.5, eqs (9)-(12), pp. 17-19 | the D-calibration measure: uncensored `Ŝ(d_i \| x_i)` uniform on [0, 1] under a calibrated model |
| same | App. B.5, eqs (21)-(23), p. 47; footnote 23, p. 46 | the censored spreading: a row censored at `c` spreads unit mass uniformly over [0, `Ŝ(c)`]; `c ⊥ d \| x` assumed; `d = c` counts as an event |
| same | Algorithm 2, p. 48 | the Pearson statistic on χ²(B − 1) with the 1e-5 floor. This part does not use it (section 2.3) |
| same | Theorem B.3, pp. 49-52 | equal expected bin mass for a strictly decreasing true curve; the text after the proof says flat stretches break it |
| same | Section 4.1, p. 26; Figure 9 footnote 16, p. 19 | the curves are out-of-fold predictions, pooled over folds for one evaluation |
| same | footnote 24, p. 47; p. 52; Table 7, p. 31 | censoring at time 0 and heavy censoring make any model pass under the Pearson form |
| Andres et al., PLoS ONE 13(3), 2018 (via sources-2) | S1, para G | origin of D-calibration; censored weights only by example. Nothing beyond Haider |
| Austin, Harrell and van Klaveren, Stat. Med. 39(21), 2020 (via sources-2) | Sec. 3.1-3.2, pp. 2716-2717; pp. 2728, 2736 | a time-t calibration curve by hazard regression of the observed time on cloglog of the predicted risk; the paper states no censoring assumption (sources-2's derivation: it needs censoring non-informative given the predicted risk alone); no variance; an omitted interaction can look calibrated. Not used (Q2) |
| Gerds and Schumacher, Biometrical Journal 48(6), 2006 (via sources-3) | abstract (PubMed 17240660) only | an IPCW estimator with weights from a regression model of censoring is consistent when censoring and event times are independent given the covariates; no variance is mentioned |
| Mogensen, Ishwaran and Gerds, J. Stat. Softw. 50(11), 2012 (via sources-3) | Section 4.1, eq (3), p. 11; Section 6.2, p. 19 | the weights `W_i(t) = (1 − Ỹ_i(t)) δ_i / Ĝ(T̃_i^- \| X_i) + Ỹ_i(t) / Ĝ(t \| X_i)` on held-out subjects, `Ĝ` a censoring regression; Kaplan-Meier weights are consistent only when censoring is independent of `T` and `X`; no variance. The time-t table's source |
| this plan's own derivation | section 2 | the interval form of the PIT, exact for any law with steps and ties; the null-centred Wald test with merged low bins; the administrative cut at the grid's end |

Graf et al. (1999) and the full text of Gerds and Schumacher (2006) were not obtained (Wiley
closed). The time-t table cites Mogensen et al. (2012) for the weights and Gerds and Schumacher only
for what its abstract says.

## 1. Scope

**Ships** (one cleverly-tmle PR):

1. Storage. `ContinuousSurvivalRecord` (`survival/engine.py:224`) gains three `(n,)` arrays, the
   `(J, n, K)` array of item 7 and the float `grid_end` (`u_M`), filled
   in the existing blockwise pass of `_initial` (`engine.py:1546-1603`), each at the row's received
   arm, read on the walk's initial (jump-bounded) hazards and predicted out of fold when the fit is
   cross-fitted, in sample otherwise:
   - `survival_before_time`: `Ŝ(τ_i^- | A_i, L_i) = ∏_{u < τ_i} {1 − Σ_j dΛ̂_j(u)}`;
   - `survival_through_time`: `Ŝ(τ_i | A_i, L_i) = ∏_{u ≤ τ_i} {1 − Σ_j dΛ̂_j(u)}`;
   - `retention_through_time`: `Ŝ_c(τ_i | A_i, L_i) = ∏_{u ≤ τ_i} {1 − dΛ̂_c(u)}`,
   where `τ_i = min(T̃_i, u_M)` and `u_M` is the grid's last time (`engine.py:1398`). The existing
   `retention_at_time` (`engine.py:305-311`) is `Ŝ_c(τ_i^-)`; it is reused only for rows with
   `T̃_i ≤ u_M`. A row past the cut is read at `Ŝ(u_M)` and `Ŝ_c(u_M)` (the "through" arrays), never
   at the "before" values, which hold `u_M^-` there. The record already
   stores out-of-fold `p1` and `retention_before` this way, so no new prediction path is needed.
2. The censored PIT reading. A new leaf module `src/cleverly/survival/_pit.py` holds the interval
   contributions, the bin merge and the Wald test (section 2). `ContinuousSurvivalNuisances`
   (`survival/diagnostics.py`, the class returned at `diagnostics.py:333`) gains
   `calibration: tuple[CensoredPIT, CensoredPIT]`, one reading for the all-cause survival curve
   (`curve="survival"`) and one for the censoring curve (`curve="censoring"`), so
   `result.diagnostics.nuisance_models()` reports both with no refit and no new argument.
   `CensoredPIT` holds the bin edges, the bin masses, the merged groups, the observed events per
   bin, `last` (the last target time or restricted horizon) and `u_M`, the censored share of the
   reading (rows censored before the cut plus rows past it, over `n`), the event count, the statistic, its df, the p-value, `passed`
   (tri-state, below), `in_sample`, the reason when the test is withheld, and the caveats of
   section 2.5; it has `to_frame()`.
3. A public function `cleverly.survival.diagnostics.censored_pit(result, *, bins=10)` for another
   bin count; `nuisance_models()` reads the default. `bins` is an integer in [2, 50]. The verdict is
   calibrated at `bins=10` only: another count prints its p-value with `passed=None` and the reason
   "the verdict is calibrated at 10 bins". On any result that is not a continuous-time survival fit it
   refuses: `longitudinal` and `continuous_longitudinal` fits with `IMPLEMENTATION_GAP` naming X131
   (Part C, not derived yet) and `alternative=NO_ALTERNATIVE` (`_refusal.py:97-100` requires one), every other family with `INVALID_DECLARATION` ("a censored PIT reads a
   fitted survival curve, which this fit does not hold"). A result built by hand (`data is None`)
   gives readings withheld with "the result holds no data, so the rows' times and statuses are
   unknown".
4. The picture. `cleverly.plotting.calibration(result)` on a continuous-time survival fit, or on
   its `nuisance_models()`, draws one PIT histogram panel per curve: each bin's mass against the
   uniform line `1/B`, merged groups shaded, the p-value (or the withheld reason) in the subtitle.
   Today it refuses in `_refuse_unread` (`plotting/_diagnostics.py:1052-1058`) with `CapabilityError:
   calibration() draws a nuisance report's ...` (`tests/unit/test_plotting_result_matrix.py:901`,
   `:1093`, `:1118`, pinned also at `:1961-1965` and `tests/unit/test_plotting_x100_continuous.py:473-474`);
   the refusal is removed and those entries flip to `"draws"`. With `horizon=` (an index into
   `result.horizons`, as the parameter's `int` type reads on the longitudinal path,
   `plotting/_diagnostics.py:358-364`; an index out of range refuses with `INVALID_DECLARATION`) and
   optionally `cause=` it draws the item 7 table at that target time (predicted against IPCW observed risk per decile);
   `regimen=` refuses with `INVALID_DECLARATION` ("a continuous-time survival fit has no regimens").
   The docstring's "Bins are descriptive: no interval is drawn" line is revised for the PIT panel,
   which prints a p-value.
5. The combined report. `_continuous_survival_item` (`assessment.py:4841`) adds both p-values to
   the `nuisance_models` detail. The status is `warning` when a licensed verdict rejects for either
   curve, `completed` otherwise. Two readings at 5% each can give up to about 10% warnings on a
   correctly specified fit; the study reads P(either rejects) in the F and O cells, and the docs print
   it beside this rule.
6. The verdict. Each reading prints `passed=None` with its numbers until the registered study
   licenses its rule through `VERDICT_EVIDENCE` (`validation/_interpretation.py:2102`, class at
   `:910`), the X82 pattern. Instrument `"censored_pit"`, rules `"survival"` and `"censoring"`,
   rung L2. The verdict lookup reads a configuration of its own, not an estimand's:
   `censored_pit_configuration(result, curve)` in `_interpretation.py`, beside
   `continuous_survival_configuration` (`:560-626`), returns a `FitConfiguration` with
   `method="ContinuousSurvivalTMLE"`, `estimand_kind="continuous:censored_pit"`, `outcome_family`
   `"survival"` or `"competing_risks"`, `treatment_kind="discrete"`, the estimator's learner
   fingerprints, `cross_fitting="folds=K"` (or `"off"`), `inference="censored_pit"` (a fixed tag; `_plain_inference`, `:2353-2360`, gains the phrase "a censored PIT reading" for it),
   `known_mechanism=False`, `n`, `covariates_per_row`, `min_event_count=None` (the burden is bounded
   by `observed_share` alone: the event-count axis is contained against every kind's passing cells,
   power cells included, `_interpretation.py:2633-2643`, which would tie the heavy-censoring size
   cell's licence to the power laws' burden),
   `clusters=None`, `arms=2`, `nodes=None`, `causes`, `variance=None` (the reading does not read the
   variance rule), `in_sample_adaptive` as the estimator rows read it, `coarsened=False` (the
   family's convention, `:206-211`), and a new field `observed_share`: the run's observed
   occurrences before the cut over `n`. `event_share` is left `None`: its meaning (`:176-178`, the
   share of events at or before an estimand's time, over events) bounds nothing here.
   `CalibrationScope` gains the matching axis `observed_share_range` (closed range; a fit recording
   no value lies outside a restricted range), with its `mismatches`, `plain_mismatches` and
   `check_scope_containment` entries, so the censoring burden is capped: a fit whose run has fewer
   observed occurrences per row than every gated cell's prints `passed=None`. Its containment reads
   the passing size cells only, because the burden axis guards the size claim (a rejection is the
   only verdict that is read; a non-rejection never certifies a curve), and the power cells are
   reported per law. `CalibrationCell` gains `observed_shares` (the per-fit values its cell
   recorded), which that check reads. `_share_axis_problems` (`:2665-2672`) requires
   `event_share_range` on every `ContinuousSurvivalTMLE` row today; it changes to require
   `observed_share_range` instead on rows whose `estimand_kinds` is `{"continuous:censored_pit"}`,
   and keeps requiring `event_share_range` on the estimator rows (the X101 rows unchanged).
   `CalibrationScope.describe` (`:900-901`) and `plain_scope` (`:2398-2399`) skip their "no missing
   or censored data" clause for the continuous-time family, where `coarsened=False` is the
   convention and censoring is in every law, so a censored-PIT reading never prints that phrase. The full scope
   literal is in section 5, "Registration". `bins = 10` and `m` are not axes: item 3's rule and the
   module constant enforce them.
7. A time-specific risk calibration table, descriptive. `CensoredPIT`'s sibling
   `RiskCalibration` (one per target time and cause, on `ContinuousSurvivalNuisances.risk_calibration`):
   rows binned at the deciles of the predicted risk `F̂_j(t_k | A_i, L_i)` (`numpy.quantile` edges;
   duplicate edges collapse, so a model with few distinct risks gives fewer bins, each holding every
   row at its tied value); per bin the rows, the mean
   predicted risk, the largest weight `1/Ĝ(T̃_i^-)` among the bin's event rows, the share of its
   event rows with `Ĝ(T̃_i^-)` below the fit's `weight_floor`, and the IPCW observed risk `n_b^{-1} Σ_{i ∈ b} 1(T̃_i ≤ t_k, D_i = j) /
   Ĝ(T̃_i^- | A_i, L_i)`, with `Ĝ` the fit's own censoring curve (`retention_at_time`, held out on a
   cross-fitted fit). This is the event half of Mogensen et al.'s weights (the censored-alive half
   carries no weight on the event indicator). No source gives a variance, so the table prints no
   verdict and no interval (`passed=None` always). Its caveat: it reads the censoring model that the
   censoring run tests, and it is biased when that model is wrong (Mogensen et al., Section 6.2). The
   record gains `risk_at_targets`, `(J, n, K)` each row's predicted risk of each cause at each target
   time at its received arm, from the same block pass. An in-sample fit shows the table with the
   in-sample note of the PIT.
8. The roadmap section for X131 in `docs/roadmap.md` (Parts A to C), opened in this PR, with
   Part A marked shipped.

**Withheld, with text.**

- *In-sample fits.* The histogram is drawn and the bin masses are reported; the test is withheld
  (`p_value=None`, `passed=None`) with: "The curves of an in-sample fit were fitted on the rows the
  check reads, so the held-out null of the test does not hold and the histogram reads optimistic.
  Refit with cross_fit=True for the test." This follows the point-treatment calibration plot,
  which draws an in-sample fit's bins and shows no slope (`plotting/_diagnostics.py:385-395`).
- *Fewer than two merged groups* (usually because the reading has fewer than `2m` observed events,
  though `2m` events in one bin with none above also give one group): `p_value=None`, reason "too few
  observed events to compare bins".
- *Outside the verdict scope* (item 6): the p-value prints with `passed=None` and the scope it
  misses.

**Not offered.** A cause-specific PIT: no source defines a censored PIT for one cause's
cumulative incidence (sources.md, "What the paper does not cover"). The all-cause curve and the
censoring curve stay well defined under competing risks and are what ships; the docs say a
per-cause check is not derived. No parameter requests it, so no refusal code is added.

**Out of scope for Part A.** The local (regression) test is Part B. `longitudinal` and
`continuous_longitudinal` fits are Part C; their `nuisance_models()` is unchanged. Non-TMLE
estimators are not reached by this family.

## 2. Theory

The tool is a test, not an estimator: there is no estimand, influence curve or remainder, and the
linear-remainder check does not apply. What needs theory is the null law of the statistic.

### 2.1 The interval form of the PIT (exact for any law)

Fix covariates `x = (a, l)`. Let `S(t) = P(T > t | x)` be any survival function (continuous, step,
or mixed) and `S(t^-) = P(T ≥ t | x)`. Let the censoring time `C` be independent of `T` given `x`,
with survival `G(t) = P(C > t | x)`, `G(t^-) = P(C ≥ t | x)`. Observe `T̃ = min(T, C)` and
`δ = 1(T ≤ C)` (a tie counts as an event, Haider p. 47).

Each row contributes the uniform distribution on an interval `J_i`, and its bin vector is
`c_{ik} = |J_i ∩ I_k| / |J_i|` (a point mass at `inf J_i`'s bin when `|J_i| = 0`), with bins
`I_k = [(k−1)/B, k/B)`, the top bin closed at 1.

- Survival run: an event row has `J = [S(T̃), S(T̃^-)]`; a censored row has `J = [0, S(T̃)]`.
- Censoring run (roles swapped): a censored row is an observed censoring time, `J = [G(T̃),
  G(T̃^-)]`; an event row is a censored observation of `C` with `C ≥ T̃`, so `J = [0, G(T̃^-)]`.

Claim: `E[c_{ik} | x] = 1/B` for every `k`. Survival run, conditional on `C = c`: the event part is
`Σ_{t ≤ c} P(T = t | x) · |[S(t), S(t^-)] ∩ I_k| / (S(t^-) − S(t))`, and `P(T = t | x) = S(t^-) −
S(t)`, so it is `Σ_{t ≤ c} |[S(t), S(t^-)] ∩ I_k| = |[S(c), 1] ∩ I_k|` (the intervals tile
`[S(c), 1]`; a continuous stretch is the limit of the same sum). The censored part is `S(c) ·
|[0, S(c)] ∩ I_k| / S(c) = |[0, S(c)] ∩ I_k|`. They add to `|I_k| = 1/B` for every `c`; integrate
over `C` given `x`, then over `x`. The censoring run is the same computation with `C` in the role of
`T` and the event "censoring" `{T ≥ c}` read at `G(t^-)`: for a fixed event time `t`, the observed
part tiles `[G(t^-), 1]` and the censored part `[0, G(t^-)]`.

This is Theorem B.3's mean result without its strict-monotonicity condition: on a step curve an
event row's mass is spread over its own jump instead of placed at one end, which is the
non-randomized PIT histogram for discrete forecasts (the conditional-expectation form of the
randomized PIT). The text after Haider's proof (p. 52) explains why the point form fails on flat
stretches; the interval form removes that failure exactly. It also removes Algorithm 2's 1e-5
floor: a censored row with `S(T̃) = 0` is a point mass at 0 (the limit), and no weight exceeds 1.
The conditioning on `x` is the published appendix's own assumption (footnote 23); sources.md check 1
re-derives it pointwise in `x`.

*Indicators.* The run reads each row's observed status `D_i`, never a comparison of curve values
(scope, split review 3 m3). Ties: a row with an event at `T̃` and the censoring hazard jumping at
`T̃` has `C ≥ T̃` in the censoring run, read at `G(T̃^-)`. This matches the engine, which fits the
censoring hazard with event rows' censoring times moved just before their event
(`censor_time = T − shift`, `engine.py:1490`), so `Ŝ_c(u^-)` is `P(C ≥ u)`.

*The administrative cut.* The record's curves stop at `u_M` (`engine.py:1398`). The check reads
`T` and `C` administratively censored at `u_M`: a row with `T̃ > u_M` is censored at `u_M` in the
survival run (`J = [0, S(u_M)]`) and in the censoring run (`J = [0, G(u_M)]`, so a censoring exactly
at `u_M` with `T > u_M` stays an observed censoring). `u_M` is the largest observed time at or below
`last` (the last target time or restricted horizon), which is data-dependent; but no observed time
lies in `(u_M, last]` and the grid curves are flat there, so the reading equals the one with a
deterministic cut at `last`. A deterministic cut is independent of everything given `x`, so the claim
holds with `min(C, last)` in place of `C` (and `min(T, last^+)` for the censoring run). The reading
therefore tests the curves on `[0, last]` only; the report states `last` and `u_M`.

*Competing risks.* The survival run reads the all-cause curve `Ŝ = ∏(1 − Σ_j dΛ̂_j)` and the
any-cause event status, so the claim is the single-event claim for the all-cause time. The censoring
run reads `C` against the all-cause time. Neither needs a cause-specific construction.

### 2.2 What the null is when the curves are estimated

The claim is about the true curves. The check reads fitted curves. Write
`m_k(Ŝ) = E[c_k(O; Ŝ)]` for a fixed curve `Ŝ`. The test's null is that the fitted curves are
calibrated: `Σ_f (n_f/n) m_k(Ŝ^{(−f)}) = 1/B` for every `k`, with `Ŝ^{(−f)}` fold `f`'s
out-of-fold curve. Under cross-fitting and `c_k(·; Ŝ^{(−f)}) → c_k(·; S*)` in L2 for some limit
`S*`, the bin-mean vector `b̄` satisfies `√n (b̄ − m̄_n) → N(0, Σ*)` with `m̄_n` the fold-weighted
mean above and `Σ*` the covariance of `c(O; S*)` (the usual cross-fitting empirical-process step;
contributions are bounded in [0, 1]). So the test reads the calibration of the curves the fit
used, which is what the TMLE consumed.

An estimated curve is never exactly calibrated. With a correctly specified parametric model,
`m̄_n − 1/B = O_p(n^{−1/2})`, the order of the noise, so the false-alarm rate on a correct model is
not the nominal level. For an efficient fit in a correctly specified model the direction is known:
`E_θ c(O; θ) = 1/B` for every `θ` in the model, so `∇m = −Cov(c, score)` and `b̄ − 1/B ≈
(P_n − P)(c − Π[c | score])`, whose variance is at most `Var(c)`, the variance the Wald uses; the
test is then conservative (Cox with the Breslow baseline and a parametric MLE are such fits). For
an inefficient root-n fit the direction is either. A pilot on a cross-fitted exponential MLE (below)
read 0.03 to 0.05. Because a conservative fit can mask the test's own over-rejection, the study
reads the test's size on the true curves too (oracle cells O1-O3, section 5), and the docs print
both rates. A learner slower than `n^{−1/2}`
has `m̄_n − 1/B` larger than the noise at large `n` and is flagged, which is a true statement about
the fitted curves at that size. The study measures the false-alarm rate on correctly specified
fits; the docs print it as measured, and the "what it cannot show" text says the null is the fitted
curves' calibration.

### 2.3 The statistic

Haider's Algorithm 2 compares fractional counts with χ²(B − 1) as if they were multinomial; with
censored rows the bin vector is not multinomial, and sources.md check 3 measured the size at 0.002
for 50% censoring and 0 above 78%. This part does not ship it.

**The null-centred Wald test.** With `z_i = c_i − 1/B` over the first `G − 1` merged groups (the
vector sums to 1, so one coordinate is dropped), `Σ̂_0 = n^{−1} Σ_i z_i z_iᵀ` and `d = b̄ − w`
(`w` the merged widths), `W = n dᵀ Σ̂_0^{+} d` on `r = rank(Σ̂_0)` df, where `Σ̂_0^{+}` keeps the
eigenvalues above `1e-10` times the largest. Centring the covariance at the null value (the score
form) rather than at `b̄` was the better-sized of the two in the pilot below.

**Reference distribution (rev 7): χ²(r), kept.** The P0 diagnosis (cleverly-tmle
`tests/studies/survival_calibration_continuous_wald_diagnosis.py` and `.json`, c56f35d0, its own
seed root, oracle curves, n = 2000, 20,000 draws per law) found no shift in level on law C at
m = 10 (mean W 7.61 against r = 7.57) and a slightly heavy tail (variance 15.8 against 2r = 15.1).
Three alternatives were read on the same draws and none is adopted. A studentized row bootstrap
(B* = 499, centred at its own mean or at the null) read .042 to .052, conservative, at 30 times the
cost. The scaling `W (n − r) / (r (n − 1))` on `F(r, n − r)` (shipped briefly as b266f2be7 and
reverted in e572025a9) is not Hotelling's: Hotelling's T² centres the covariance at the sample mean,
and its conversion for this null-centred `W` is `W (n − r) / (r (n − W))`, whose critical value at
n = 2000, r = 8 (15.49) sits below χ²'s (15.51); the shipped form was a 3% deflation with no theory
behind it (rev 6 review, major A). On oracle curves rows are i.i.d.; on cross-fitted curves they
share fitted nuisances, so no finite-sample reference has theory there and the F and O cells'
measured size is the evidence. The test is asymptotically χ²(r) and, on oracle curves at n = 2000,
about 0.004 liberal (section 5, P0 outcome); the docs print the measured size.

**Merging the low bins.** Bins below `min_i Ŝ(u_M | x_i)` receive only censored spreading, which
gives every row the same contribution `(1/B)/s_i` to each such bin, so their differences are
exactly degenerate, and bins with a handful of events are nearly so; the pilot shows that the
unmerged test over-rejects when the low bins hold few events. Rule: walk the bins from the lowest
up, accumulating observed events (rows whose event-run interval lies in the bin, counted by its
lower end); close a group when it reaches `m` events; a final short group (the top one, since the walk runs
upward) joins the group below it.
Under the null, a bin with positive expected event mass collects `≥ m` events with probability
tending to one, so the merged partition converges to the fixed partition that merges only bins with
no event mass, whose contrasts are degenerate anyway. The test is therefore asymptotically χ²(r) on
a fixed partition. At finite `n` the partition depends on the event rows whose mass it tests:
closing a group at its `m`-th event puts the group's upper edge just above an event, which raises
that group's mass by up to about one event's worth, not small against its standard deviation when
its expected count is near `m`. The effect vanishes as counts grow; the study sees it because P0 and
the declared run record each fit's number of merged groups and the lowest group's event count, and
the design test checks that the F and O laws merge in most fits. `m = 10` is provisional; pilot P0 (section 5) fixes it before the declaration on
its own seed stream. The bin-mean claim of 2.1 holds for any interval partition.

**Pilot already run** (scripts `rows/X131/wald_pilot.py`, `wald_tol.py`, `wald_counts.py`,
`wald_merge.py`, reproduced in P0): event `T ~ Exp(e^{0.5x})`,
censoring `Exp(r e^{0.5x})`, `x ~ N(0, 1)`, true curves, 500 to 1,000 replications per cell, rate of
`p < 0.05`:

| n | censored | Pearson (sources.md) | Wald, null-centred, unmerged | merged, m = 10 |
| --- | --- | --- | --- | --- |
| 1000 | ~0.33 | 0.005 | 0.053 | 0.058 |
| 1000 | ~0.67 | - | 0.068 to 0.088 | 0.074 |
| 1000 | ~0.80 | 0.000 | 0.102 | 0.052 |
| 4000 | ~0.67 | - | 0.052 | 0.050 |
| 4000 | ~0.80 | - | 0.084 | 0.038 |
| 4000 | ~0.89 | - | - | 0.070 |

Cross-fitted (10 folds) exponential MLE curves, unmerged: 0.03 to 0.05 at every censoring level up
to 0.67. These are on toy laws with true or parametric curves; P0 and the study read the engine.

### 2.4 The time-t table

Given `x`, with censoring independent of `(T, J)` given `x` and `G(t^-) = P(C ≥ t | x)`:
`E[1(T̃ ≤ t, D = j) / G(T̃^- | x) | x] = Σ_{u ≤ t} P(T = u, J = j | x) P(C ≥ u | x) / G(u^- | x) =
F_j(t | x)`. So the IPCW mean of a bin estimates the bin's mean true risk when `Ĝ` is the true
censoring curve (Gerds and Schumacher's consistency statement, abstract; the competing-cause form is
the same one-line step with the cause indicator). With an estimated `Ĝ` it is consistent for a
consistent `Ĝ` and biased otherwise; the table is descriptive and carries no interval. It reads
`Ĝ(T̃_i^-)` only for rows with an event at or before `t_k ≤ u_M`, where `retention_at_time` is
exactly that value.

### 2.5 What it cannot show (printed with every reading)

- The test reads only under the estimator's own assumption that censoring is independent of the
  event times given treatment and baseline covariates.
- It tests the fitted curves on `[0, last]`, the last target time or restricted horizon (the report
  also gives `u_M`, the last observed time there), and is
  global over covariates: a curve equal to the true law given a reduction of the covariates passes
  (Part B is the local test).
- The more rows are censored, the more of each row's mass is spread by the curve itself, and the
  less the test can see; with heavy early censoring any curve looks calibrated (Haider footnote 24).
  The report gives the censored share and the events per merged group.
- An omitted interaction between covariates can leave the curve close to the law given a reduction
  of the covariates, which this global test passes; the study measured it (cells D2, D5).
- The null is the calibration of the fitted curves; an efficient correct model's estimation error
  makes the test conservative, another learner's can move it either way (both rates measured, docs),
  and calibration is necessary, not sufficient, for the rate the estimator needs.

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/survival/engine.py` | `ContinuousSurvivalRecord` (`:224-336`) gains `survival_before_time`, `survival_through_time`, `retention_through_time`, `risk_at_targets` `(J, n, K)` and `grid_end` with docstrings in the style of `retention_at_time` (`:305-311`). `_initial`'s block loop (`:1546-1603`) computes them from `total = dlam.sum(axis=1)` (`:1588`) and the censoring retention (`:1599-1601`) before they are deleted, at index `own` for "before" and `through = min(searchsorted(grid, T, "right") − 1, M − 1)` for "through" (a time past `u_M` reads `u_M`). `_Initial` (`:1838`) carries them; `_target` writes them into the record. |
| `src/cleverly/survival/_pit.py` (new) | `interval_bins(lo, hi, bins)`, `merge_groups(event_bins, bins, m)`, `null_wald(contributions, widths)`; the array-level entry point `pit_reading(before, through, time, status, grid_end, curve, bins, m)`, which holds everything from the past-cut selection onward (intervals of 2.1, merge, Wald); and `censored_pit(record, data, curve, bins, m) -> CensoredPIT`, which picks the record's arrays for the run and calls `pit_reading`. The oracle cells call `pit_reading` with the true curves on the draw's grid, so they cover the past-cut selection too; `risk_calibration(record, data, horizons, causes)` for the time-t table. Leaf module: numpy and scipy only. |
| `src/cleverly/survival/diagnostics.py` | `CensoredPIT` dataclass (fields of scope item 2, `to_frame()`, `plot()`), `ContinuousSurvivalNuisances.calibration`, `nuisance_report` (`:308-338`) fills it; public `censored_pit(result, *, bins=10)`; `__all__`. |
| `src/cleverly/survival/__init__.py` | export `CensoredPIT`. |
| `src/cleverly/assessment.py` | `_continuous_survival_item` (`:4841`, the fallthrough at `:4879-4881`) adds the two p-values and the warning status on a licensed rejection. |
| `src/cleverly/plotting/_diagnostics.py` | `calibration()` (`:358`) dispatches a continuous-time survival result or its nuisance report to a PIT panel drawer (or, with `horizon=`, the time-t table) in `plotting/_continuous.py`; the refusal in `_refuse_unread` (`:1052-1058`) is removed; the docstring is revised. |
| `tests/unit/test_plotting_result_matrix.py`, `tests/unit/test_plotting_x100_continuous.py` | the entries at `:901`, `:1093`, `:1118` and the pins at `:1961-1965` and `:473-474` move to the drawn path. |
| `tests/tiers.py`, `tests/ci-budget.json` | the new design test joins the artifact tier (it imports study code); `test_censored_pit.py` runs in the library tier; both within budget. |
| `src/cleverly/validation/_interpretation.py` | `FitConfiguration.observed_share`, `CalibrationScope.observed_share_range` with its mismatch and containment entries, `censored_pit_configuration(result, curve)`, `CalibrationCell.observed_shares`, the `_share_axis_problems` change, the `describe` and `plain_scope` clause skip and the `_plain_inference` phrase (section 1 item 6); instrument `"censored_pit"` and its two rules; rows added at registration (section 5). |
| `src/cleverly/_support_rows.py` | the study's `EXEMPT_STUDIES` entry at registration, as `"learner-assessment-point"` (`:8225`), whose reason says the study licenses the `VERDICT_EVIDENCE` rows `censored_pit/*` and no support row. |
| serialization | the record's new arrays go through `cleverly.estimators.serialize` and `result.save()` like `retention_at_time`; no compatibility code (CLAUDE.md). |
| `tests/docs_map.py` | `survival/_pit.py` joins the continuous-time survival area. |

Bootstrap refits and the refutation's refits build records through the same `_initial`, so they
carry the arrays at no extra cost (three `(n,)` arrays; the block arrays they read exist already).
The `continuous_longitudinal` engine is not touched.

## 4. Tests

Exact-law witnesses (`tests/unit/test_censored_pit.py`):

1. *Exact enumeration.* A finite law: `x` in two strata, `T` and `C` on a common finite support,
   independent given `x`, with an administrative cut inside the support, chosen so that every
   mutation below can bite: a jump of `S` that straddles a bin edge (for (a)), `P(T = C) > 0` at event
   times (for (b) and (d)), mass of both `T` and `C` past the cut (for (e)), and an atom of `T` and of
   `C` exactly at the cut (for (f) and (g)).
   Enumerate every outcome with its probability, build each row's interval from the true curves,
   and check `E[c_k] = 1/B` to 1e-12 for both runs and every `k`. Mutation controls, each of which
   must move some bin mean by more than 1e-3 on that law:
   (a) the point form `J = {S(T̃)}` for an event row (the step rule);
   (b) a tie counted as censored;
   (c) the censored spreading dropped (a censored row's mass all at `S(T̃)`);
   (d) the censoring run reading `G(T̃)` instead of `G(T̃^-)` for an event row;
   (e) a row past `u_M` read as an event at `u_M`;
   (f) a past-cut row read at `G(u_M^-)` in the censoring run;
   (g) a past-cut row read at `S(u_M^-)` in the survival run.
   Each mutation is a flag on a private helper, so the control runs the shipped code path.
2. *Record witness.* On a small cross-fitted fit with `CoxHazard("main")` whose times are rounded to
   a coarse lattice (so held-out rows share times with training rows and the curves jump at a row's
   own time), the arrays equal a direct recomputation from `hazards.jumps` and
   `hazards.censoring_jumps` at each row's received arm, `survival_before_time >
   survival_through_time` strictly on a named share of event rows and `retention_at_time >
   retention_through_time` on a named share of censored rows (so an index swap fails), and past-cut
   rows hold the values at `u_M`. Out-of-fold witness, with a frozen fold plan: change the outcomes
   (event status, and times by an order-changing amount) of the other rows in row `i`'s own fold, and
   flip row `i`'s own status. Row `i` has `T̃_i < u_M`, and the row holding `u_M` is left unchanged
   so the cut does not move. In the cross-fitted fit, row `i`'s `survival_before_time`,
   `survival_through_time`, `retention_at_time` and `retention_through_time` all stay bit-identical;
   in the in-sample fit each changes by more than a named floor. (A Cox fit depends only on the order of the times, so moving row `i`'s own time without
   crossing another leaves even the in-sample curve unchanged and could not fail.)
3. *Wald.* Hand-computed `W`, df and p-value on a fixed contribution matrix; a rank-deficient matrix
   (two identical low-bin columns) gives `r = G − 2`; the merge rule on fixed event counts
   (including the short top group joining the group below).
4. *Registry.* The two rows pass `check_scope_containment` and `_share_axis_problems` against
   stand-in passing cells (as the review's `containment.py` did); a censored-PIT row without
   `observed_share_range` fails `_share_axis_problems`, and an X101 row still needs
   `event_share_range`; the descriptive scope text of a censored-PIT row has no "censored data"
   clause. *Report.* `censored_pit_configuration` records the fields of section 1 item 6, `observed_share`
   by run on a hand-built case; a fit below the scope's `observed_share_range` prints `passed=None`
   with a registry row in place; a mutation that makes the configuration reader fill the burden from
`event_share` instead of `observed_share` must let that fit through, so the test fails on it. In-sample fit: histogram present, `p_value is None`, the withheld text. `bins=12`:
   `passed is None` with its reason. Refusals of `censored_pit` on a `longitudinal`, a
   `continuous_longitudinal` and a point fit, with their codes; a hand-built result's withheld text. The caveats are
   present on every reading. `passed is None` with an empty registry entry for `"censored_pit"`
   (the X82 empty-registry test pattern). `assess()` detail and status.
5. *Plot.* The matrix entries flip to `"draws"` (the sweep fixtures are in-sample,
   `_capability_sweep_support.py:3319-3347`, so they draw the withheld path). A cross-fitted plot
   test checks the p-value in the subtitle, the shaded merged groups, one panel per curve and the
   uniform line; `horizon=` draws the time-t table; `horizon=len(result.horizons)` and a non-integer
   `horizon` refuse with `INVALID_DECLARATION`; `regimen=` refuses.
6. *Serialization.* A round trip keeps the four arrays and `grid_end`.
7. *Time-t table.* On the finite law of item 1 with two causes, the IPCW bin mean with the true `G`
   equals the bin's mean true risk exactly (enumeration). Mutations: `Ĝ(T̃_i)` in place of
   `Ĝ(T̃_i^-)` with ties present, and the cause indicator dropped (any-cause events) under a
   competing cause; each moves the bin mean by more than 1e-3. `risk_at_targets` equals a direct
   recomputation from the hazards on a small fit. Tied deciles: a model with three distinct predicted
   risks gives three bins. The largest-weight and below-floor columns on a hand-built case.

The statistical behaviour (size, power, the dropped-spreading control) is the study's.

## 5. Studies

One study, `survival-calibration-continuous` (driver `tests/studies/survival_calibration_continuous.py`,
design test `tests/unit/test_survival_calibration_continuous_design.py`). It validates the tool,
not any learner (decision 2026-11-30): the correct arms use correctly specified Cox learners as
known-correct nuisances, the wrong arms use deliberately wrong ones. Python only; no comparator
exists (no maintained package computes a censored PIT Wald test), recorded by a zero-row
equivalence artifact as in `learner-assessment-point`.

**Laws.** Baseline `L1, L2 ~ N(0, 1)`, `L3 ~ Bernoulli(0.5)`; `logit P(A = 1 | L) = 0.3 L1 − 0.4 L2
+ 0.3 L3`. Event hazards and censoring hazards are Weibull-type `λ(t | x) = λ0 k t^{k−1} exp(η(x))`
so the engine's Cox learners are correctly specified exactly when `η` is linear.
- `C` (correct): event `η = 0.5 L1 + 0.3 L2 − 0.4 A + 0.3 L3`, censoring `η_c = 0.4 L2 + 0.3 L1 −
  0.2 A`, scale set for about 40% censored before `u_M`.
- `Cc`: `C` plus a competing cause with `η_2 = −0.3 L1 + 0.4 L3`.
- `Ch`: `C` with the censoring scale raised so that the event share (events before the cut over
  `n`) is about 0.20, against about 0.45 in `C` (the cut at `t80` censors 20% of rows by itself).
  The declaration states each law's event share and expected event count, computed by the design
  test from the law.
- `NPH` (event model wrong): the coefficient of `L1` switches from `+0.9` to `−0.5` at the event
  time's median (a time-varying effect), fitted with `CoxHazard("main")`.
- `INT` (event model wrong, the global test's blind spot): `η` adds `γ L1 L2` with `γ = 1`, fitted
  with `CoxHazard("main")` (the `"interaction"` member has only treatment products,
  `cox.py:227-229`). A main-terms fit sits close to the law given a reduction of the covariates,
  which is globally calibrated; the review's approximate exact-law noncentrality is about 2 and
  saturates as `γ` grows (power below 0.2 at `n = 2000`; about `n = 15,000` would reach 0.9). This
  cell is a declared reading that measures the blind spot, the evidence for the 2.5 caveat and the
  motivation of Part B. Eric is asked to confirm this change from scope.md's "detection on the two
  wrong laws" (decision card, 2026-12-02); the plan proceeds on it meanwhile.
- `CW` (censoring model wrong, non-proportional): event as `C`; the censoring coefficient of `L2`
  runs at `+b` before the censoring time's median and `−b` after it, fitted with
  `CoxHazard("main")`. The review measured power 0.055 at `b = 0.4`, 0.80 to 0.94 at `b = 1.0` and
  0.88 to 0.98 at `b = 1.1`; `b` starts at 1.1. (An `L1 L2` term in
  censoring adds nothing a global test can see, the review found, so it is not included.)
- `NPHc`, `INTc`, `CWc`: each wrong law with the competing cause of `Cc`.
The `NPH`, `CW`, `NPHc` and `CWc` switch sizes are set for an approximate exact-law power of at
least 0.90 (`λ ≥ 20` at df 9; 0.95 would need `λ ≈ 23.6`), enough for the family-wise assumption of
0.85, at `n = 2000` by the review's large-sample noncentrality method (a limit fit on
30,000 rows read on 60,000 fresh rows, `λ = n dᵀΣ̂^{-1}d`). The design test takes the median `λ` of at
least four independent limit-fit and test-sample pairs on a pinned seed (one pair spreads about ±4 at
`λ ≈ 20`), and P0's 200 confirmation fits check it. A limit fit that warns of non-convergence
rejects that switch size. For each of `NPH`, `NPHc`, `CW` and `CWc` the design test starts from
the stated switch size (the `L1` switch for `NPH`, `b = 1.1` for `CW`) and raises it in steps of 0.1
until the median `λ` reaches 20, capped at the largest size whose four limit fits converge; if the
cap leaves the median `λ` below 20 the thread redesigns that law before the declaration. `NPH` as written reads λ ≈ 21 to 26 (power
about 0.97).

**Fit.** `ContinuousSurvivalTMLE(horizons=(t80,), cross_fit=True, n_folds=10,
hazard_library=(CoxHazard("main"),), censoring_library=(CoxHazard("main"),))` with a main-terms
logistic treatment model, `t80` the law's 80th percentile of observed time, fixed per law in the
declaration. `n = 2000` (one n per record).

**Oracle cells** (no fit): each draw of laws C, Cc and Ch is read through the shipped
`_pit.pit_reading` path with the true `S` and `G` evaluated on the draw's own grid and cut, so they
measure the Wald and merge machinery's own size, which a conservative efficient fit could mask (2.2).

**Cells and gates** (each a distinct seed stream; check and control cases have their own cells):

| cell | law | readings | R | gate |
| --- | --- | --- | --- | --- |
| F1 | C | size, survival and censoring | 3000 | each rate's 95% Wilson upper limit ≤ 0.075 |
| F2 | Cc | size, both | 3000 | same |
| F3 | Ch | size, both | 3000 | same, or a declared reading if P0 shows the oracle rate on Ch above 0.055 at `m = 10` (decided before the declaration) |
| O1-O3 | C, Cc, Ch (oracle curves) | size, both, and P(either rejects) | 3000 each | as F1 (O3 as F3) |
| D1 | NPH | power, survival; size, censoring | 1000 | power: Wilson lower limit ≥ 0.75; the censoring size is a declared reading |
| D2 | INT | rejection rate, survival; size, censoring | 1000 | declared reading (the blind spot), no gate |
| D3 | CW | power, censoring; size, survival | 1000 | power as D1; the survival size a reading |
| D4, D6 | NPHc, CWc | as D1, D3 | 1000 | as D1, D3 |
| D5 | INTc | as D2 | 1000 | reading |
| M1 | C | the shipped test with the censored spreading dropped (mutation (c)), both runs | 500 | each run's rejection rate: Wilson lower limit ≥ 0.90 |

F cells also report P(either run rejects) as a reading. Size readings of D cells (R = 1000) are
declared readings with this rule: each run's null needs only `C ⊥ T | x`, whatever the other curve's
model, so a Wilson lower limit above 0.075 is a defect suspect, routed like a red cell. No cluster
clause applies: a continuous-time fit has no clusters (`engine.py:2417-2420`).

Pass probabilities (exact binomial, computed in this session and recomputed in the design test):
`P(Wilson upper ≤ 0.075)` at R = 3000 is 0.9999 at a true rate of 0.05, 0.993 at 0.055 and 0.897 at
0.06; at R = 2000 it would be 0.996, 0.945 and 0.733, and at R = 1000 only 0.889 at 0.05, which is
why size is gated only in the F cells. At a true power of 0.85 or more, `P(Wilson lower ≥ 0.75)` at
R = 1000 is above 0.9999 (0.967 at 0.80). M1's noncentrality is about 1,200 (survival run) and
2,000 (censoring run) at `n = 2000` (review, `m1.py`), so its rejection rate is about 1 and the
Wilson gate passes with probability above 0.9999. Family-wise over the twelve size gates (F and O),
the four power gates and M1: about 0.999 at size 0.05 and 0.92 at size 0.055, assuming power of
at least 0.85 on every power gate (recomputed in the design test; the review's `fw.py` gives 0.9989
and 0.9206, and 0.861 if D3 and D6 sit at 0.80, which the 0.90 power target above rules out).

**Primary phase (rev 8).** The harness's sharded runner needs a primary phase, so the record
carries a sanity row as the X130 refuter-calibration studies do: 1,000 fits of law C with the
study's estimator, each reporting `ate_regimen[1 vs 0 @ t=1.29545]` (the risk difference at
`t80`) against its exact value −0.125039 (checked by a 2M-row Monte Carlo, −0.12505), with the
gates the record's `Margins()` give a primary (coverage: 99% Clopper-Pearson lower limit ≥ 0.90,
plus bias and SE-ratio gates). Cross-fitted, correctly specified Cox rows of the `continuous_survival`
study cover 0.942 to 0.949, so the coverage gate passes with probability 0.997 at 0.945 and 0.978
at 0.94. It shows the curves under test come from the correctly specified fit the study claims; no
verdict of the censored PIT reads it. **Its red reading:** a red primary is a fit defect suspect;
the censored PIT gates are still read, but nothing is registered until the thread diagnoses the
fit.

**Family-wise pass, realistic (rev 8).** The common-size figure above is pessimistic: the F
cells read fitted curves, whose P0 sizes are 0.005 to 0.0175 (pass probability about 1), so the
O cells are the binding size check (and the F gates cannot see a moderate anti-conservative
defect, which the docs state). At the measured oracle rates the six O gates pass together with
probability 0.98 (0.96 at P0's own C rates), the power cells and M1 about 1, and with the
primary the whole record about 0.94 to 0.98. D4 (NPHc) and D6 (CWc) had no P0 power read; a
16-fit smoke in the design review rejected 15/16 and 16/16.

**Red-cell reading, declared now.** A size row above its gate: the tool's test is mis-sized on that
law; the rule stays descriptive (no `VERDICT_EVIDENCE` row) for the configuration the law
represents, the docs print the measured rate, and the thread diagnoses (merge rule, covariance)
within the row before any rerun, with a new declaration. A power row below its gate: as
`check_scope_containment` requires a passing power cell for every combination of the categorical
axes (`:2568-2571`, `:2611-2623`), a red D4 (or D6) narrows that rule's scope to
`outcome_families={"survival"}` and `causes={1}`, a red D1 (or D3) to `{"competing_risks"}` and
`{2}`, and both red power cells of a rule leave it descriptive; the docs print the measured rates. M1 below its gate is a blocker: the
control cannot see the failure it targets.

**Pilot P0** (before the declaration, own seed stream, not a registered run): `m ∈ {5, 10, 20}` on
laws C, Cc, Ch and an event-share-0.10 variant, 400 fits and 20,000 oracle draws each (standard
error about 0.0015); the `NPH` and `CW`
strengths confirmed on 200 fits each. It records merged-group counts and the lowest group's events.
Output: `m`, the F3 decision, the strengths, the per-fit time. About 4 CPU-hours. If P0's oracle
rate on C or Cc exceeds 0.055 at every `m`, no declaration is made: the thread diagnoses the Wald
and merge (covariance form, `m`, `B`) within the row and repeats P0, because F1, F2, O1 and O2 would
then fail with probability above 0.5 (the family-wise pass probability is 0.27 at a size of 0.06).

**P0 oracle outcome and stop-rule override (rev 7).** The stop rule above **fired**: the oracle
part (cleverly-tmle 3fd0d091, committed `survival_calibration_continuous_p0.json`, χ²) read law C
above 0.055 at every `m` (m = 5 .0573/.0587, m = 10 .0563/.0559, m = 20 .0566/.0561,
survival/censoring). The diagnosis (2.3) found no defect in the statistic or the merge, and no
better-sized reference with theory behind it. The thread therefore **overrides** the rule rather
than reading a repeat as a pass: C at m = 10 has three independent χ² readings of 20,000 draws
(.0541/.0524 on the abandoned seed root, .0563/.0559 on P0's, .0524/.0532 on the diagnosis's), and
repeating until one passes would be selection. Pooled over all three (60,000 draws, standard error
about 0.0009), C at m = 10 reads **.0543/.0538**; the Wilson 95% interval is about .0525 to .0561.
That is 0.8 and 1.3 standard errors below the 0.055 ceiling and more than six below the rule's
premise of 0.06 (family-wise pass 0.27). At a true size of .054 each F/O size gate (Wilson upper
≤ 0.075, R = 3000) passes with probability 0.997 and the twelve together about 0.96; at the
interval's upper end (.056) about 0.86. **Restated rule, from here on:** pool every independent
oracle reading of C and Cc under the shipped reference; proceed while the pooled point estimate is
≤ 0.055 and its Wilson lower limit is ≤ 0.055. Both hold. The override is put to Eric (Q6); the
work proceeds on it meanwhile, since nothing irreversible follows. Decisions: **m = 10** (no `m`
is better sized on C); **F3 and O3 gated** (Ch at m = 10: .0542/.0524 on P0 draws, .0541/.0521 on
the diagnosis draws); the fit part of P0 (NPH, CW strengths and timing) runs next, then the
declaration. The size gates are unchanged.

**Budget.** A fit at `n = 2000` with Cox learners takes 3.4 s on one cloud core (measured, two
covariates, 10 folds); with five covariate columns and a competing cause, about 6 s is assumed until
P0 measures it. 9,000 + 6,000 + 500 fits at about 6 s is about 26 CPU-hours, plus P0; the oracle cells cost
minutes. Cloud, sharded
over up to four runners (guide/studies.md); a Study queue estimate is made in the brief.

**Registration.** On a pass: `VERDICT_EVIDENCE` rows `censored_pit/survival` and
`censored_pit/censoring` (L2), each with this scope, which `check_scope_containment`
(`_interpretation.py:2542-2648`) must accept against the cells in its `study` tuple. Each cell id
names its reading, because every F cell has a survival and a censoring verdict and D1 and D3 are a
different kind in each rule: survival = `F1/survival`, `F2/survival`, `F3/survival` (size) and
`D1/survival`, `D4/survival` (power); censoring = `F1/censoring`, `F2/censoring`, `F3/censoring`
(size) and `D3/censoring`, `D6/censoring` (power). `CalibrationCell.observed_shares` is the (min,
max) pair of that run's observed share over the cell's fits. The D-cell size readings and D2, D5
stay out of both tuples, and F3 leaves both if P0 makes it a reading. When a red D1 (or D3) narrows
a rule to competing risks, its `observed_share_range` is recomputed over `F2` alone, since F3 ran
heavy censoring on single-cause data only; a red D4 (or D6) recomputes it over F1 and F3.
`CalibrationScope(methods={"ContinuousSurvivalTMLE"}, estimand_kinds={"continuous:censored_pit"},
outcome_families={"survival", "competing_risks"}, treatment_kinds={"discrete"},
in_sample_adaptive=False, coarsened=False, cross_fitting={"folds=10"}, inference={"censored_pit"},
known_mechanism={False}, arms={2}, replicates={None}, nodes={None}, n_min=2000, n_max=None,
covariates_per_row_max=<the study's columns over 2000>, min_event_count_min=None, clusters_min=None,
causes={1, 2}, event_share_range=None, observed_share_range=<the range of the run's observed share
over the passing size cells' fits>, variances={None})` (frozensets written as sets
here). The O cells have no fit and are study-level gates only: they stay out of the rows' `study`
tuples, and the record keeps their verdicts. The `EXEMPT_STUDIES` entry, the method-evidence page, and the implementation-validation-grid rows
(tools are validated like estimators, decision 2026-11-30).

## 6. Plots and assessment

Part A adds no estimator, engine, target, estimand or option. It adds a report field and a plot
path on an existing result class.

| operation | answer |
| --- | --- |
| `cleverly.plotting.calibration` | supported for `continuous_survival` and its bootstrap, restricted and study kinds: the PIT panels; `horizon=` (and `cause=`) the time-t table; `regimen=` refused, `INVALID_DECLARATION` (section 4 item 5) |
| `censored_pit()` on another family | refused: `longitudinal` and `continuous_longitudinal` with `IMPLEMENTATION_GAP`, roadmap X131 (Part C); others `INVALID_DECLARATION` (section 4 item 4) |
| other plots (`forest`, `curve`, `influence`, `overlap`, `weights`, `balance`, `learners`, `repeats`, `bootstrap`) | unchanged: none reads the new fields |
| `diagnostics.nuisance_models()` | supported: gains `calibration` and `risk_calibration` (section 4 items 2-4 and 7) |
| `diagnostics.support()`, `score_equations()`, `influence()`, `refute()`, `truncation_curve()`, `corrections()` | unchanged: none reads the new fields; refits carry the arrays in their records |
| sensitivity operations | unchanged (their refusals at `_continuous_survival_family.py:96-106` stand) |
| `diagnostics.learners()` (X130) | unchanged in Part A; X130 Part D reads the calibration readings when it reaches this family (scope, "Dependencies") |

No new kind in `KINDS` (`tests/unit/_capability_sweep_support.py`); no new result class, fitted
method, engine, target family, estimand or support-key value. New public names: `CensoredPIT`,
`RiskCalibration`, `cleverly.survival.diagnostics.censored_pit`, `ContinuousSurvivalNuisances.calibration` and `.risk_calibration`, five
record fields.

## 7. Docs

- `docs/roadmap.md`: the X131 section (Parts A to C), with Part A shipped and its evidence pending
  until registration; the summary table row.
- `docs/technical-reference/continuous-time-survival.md`: the `nuisance_models()` row of the
  Assessment table (`:451`) and a short subsection on the censored PIT (intervals, merge, Wald, the
  null, the cut at `u_M`, what it cannot show).
- Wherever the docs state the verdict's reach: "ten-fold cross-fitted fits", not "cross-fitted fits".
- `docs/technical-reference/nuisance-learners.md`, "Checks of one fit's learners" and "What the
  checks do not establish": the continuous-time check, led by the user-owns-validation principle.
- `docs/technical-reference/validation-methods.md`: a pointer under the nuisance checks.
- `cleverly.plotting.calibration` docstring; `docs/user-guide/plots.md` (`:28`, `:42-47` say a
  continuous-time fit's calibration plot refuses).
- `docs/examples/exact-event-times.ipynb:698` ("`nuisance_models` ... ran and have no pass or
  fail"), with the notebook's slow refit check.
- The method-evidence page `survival-calibration-continuous.md`, `evidence.md`,
  `technical-reference/index.md` grid rows, at registration.
- `python -m tests.docs_impact --worktree` decides the rest before the PR.

## 8. Order of work

1. Plan review and remediation until clean.
2. Implementation on `claude/project-thread-p97afc` (cleverly-tmle): storage, `_pit.py`, report,
   plot, assessment, tests, roadmap section. Implementation review and remediation.
3. P0 pilot, the declaration and design test, the study design review, runner briefs; runs; reading.
4. Registration, docs review, PR, merge. Then Part B's plan.

No dependency on an open row. X130 Part D (not started) reads this part's readings.

## 9. Open questions

- **Q1. In-sample fits: histogram without a test, or an out-of-fold refit?** Recommend the histogram
  without a test. The point-treatment calibration plot sets that precedent, the scope asks for a
  single-fit check with no refit, and a refit would test the library rather than the curves the
  estimator used. The default fit is cross-fitted (`engine.py:537`).
- **Q2. The time-specific risk calibration table: settled.** Austin 2020 states no censoring
  assumption; this row's derivation (sources-2) is that its hazard-regression curve needs censoring
  non-informative given the predicted risk alone, which this family does not assume (censoring may
  depend on `(A, L)`), so it can be biased here; it is not used. The IPCW
  table of scope item 7 uses the fit's own censoring curve, which matches the family's assumption;
  its weights are read first-hand in Mogensen et al. (2012), and it ships descriptive with no
  interval because no source gives a variance.
- **Q3. `m` and `B`.** `B = 10` (Haider's) by default; `m = 10` provisional, fixed by P0 before the
  declaration. Recommend fixing `m` as a module constant pinned by the design test, not a user
  argument, so the registered scope matches what ships.
- **Q4. Gate on F3 (heavy censoring): settled.** F3 and O3 are gated like F1 unless P0 shows the
  oracle rate on Ch above 0.055, in which case both are declared readings. In either case the verdict
  scope's `observed_share_range` covers only the gated cells (section 1 item 6).
- **Q5. The omitted-interaction cells: settled.** D2 and D5 are readings that measure the global
  test's blind spot; detection is gated on the non-proportional laws. Eric chose this option on the
  decision card, 2026-12-02 15:48Z (card cmsg_01SGEzGjUnRawkmyRzYxJfL9LjJ4kai5LnvHExRLWSrfSP; scope.md had
  asked for detection on both wrong laws). Gating detection instead would move D2 and D5 to `n ≈ 15,000` (about 1,000 fits each at
  7.5 times the rows, roughly 30 further CPU-hours), and either name them in the survival rule's
  `study` tuple, which forces that rule's `n_min` to 15,000 under `check_scope_containment`
  (`_interpretation.py:2623-2625`), or leave them unnamed as study-level gates that license
  nothing. Dropping them leaves the blind spot stated from theory only.
- **Q6. The P0 stop-rule override (section 5): settled.** The rule fired on P0's draws; pooled over three
  independent draw sets the oracle size on C is .054, and the restated pooled rule passes.
  Recommend proceeding with χ²(r) and the restated rule (the test's measured size is printed in the
  docs). Alternatives: the conservative bootstrap (size .042 to .052, 30 times the cost, some power
  lost), or redesign at a larger n where the finite-sample tail shrinks (fits cost scale with n).
  Settled: Eric chose "Proceed on pooled evidence" on the decision card, 2026-12-02 16:24Z
  (cmsg_01SGEzGjUnRawkmyRzYxJfL9Adb2dT6ibhwEBpNrw7LV41).
