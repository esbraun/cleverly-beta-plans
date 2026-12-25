# X336 plan: the intervals of thin coefficients that X319 left as they were

Rev 5, 2026-12-25. Rev 1 was reviewed in [plan-review.md](plan-review.md), rev 2 in [plan-review-2.md](plan-review-2.md), rev 3 in [plan-review-3.md](plan-review-3.md) and the fixes of rev 4 in [plan-review-4.md](plan-review-4.md). The section "Remediation" of each says where a finding went.

Code is cited at cleverly-tmle `36e56a91` (main, with X319). `tmle` is `src/cleverly/estimators/tmle.py`, `curves` is `src/cleverly/effect_curves.py`, `longitudinal` is `src/cleverly/longitudinal/estimator.py`, `leverage` is `src/cleverly/inference/_projection_leverage.py`, `influence` is `src/cleverly/inference/influence.py`, `replicate` is `src/cleverly/inference/replicate.py`.

**In short.** X319 widened, or withheld, the interval of a coefficient that few rows or clusters decide. It left out two places: fits with replicate weights, and the risk difference of a score assessment. Both show intervals that cover 0% where an arm is empty. Replicate fits also cover 28% to 91% where a level sits in 1 to 9 sampling units. This row corrects both. Under replicate weights the correction is matched to the design's own variance form, so strata are not counted twice. No estimate changes.

## 0. What was checked, and sources

Scripts and their outputs are in [probes](probes/). Each line is on main unless it says otherwise.

| # | finding | numbers |
| --- | --- | --- |
| 1 | **Gap 1 is real.** `calibration[S]` is shown when every untreated row at S = 1 has the same outcome. The projection coefficient of the same data is withheld | coverage 0% in each such sample (1 row: 200 of 200 samples; 2 rows: 99; 3 rows: 49) |
| 2 | **Gap 2 is real.** With 40 JK1 replicates and no untreated row at S = 1, `calibration[S]` and `cate_projection[S]` are both shown | coverage 0%: bias -0.105, SE 0.034 |
| 3 | **New: the score's `risk_difference` has the same defect**, with and without replicates. X319 did not touch it | 0% at an empty or constant arm; 37% to 73% at 2 to 10 untreated rows |
| 4 | **New: a thin level under replicate weights is too narrow**, not only an empty one. 40 sampling units, level in 1, 2, 4, 6, 10, 20 of them | coverage .28, .68, .84, .89, .94, .96, alike for JK1, JKn and bootstrap |
| 5 | `TMLE(msm=)`, `LTMLE(msm=)` and `SDR(msm=)` show empty and constant cells under replicate weights | each reproduced |
| 6 | `BlipProjection` under replicate weights already reads the corrected curve, but with the factor of the clustered variance inside, and it drops the deciding units | on one sample the SE is .084 on main; the factor belongs to another variance |
| 7 | A cluster jackknife and a replicate refit read the leverage in their variance, as the docs say, but the reference ignores the deciding units | normal at 4 deciding clusters; t(39) for the refit |
| 8 | The dense case is sound: 500 untreated rows | 94% to 98.5% |

The X319 docs say that a replicate variance prices the leverage itself ([inference.md](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/inference.md#leverage-of-a-projection-coefficient)). That is true of the refit. The default is the *linearized* variance, which is a variance of the uncorrected curve (`replicate:307-352`), so it is false there. Finding 4 is the measurement.

Severity: S2 for all four. The interval is wrong and shown. Every such label under replicate weights is already `experimental`, and the score's sparse cases are few, which is why it is not S1.

Sources. The correction and the degrees of freedom are X319's, with the sources it cites (Bell and McCaffrey, 2002). The replicate variances and their equivalence to the clustered one are in [replicate-weights.md](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/replicate-weights.md) and tests T2 and T3 of `tests/unit/test_replicate_weights.py`. No paper was read for this plan. Section 2 derives the one step that is new.

## 1. Scope

**Ships.**

1. The linearized replicate variance of a projection or working-model coefficient reads the corrected curve, on every route: conditional contrasts, `effect_modification=`, `TMLE(msm=)`, `LTMLE(msm=)` on means and on the hazard, `SDR(msm=)`, `IPSI(msm=)`, `BlipProjection`, and the score assessment.
2. On those routes, and under a cluster jackknife or a replicate refit, the interval takes the units that decide it, counted through the design's strata: withheld below 3, a t below 40, never more degrees of freedom than the design has.
3. A coefficient that reads an empty cell has no interval on any of these routes. The others keep theirs.
4. The score's calibration reads constant cells as projections do. Its risk difference and paired difference take the correction, and have their own rule for empty and constant cells.
5. Contrasts, curve points, bands and the heterogeneity test agree with the coefficients they come from.
6. `assess_score` refuses `cluster_variance="jackknife"` and `replicate_variance="refit"`, which it silently ignores today.
7. A replicate or jackknife refit counts as failed for few deciding units only when its point value is extrapolated. Today a BRR refit withholds a thin term that 8 units hold, because each half-sample keeps about 4.
8. A `verification` test that compares the whole committed `gates.csv` of `projection_thin_cells`.

**Unchanged.** Every point estimate. Fits without replicate weights, a jackknife or a score. The variance of a jackknife and of a refit. Arm means, whose rule is X151's. All support labels: replicate projections stay `experimental`.

**Out of scope.** The ATE's own positivity problem, which the overlap diagnostics report and which the risk difference inherits in part. `StructuralNestedMean`, the targeting curve and dose response refuse replicate weights. `DRTMLE(msm=)` and `CTMLE(msm=)` are refused.

## 2. Theory

### The correction under a replicate variance

Rev 1 put X319's corrected curve into the replicate variance as it stands. That counts the leverage twice wherever thin units share a stratum, because a form that subtracts stratum means already pays for part of it (review, B1). The rule below removes the double count for every design.

**The form.** Let $m_{gr}$ be the multiplier of sampling unit $g$ in replicate $r$, and

$$L_{gr} = \sqrt{\text{scale}\cdot\text{rscale}_r}\,(m_{gr} - c_g), \qquad A = LL^\top,$$

with $c_g$ the design's centre. The linearized variance of a curve with unit totals $T_g$ is $n^{-2}\sum_{gh}A_{gh}T_gT_h$.

**The target.** On the *true* residuals the totals $u_g$ are independent with working variance $V_g$, so the form has expectation $V_A = \sum_g A_{gg}V_g$. This is what the user's design would report without fitting. It holds the finite-population correction and any scale that the design declares. For JK1, JKn, BRR and Fay without such a correction $A_{gg}=1$, and $V_A$ is X319's $V$.

**What the form sees.** For each piece $k$ of the curve, X319 has per unit the score variance $V_{kg}$, the pull $P_{kg}$ and the map $X_{kg}$ from the unit's score to the coefficients. The fitted totals are $t_{kg} = X_{kg}(u_{kg} - P_{kg}\sum_h u_{kh})$, so with $V_k=\sum_h V_{kh}$

$$\operatorname{Cov}(t_{kg},t_{kh}) = X_{kg}\left[\delta_{gh}V_{kg} - P_{kg}V_{kh} - V_{kg}P_{kh}^\top + P_{kg}V_kP_{kh}^\top\right]X_{kh}^\top ,$$

and the form has expectation $E_1=\sum_k\sum_{gh}A_{gh}\operatorname{Cov}(t_{kg},t_{kh})$. With the columns of $L$ this costs one pass over units and replicates, not a pass over pairs of units. A piece that solves no equation adds the same term to $E_1$ and $V_A$.

**The correction.** With $W = V_A^{-1/2}$ and $E = WE_1W$, multiply the vector curve by the matrix below. Where $V_A$ is singular, $V_A^{-1/2}$ is the inverse on its range and $C$ is 0 off it. The rank is read after the coefficients are scaled to $\operatorname{diag}(V)=1$: $C$ is formed in that scale, with the eigenvalues of $V_A$ cut at $10^{-12}$ of the largest, and is scaled back. In the raw basis the cut would depend on the outcome's unit, because the risk difference and the calibration slope have different units (review 4, M1).

$$C = V_A^{1/2}E^{-1/2}V_A^{-1/2}, \qquad\text{so that}\qquad CE_1C^\top = V_A .$$

Every coefficient, contrast, curve point and covariance then has the right working expectation at once. The symmetric root in the whitened basis makes $C$ follow a recoding of the basis exactly. A direction in which $E$ is 0 cannot be read by the design, such as a level held by one unit of a JK1 design. It joins `DecidingDesign.lost`, and a combination that rests on it is withheld. The share of this entry is taken of $c^\top V_A c$ and not of $c^\top V c$, because the two differ under a finite-population correction.

$X_{kg}$ is X319's per-unit map and not the first-order one. Both are exact under the working law. The per-unit map raises the SE by .3% to .6% when the outcomes of a unit are correlated and unit sizes differ, where the working law is wrong, and costs nothing.

If multipliers differ inside a unit, as calibrated replicate weights do, $A$ reads the unit's mean multiplier. The variance itself still reads each row's. The docs say so.

### Degrees of freedom

The variance of a combination $c$ is a quadratic form in the working law with second-moment matrix $S_c = L^\top \Sigma_c L$, where $\Sigma_c$ holds the covariances above for $C^\top c$. Its Satterthwaite degrees of freedom are

$$\nu_c = \frac{(\operatorname{tr}S_c)^2}{\operatorname{tr}S_c^2}, \qquad \nu = \min(\nu_c, \nu_{\text{design}}).$$

- $\nu_c$ sees the strata: 8 thin units that fill 4 pairs give 4.9 and not 8.9. Under JK1 with equal units and one direction it is X319's $K-1$ to within .3.
- For a bootstrap, $A$ comes from the realized draws, so their noise is in $\nu_c$ already.
- X319's thresholds read $\nu_c + 1$: no interval below 3, a t below 40. Above that the design's own degrees of freedom stand.
- **A coefficient the design gives no variance.** Units that no replicate deletes have $A_{gg}=0$. A combination that only such units decide has $c^\top V_A c = 0$ although $c^\top V c > 0$. Rounding leaves a trace near 1e-31 there, and a ratio of two such traces looks like an ordinary count (review 3 found 34 to 36). So $\nu_c = 0$ whenever $c^\top V_A c \le 10^{-4}\,\max_g A_{gg}\,c^\top V c$, for every combination: a coefficient, a contrast, a curve point, a band and a test. The trace is summed over units after $c$ is applied to each unit's map: a stored $p\times p$ matrix leaves up to 1e-11 when a modifier is far from 0. The threshold is well above that because replicate weights rounded to 2 decimals leave $A_{gg}$ near 1e-5 under `mse=True`. It is relative to the largest $A_{gg}$, so a finite-population correction of the whole design does not reach it. Its interval is withheld and the others stay. Main shows such a contrast with zero width today. A coefficient that such units hold in part keeps the variance the design declares, and the docs say so.
- $\nu_{\text{design}}$ is the design's own count over the whole fit, not over the rows where this coefficient's curve is nonzero (`replicate:380`). $\nu_c$ is the exact form of that second count. Today a level that sits in one unit of each pair gets 0 degrees of freedom, and that withholds the interval of **every** estimate of the fit (`replicate:916-932`). The fit-level status stays for a design whose own count is below 1.

**Check.** `cov3.py` computes the expectation exactly and draws coverage (60,000 draws, 80 units, so a standard error of .0009) for a difference of two cells, on eleven layouts: JK1, JKn with 2 and 4 units a stratum, BRR and a bootstrap of 200 draws, with 4 to 40 thin units placed apart, mixed, or filling their strata.

| case | expectation over the truth | coverage |
| --- | --- | --- |
| JK1, JKn, BRR, equal or unequal units | 1.0000 in each | .951 to .960 with 7 or 8 thin units |
| 4 thin units filling 2 pairs ($\nu_c$ = 2.2) | 1.0000 | .965 to .972 |
| bootstrap, one realized set of draws | .988 to 1.029 | .951 to .957 |
| the same with within-unit correlation .2 and unequal units | not exact | .950 to .971, SE over SD .984 to 1.008 |
| 40 dense units, JK1 | 1.0000 | .949 to .950 |

Rev 1's rule covers .941 to .967 on such layouts and main .844 to .930 (review, M1).

**Why does an arm mean keep the cap alone?** Its arm factor widened intervals 12% to 29% in the replicate study. That factor multiplies a whole variance by a bound. $C$ restores one expectation and is within about 1% of 1 in a dense fit of 80 units.

### The joint test

In the working law the coefficient vector is $b \sim N(0, V_A)$, independent of $S = \sum_{gh}A_{gh}(Ct_g)(Ct_h)^\top$. The statistic $b^\top S^{-1}b$ is simulated with $S$ drawn through that form, and `_whitened` (`_joint_reference.py`) reads $V_A$ on replicates in place of the units' total $V$. Units above `SMALL_UNIT` are drawn. The others enter by their expectation under the form, cross terms included. A review check on filled pairs gives a size of .0502 at .05, and .0492 with a finite-population correction of .7. Scaled by $V$, that last size is .0016.

### Jackknife and refit

Their variance comes from refitted estimates, so it already holds the leverage, and only its reference is wrong. They keep the first-order curve and their variance, and take the withheld status and the cap. The jackknife reads X319's $K-1$, and a refit reads $\nu$ above. This is X151's rule for arm means.

A refit itself runs X319's rule on fewer units. Its status `few_deciding_units_plugin` then means one of two things. Either the refit reads an empty or unread direction (`DecidingDesign.unread`), so its point value is an extrapolation and the refit has failed. Or only its own variance is unreadable, which the refit variance never uses. Both `refit_withheld` functions (`replicate:942`, `cluster_jackknife.py:624`) then count the refit as failed when the estimate's combination loads on an `unread` entry, or when its `design_status` is itself a status that they count. The second condition is needed because `few_deciding_units_plugin` can cover a constant cell, whose status then sits only in `design_status`.

### The score's risk difference

On the difference scale $\widehat{RD} = P_n[s^2 - 2s\hat\tau] + \hat\tau_{\text{ATE}}^2$. Its derivative in the regressions is the weight function

$$\omega(s) = -2(s - \hat\tau_{\text{ATE}}),$$

plus on arm 1 and minus on arm 0. The fluctuation solves the score in the span of its numerators, and $\omega$ lies in that span (the span holds 1 and s). So $\widehat{RD}$ is one more coordinate of the coefficient vector $\beta$:

- a loading of $\omega$ through the same numerators, solved with the metric that `_corrected_calibration` uses (`curves:2627`);
- a plug-in piece $s^2 - 2s\hat\tau + 2\hat\tau_{\text{ATE}}\hat\tau$, centred, with design 1. Two scores enter as one piece with two residuals and their covariance, because their plug-in parts are correlated.

On the log-ratio scale the loadings are $\ell_t(s) - \ell_t(c)$ on arm 1 and $\ell_r(s) - \ell_r(c)$ on arm 0, where $c$ is the constant score at which the comparison is made. The paired row of two scores is the difference of two such coordinates, so all rows of one call come from one `correct`.

### Which estimates an empty or constant cell reaches

A cell is one arm at one pattern of a score's values. It is *empty* with no row, and *constant* when a binary outcome has one value there. An empty cell gives `few_deciding_units_plugin`, and a constant one `constant_arm_cell_plugin`, as `_coefficients_on_constant_cells` (`tmle:12079`) gives a projection.

- **Calibration of one score.** The rule of a projection on $(1, s)$: with two values, a coefficient is withheld when its weight $\Phi^{-1}$ on such a cell is nonzero beyond rounding. A small weight is not let through, because it does not shrink with the cell.
- **Risk rows.** Their weight on a cell shrinks with the cell's share of the rows, so a rare value cannot matter much. The rule asks how far the row could move if the outcome means of its bad cells were wrong by up to $R$, the outcome's range, or its standard deviation when it is unbounded. For arm $a$ and pattern $p$ let $P_p = P_n[w\,1_p]$ be the share of **all** rows at the pattern, of either arm, because the arm's prediction is used on all of them. With $r_a \le R$ the largest move of a row's own prediction that stays inside the outcome's range, read row by row,

$$B = \sum_{(a,p)\ \text{bad}} P_n[w\,1_p\,|\omega_a|\,r_a] \;+\; D .$$

  $D$ is the part that is not linear in the means. The row of one score subtracts the risk of the best constant, which depends on the two arm means $\mu_1,\mu_0$ alone and is concave in them. $D$ is the largest gap between that function's tangent and its value over the four corners of the box in which the bad cells can move $(\mu_1, \mu_0)$. On the difference scale it is at most $\{\sum_{\text{bad}} P_n[w\,1_p\,r_a]\}^2$; the code computes the corners on both scales. The corners are clipped to the outcome's range, $0\log 0 = 0$, and a $B$ that is not finite withholds. Without $D$ a cell whose score is near $\hat\tau_{\text{ATE}}$ would pass with coverage 0% (review 3, P1). The paired row has $D=0$, because the constant cancels.

  The row is withheld when $B > .25$ of its SE. A bias of .25 SE takes a 95% interval to .943, so what the rule lets through costs at most .7 points. For an unbounded outcome $R$ is a scale and not a bound, which the docs say. `bound_check.py` compares $B$ with the largest change found by moving the cells, on 400 random laws a scale: no change exceeds $B$, and the largest equals it on both scales.
- **Which patterns.** The risk row of one score reads that score's own patterns, so it does not change when a second score is added. The paired row, with $\omega = \mp 2(s_1-s_2)$ on the difference scale, reads the joint patterns and the patterns of each score alone. Its bad rows are the union, for each arm, of the rows in a bad cell of any of these sets, with $|\omega|$ taken row by row. A set is read only when it has at most 10 patterns (`SCORE_CELL_LIMIT`). A continuous score has a new pattern at each row, so an empty cell there says nothing. A whole arm with one outcome value always withholds (`tmle:11240`, which the score route lacks today). The docs state this limit: the row of a continuous score does not see that a group has no untreated rows, even when the other score of the call shows it.

### Linear remainder

No reduced regression, nuisance or targeting step is added, and no estimate changes. The row is not of the form that [the audit](../../guide/linear-remainder-audit.md) covers.

## 2a. Four questions

The row is outside the early-challenge trial, which has its five. The answers are here because they are cheap.

1. **Can it work at all?** Yes. A prototype outside the repository ([patch](probes/prototype.patch)) was run on 80 sampling units of 25 rows with a level in 7 to 9 of them, and five folds. The exact check in section 2 came first:

| cell | coefficient | coverage, main | coverage, prototype | SE over SD, main | prototype | fits of the prototype |
| --- | --- | --- | --- | --- | --- | --- |
| JKn, level filling 4 pairs | projection V | .898 | .954 | 1.029 | 1.020 | 3,000 |
| JKn, lognormal weights | projection V | .884 | .944 | .903 | .981 | 2,000 |
| bootstrap, 200 replicates | `TMLE(msm=)` A V | .879 | .949 | .908 | .999 | 2000 |
| JKn | `LTMLE(msm=)` duration times V | .909 | .951 | .965 | 1.038 | 1500 |
| JKn, dense | the intercept, V | .943, .940 | .947, .940 | .937, .962 | .938, .963 | 300, same samples |
| cluster jackknife | `TMLE(msm=)` A V | .935 | .970 | 1.023 | 1.023 | 200, cap only |
| refit, JK1 | `TMLE(msm=)` A V | not run | .970 | not run | 1.009 | 200, cap only |

Main has 1,000 fits a thin cell (1,500 for the filled one). On the same samples the dense SEs differ from main's by about .1%, against a gate of .5%.

2. **Which routes reach the code?** The table in section 4.
3. **Which input would break the rule?** The risk difference with 3 to 10 untreated rows among 1,000 at a value: .66, .71 and .86 with the correction (.55, .37 and .73 now). These are X319's documented limit for few rows of a binary outcome, and the estimates carry the sparse label. The rule makes them better and not good. Next hardest: 4 thin units that fill 2 pairs, where the interval is conservative (.965 to .972).
4. **What ends the row?** For the variance: a sizing pilot of 20,000 fits with coverage outside [.943, .97] or an SE ratio outside [.93, 1.07] in a thin cell, at the study's size. The row then returns to its plan. The cap alone is no fallback: it covers .928 to .938 on five of the seven layouts of the review. The empty and constant cells ship in any case.

## 3. Code

| # | file | change |
| --- | --- | --- |
| 1 | `leverage:1146` `correct`, `:826` `correct_working_model`, `:669` `PointLeverage` | an argument `replicates`. With it, `correct` collects $V_{kg}$, $P_{kg}$ and $X_{kg}$, applies $C$ in place of `_centring_factor`, and stores the record on `DecidingDesign`, whose `deciding_dfs` then returns $\nu_c$. The arithmetic is one new class, `ReplicateForm` |
| 2 | `leverage:669`, `influence:6671` `_corrected_coefficients` | a flag `keeps_curve` for a jackknife or refit fit: the estimate keeps the first-order curve and takes the deciding record |
| 3 | `tmle:11368` `_projection_leverage` | no early return for a jackknife or replicates; sets the two fields |
| 4 | `longitudinal:6892` `_msm_estimates`, calls at `:10595` and `:14986` | the record is kept on every route. `corrected=` then means "use the corrected curve" and is false for a jackknife and a refit |
| 5 | `replicate:789` `with_linearized` | the status and the cap of `deciding_reference`, and `design_df` set to the design's own count. An estimate with a deciding record leaves the nonzero-row count out, so it cannot withhold the fit |
| 6 | `influence:5038` replicate branch of `make_estimate` | the same cap, after the branch, by one shared function |
| 7 | `curves:280-385` heterogeneity test | `recorded` no longer excludes replicates. `_joint_reference.py` draws $S$ through the design's form: unit totals $u_{kg}$ from the working law, then $t_{kg}$, $L$ and $C$. The p-value is the largest of the chi-square, that law, and Hotelling at the design's own count |
| 8 | `curves:2402`, `:2605` | the score route: one joint correction for the calibration, the risk difference and the paired row; the cell rules of section 2; the whole-arm check; replicates allowed. `_check_score_settings` (`src/cleverly/study.py:5909`) refuses the jackknife and the refit, as an inference gap like the bootstrap's |
| 9 | `replicate:942`, `cluster_jackknife.py:624` | `refit_withheld` reads the estimate and not only its status, as section 2 says |
| 10 | `replicate:970` `refit_estimates`, `_learner_assessment.py:754` | the refit record stores the linearized variance of the corrected curve, which the learner assessment compares its own refits with |
| 11 | `replicate:457` `uncentred_estimates`, `longitudinal:6665` | both read the curve's mean less `score_offset` |

A shared `replicate_reference(deciding, df)` in `influence` serves lines 5 and 6, so the two cannot differ. For the calibration, line 8 calls X319's `empty_cells` and `constant_cells` as they stand, and their `unread` record has a loading of 0 on the risk coordinates of the joint `correct`. Otherwise `unestimable_shares` would withhold a risk row whatever $B$ is. The risk rows need one new function for the patterns, shares and $B$.

Traps, each found by running the prototype:

1. `make_estimate` overwrites `reference_df` on replicates. A contrast that equals a curve point read t(40) where the point read t(3.27).
2. `design_df` was `None` on replicate projections. Dense curve points then read the normal, and the test read Hotelling at the thin coefficient's 3.34.
3. The replicate centring warning reads the mean of the curve. A corrected curve has a nonzero one by construction, so sound fits would warn.
4. Both variances can apply one status each. `few_deciding_units_plugin` and `constant_arm_cell_plugin` withhold and win over `concentrated_psu_plugin`, which only labels.
5. The covariance of two coefficients under replicates (`replicate:1316`, `VarianceOperator`) must read the same curves as their variances.

6. A coefficient below 3 units keeps `few_deciding_units_plugin` under a refit and never reads the refits (`replicate:1014`). Otherwise `replicate_refit_plugin` wins over the t.

Cost: the form holds three small matrices a unit and piece, and one $R\times R$ product a combination. The pilot fits took no measurable extra time at 80 units.

## 4. Tests

New module `tests/unit/test_replicate_projection_leverage.py`, and additions to `test_score_assessment_tmle.py`. Each has the mutation that must make it fail.

| test | asserts | mutation |
| --- | --- | --- |
| T1 | JK1 in sample, where both fits have the same estimates: the variance of each coefficient equals the clustered fit's to 1e-10 when all units are equal and the terms are constant in each unit, and to 1e-4 otherwise (2e-5 in the prototype) | keep the factor and also apply $C$; apply neither |
| T2 | exact enumeration of a working law with **unequal** units, for JK1, JKn with 2 and 4 units a stratum, BRR and Fay, with thin units apart, mixed and filling strata: $E[\text{form}] = V_A$ to 1e-10, also with `fpc` and with `mse` both ways | rev 1's rule, which reads 1.14 to 1.30 on filled strata; the first-order curve; drop either cross term |
| T3 | the same for one realized bootstrap, against its own $V_A$. Recoding the basis by a rotation and by a new order of its terms moves the curve as the coefficients. Outcome and score times 1e4 leave the calibration slope and its SE unchanged | a triangular root for the symmetric one; cut the rank in the raw basis |
| T4 | an empty cell under replicates withholds the coefficients that read it, and only those. Each route: conditional contrast, both `msm=` estimators, hazard, SDR, IPSI, blip, score | drop the record on that route |
| T5 | a constant cell does the same on the score, per arm, for both scales. A near miss with two outcome values is shown | drop the rule; test only arm 1; test only arm 0 |
| T6 | $\nu_c$ equals the two moments of the form from explicit matrices, on filled pairs too. Below 3 withholds and 3 to 39 gives a t, for the linearized, refit and jackknife variances. The refit and jackknife SEs do not move. A BRR refit with 8 thin units shows its interval; a refit that empties a cell still fails, and so does one with 2 thin units and a constant arm | drop the cap; use $K-1$ on filled pairs; let any `few_deciding_units_plugin` refit fail; let none; ignore `design_status` |
| T6b | an indicator-coded model under JKn whose thin level sits in one unit of each pair: every coefficient keeps an interval, and with an empty cell only that one loses it. A level held only by units that no replicate deletes, single and in pairs with zero `rscales`: its coefficients are withheld and the others shown. The same model with treatment coding, also with the modifier offset by 100, and with replicate weights rounded to 2 decimals under `mse=True`: its four coefficients are shown, and the contrast and curve point at that level are withheld | restore the nonzero-row count; return infinity for a zero trace; test for an exact 0 |
| T7 | a contrast, a curve point, a band and a one-term test agree with the coefficient in SE, reference and status | trap 1; trap 2 |
| T8 | the size of the heterogeneity test at .05 and .01 on exact finite designs, at the true coefficients: JK1, JKn with filled pairs, and the same with a finite-population correction of .7 | the clustered law; Hotelling at the design's count alone; whiten by $V$ |
| T9 | point, SDR and IPSI fits: no centring warning on a sound corrected fit, and one on a fit stopped early. `LTMLE(msm=)` has no such check | trap 3, both places |
| T10 | the risk difference and paired row: the correction equals an explicit matrix calculation, and the calibration rows do not move from main's (1e-12). The paired row's count of units reads the variance of the difference | drop the plug-in piece; flip $\omega$'s sign; drop one arm; two separate plug-in pieces |
| T11 | the risk rows on empty and constant cells, on both scales. Withheld: one binary score; the paired row of two binary scores with only a joint cell empty, whose two single rows are shown; a binary score S with an empty arm compared with a continuous score Z, the row of S and the paired row; an empty cell whose score equals $\hat\tau_{\text{ATE}}$, or the best constant on the log-ratio scale, with a share that makes $D$ alone exceed the bound; a binary score whose treated outcomes are all 0 at one value and all 1 at the other. Shown: the row of Z; nested scores with an empty cell where they agree; a rare value on the small side of $B$, empty and constant. Withheld just above the bound | count the patterns of the whole call; read each score alone; use the rank test; drop the bound; drop $\omega$ from it; drop $D$; count one arm's rows of a pattern |
| T12 | repeats take the smallest count over the splits; `strata=` reads the stratum's units; a truncation replay and `retarget` return the same status, SE and reference as the fit | drop each |
| T13 | save and load keep the record, and the frame prints the reference | |
| T13b | `assess_score` refuses the jackknife and the refit before any learner | drop the check |
| T14 | `verification`: all of `gates.csv` of `projection_thin_cells` recomputes from the rows. X319's fast test keeps its quarter | change one committed gate value |

Routes, for question 2:

| route | answer |
| --- | --- |
| folds, in-sample, repeats, `strata=` | covered: T4, T12 |
| clusters without replicates | unchanged; T10 and the X319 tests hold it |
| weights, unequal units, `fpc`, `mse`, `rscales`, Fay | covered: T2. The correction precedes the design's own form |
| linearized, refit, jackknife | covered: T6 |
| stored copies, truncation replay, `retarget` | covered: T12, T13 |
| contrasts, curve points, bands, joint test | covered: T7, T8 |
| empty and constant cells | covered: T4, T5, T11 |
| unconverged fits, missing outcomes | covered: T9, and T4 with censoring |
| failed refits | covered: T6 |
| strata with one, some or all units thin | covered: T2, T6, T6b |
| multipliers that differ inside a unit | covered: T2 has one such design, and asserts the stated approximation within 2% |
| continuous dose in `msm=` | covered by T4's route list through the projection piece alone |
| `DRTMLE` projection | covered: T4 calls it. Its status `reduced_regression_plugin` withholds with an estimated mechanism, and it reads the correction with a known one |

## 5. Studies

**One new study, `replicate-thin-projections`.** Laws: 80 units of 25 rows. V is 1 on 55 rows in 7 units drawn at random (90 rows in 9 units for the longitudinal cell). In `proj_fill` it is 1 on 54 rows in 6 units that fill 3 pairs. The effect varies by unit. Treatment probability is declared. Outcome regressions hold the law's terms, five folds.

| cell | reads | kept fits | gated |
| --- | --- | --- | --- |
| `proj_jkn` | JKn, lognormal weights, projection | 60,000 | V |
| `proj_fill` | JKn, level filling its strata, projection | 60,000 | V; joint test of V and X |
| `proj_brr` | BRR, projection | 60,000 | V |
| `msm_boot` | bootstrap with 200 replicates, `TMLE(msm=)` | 60,000 | V, A V |
| `ltmle_jkn` | JKn, `LTMLE(msm=)` | 160,000 (pilot) | V, duration times V |
| `score_brr` | BRR, score assessment on V | 240,000 (pilot) | calibration of V; risk difference at the dense band |
| `dense_jkn` | JKn, V on half of every unit, projection | 60,000 | every coefficient |
| `jack_msm`, `refit_msm` | jackknife, and in-sample refit, `TMLE(msm=)` | 2,000 each | reported, no gate |

Gates are those of `projection-thin-cells`: the exact 99% coverage interval inside [.94, .97] for a thin estimate and [.935, .965] for a dense one; the 99% bootstrap interval of the SE ratio inside [.93, 1.07]; dense estimates less than .5% wider; at most 1% withheld or refused. The joint test rejects within [.03, .06] by the exact 99% interval. Coverage is over kept fits.

**Control.** The same fits with main's rule: first-order curve, design degrees of freedom. It must fail each thin cell's band and lie wholly below .95. In the pilot it covers .88 to .91, so its power at 60,000 fits is 1 to rounding. `proj_fill` has a second control, rev 1's rule with its $K-1$ and no strata. Its standard error of V must fail the SE gate from above. The first law, with eight units in four pairs, put that rule on the edge of the gate, so the [design review](design-review.md) changed the law to six units.

**Power.** At 60,000 fits the thin gate passes with probability .946 at a true coverage of .944, .996 at .945 and over .9999 at .950 (`test_projection_thin_cells_design.py:175`). The pilots of section 2a have standard errors of .004 to .006, so they do not settle a cell. `score_brr` and the joint test of `proj_fill`, whose basis is V and X, have no pilot of the rule yet, because the prototype holds neither. A sizing pilot of 20,000 fits a cell on its own seed comes first, and the design test computes each cell's chance of passing from it, as X319 did. A cell below .99 gets more fits (160,000 when its pilot is .943 to .945). A pilot below .943, or a joint test outside its band, returns the row to its plan: no law is made easier to pass. Those numbers are for the thin band. The dense band starts .005 lower, so the same rule for the risk difference reads 160,000 fits at .938 to .940, and the plan below .938. It is expected near .939 to .941, because the estimate squares the average effect and has a bias of about .11 SD with either rule. All gated cells together must pass with probability at least .90.

**Red cells, declared now.** Any failed gate stops the merge, and the row returns to its plan. There is no fallback that ships a part. A control that does not fail makes its cell uninformative, and the cell is redesigned. The reported cells decide nothing.

**Comparator.** None: no package known to the project gives a leverage-corrected replicate variance of a targeted projection. T1 is an exact internal one.

**Budget.** About 0.09 to 0.31 CPU-seconds a fit from the pilots, so 23 CPU-hours for the gated cells, 8 for the sizing pilot and 6 for the two reported cells: 37, with a cap of 50. After the pilot: 41 for the declared run and 9 for the pilot. No cloud money.

**Not in the study.** The constant and empty cells of the score, which T4, T5 and T11 settle exactly. The corrected risk difference at few rows: section 2a gives it, and a pilot with a declared propensity of .97 and .985 covers .928 and .942 after the correction against .928 and .922 before, so it is not a cell that separates the rules well. It stays `experimental` through the sparse label.

**Registered studies.**

| study | reading |
| --- | --- |
| `score_assessment`, `score_assessment_compositions`, and the group `assess_score_2k` of `conditional_projection` | stand. Their risk rows rest on hundreds of rows of each arm, so the correction should move the SE by about 1/K. That is not measured yet. Each gets a row in `recorded-before.md` with a paired probe |
| `replicate_weight_tmle`, `replicate_weight_ltmle`, `replicate_weight_calibration` | untouched: no cell reports a projection |
| `projection_thin_cells`, `hazard_msm`, `blip_projection` | untouched: no replicates, no jackknife. A paired refit of 20 committed samples checks it |

## 6. Plots and assessment

The row adds no estimator, engine, target, option, estimand, result class or support key. It adds no kind to the sweep and no entry to the plot matrix.

| operation | answer |
| --- | --- |
| curve, coefficient and score plots | supported and unchanged in form. They read `ci` and leave out a withheld interval. T7 draws one of each on a replicate fit |
| refutations and negative controls | unchanged: they read point estimates or refit |
| sensitivity bounds on a projection | read the SE and the reference of the estimate. T7 checks one bound on a replicate fit |
| `subset_fraction` ladders | unchanged: refused on replicates |
| learner assessment | supported: section 3, line 10. A test on a refit fit checks that its unit SE is the corrected linearized one |
| simultaneous bands | covered by T7 through `replicate_band_units`, on the corrected curves |

## 7. Docs

- `inference.md`: "Leverage of a projection coefficient" (the false sentence; the rule for each variance; the score's risk difference; why arm means differ), "Joint test of projection coefficients" (its last paragraph on replicates), the status table, and the limits.
- `replicate-weights.md`: lines 45 to 57, the matched correction and its degrees of freedom, when a refit counts as failed, and calibrated multipliers.
- `conditional-effects.md`: the score assessment (constant cells, the risk difference, the continuous-score limit), the refusals table and line 1024's study.
- `msm-projections.md`, `scope-and-refusals.md`, `blip-projections.md:264`, `longitudinal-tmle.md` (its replicate table), `architecture-invariants.md:343`, and the user guide's `data-design.md` and `reading-output.md` where they name what replicates price.
- A new method-evidence page, `evidence.md`, the study index, and `recorded-before.md`.
- Docstrings that say a replicate variance prices leverage itself: `targets/base.py:593`, `tmle.py:11380`, `effect_curves.py:550`, `longitudinal/msm.py:563`.
- `roadmap.md`: F44's text names the sparse label and does not change. No entry closes.
- Changelog: intervals of replicate-weight projections widen, and some disappear.

## 8. Order of work

1. `leverage`, `influence` and `replicate` with T1 to T3 and T6, then the routes with T4, T7 to T9 and T12.
2. The score route with T5, T10 and T11.
3. T14, docs, and the study code. A fresh-session review, then one independent review of the finished change, both before the study starts.
4. The sizing pilot, the declaration, the run, the registration. One pull request.

**X327** (plain structural nested mean models) is planned beside this row. It adds its own entry point in `leverage`, calls `constant_cells`, `Unread` and `DecidingDesign` as they stand, and replaces some `!= 0.0` tests in `influence`, `curves`, `cluster` and `replicate` with a relative threshold. This row changes none of those: it adds one argument to `correct` and one class. Whichever is ready first lands first and the other merges main.
**X330** splits the support registry. This row changes no label, so they do not meet. **X338** changes `_msm_estimates` too: the later one merges main and keeps both statuses, the withheld one first.

## 9. Open questions

1. **Correct the variance, or only cap and withhold?** Correct it, matched to the design. The cap alone covers .928 to .938 on five of the review's seven layouts, and the SE stays up to 20% short.
2. **Include the risk difference?** Yes. It is the same call and the same missing check, and it covers 0%.
3. **Refuse the jackknife and the refit in `assess_score`, or build them?** Refuse. Nobody gets the variance they asked for today, and a refit route is its own piece of work.
4. **Put the study's cells in `projection-thin-cells`?** No. That study stands, and new cells would force a new manifest for 9.6 million rows.
