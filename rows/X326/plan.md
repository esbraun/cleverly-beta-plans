# X326 plan: which levels the plain omitted-variable limits may claim

Rev 1, 2026-12-24

"Plain" means a bound that `bound_features` gives no feature, such as the complete-data ATE. Code is cited at cleverly-tmle
`856bc1a3`, the reviewed head of X321's branch `claude/project-thread-h6frex`, because this row is implemented after X321 merges.
Short names: `interp` is `src/cleverly/validation/_interpretation.py`, `ovb` is `src/cleverly/sensitivity/omitted_variable.py`.

**In short.** The pilot for this row found a defect: the limits of a binary arm mean read the logit scale at the *moved* end of the
bound, and there they can cover far too little (.87 where .95 is stated). Part A repairs that rule. Part B gives the plain bound
registry rows, licensed by a new registered study at the default level and at .975. A plain fit outside the rows prints that its
limits are descriptive, as every other kind of fit does. The plain E-value gets no row.

## 0. What was checked, and sources

| # | finding | evidence |
| --- | --- | --- |
| 1 | The plain limits ask the registry nothing, unless the outcome model is past its width limit | `ovb:1796`, `interp:4333` |
| 2 | **Defect.** `bound_limits` applies the estimate's interval rule at the moved end. For a range-logit estimate (a binary `ey1`, `ey0`, and the regime, shift, stratum and learned-rule values that share `_clamped_limit`), the half-width then shrinks like m(1 - m) as the end m nears 0 or 1, while the sampling error of the end does not shrink. When m leaves (0, 1) the rule switches to the identity scale, so the limit jumps | `sensitivity/_limits.py:25`, `ovb:3932`. [evidence/repro.py](evidence/repro.py), one fit, `ey1` = .573: at cf_y = cf_d = .45 the upper end is .987 and the shipped margin is .44 of the normal one; at .50 the end is 1.055 and the ratio is 1.00 |
| 3 | The defect costs coverage | [evidence/pilot.csv](evidence/pilot.csv): the lower limit of `ey1` at multiplier .707, n = 2,000, 5 covariates, 10 folds covers .874 at .95 and .911 at .975 (752 draws, error .012). A normal limit at the *same* standard error covers .939 and .968, and the repaired one .940 and .972, so the scale is at fault and not the standard error. The upper limit at .463 covers .916 against .944 |
| 4 | `ate`, `att`, `atc` and every continuous-outcome limit is unaffected. An `ate` of a binary outcome carries its own MOVER multiples to the end (`inference/influence.py`, `transported`), which are close to normal | pilot.csv, columns `shipped` and `normal` |
| 5 | With cross-fitting, the ends are biased toward the estimate by an amount that grows with the strength and with p/sqrt(n), p the adjustment columns | pilot.csv; section 2 explains it |
| 6 | An in-sample fit of a continuous outcome is always `experimental`, because no support row covers it (nearest `T01.binary`) | every in-sample continuous fit of the pilot, with `q_bounds` declared |
| 7 | With adaptive cross-fitted nuisances (splines with a cross-validated penalty, n = 2,000) the bias is larger. At .274 it reaches .16 to .19 SE with 5 covariates and .32 to .35 with 10, and the coverage falls to .92 and .88. At .105 it is at most .15 and .18. In .5% of the draws with 5 covariates nu^2 is not positive, which the package refuses | pilot.csv, `law` = adaptive, 270 to 400 draws, so error .05 to .06 in the bias |
| 8 | At n = 1,000, 17% to 21% of the in-sample binary fits read `experimental` for a sparse arm, and no cross-fitted one. At 2,000 the share is 1.5% | pilot.csv, column `supported` |
| 9 | The plug-in bound (`nu2_estimator="plugin"`) has limits on a plain fit only (`ovb:2122`), and no scope axis or rule names the estimator, so a plain row must not cover it by accident | reading, and a run on O1 to O5 |

The two studies that the scope names read each end at plus or minus 1.96 SE, one-sided .975. Their stored draws, re-read one-sided
with normal limits (10,000 a cell, not committed as evidence): the doubly robust study covers .947 to .953 at .95 and .973 to .976 at .975.
The plug-in study covers .933 to .960 and .963 to .979.

| source | locator, and who read it | what it gives |
| --- | --- | --- |
| Chernozhukov, Cinelli, Newey, Sharma and Syrgkanis (2026), *Long Story Short*, doi:10.1162/REST.a.1705 | arXiv v6, Lemma 3 and Theorem 4 (section 4). Not re-read here: read first-hand for `rows/X11/plan-n2.md` section 0, which records that the published text could not be opened | Theorem 4: pointwise one-sided limits of each bound at a fixed strength. Lemma 3: the doubly robust score of nu^2 has mean nu^2 - \|\|alpha_hat - alpha\|\|^2 |
| Tang (2021), arXiv:2110.12636 | section 2.1, display (1), as `docs/references.md` "Asymmetric intervals" records it. Not re-read here | MOVER for two independent estimates. The package already adds the correlation of two estimates of one fit |

The repaired limit rests on the short argument of section 2, not on a citation.

## 1. Scope

**Part A, the repair.** The limits of a moved end of a range-logit estimate follow the rule of section 2. No point estimate, bound,
standard error or influence curve changes. The marginal sensitivity limits (`marginal.py:1637`) keep the logit at the end: their end is
itself a mean in [0, 1], and its own registered study measured them.

**Part B, the rows.** Three rows for the plain doubly robust bound and one for the plug-in bound:

| rule | outcome | folds | n | covariates p | strength up to | levels |
| --- | --- | --- | --- | --- | --- | --- |
| `plain` | continuous | 5, 10 | >= 2,000 | p/n <= .005 and p^2/n <= .05 | .105 | .95, .975 |
| `plain` | binary | 5, 10 | >= 2,000 | the same | .105 | .95, .975 |
| `plain` | binary | off | >= 2,000 | the same | .707 | .95, .975 |
| `plugin` | continuous | 5 | >= 1,000 | those of its cells | .707 | .975 |

Common to the `plain` rows: `TMLE`, two arms, estimands `ate`, `att`, `atc`, `ey1`, `ey0`, unweighted, unclustered, every outcome and treatment
recorded, unknown mechanism, default settings, pooled targeting, influence-curve inference, in-sample learners in the Donsker classes, and a floor
on events for a binary outcome. The caps allow 10 covariates at n = 2,000, 15 at 5,000 and 22 at 10,000.

**Why the cross-fitted rows stop at .105,** the multiplier of cf_y = cf_d = .10. A row may not read a learner's class (the nuisance standard), so a cross-fitted row also covers adaptive fits, and with those
the ends cover too little at .274 (finding 7). Parametric nuisances alone would pass there, but a row that rests on them would license fits known to fail. The cap still holds the default strength (.03, multiplier .0305) and the
.05 of the user guide. The in-sample row reads only learners in the Donsker classes, and its cells pass at .707.

Answers to the four questions of the scope:

1. **Rows: yes,** as above.
2. **A plain fit outside them prints the note that every other unstudied configuration prints** (`limits_descriptive`), with the level, the
   strength, the width or an experimental estimate named when one of those is the only cause. Silence would now mean two things: "measured" and
   "never asked". The marginal bound already prints such a note on the user guide's own example. The note is one line, and it does not change a number.
3. **New cells at .95: yes** (section 5). The stored draws cannot license it, for the reason X321's plan section 1 gives, and because they
   cover neither a binary outcome, nor an arm mean, nor a cross-fitted doubly robust bound.
4. **The plain E-value: no row** (below).

**The estimate caps the plain limits.** At zero strength a plain limit *is* the estimate's own one-sided limit, so a licensed limit beside an
`experimental` estimate would print an interval that the label denies. This is the stated reason of `_CAPPED_FEATURES` (`interp:4088`) for learned
rules, and it holds here without exception, because the support rows of a plain fit are rows for that same estimate. So an in-sample fit of a
continuous outcome cannot be licensed (finding 6), and the study has no cell for it.

**Why no E-value row.** The limit of a plain E-value is a fixed monotone transformation of one end of the estimate's own two-sided interval. Its
coverage is that interval's coverage, which the support label printed beside the estimate already describes. The standardized and the
fixed-baseline conversions also treat a standard deviation or a baseline risk as known, and the docs say so. A row would repeat the label or
claim more than was measured. The reading of the width stays.

**Out of scope.** Other levels, more than two arms, clusters, weights, a known mechanism, declared `g_bounds`, `repeats`, fold-evaluated estimates
(X325 changes them) and other fold counts: all descriptive, and named so. Bias correction of cross-fitted nu^2 is a new method; finding 5 is the
known second-order remainder, not an error.

## 2. Theory

**Estimand.** For a fixed multiplier S = |rho| sqrt(cf_y cf_d / (1 - cf_d)) the ends are theta(s) = psi + s sigma nu, s = -S or S. Theorem 4 gives each end's
curve, phi_s = phi_psi + s phi_b with phi_b the curve of sigma nu, and pointwise limits theta_hat(s) -/+ z se(phi_s). Nothing here changes that theory.

**The repaired limit.** Let d_L(z), d_U(z) > 0 be the distances from psi_hat to the estimate's own one-sided limits at the level, with the margin of a stopping
rule included. Let q = z |s| se(phi_b), and let c = (se(phi_psi)^2 + s^2 se(phi_b)^2 - se(phi_s)^2) / 2, which is minus the covariance term. Write
r = c / (|s| se(phi_psi) se(phi_b)), clipped to [-1, 1]. For either end,

    lower limit = theta_hat(s) - sqrt(d_L^2 + q^2 - 2 r d_L q),    upper limit = theta_hat(s) + sqrt(d_U^2 + q^2 - 2 r d_U q).

This is MOVER for the sum of the estimate, whose own interval is asymmetric, and the bias term, whose interval is symmetric. Three facts carry it:

- *It is asymptotically Theorem 4's limit.* The logit interval has d = z se(phi_psi) + O(1/n). Put d = z se(phi_psi) in the root: it becomes z^2 se(phi_s)^2, by
  the definition of c. So the limit differs from Theorem 4's by O(1/n), at every fixed s, whether or not theta(s) lies in (0, 1).
- *At s = 0 it is the estimate's own limit,* so the agreement of a bound at no confounding with the estimate's `ci` holds, as now.
- *It is continuous in s.* The shipped rule jumps where the end crosses 0 or 1, which also puts a jump under the root finder of the robustness value.

The logit scale is right for a mean because its standard error shrinks as the mean nears 0 or 1. The end of a bound is not a mean of a binary
variable: at a fixed s its error stays of the order of se(phi_s) wherever it lies. The limit may lie outside [0, 1], as the bound itself does.

| alternative | why not |
| --- | --- |
| a normal limit at the end | loses the agreement with the estimate's `ci` at s = 0 |
| carry the estimate's own multiples d/se to the end, as an `ate` of a binary outcome does | the same first order, but it stretches the symmetric error of the bias term by the asymmetry of the mean. For `ate` those multiples come from two means and are near normal, and finding 4 gives no reason to change them |

**Finite-sample bias (finding 5).** By Lemma 3 the cross-fitted nu^2 is low by ||alpha_hat - alpha||^2 on average, and the residual variance of an
out-of-fold regression is high by ||Q_hat - Q||^2. With parametric nuisances both are of order p/n, so the end is off by s times a multiple of p/n, and in standard
errors by a multiple of s p/sqrt(n). In sample the first-order optimism of the fit offsets most of it. Hence the two caps on covariates: p/n
alone would let p/sqrt(n) grow with n. At a fixed cap on p^2/n and n >= n_min, both p/n and p/sqrt(n) are largest at the cell with n = n_min.

**Linear remainder.** The form does not arise. No reduced regression is fitted on an estimated index, and the remainder of each end is the
usual product of nuisance errors plus the two squared errors above, which vanish under the rate condition already stated for the bound. No interval changes status.

**What a level says.** Coverage at one level settles no other, so `levels` stays an axis, as X321 set it. The strengths between two measured ones rest on Theorem 4.

## 3. Code

**Part A**

1. `sensitivity/_limits.py`: a new `moved_mean_limits(estimate, *, level, end, end_std_error, bias_std_error, margin)` computes section 2. It reads d_L and d_U from
   `interval_reference(estimate, level=level, sided="one", std_error=<own>, margin=margin)`, and z from the same reference (t when it has degrees of freedom).
2. `ovb:_clamped_limit` (`:3896`) calls it when `estimate.interval_scale == "range_logit"`, and `bound_limits` otherwise. The own, bias and end standard errors all come from the
   one operator `_bound_std_error` with the same leverage factor (`:3907`), so r is a correlation. With several splits the bias term's error is combined by
   `_median_rule`, as the end's is, and r is then only clipped. An estimate whose status withholds its interval keeps `bound_limits`'s diagnostic path.
   The clamp at the point end (`:3943`) stays after it.
3. `bound_limits` keeps its fallback for a mean on or past the edge, now for `marginal.py` only, and its docstring says so. The docstrings of `_limit` (`:3862-3888`) and
   `omitted_variable_bounds` state the new rule.
4. The harnesses that rebuild a limit follow the package: `ovb_limit_default_level._regime_end`, `_learned_rule_ovb_limits_law.py:1027` and `evidence/asymmetric_refit.py:298`, which must log the new function.

**Part B**

5. `interp`: `CalibrationScope.covariates_squared_per_row_max` (p^2/n, computed as `covariates_per_row**2 * n`, so `FitConfiguration` gains nothing). It joins
   `mismatches`, the plain-word mismatches, `describe`, `plain_scope`, `_design_mismatches` where the present cap is read, and `check_scope_containment`, which refuses a cap
   above its cells' largest value. Rows that leave it `None` are unchanged.
6. `interp`: `_plain_rows()` builds the table of section 1 from one constant per row. `_OVB_LEVELS` gains one key per row, since the rule `plain` now has three. They differ on outcome or folds, so at most one covers a fit.
7. `ovb:_limit_reading` (`:1769`) takes the resolved `nu2_estimator`. The rule is the features joined, or `plain`, or `plugin`. All three callers pass it. `read_plain_limits` stays for
   the E-value alone, renamed `read_width`, and loses its mention of the bound.
8. `interp:limit_causes` (`:4196`) already returns the one row that covers the fit apart from level and strength. Its docstring says "one row per rule"; it now says that the rows of one rule are disjoint on
   a categorical axis, which the registry test holds for all of them.
9. `_CAPPED_FEATURES` gains `plain` and `plugin`, and its comment the reason of section 1.
10. Every reader already handles a descriptive reading: `SensitivityBounds`, `robustness_value()`, both summaries, `_robustness_item`, `to_dict()` and the figures (X321's
    table). For a plain bound `to_dict()` gains `limit_rung`, `limit_licensed` and `limit_sentence`, and still no `features`.

**Row sentences** give the law, learners, n, covariates and strengths measured, and the lowest one-sided coverage at each level, as X321's do. The cross-fitted sentences say that one adaptive
fit was measured and that another rests on the rate condition. All say that another law is not covered.

## 4. Tests

| rule | witness | mutation control |
| --- | --- | --- |
| repaired limit, closed form | hand-made curves with known variances and correlation, ends at .5, .95, 1.05 and -.02, both sides | replace r by 0; flip its sign; read the logit at the end; swap d_L and d_U |
| s = 0 | both limits equal `ci` at the matching level, with and without a stopping margin and an arm-leverage factor | drop the margin or the factor from one of the three standard errors |
| continuity | the limit over a grid of strengths that takes the end through 1 has no step above the grid's slope; the robustness value solves its equation | put the fallback back |
| asymptotic equality | (limit - normal limit) x sqrt(n) falls as n grows from 500 to 50,000 on resampled curves | the shipped rule at an end of .98 fails |
| several splits | r stays in [-1, 1] and each limit lies outside its end | |
| unchanged limits | `ate`, `att`, `atc`, a continuous outcome and every marginal limit equal main's | |
| harness equality | each harness rebuilds the shipped limit | the old rule raises `HarnessMismatch` |
| rows | each row licensed on a fresh draw of each of its cells; descriptive on one step past every axis: a third arm, weights, clusters, a missing outcome, a known mechanism, `g_bounds`, 3 folds, `repeats`, n = 1,999, each covariate cap on its own, strength, level .90 and .99 | drop the axis |
| p^2/n | n = 20,000 with 60 covariates: p/n passes (.003), p^2/n (.18) does not | drop the cap |
| estimator | a plug-in bound never reads a `plain` row, nor the reverse | pass no estimator |
| disjoint rows | no configuration in the grid of all row corners is covered by two rows of one rule, and `resolve` and `limit_causes` agree on each | overlap two rows |
| cap by the estimate | a sparse-arm fit inside a row is descriptive, with the estimate named | remove `plain` from `_CAPPED_FEATURES` |
| what prints | in both summaries, the report, `to_dict()` and the figure notes: silent when licensed, the generic note outside, one note for the limit and the robustness value together | return `None` for a plain fit |
| levels | a row's levels equal those its cells ran and passed | add .90 |

Tests whose claim changes: `test_omitted_variable_part_g.py::test_the_shipped_bound_prints_no_sentence`; in `test_sensitivity_limit_causes.py`, `test_each_rule_of_a_limit_has_one_row`
(now: rows of one rule are disjoint on a categorical axis), `test_a_wide_outcome_model_is_named_where_no_row_is_asked` and
`test_a_narrow_plain_fit_has_no_reading`, which keep their E-value halves. Tests that rebuild a range-logit limit read the new rule: `test_omitted_variable_standard_error.py:206`,
`test_omitted_variable_repeats.py:105`, `test_learned_rule_bound_limits.py`, `test_interval_reference.py:381` and `test_few_cluster_reference.py:741`.

## 5. Studies

### New study: `ovb-limit-plain`

**Question.** Does each one-sided limit that `omitted_variable_bounds` reports on a plain fit cover its end, at .95 and .975, up to the strength its row names?

It reuses X321's study D (`tests/studies/ovb_limit_default_level*.py`): its harness, its property families with their rules, its in-scope and refusal gates, and its merge of shards.

**Law.** W ~ N(0, I_p). logit g = -.4 + .4 W1 - .3 W2 + .2 W3. The outcome index is .5 W1 - .4 W2 + .3 W4. Continuous: Y = 1 + A + index + N(0, 1), with `q_bounds = (-40, 45)`.
Binary: logit Q = -.5 + .8 A + index. The other covariates are noise that the nuisances still fit. Truths by quadrature (`evidence/pilot.py`, `truth`).
**Adaptive law.** W ~ N(0, I_p). logit g = -.4 + .5 sin(1.5 W1) - .3 W2, index .6 cos(1.5 W1) + .4 W2.

| fit | outcome | learners | folds | n | p | strengths | licenses |
| --- | --- | --- | --- | --- | --- | --- | --- |
| cross-fitted | both | linear and logistic, no penalty | 5; 10 | 2,000 | 10 | .0305, .105 | the two cross-fitted rows |
| in sample | binary | the same | off | 2,000 | 10 | .0305, .274, .707 | the in-sample row |
| large | both | the same | 10 | 8,000 | 20 | .0305, .105 | the cap on p^2/n (.05) at a larger n |
| adaptive | both | splines with a cross-validated ridge or logistic penalty | 10 | 2,000 | 10 | .0305, .105 | the reach of the cross-fitted rows to adaptive learners |

Each fit reads both ends of the five estimands. A targeted limit is the package's own `ci_lower` or `ci_upper`. The target of an end is the raw psi -/+ S sigma nu, which can lie outside [0, 1].
That is 190 cells a level. Strengths are (.03, .03), (.1, .1), (.3, .2) and (.5, .5) with rho 1. The robustness value is read at its own multiplier, so a value above .10 is past the cross-fitted cap and
says so (the point-treatment tutorial prints .445, a multiplier of .60).

| family | role | what must hold (99% exact interval of one-sided coverage) |
| --- | --- | --- |
| `default_level_coverage`, 190 cells | positive | at .95, inside [.92, .98] |
| `upper_level_coverage`, 190 cells | positive | at .975, lower end at least .955 |
| `level_control`, 90 cells at .105, or .274 in sample | control | the limit at `level=.85`: upper end under .92 |
| `wide_level_control`, 90 cells at the same strengths | control | the limit at `level=.995`: lower end over .98 |
| `moved_logit_control`, 2 cells | control | the *old* rule on the lower end of `ey1` at .707, on the two binary cross-fitted fits (.890 and .887 in the pilot): upper end under .92. It shows that the study sees the defect of Part A. The repaired limit at the same place is published as a diagnostic, since no row covers it |

Also as in study D: the coverage at .975 exceeds that at .95 in every cell, paired by draw; at least .90 of each cell's draws lie inside the row and read `supported`; refusals stay under .015.
A primary phase of 4,000 draws reads each end at the default strength under the shared performance tests. No comparator: no maintained implementation computes these limits.

**Size.** 20,000 draws a cell on fresh seeds. [evidence/size.py](evidence/size.py) predicts each cell's coverage from the pilot's bias and SE ratio, pooled as section 2 allows:

| fits | draws | worst predicted cell at .95 | all at .95 | all at .975 | both (sum of misses) |
| --- | ---: | --- | ---: | ---: | ---: |
| parametric, 150 cells a level | 16,000 | .933 (`ey0` upper, in sample, .707) | 1.000 | .998 | .998 |
| **parametric** | **20,000** | the same | **1.000** | **1.000** | **1.000** |
| with the adaptive fits, 190 cells | 20,000 | .924 (`atc` upper, continuous) | .38 | .74 | .13 |

The adaptive fits decide the size, and the pilot is too small to settle them: their worst bias is -.19 SE with an error of about .05, and .13 SE would pass. A longer adaptive pilot (seeds from 1,000) was running when this
revision was written, and the next revision carries it.

These predictions rest on 270 to 750 draws a fit. Before the declaration a pilot of 4,000 draws a fit, on seeds of its own, replaces them, and the design test computes the joint probability of every gate from it. It must be at least .90. If it
is lower, these steps are taken in order, and the first that reaches .90 is declared: 24,000 draws; then the cross-fitted, large and adaptive fits at half the covariates (5 at n = 2,000, 10 at 8,000), with both caps of the two
cross-fitted rows cut to match (.0025 and .0125); then the cross-fitted cap at the default strength, .0305. The pilot shares no draw with the study, so this choice does not bias a gate. Never widen a band.

**Red cells, declared now.** Diagnose each red cell first, by its bias in standard errors and its SE ratio. A red `default_level_coverage` cell removes .95, and a red `upper_level_coverage` cell removes .975, from
the row the fit licenses. Rows are not split by estimand after the draws are seen. A red "large" cell sets `n_max` of the cross-fitted row of that outcome to 2,000 and says that the cap on p^2/n failed.
A red adaptive cell removes the level from the cross-fitted row of that outcome, as a parametric cell does, because no key can tell the two fits apart. A red control or paired check is a harness defect. No reading of a red
restores a license.

**Cost.** About 65 CPU-hours at the pilot's rate (.5 s a parametric draw at n = 2,000, 1.3 s at 8,000 and 3 s an adaptive one, with every read), and 10 for the 4,000-draw pilot. Three 4-core cloud runners, split by fit. Each smokes its rate first.

### The plug-in row

It cites the committed cells of `omitted-variable-bound-plugin-se` for its two 5-fold logistic scenarios (`binary_logistic_crossfit`, `binary_logistic_ridge_crossfit`), at .975 only. No new cells: the estimator is opt-in, and
its limits refuse on many fits at the default bounds (at n = 500 between 48% and all of them in the first pilot). The sentence says that the study read each end plus or minus 1.96 SE and gives the lowest one-sided coverage. The implementer recomputes
that number from the committed rows. If the cells' recorded configurations do not cover the row (`check_scope_containment`), the row shrinks to them.

### Registered studies that Part A moves

`learned-rule-ovb-limits` and X321's `ovb-limit-default-level` read range-logit limits through the shipped rule. The repair is the same limit to first order, and in the pilot it moves the limit away from the end wherever the
old one undercovers. That gives no reason to believe that a *passing* cell is false, so both stand, each with a `recorded-before.md` row and a paired probe of 200 draws a cell that reports the largest move
in coverage. If study D ends with a red `.95` cell on a range-logit end (O1 `ey1`, O3 `coin`, O5 `plus1`, or a value of S1 to S7), that end's fit is declared again on fresh seeds in this row after Part A, under
study D's own gates. `ovb-limit-coverage` gates a normal limit, so nothing in it moves.

## 6. Plots and assessment

No new estimator, engine, target, estimand, result class, support key, note code or sweep kind. New values: the rules `plain` and `plugin`, and one scope axis.

| reader | after |
| --- | --- |
| omitted-confounding contour, benchmark, `sensitivity_elements` | unchanged: they draw or hold no limit |
| the confounding figure of a bound, its notes | supported: the note of a descriptive plain limit, from the summary |
| `robustness_value()` and the combined report | supported: read at the value's own multiplier |
| marginal bound, tilt, E-value, tipping point, positivity, refutation, validation | unchanged: none reads an omitted-variable limit |

`tests/unit/test_plotting_result_matrix.py` and the capability sweep gain no entry. The plain summary snapshots change, and each new line is one of X321's notes.

## 7. Docs

- `docs/technical-reference/inference.md`, "Small-sample scale": the paragraph on the limits of a sensitivity bound states the repaired rule for a mean and why the marginal bound keeps the logit.
- `docs/technical-reference/validation-methods.md`: the omitted-variable limits section gains the rows, both covariate caps, the cap by the estimate and the plug-in row, and loses "A bound with no feature ... has no row". The E-value
  section says why its limit has no row.
- `docs/user-guide/sensitivity.md`: "The example's limits need no note" becomes false (an in-sample fit of a continuous outcome). Re-run the example and explain its note in one sentence. `reading-output.md`, the same.
- `docs/technical-reference/method-evidence/`: a page for the study, a line on each moved study's page, the index, the validation grid. `evidence.md`, `docs/api/sensitivity-validation.md`, and the docstrings of `level=`, `limit_reading` and `robustness_value`.
- `tests/canonical/recorded-before.md`, `tests/tiers.py`, `tests/docs_map.py`, `tests/ci-budget.json`.
- Tutorials: sixteen call `robustness_value()` or print a bound. Re-execute those whose output changes, found by the tutorial semantics tests. Their prose explains a note once, where the reader first meets it.
- The roadmap has no X326 section, so nothing leaves it.

## 8. Order and dependencies

1. X321 merges first. It adds the level axis, the causes and study D.
2. **Part A, its own PR,** as soon as X321 is on main: a wrong limit is worse than a missing reading. With it the harness updates, the probes, the `recorded-before.md` rows and the docs of the rule.
3. Study module, design test, 4,000-draw pilot, declaration, design review. The study runs at the merged Part A.
4. Part B's code, with the rows' levels empty until the study registers: then the rows land with the study in one PR. Not before, or every plain fit would read descriptive for a while and then change back.
5. Docs review, PR.

**Overlaps.** X325 (`codex/x325-folds`) changes the variance operator of fold-evaluated ends in the same function, `_clamped_limit`, and the same two pages. Whichever lands second merges main and uses X325's
operator for all three standard errors of the repair. X237 Part B is merged. Study D describes the old rule, so Part A must not land between its shards and its registration.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| Should the many plain fits outside the rows print a note? | Yes. It is one line, it is true, and silence is now ambiguous |
| License an in-sample continuous fit, the user guide's example? | No, while the estimate's own interval reads experimental. A support row for that estimate would be the first step, and is not this row's |
| Extend the rows to a declared known mechanism, or other fold counts? | Not now. Each needs its own cells, and neither is a default |
| Cap other registry rows on p^2/n? | Their caps on p/n are small (.001 to .0015), so p/sqrt(n) reaches only .045 to .067 at n = 2,000 but grows with n. Record it in the implementation's progress log and let the coordinator decide on a row |
