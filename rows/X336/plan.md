# X336 plan: the intervals of thin coefficients that X319 left as they were

Rev 1, 2026-12-25

Code is cited at cleverly-tmle `36e56a91` (main, with X319). `tmle` is `src/cleverly/estimators/tmle.py`, `curves` is `src/cleverly/effect_curves.py`, `longitudinal` is `src/cleverly/longitudinal/estimator.py`, `leverage` is `src/cleverly/inference/_projection_leverage.py`, `influence` is `src/cleverly/inference/influence.py`, `replicate` is `src/cleverly/inference/replicate.py`.

**In short.** X319 widened, or withheld, the interval of a coefficient that few rows or clusters decide. It left out two places: fits with replicate weights, and the risk difference of a score assessment. Both show intervals that cover 0% where an arm is empty. Replicate fits also cover 28% to 91% where a level sits in 1 to 9 sampling units. This row runs the same correction in both places. No estimate changes.

## 0. What was checked, and sources

Scripts and their outputs are in [probes](probes/). Each line is on main unless it says otherwise.

| # | finding | numbers |
| --- | --- | --- |
| 1 | **Gap 1 is real.** `calibration[S]` is shown when every untreated row at S = 1 has the same outcome. The projection coefficient of the same data is withheld | coverage 0% in each such sample (1 row: 200 of 200 samples; 2 rows: 99; 3 rows: 49) |
| 2 | **Gap 2 is real.** With 40 JK1 replicates and no untreated row at S = 1, `calibration[S]` and `cate_projection[S]` are both shown | coverage 0%: bias -0.105, SE 0.034 |
| 3 | **New: the score's `risk_difference` has the same defect**, with and without replicates. X319 did not touch it | 0% at an empty or constant arm; 37% to 73% at 2 to 10 untreated rows |
| 4 | **New: a thin level under replicate weights is too narrow**, not only an empty one. 40 sampling units, level in 1, 2, 4, 6, 10, 20 of them | coverage .28, .68, .84, .89, .94, .96, alike for JK1, JKn and bootstrap |
| 5 | `TMLE(msm=)`, `LTMLE(msm=)` and `SDR(msm=)` show empty and constant cells under replicate weights | each reproduced |
| 6 | `BlipProjection` under replicate weights already reads the corrected curve, but with the factor of the clustered variance inside, and it drops the deciding units | SE .084 on main against .089 with section 2's rule |
| 7 | A cluster jackknife and a replicate refit read the leverage in their variance, as the docs say, but the reference ignores the deciding units | normal at 4 deciding clusters; t(39) for the refit |
| 8 | The dense case is sound: 500 untreated rows | 94% to 98.5% |

The X319 docs say that a replicate variance prices the leverage itself ([inference.md](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/inference.md#leverage-of-a-projection-coefficient)). That is true of the refit. The default is the *linearized* variance, which is a variance of the uncorrected curve (`replicate:307-352`), so it is false there. Finding 4 is the measurement.

Severity: S2 for all four. The interval is wrong and shown. Every such label under replicate weights is already `experimental`, and the score's sparse cases are few, which is why it is not S1.

Sources. The correction and the degrees of freedom are X319's, with the sources it cites (Bell and McCaffrey, 2002). The replicate variances and their equivalence to the clustered one are in [replicate-weights.md](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/replicate-weights.md) and tests T2 and T3 of `tests/unit/test_replicate_weights.py`. No paper was read for this plan. Section 2 derives the one step that is new.

## 1. Scope

**Ships.**

1. The linearized replicate variance of a projection or working-model coefficient reads the corrected curve, on every route: conditional contrasts, `effect_modification=`, `TMLE(msm=)`, `LTMLE(msm=)` on means and on the hazard, `SDR(msm=)`, `IPSI(msm=)`, `BlipProjection`, and the score assessment.
2. On those routes, and under a cluster jackknife or a replicate refit, the interval takes the deciding units: withheld below 3, a t below 40, never more degrees of freedom than the design has.
3. A coefficient that reads an empty cell has no interval on any of these routes. The others keep theirs.
4. The score assessment reads constant cells as projections do, for the calibration and the risk difference, and its risk difference and paired difference take the correction.
5. Contrasts, curve points, bands and the heterogeneity test agree with the coefficients they come from.
6. A `verification` test that compares the whole committed `gates.csv` of `projection_thin_cells`.

**Unchanged.** Every point estimate. Fits without replicate weights, a jackknife or a score. The variance of a jackknife and of a refit. Arm means, whose rule is X151's. All support labels: replicate projections stay `experimental`.

**Out of scope.** The ATE's own positivity problem, which the overlap diagnostics report and which the risk difference inherits in part. `StructuralNestedMean`, the targeting curve and dose response refuse replicate weights. `DRTMLE(msm=)` and `CTMLE(msm=)` are refused.

## 2. Theory

### The correction under a replicate variance

Let $T_g$ be the total of the corrected curve over sampling unit $g$. X319's correction makes $E[T_g^2] = \operatorname{Var}(u_g)$ under the working covariance, where $u_g$ is the total of the true residuals' curve. Each replicate variance of a linear total is a quadratic form in the $T_g$:

| design | linearized variance, times $n^2$ |
| --- | --- |
| JK1 | $\frac{J}{J-1}\sum_g (T_g - \bar T)^2$ |
| JKn | $\sum_h \frac{n_h}{n_h - 1}\sum_{g \in h}(T_g - \bar T_h)^2$ |
| BRR, Fay | $\sum_h (T_{h1} - T_{h2})^2$ |
| Rao-Wu bootstrap | the JKn form, in expectation over the draws |

If the $T_g$ are uncorrelated with a common mean within a stratum, each form has expectation $\sum_g \operatorname{Var}(T_g)$. That holds for any unit sizes, because the forms do not divide by a unit's share.

So the corrected curve enters **without** the factor $(1 - s_g)\sqrt{m/(m-1)}$ of `_centring_factor` (`leverage:1129`). That factor exists only to cancel the divisor $1 - s_g$ of the library's clustered variance, which no replicate variance has. With equal units JK1 equals the clustered variance of the same fit exactly, which gives an identity test (T1).

Two approximations remain, both X319's. The $T_g$ of a fitted curve are weakly correlated: they sum to nearly 0. The working covariance is of independent rows. A stated finite-population correction in the design scales the variance as the user declared it.

The mean of a corrected curve is not 0, by an amount of order $1/n$ times the correction. In a replicate statistic it is multiplied by the change of the total weight, so it is of second order, and 0 at equal units. But any code that reads the mean as a *failure to solve the score equation* must first subtract it (section 3, trap 3).

### Degrees of freedom

$\nu = \min(\nu_{\text{design}}, K - 1)$, with $K$ X319's count of deciding units and $\nu_{\text{design}}$ from `estimate_df` (`replicate:380`). Below $K = 3$ nothing is shown. At $K$ that rounds to 40 or more the design's own degrees of freedom stand. A design's degrees of freedom are also an upper bound for the bootstrap, whose replicate count costs some. The minimum is the rule X151 takes for arm means.

**Why not the cap alone?** For arm means the library keeps the linearized variance and takes the cap only, because the *whole* arm factor widened intervals 12% to 29% in the replicate study. This correction is not that factor. It repairs the expectation of the variance and leaves the reference to the t. Measured here: with the cap alone the SE stays 20% short of the SD (.332 against .414) at 4 units; with the correction it is .381. The clustered fit of the same data gives the same number.

### Jackknife and refit

Their variance comes from refitted estimates, so it already holds the leverage, and only its reference is wrong. They keep the first-order curve and their variance, and take the withheld status and the cap. This is X151's rule for arm means again.

### The score's risk difference

On the difference scale $\widehat{RD} = P_n[s^2 - 2s\hat\tau] + \hat\tau_{\text{ATE}}^2$. Its derivative in the regressions is the weight function

$$\omega(s) = -2(s - \hat\tau_{\text{ATE}}),$$

plus on arm 1 and minus on arm 0. The fluctuation solves the score in the span of its numerators, and $\omega$ lies in that span (the span holds 1 and s). So $\widehat{RD}$ is one more coordinate of the coefficient vector $\beta$:

- a loading of $\omega$ through the same numerators, solved with the metric that `_corrected_calibration` uses (`curves:2627`);
- a plug-in piece $s^2 - 2s\hat\tau + 2\hat\tau_{\text{ATE}}\hat\tau$, centred, with design 1.

On the log-ratio scale the loadings are $\ell_t(s) - \ell_t(c)$ on arm 1 and $\ell_r(s) - \ell_r(c)$ on arm 0, where $c$ is the constant score at which the comparison is made. The paired row of two scores is the difference of two such coordinates, so all rows of one call come from one `correct`.

### Which rows an empty or constant cell reaches

A coefficient of a saturated two-valued score is $\Phi^{-1}$ times the cell differences. A functional is withheld when its weight on a cell is nonzero beyond rounding and that cell

- has no row of one arm: `few_deciding_units_plugin`, X319's rule for an empty cell; or
- has one outcome value in one arm, with a binary outcome: `constant_arm_cell_plugin`, as `_coefficients_on_constant_cells` (`tmle:12079`) does for a projection.

For $\beta$ the weight is $\Phi^{-1}$. For the risk difference it is $\omega$ at that value, which is 0 only where $s = \hat\tau_{\text{ATE}}$. A small weight is not let through, which is X319's principle. The patterns are those of each score alone, and those of both scores jointly when their number equals the rank of the pooled span.

A score with more values than the span has terms has no saturated cell. It keeps X319's correction and takes only the check of a whole arm with one outcome value (`tmle:11240`), which the score route lacks today. This limit is documented.

### Linear remainder

No reduced regression, nuisance or targeting step is added, and no estimate changes. The row is not of the form that [the audit](../../guide/linear-remainder-audit.md) covers.

## 2a. Four questions

The row is outside the early-challenge trial, which has its five. The answers are here because they are cheap.

1. **Can it work at all?** Yes. A prototype outside the repository ([patch](probes/prototype.patch)) was run on 80 sampling units of 25 rows with a level in 7 to 9 of them, and five folds:

| cell | coefficient | coverage, main | coverage, prototype | SE over SD, main | prototype |
| --- | --- | --- | --- | --- | --- |
| JKn, lognormal weights | projection V | .884 | .944 | .903 | .987 |
| BRR | projection V | .880 | .942 | .915 | .997 |
| bootstrap, 200 replicates | `TMLE(msm=)` A V | .879 | .948 | .908 | 1.005 |
| JKn | `LTMLE(msm=)` duration times V | .909 | .952 | .965 | not summarized: one of 2,000 fits raised |
| cluster jackknife | `TMLE(msm=)` A V | .935 | .970 | 1.023 | 1.023 |
| all | the intercept (dense) | .942 to .952 | .946 to .958 | .99 to 1.00 | 1.02 |

Main has 1,000 fits a cell and the prototype 2,000 (1,200 for `LTMLE`), and the jackknife has 200 each.

2. **Which routes reach the code?** The table in section 4.
3. **Which input would break the rule?** The risk difference with 3 to 10 untreated rows among 1,000 at a value: .66, .71 and .86 with the correction (.55, .37 and .73 now). These are X319's documented limit for few rows of a binary outcome, and the estimates carry the sparse label. The rule makes them better and not good. Next hardest: lognormal sampling weights with 7 units, .944 above.
4. **What ends the row?** For the variance: a sizing pilot of 20,000 fits with coverage outside [.94, .97] or an SE ratio outside [.93, 1.07] in a thin cell, at the study's size. Above the band, only the withholding and the cap ship. Below it, the row returns to its plan, because the cap alone is narrower still. The empty and constant cells ship in any case.

## 3. Code

| # | file | change |
| --- | --- | --- |
| 1 | `leverage:1146` `correct`, `:826` `correct_working_model`, `:669` `PointLeverage` | an argument `divided` (default true): whether the variance that reads the curve divides by the unit's share. Only then is `_centring_factor` applied. `correct_working_model` sets it from `data.replicates` |
| 2 | `leverage:669`, `influence:6671` `_corrected_coefficients` | a flag `keeps_curve` for a jackknife or refit fit: the estimate keeps the first-order curve and takes the deciding record |
| 3 | `tmle:11368` `_projection_leverage` | no early return for a jackknife or replicates; sets the two fields |
| 4 | `longitudinal:6892` `_msm_estimates`, calls at `:10595` and `:14986` | the record is kept on every route. `corrected=` then means "use the corrected curve" and is false for a jackknife and a refit |
| 5 | `replicate:789` `with_linearized` | the status and the cap of `deciding_reference`, and `design_df` set to the design's degrees of freedom |
| 6 | `influence:5038` replicate branch of `make_estimate` | the same cap, after the branch, by one shared function |
| 7 | `curves:280-385` heterogeneity test | `recorded` no longer excludes replicates. The largest of the chi-square, the joint law and Hotelling at the design's degrees of freedom |
| 8 | `curves:2402`, `:2605` | the score route: one joint correction for the calibration, the risk difference and the paired row; the cell rule of section 2; the whole-arm check; replicates allowed |
| 9 | `replicate:457` `uncentred_estimates`, `longitudinal:6665` | both read the curve's mean less `score_offset` |

A shared `replicate_reference(deciding, df)` in `influence` serves lines 5 and 6, so the two cannot differ. The cells of line 8 call X319's `empty_cells` and `constant_cells` as they stand.

Traps, each found by running the prototype:

1. `make_estimate` overwrites `reference_df` on replicates. A contrast that equals a curve point read t(40) where the point read t(3.27).
2. `design_df` was `None` on replicate projections. Dense curve points then read the normal, and the test read Hotelling at the thin coefficient's 3.34.
3. The replicate centring warning reads the mean of the curve. A corrected curve has a nonzero one by construction, so sound fits would warn.
4. Both variances can apply one status each. `few_deciding_units_plugin` and `constant_arm_cell_plugin` withhold and win over `concentrated_psu_plugin`, which only labels.
5. The covariance of two coefficients under replicates (`replicate:1316`, `VarianceOperator`) must read the same curves as their variances.

Not a change: `estimate_df` counts the units with a nonzero curve, so with stratified pairs a coefficient that reads one unit of each pair has no degrees of freedom and is withheld. That is the existing replicate rule and it is conservative. The docs name it.

## 4. Tests

New module `tests/unit/test_replicate_projection_leverage.py`, and additions to `test_score_assessment_tmle.py`. Each has the mutation that must make it fail.

| test | asserts | mutation |
| --- | --- | --- |
| T1 | JK1 with equal units: the SE of every coefficient equals the clustered fit's, to 1e-10, on each route | keep the factor under replicates; keep the first-order curve |
| T2 | exact enumeration of a small working law with **unequal** units, for JK1, JKn, BRR and Fay: the mean of the variance equals the variance of the true totals | the same two |
| T3 | bootstrap: the mean over many weight draws approaches T2's value | the same |
| T4 | an empty cell under replicates withholds the coefficients that read it, and only those. Each route: conditional contrast, both `msm=` estimators, hazard, SDR, IPSI, blip, score | drop the record on that route |
| T5 | a constant cell does the same on the score, per arm, for both scales. A near miss with two outcome values is shown | drop the rule; test only arm 1; test only arm 0 |
| T6 | 3 to 39 deciding units give t(min) and below 3 withholds, for the linearized, refit and jackknife variances. The refit and jackknife SEs do not move | drop the cap; let the refit read the corrected curve |
| T7 | a contrast, a curve point, a band and a one-term test agree with the coefficient in SE, reference and status | trap 1; trap 2 |
| T8 | the heterogeneity test on replicates: p equals the clustered fit's under JK1 with equal units, less the difference of the two designs' degrees of freedom | skip the joint law |
| T9 | no centring warning on a sound corrected fit, and one on a fit stopped early | trap 3, both places |
| T10 | the risk difference and paired row: the correction equals an explicit matrix calculation, and the calibration rows do not move from main's (1e-12) | drop the plug-in piece; flip $\omega$'s sign; drop one arm |
| T11 | the risk difference is withheld where $\omega \ne 0$ at an empty cell. A score value equal to $\hat\tau_{\text{ATE}}$ is the nonzero witness's opposite and is shown | withhold always; never |
| T12 | repeats take the smallest count over the splits; `strata=` reads the stratum's units; a truncation replay and `retarget` return the same status, SE and reference as the fit | drop each |
| T13 | save and load keep the record, and the frame prints the reference | |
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
| failed refits | untouched: `replicate_refit_plugin` and `jackknife_refit_plugin` still win |
| continuous dose in `msm=` | covered by T4's route list through the projection piece alone |
| `DRTMLE` projection | covered: T4 calls it. Its status `reduced_regression_plugin` withholds with an estimated mechanism, and it reads the correction with a known one |

## 5. Studies

**One new study, `replicate-thin-projections`.** Laws: 80 units of 25 rows. V is 1 on 55 rows in 7 units (90 rows in 9 units for the longitudinal cell). The effect varies by unit. Treatment probability is declared. Outcome regressions hold the law's terms, five folds.

| cell | reads | kept fits | gated |
| --- | --- | --- | --- |
| `proj_jkn` | JKn, lognormal weights, projection | 60,000 | V |
| `proj_brr` | BRR, projection | 60,000 | V |
| `msm_boot` | bootstrap with 200 replicates, `TMLE(msm=)` | 60,000 | V, A V |
| `ltmle_jkn` | JKn, `LTMLE(msm=)` | 60,000 | V, duration times V |
| `score_brr` | BRR, score assessment on V | 60,000 | calibration of V; risk difference at the dense band |
| `dense_jkn` | JKn, V on half of every unit, projection | 60,000 | every coefficient |
| `jack_msm`, `refit_msm` | jackknife, and in-sample refit, `TMLE(msm=)` | 2,000 each | reported, no gate |

Gates are those of `projection-thin-cells`: the exact 99% coverage interval inside [.94, .97] for a thin estimate and [.935, .965] for a dense one; the 99% bootstrap interval of the SE ratio inside [.93, 1.07]; dense estimates less than .5% wider; at most 1% withheld or refused. Coverage is over kept fits.

**Control.** The same fits with main's rule: first-order curve, design degrees of freedom. It must fail each thin cell's band and lie wholly below .95. In the pilot it covers .88 to .91, so its power at 60,000 fits is 1 to rounding. The failure it targets is findings 4 and 6.

**Power.** At 60,000 fits the thin gate passes with probability .946 at a true coverage of .944, .996 at .945 and over .9999 at .950 (`test_projection_thin_cells_design.py:175`). The 2,000-fit pilots read .942 to .952, with a standard error of .005, so they do not settle a cell. A larger pilot is running and its table goes in `probes/`. A sizing pilot of 20,000 fits a cell on its own seed comes first, and the design test computes each cell's chance of passing from it, as X319 did. A cell below .99 gets more fits (160,000 when its pilot is .943 to .945). A pilot below .943 is read by section 2a, question 4: no law is made easier to pass. All gated cells together must pass with probability at least .90.

**Red cells, declared now.** A thin cell above its band withdraws the variance change for that design type, which then takes the cap and the withholding only. A thin cell below its band, or a failed dense, width or withheld gate, stops the merge, and the row returns to its plan. A control that does not fail makes its cell uninformative, and the cell is redesigned. The reported cells decide nothing.

**Comparator.** None: no package known to the project gives a leverage-corrected replicate variance of a targeted projection. T1 is an exact internal one.

**Budget.** About 0.09 to 0.31 CPU-seconds a fit from the pilots, so 20 CPU-hours for the gated cells, 6 for the sizing pilot and 6 for the two reported cells: 32, with a cap of 45. No cloud money.

**Not in the study.** The constant and empty cells of the score, which T4, T5 and T11 settle exactly. The corrected risk difference at few rows: section 2a gives it, and a pilot with a declared propensity of .97 and .985 covers .928 and .942 after the correction against .928 and .922 before, so it is not a cell that separates the rules well. It stays `experimental` through the sparse label.

**Registered studies.**

| study | reading |
| --- | --- |
| `score_assessment`, `score_assessment_compositions` | stand. The risk-difference SE moves by .5% or less in their dense cells. Each gets a row in `recorded-before.md` with a paired probe |
| `replicate_weight_tmle`, `replicate_weight_ltmle`, `replicate_weight_calibration` | untouched: no cell reports a projection |
| `projection_thin_cells`, `hazard_msm`, `blip_projection` | untouched: no replicates, no jackknife. A paired refit of 20 committed samples checks it |

## 6. Plots and assessment

The row adds no estimator, engine, target, option, estimand, result class or support key. It adds no kind to the sweep and no entry to the plot matrix.

| operation | answer |
| --- | --- |
| curve, coefficient and score plots | supported and unchanged in form. They read `ci` and leave out a withheld interval. T7 draws one of each on a replicate fit |
| refutations and negative controls | unchanged: they read point estimates or refit |
| sensitivity bounds on a projection | read the SE and the reference of the estimate. T7 checks one bound on a replicate fit |
| `subset_fraction` ladders, learner assessment | unchanged: refused on replicates, or they read `with_linearized`, which carries the rule (`_learner_assessment.py:754`) |
| simultaneous bands | covered by T7 through `replicate_band_units`, on the corrected curves |

## 7. Docs

- `inference.md`: "Leverage of a projection coefficient" (the false sentence; the rule for each variance; the score's risk difference; why arm means differ), "Size of the joint test" (its last paragraph on replicates), the status table, and the limits.
- `replicate-weights.md`: lines 45 to 57, and the degrees of freedom of a stratified pair.
- `conditional-effects.md`: the score assessment (constant cells, the risk difference, the continuous-score limit), the refusals table and line 1024's study.
- `msm-projections.md`, `scope-and-refusals.md`, `structural-dynamic-effects.md` for the blip, and the user guide's `data-design.md` and `reading-output.md` where they name what replicates price.
- A new method-evidence page, `evidence.md`, the study index, and `recorded-before.md`.
- `roadmap.md`: F44's text names the sparse label and does not change. No entry closes.
- Changelog: intervals of replicate-weight projections widen, and some disappear.

## 8. Order of work

1. `leverage`, `influence` and `replicate` with T1 to T3 and T6, then the routes with T4, T7 to T9 and T12.
2. The score route with T5, T10 and T11.
3. T14, docs, and the study code. A fresh-session review, then one independent review of the finished change, both before the study starts.
4. The sizing pilot, the declaration, the run, the registration. One pull request.

**X327** (plain structural nested mean models) is planned beside this row. It adds its own entry point in `leverage`, calls `constant_cells`, `Unread` and `DecidingDesign` as they stand, and replaces some `!= 0.0` tests in `influence`, `curves`, `cluster` and `replicate` with a relative threshold. This row changes none of those: it adds one argument to `correct`. Whichever is ready first lands first and the other merges main.
**X330** splits the support registry. This row changes no label, so they do not meet. **X338** changes `_msm_estimates` too: the later one merges main and keeps both statuses, the withheld one first.

## 9. Open questions

1. **Correct the variance, or only cap and withhold?** Correct it. The cap alone covers .945 to .96 in the probes, but with an SE 20% short, so a joint test, a band or a contrast that adds two such coefficients inherits a wrong variance. It would also make a replicate fit differ from the clustered fit of the same data.
2. **Include the risk difference?** Yes. It is the same call and the same missing check, and it covers 0%.
3. **Put the study's cells in `projection-thin-cells`?** No. That study stands, and new cells would force a new manifest for 9.6 million rows.
