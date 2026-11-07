# X92 plan: plots and visualizations

Revision 3, 2026-11-07. Rev 1 review `X92-plan-review.md` (Opus medium, REVISE: 3 blockers, 9
majors, 7 minors); rev 2 re-review `X92-plan-review-2.md` (APPROVE WITH CHANGES: 6 new majors,
9 minors, partly resolved items). All findings adopted; section 11 maps them. Planning thread: cloud thread jis85z ("Plan plots and visualizations
roadmap row"), plans branch `claude/project-thread-jis85z`. Base: cleverly-tmle main fd2bfb5e
(after #562). X92 is a TRACKER row (row 41) and a PRIORITIES.md entry between X90 (rank 4) and
X91 (rank 5). Its first cleverly-tmle PR adds the `docs/roadmap.md` section and the priority-order
line. Implementation waits until the tier-1 rows (P1 parts a to c, X90) are done (Eric,
2026-11-07 02:23Z).

## 1. The ask

Eric, 2026-11-07 02:23Z: "plan a new roadmap item after the current tasks and before the survival
estimands: plots and visualizations. research the visualizations in the comparator libraries (and
other causal inference libraries) for the estimators, validation, sensitivity analyses (overlap
etc) and results (dose response curves, qini and uplift curves for cate etc). dont just include
plots because we can- each should provide unique and useful insight and have appropriate labels
aesthetics etc to look like a professional product". 02:23:58Z: "use a local thread if needed to
do research if youre blocked from some sources".

Reading: cleverly gets one plotting layer, with a short list of plots, each chosen because it
shows something that the printed summary (X89) and `to_frame()` cannot. Every plot draws numbers
the result already holds, labels them in the reader's words, and never draws an interval or band
the fit did not compute. Two CATE plots (the TOC and cumulative-gain curves) need a new
estimated quantity with intervals; that part (PR-5) is a new method with its own source read,
checklist and study. A few plots need small derived accessors in the modules that own the
numbers (section 5.3). No shipped estimate changes.

## 2. What the libraries offer

Read first-hand from source in this session (documentation sites are blocked in the cloud, so
the packages were read from the CRAN mirror on GitHub, the authors' GitHub repos, and PyPI
wheels). Function names below are the packages' own.

| package (version) | plots | notes for us |
| --- | --- | --- |
| R `tmle` 2.1.1, `ltmle` 1.3-0, `lmtp` 1.5.4, `ctmle` 0.1.2, `tipr` 1.0.2 | none | the main comparators ship no plots; users draw by hand |
| R `drtmle` 1.1.2 | `plot.drtmle`: the fitted reduced regressions E[Y - Q_n \| g_n] and E[(A - g_n)/g_n \| Q_n] against the index | method-specialist diagnostic |
| R `survtmle` 1.1.1 | `plot.tp.survtmle`: cumulative incidence per group over time, raw or isotonic-projected (`type = "iso"`) | raw against projected is the insight |
| R `concrete` 1.0.5 | `plot.ConcreteOut`: risk curves with pointwise bars and a simultaneous ribbon (`SimCI`); `plot.ConcreteEst`: TMLE convergence (norm of the score mean per step) and the distribution of intervention weights with a positivity line at 5/(sqrt(n) log n) | best survival-plot model among the TMLE packages |
| R `npcausal` 0.1.0 | `plot.ctseff`: dose-response curve with pointwise limits; `cdensity` counterfactual densities; `cv.cdensity` risk of candidates | continuous dose-response is an estimator we do not ship (section 9) |
| R `grf` 2.6.1 | `plot.rank_average_treatment_effect`: the TOC curve over the treated fraction q with 95% bars and a zero line; `plot.grf_tree` | TOC with AUTOC and Qini weights (Yadlowsky et al., JASA 2025) |
| R `policytree` 1.2.5 | `plot.policy_tree` | tree rules only |
| R `tmle3` 0.2.0 | `plot.tmle3_Fit` (initial and TMLE estimates with intervals, per parameter); `propensity_score_plot` (histogram of g by arm, faceted); `plot_vim` (importance with intervals and a zero line) | |
| R `sl3` 1.4.5, `SuperLearner` 2.0-42 | `plot.CV.SuperLearner` (cross-validated risk per learner with ±1.96 SE); `importance_plot`, `prediction_plot` | |
| R `sensemakr` 0.1.6 | `ovb_contour_plot` (adjusted estimate or t over partial R² with treatment and outcome, benchmark covariates at 1x, 2x, 3x, the threshold contour in red); `ovb_extreme_plot` | the standard sensitivity figure |
| R `EValue` 4.1.4 | `bias_plot` (the curve of RR_EU, RR_UD pairs that explain the estimate away, E-value marked); `sens_plot` (meta-analysis) | |
| R `cobalt` 5.0.0, `WeightIt` 2.1.0, `MatchIt` 4.8.2, `twang` 2.6.2, `PSweight` 2.1.2 | `love.plot` (absolute SMD before and after weighting, threshold 0.1); `bal.plot` (covariate distributions by arm, weighted); `plot.summary.weightit` (weight histogram); `plot.matchit` (QQ, eCDF, density, jitter); `twang` balance and convergence; `plot.SumStat` (balance and propensity density) | balance is standard practice for weighting estimators |
| R `adjustedCurves` 0.12.0, `survminer` 0.5.2, `riskRegression` 2026.03.11 | adjusted survival and incidence with ribbons, risk tables, difference and ratio curves, RMST and RMTL curves over the horizon (`plot_rmst_curve`); `ggsurvplot` risk table and censoring marks; `plotCalibration`, `plotROC`, `autoplot.ate` | the reference for survival aesthetics |
| Py `causalml` 0.18.0 | `plot_gain`, `plot_qini`, `plot_lift`, `plot_toc`, `plot_tmlegain` and `plot_tmleqini` (TMLE per score segment, `ci=True`), `plot_importance`, `plot_shap_values`, `plot_ps_diagnostics` (SMD), `plot_causal_tree` | TMLE-based uplift curves exist; segment intervals only |
| Py `econml` 0.17.0 | `DRTester`: `plot_cal` (GATE by predicted quantile group, with 95% CI, against predicted GATE; calibration R² in the title), `plot_qini`, `plot_toc`, `plot_uplift` with `err_type` normal, `ucb2` (two-sided uniform band) or `ucb1`; `plot_heterogeneity_tree`, `plot_policy_tree` | the closest model for our CATE assessment plots |
| Py `dowhy` 0.14 | sensitivity contours (`linear_sensitivity_analyzer.plot`, partial-linear and E-value analyzers), `plot_evaluation_results` (graph falsification histogram), causal-graph plots | |
| Py `zepid` 0.9.1 | `EffectMeasurePlot` (forest plot with the numbers in columns), `functional_form_plot`, `plot_kde` and `plot_love` (diagnostics of IPTW and AIPTW), `dynamic_risk_plot` (risk difference over time), `zipper_plot` (simulation intervals sorted, misses coloured), `labbe_plot`, `spaghetti_plot` | |
| Py `causallib` 0.10.0 | evaluation plots: propensity distribution, weight distribution, love plot (folds), calibration, ROC and PR, common support, residuals, continuous accuracy | the fullest diagnostic set |
| Py `scikit-uplift` 0.5.1 | `plot_qini_curve`, `plot_uplift_curve`, `plot_uplift_by_percentile`, `plot_treatment_balance_curve` | |
| Py `doubleml` 0.11.4 | `plot_effects` (estimates with joint intervals), `plot_tree` | |
| Py `lifelines` 0.30.3 | survival and hazard functions with ribbons, `add_at_risk_counts` | |
| Py `causal-curve` 1.0.6 | GPS dose-response (no plot code in the package) | |

What we take from the survey:

- No TMLE package ships the plots a data scientist expects; users of ltmle, lmtp and tmle draw
  them by hand. The plots that recur across packages are: estimates with intervals, survival or
  risk curves with ribbons, propensity overlap, weights, covariate balance, the sensitivity
  contour, the TOC and Qini curves, calibration by group, and learner risks.
- The packages that do best (concrete, adjustedCurves, sensemakr, EconML's DRTester) share three
  habits: they say which interval is drawn (pointwise or simultaneous), they mark the reference
  value (zero effect, the ATE, random targeting, a threshold), and they annotate one headline
  number (robustness value, calibration R², the area under the TOC).
- What they get wrong and we avoid: unlabeled y axes (grf's TOC has `ylab = ""`), symbols as axis
  labels (`E[Y-Q_n(W) | g_n(W)]`, partial R² notation), dashed limits that look like extra curves,
  default ggplot colours that fail colour-blind checks, and intervals drawn where the method has
  none (causalml's lift and gain curves have no intervals but read as estimates).

## 3. The catalog

### 3.1 The selection rule

A plot ships only when all three hold, and the plan records the answer per plot:

1. **Question.** It answers a question the reader of the result asks ("does the conclusion depend
   on the truncation bound?"). The title states the question, or the quantity where a question
   reads oddly (a forest, a survival curve), and the subtitle names the estimand.
2. **Shape.** It shows something a table of the same numbers hides: a shape over an axis, a tail,
   a trade-off between two parameters, or where along an axis the data run out.
3. **No overlap.** No other kept plot answers the same question for the same object.

### 3.2 Plots that ship

Data sources are on cleverly-tmle main fd2bfb5e. "Holds" means the object already stores every
drawn number. "Derived" means a small computation from held fields that the owning module (not
the plotting layer) adds as a public, tested accessor; section 5.3 lists them. "New" marks the
targeting curves of section 5.1.

| id | title (the question) | object and data | draws | why it earns a place | seen in |
| --- | --- | --- | --- | --- | --- |
| V1 | "Estimated effects" (quantity title) | `TMLEResult`, `TMLEResultSet`, `LongitudinalResult`, `ParameterEstimate`s from several fits or methods (holds) | forest plot: one row per estimate, point and interval, a null line (0, or 1 on a log axis for ratios), the numbers in a right-hand text column | compares several estimates, contrasts or methods on one scale; shows overlap with the null at a glance | zepid `EffectMeasurePlot`, tmle3, doubleml |
| V2 | "Risk over time" / "Survival over time" / "Mean outcome over time" (quantity titles) | `LongitudinalResult.curve(scale=)`, `simultaneous` (multiplier band), `bootstrap_band` (studentized sup-t band), `isotonic_moves` (holds); counts from `LongitudinalDiagnostics.rows[].n_followed` per regimen and node (holds) | step curves per regimen with pointwise ribbon and, where the fit has one, a lighter band at the horizons; a second panel (shared x) with the difference between regimens and its band; a count row under the axis labelled "Following the regimen, uncensored" (not "at risk": it can include rows that already had the event) | shows when the regimens separate and where the data thin out; the table cannot show the shape or the thinning | concrete, adjustedCurves, survminer, survtmle |
| V3 | "Restricted mean survival up to each horizon" (quantity title) | `rmst()` / `rmtl()` at the integer horizons of a fit that reports every node (holds; `rmst` refuses otherwise) | RMST per regimen as points joined by a thin line at integer horizons, pointwise intervals only (no fit computes a band for RMST over the horizon); difference panel | the horizon choice drives RMST; the curve shows how | adjustedCurves `plot_rmst_curve` |
| V4 | "How does the mean outcome change with the dose?" | counterfactual means per declared level of a multi-level treatment (holds) and a point-treatment `MSMProjection` fit over them (`cleverly.msm`); the working model's fitted mean at each level with its pointwise interval is derived (5.3) from the coefficients' influence curves | the per-level means as points with intervals; the working-model line on the outcome scale with "95% pointwise interval of the working model"; a model with baseline-modifier terms draws one line per declared modifier value, or refuses | shows how well the working model summarises the means, which the coefficient table cannot | npcausal `plot.ctseff` (different estimator) |
| V5 | "How does the effect change as the policy shifts?" | one fit whose request holds a sequence of modified treatment policies or IPSI δ values (`study.py:2307-2320`, `2371-2412`) (holds); its `SimultaneousBands` when that fit computed them | the effect against the policy parameter, pointwise intervals, the joint band as marks at the policies only from that one fit (refused on repeated fits today, `estimators/tmle.py:553`), a null line. An axis is drawn only when every policy is one family with one scalar parameter (all `Shift` deltas with one cap, stated in the subtitle; all `Scale` factors; scalar δ on a log axis); otherwise the plot falls back to V1. Separate fits are never joined into a band | shows the policy-response shape (Kennedy 2019 draws exactly this for IPSI); one number per shift hides the shape | npcausal ipsi figures, lmtp users by hand |
| V6 | "Conditional effect by <modifier>" | `EffectCurveResult` (projection or EP curve), `CurveBand`, `predict(..., interval=True)` (holds) | the curve over one modifier with pointwise interval (projection only; an EP curve carries none and the note says so), the band as marks at its declared grid points only, a rug of the modifier's distribution, the ATE as a reference line; other continuous modifiers must be held at declared values (`at={...}`), otherwise the plot refuses; small multiples for a categorical second modifier | shows where the effect changes and where data are thin | EconML CATE interpreters |
| V7 | "How much does targeting by this score gain?" (TOC) and "Extra outcomes from targeting by this score" (cumulative gain) | new: `TargetingCurve` (section 5.1) | TOC(q) with reference 0, or the cumulative gain G(q) = q · E[τ(X) \| top q by score] with reference q · ATE, over the treated fraction q on the declared grid; pointwise intervals and the uniform band as marks at the grid points; the area (AUTOC, or the Qini RATE) with its interval in the subtitle; up to three scores on one axes | answers "is the score finding people who benefit more, and how much is gained at each budget"; the main CATE validation plot in grf, EconML and causalml | grf, EconML DRTester, causalml, scikit-uplift |
| V8 | "Do the predicted effects match the measured ones?" | `CurveCalibration` bins (holds, descriptive) | the bin's doubly robust contrast against the mean predicted effect, the 45-degree line, "linear calibration slope and intercept" (the projection on (1, s), not the slope of the drawn bins) in the subtitle; no interval, with the note "descriptive: bins of out-of-fold refits"; intervals come only for a held-out score from `TargetingCurve` group effects (5.1) | shows where along the prediction range the curve over- or under-states the effect | EconML `plot_cal`, scikit-uplift `plot_uplift_by_percentile` |
| V9 | "Predicted probability of treatment, by group" | `result.repeats[r].nuisance.propensity` (out-of-fold, untruncated, `estimators/_nuisance.py:561-568`), `PositivityReport` bounds and tail mass (holds); weighted by the data's weights | mirrored histograms (treated above, untreated below) on a shared probability axis, the truncation bounds as vertical lines with the share of rows beyond each, one panel per arm against the rest when there are more than two arms; with repeats, the first repeat, and the note says so; refused for a continuous treatment | the standard overlap check; shows where one group has no counterparts | tmle3, MatchIt, cobalt `bal.plot`, causallib, twins notebook |
| V10 | "At which time point do the weights grow too large?" | per row and node, the weight the fit used (`obs_weights * clever` on `trained_on`, `validation/longitudinal.py:776`, `810-813`) and the raw and bounded cumulative probabilities (`RegimenFit.cumulative_unbounded`, `cumulative`, `longitudinal/sequential.py:814`, `825`), read by a thin derived accessor (5.3); `LongitudinalStageRow.effective_n`, `share_truncated` (holds) | per node a box of the log used weights with the declared bound marked and the share beyond it (no bound line at an IPSI tilt node, whose factor is never bounded), and a second panel of the effective sample size over nodes; the largest horizon of a curve fit and the first repeat by default, named in the note | shows at which decision point positivity breaks down, which a single summary hides | concrete weight distribution |
| V11 | "Covariate balance before and after weighting" | new descriptive computation (5.2) | love plot: absolute SMD per covariate, two markers (unweighted, weighted), a 0.1 reference line, sorted by unweighted SMD | checks the propensity model on the covariates the reader knows; standard in every weighting package | cobalt, causallib, causalml, zepid |
| V12 | "Does the estimate depend on <parameter>?" | `TruncationCurve` (bound), `MarginalSensitivityBounds` (Γ), `MissingnessTilt` (tilt) (holds) | the estimate (or the bounds interval for Γ) with its interval against the parameter; a null line; the breakdown or tipping value marked; for truncation, a second panel with the truncated share | one family for every "estimate across a declared parameter" analysis: shows where the conclusion changes | sensemakr extreme plot, concrete |
| V13 | "How strong would hidden confounding need to be?" | `SensitivityContour` / `contour_data` cells over (cf_d, cf_y) partial R² (`omitted_variable.py:3448-3481`), each the median over draws of the bias-adjusted bound with no sampling error (`_edge`, `:2746-2749`); `BenchmarkResult`; `RobustnessValue["rv"]` (holds) | filled contour of the cells with the colour-bar label "Bias-adjusted lower (or upper) bound, no sampling error"; the null contour bold; benchmark covariates marked at their multiples; the point robustness value on the diagonal, with ρ and the bound side in the subtitle. A confidence-limit contour is not drawn: the limit (`_limit`, `:2752-2768`) is not on the grid, and the plot does not compute it | the standard sensitivity figure: shows the trade-off between the two strengths, which a single robustness value cannot | sensemakr, dowhy |
| V14 | "How far does the estimate move under a simulated common cause?" | `SimulatedConfoundingResult` cells over its own `ConfounderStrengthGrid` (signed perturbation strengths and flip probabilities), `movement_scale`, `calibrations` (holds) | a heat map of the estimate over two strength axes in their own units, the null crossing outlined; a grid with more axes (vector-treatment components, a direct-effect intermediate) draws small multiples over the extra axis at declared values, or refuses; failed cells hatched and counted in the note; calibrations marked on an axis only when their scale matches it, listed in the note otherwise; the note says "qualitative: not a bound or an interval" | covers the estimators the omitted-variable bound does not (longitudinal, learned rules, incremental), so for those fits it is the only answer to V13's question | dowhy simulated confounders |
| V15 | "Which learners carry the fit?" | `SuperLearnerDiagnostics.cv_risk`, `weights` (holds); `CTMLESelection.cv_risk` along the candidate sequence (`estimators/ctmle.py:1255`) (holds) | two panels: cross-validated risk per candidate and the ensemble weights; no ensemble-risk line, because `ensemble_cv_risk` scores weights on the predictions they were fitted to (`learners/super_learner.py:318`); for C-TMLE, the cross-validated risk along the sequence with the chosen step marked | shows whether one learner dominates the ensemble and which ones fail; for C-TMLE, whether the selection was sharp | SuperLearner, sl3 |
| V16 | "Are the predicted probabilities calibrated?" | `NuisanceModelReport.calibration` bins of the cross-fitted propensity and binary-outcome predictions (`validation/nuisance.py:1340-1362`) (holds) | weighted mean observed against mean predicted per bin, point size by bin count, the 45-degree line, "logistic calibration slope (1 = calibrated)" in the subtitle; no interval ("descriptive") | miscalibrated propensities distort the weights; the slope alone hides where | causallib, riskRegression |
| V17 | "Estimates across cross-fitting repeats" and "Bootstrap distribution" | `result.repeats[r].psi` (holds, points only), the reported combined estimate and interval; `BootstrapResult.draws` (holds) | a strip of per-repeat points with the reported estimate and interval as the reference; a histogram of the draws with the normal approximation overlaid and the percentile limits marked | shows split sensitivity, and skew that would make a Wald interval wrong | none found in the surveyed packages |
| V18 | "Simulation intervals, sorted" | `StudyResult` replications; interval limits added to `ReplicationRecord` (5.3), with a check that each drawn interval agrees with `covered` | zipper plot per estimand: intervals sorted by their centred position, misses coloured, coverage and the target level in the subtitle | shows whether misses are one-sided (bias) or symmetric (variance), which a coverage number hides | zepid `zipper_plot` |
| V19 | "How concentrated is the uncertainty?" | `ParameterEstimate.influence_curve` (holds), summed within clusters on a clustered fit | the share of the sum of squared influence values carried by the top k% of rows (or clusters, labelled "share of clusters"), against k, with the even-spread diagonal and the top 1% share in the subtitle; on a repeated or fold-evaluated fit the note says this is not the reported variance; an estimate whose inference is not from the influence curve draws nothing and says why | shows when a few rows carry the standard error, the estimator-side reason a Wald interval can mislead even without a bootstrap | none found in the surveyed packages |

### 3.3 Plots considered and dropped

| plot | source | why dropped |
| --- | --- | --- |
| uplift (gain) curve on a total scale and lift chart | causalml, scikit-uplift | V7's cumulative gain is the gain curve per person; the lift chart is a rescaling of the TOC |
| treatment balance curve | scikit-uplift | a randomization check with no causal reading on observational data |
| histogram of predicted CATEs | common | the spread of predictions overstates heterogeneity (it includes estimation noise); V7 and V8 answer the question it seems to answer |
| initial against targeted estimate | tmle3 | the initial plug-in has no valid interval and no result field a reader uses; not drawn |
| targeting convergence (score norm per step) | concrete | the score check is one number per fit for the shipped one-step and iterated fluctuations; the summary table already shows it |
| DR-TMLE reduced-regression fits | drtmle | a method-specialist diagnostic; the residual readings in `result.diagnostics` cover it for the reader |
| E-value bias plot | EValue `bias_plot` | the curve RR_EU · RR_UD / (RR_EU + RR_UD - 1) = RR is fixed by one number, so it shows nothing beyond the E-value. It appears once as an explainer figure in the user-guide page, not as an API plot |
| ensemble against best-candidate risk | SuperLearner | needs nested cross-validation (refits), which a pure plotting layer cannot do; the stored ensemble risk is optimistic |
| policy tree, causal tree | grf, policytree, econml, causalml | cleverly's learned rules are not trees in general; a tree rule can use scikit-learn's `plot_tree` |
| causal graph | dowhy | cleverly declares the adjustment set, not a graph |
| extreme-scenario plot | sensemakr | a slice of V13 |
| ROC and precision-recall of the propensity | causallib | separation of the propensity measures overlap badly and is shown better by V9; high AUC is not a defect |
| functional form, L'Abbé, spaghetti plots | zepid | exploratory data plots, outside a results library |
| counterfactual densities | npcausal `cdensity` | no shipped estimator |
| refutation tests on the forest | (rev 1 V1) | a `RefutationTest` holds no interval and its expectation is text (`validation/refute.py:430-460`); the printed report already states each verdict |
| point-treatment weight histogram | WeightIt, causallib | covered by V9's truncation lines and the summary's effective sample size |
| longitudinal covariate balance per node | cobalt | out of scope until the point-treatment V11 exists; a later row can extend it |

### 3.4 What the coverage looks like by audience

Marketing: V6, V7, V8, V5 (pricing shifts), V1. Clinical trials: V2, V3, V1, V9, V12, V13.
Policy and performance evaluation: V5, V4, V1, V13, V14. Economics: V4, V5, V11, V13. Method
validation (all): V15 to V19.

## 4. Design

### 4.1 API

- A new subpackage `cleverly.plotting`, one function per plot family, named for what it draws:
  `forest` (V1), `curve` (V2 to V6, dispatching on the object), `targeting` (V7),
  `calibration` (V8, V16), `overlap` (V9), `weights` (V10), `balance` (V11), `sensitivity`
  (V12), `confounding` (V13, V14), `learners` (V15), `repeats` and `bootstrap` (V17), `zipper`
  (V18), `influence` (V19).
- Each object with one natural plot gets a `plot()` method that calls its function. A fit with
  several plots (a `TMLEResult` has V1, V9, V11, V19) keeps `plot()` for its main one and the
  reader calls the others with the fit, `cleverly.plotting.overlap(result)`, so one name per
  plot holds everywhere. No facade gets plot methods. The `plot()` methods and their owning PRs:

  | PR | `plot()` methods |
  | --- | --- |
  | PR-1 | `TMLEResult`, `TMLEResultSet` (V1); `TruncationCurve`, `MarginalSensitivityBounds`, `MissingnessTilt` (V12) |
  | PR-2 | `LongitudinalResult` (V2 when the fit has horizons, else V1); `EffectCurveResult` (V6) |
  | PR-3 | `CurveCalibration` (V8), `NuisanceModelReport` (V16), `SuperLearnerDiagnostics`, `CTMLESelection` (V15), `BootstrapResult` (V17), `StudyResult` (V18), `CovariateBalance` (V11, new) |
  | PR-4 | `SensitivityContour` (V13), `SimulatedConfoundingResult` (V14) |
  | PR-5 | `TargetingCurve` (V7, new) |
- Each function takes `ax=` (or `fig=` for two-panel plots) and returns the `Axes` or `Figure`
  it drew, so a caller can compose and restyle. It takes plain-language labels as arguments
  (`outcome_label=`, `treatment_label=`, `units=`, `time_label=`, `labels=` for arms and
  regimens) and defaults them from the result's declared names.
- Pure: no refit, no new estimate, no random draws, nothing cached on the result. Each plot
  reads the object's existing fields or `to_frame()` (V7 reads its own new result object).
- `matplotlib` stays an optional dependency through the existing `plot` extra (`matplotlib>=3.7`,
  not pinned further). Importing `cleverly` never imports matplotlib; calling a plot without it
  raises an `ImportError` that names `pip install "cleverly[plot]"`.
- No plotly or seaborn dependency. An interactive backend is out of scope (section 9).

### 4.2 Style

- A cleverly style that never changes the caller's global settings. Each function sets the
  properties it relies on directly on the figure, axes and artists (face colour, fonts, line
  widths, spines, grid), because settings read at draw or save time would be lost when an
  `rc_context` exits; tests read those properties. `cleverly.plotting.style()` is a context
  manager for users who want their own plots to match. The figure face is opaque white, so a
  figure reads on the docs site's dark theme too.
- Colours: the validated categorical palette of the data-visualization reference (slots in fixed
  order: blue `#2a78d6`, orange `#eb6834`, aqua `#1baf7a`), committed as a constant. A series is
  one coloured entity (a regimen, arm, score or method). Rows of a forest, bars of one encoding,
  the ribbons and markers of one entity, and grey references are not separate series. One cap
  everywhere: at most three series on one axes, the three slots that pass the colour-vision
  checks for every pair. With four or more entities the plot becomes small multiples, one panel
  per entity, drawing that entity in its slot-1 colour and the others as grey context. PR-1 runs
  the palette validator (`validate_palette.js --pairs all --mode light`, against the white face)
  and commits its output beside the constant. Reference lines (null, ATE,
  random targeting, 45 degrees) are neutral grey and dashed. A regimen or arm keeps its colour
  across every plot of one result (colour follows the entity).
- Identity never rests on colour alone: each series also differs by marker or line style and
  carries a direct end label. The legend lists only interval kinds and reference lines.
- Intervals: the pointwise interval is a ribbon (alpha about 0.25) or error bars; a band is a
  lighter, wider ribbon (alpha about 0.12) behind it over a curve the fit evaluates on a fine
  grid, and bracket marks at the grid points over a finite grid (V6, V7, V5), never a ribbon
  that suggests a claim between grid points. The one exception is in rule 2. The legend names each with its level and kind:
  "95% pointwise interval", "95% simultaneous band (multiplier)", "95% simultaneous band
  (bootstrap sup-t)". A fit with both bands draws the one its summary reports as primary and
  names the other in the note.
- Typography and layout: titles state the question (section 3.2), a subtitle line carries the
  headline number or the estimand ("Average treatment effect, risk difference"); axis labels
  in words with units; numbers formatted to the summary's decimals (X89 `_summary` formatting);
  top and right spines off; a light horizontal grid only; default size 7 x 4.5 inches; text 10
  to 12 points; long labels wrapped, not shrunk. Ratios on a log axis with the null at 1.
- One y-scale per axes, always. Two measures of different scale go in two panels with a shared
  x axis (V2 difference panel, V10, V12 truncated share, V15).
- Words: estimand and column names come from the X89 summary vocabulary
  (`cleverly._summary.vocabulary`), so a plot and a printed summary say the same thing. No
  library words on the figure (protocol, nuisance, fluctuation, rung).

### 4.3 Honesty rules (each one has a test, section 6)

1. Draw only what the object holds. A result whose inference is withheld (points only) draws
   points with no interval and adds a note line with the reason the result gives.
2. Draw a simultaneous band only when the fit computed one (`simultaneous`, `bootstrap_band`,
   `CurveBand`, a `TargetingCurve` band); never widen a pointwise interval into a band, never
   join pointwise limits or separate fits into a band, and never draw a band between the grid
   points it covers. The one exception: a discrete-time curve (V2) from a fit that reports every
   node is constant between nodes, so its pointwise ribbon and band are step ribbons, with the x
   axis in node units (or time units through `time_label`). A fit that reports a declared subset
   of horizons draws points and bracket marks at those horizons only.
3. A result labelled `experimental`, or a band whose own `support` is experimental
   (`SimultaneousBands.support`, the bootstrap band's support), says so in the note line, with the
   support reason.
4. Descriptive quantities (calibration bins, learner risks, balance, per-repeat points) carry no
   interval unless the object holds one, and the note says "descriptive".
5. Survival levels and contrasts come from `curve(scale=...)`, never from `1 - x` in the plot
   layer (the contrast map is a negation, `estimator.py:2742`).
6. Where an isotonic projection binds, draw the projected curve and the raw estimates as hollow
   markers, and say so.
7. A fit that refused a view (two-cause survival complement, for instance) refuses the plot
   with the same reason; no plot invents a view.
8. A quantity optimistic by construction is not drawn as a comparison (the in-sample ensemble
   risk, V15).
9. Each sensitivity figure says which quantity it maps: the bias-adjusted bound without sampling
   error (V13), and the units of its own strength axes with "qualitative" (V14).

## 5. New computations

### 5.1 Targeting curves (TOC and cumulative gain)

The one part with new statistics, and a new method in the package's sense, so it carries the
whole method checklist below. It stays inside X92 (Eric asked for Qini and uplift curves in this
row) as its own PR (PR-5), so the other PRs stay presentation-only. It is gated on the first-hand
source read `X92-sources.md` (Yadlowsky, Fleming, Shah, Brunskill and Wager, JASA 2025,
arXiv:2111.07966; Imai and Li, JASA 2023, arXiv:1905.05389), which a local research thread is
writing because arxiv is blocked in the cloud. This section is a draft until that file lands;
PR-5's plan amendment fixes every open choice below against the file and gets its own Opus
review.

**Estimand.** For a priority score S and the evaluation population, with ties in S broken at
random (the estimand grf's averaging within ties defines, which is well defined and linear in q
across an atom):

- TOC(q) = E[τ(X) | S in the top fraction q] - ATE, over a declared finite grid of q, by default
  q = 0.1, 0.2, ..., 1.0 as in grf (q = 1 gives 0 and is drawn as the anchor);
- the cumulative gain G(q) = q · E[τ(X) | S in the top fraction q], whose random-targeting
  reference is q · ATE, so G(q) - q · ATE = q · TOC(q);
- the two areas: AUTOC = ∫ TOC(q) dq and the Qini RATE = ∫ q · TOC(q) dq (grf's `AUTOC` and
  `QINI`), each a scalar with an interval.

The top fraction is defined by the score's own quantile in the evaluation population, not by a
threshold fixed from training predictions. EconML's `DRTester` estimates the fixed-threshold
version, so its comparison must either match the threshold rule or report the difference
(`docs/architecture-invariants.md`, theory and comparators).

**Where the score comes from.** Two routes, and `X92-sources.md` must say which one each source
supports:

1. A score fitted on other rows (the shipped `score_assessment` setting; an
   `EffectCurveResult` column fitted on these rows carries `PREDICTION_PREFIX` and is refused,
   as today).
2. A declared sample split for the common case, a curve the user fits on their own data:
   `targeting_curve(study, ..., split=0.5, random_state=...)` fits the CATE curve on one part and
   evaluates it on the other, stating that the evaluation uses only that part. A cross-fitted
   estimand (the average over folds of fold-specific TOCs) is the alternative; it ships only if
   the source read finds a result for it (Imai and Li's cross-fitting setting is the candidate),
   and otherwise is refused with that reason.

**Estimator.** The doubly robust scores Γ from the cross-fitted nuisances of an ATE fit on the
evaluation rows, ranked by S, averaged within ties.

**Inference.** At a fixed q the estimated quantile adds the term -μ(s_q) (1{S ≥ s_q} - q) / q to
the influence function, with μ(s) = E[τ(X) | S = s]. Estimating its variance needs μ at a point,
a local regression with a tuning choice, so it is not a routine delta step. The default is what
the source supports: grf's half-sample bootstrap standard errors for the pointwise intervals and
the two areas, and no band. grf draws pointwise bars only, and EconML's uniform band is built on
its fixed-threshold estimand. A uniform band over the declared grid ships only if
`X92-sources.md` licenses one (for example a sup-t from the same bootstrap draws, with a theorem
for the evaluation-quantile estimand); it then excludes the q = 1 anchor, which has zero
variance, and V7 marks it at the grid points only. The influence-function route ships only if
the source gives a theorem for it, including how μ(s_q) is estimated.

**Questions for `X92-sources.md`.** Besides the routes above: whether the claim "targeting beats
random" calls for a one-sided interval or band (EconML ships `ucb1`); how sampling weights and
clusters enter (`score_assessment` reads `data.weights` and `data.cluster`,
`effect_curves.py:747-750`; grf bootstraps by cluster); the difference scale only, with ratio
scales refused; which arm pair a multi-arm fit uses; and the paired comparison of two scores.

**What `X92-sources.md` settled (plans #489, 2026-11-07).** PR-5's plan amendment starts from
these, and its Opus review checks the two items marked [derivation] there:

- AUTOC and the Qini RATE with half-sample bootstrap standard errors are covered (Yadlowsky et
  al., Thm 3, Lemma 4, Cor 7, Prop 8): they ship first.
- The pointwise TOC at a fixed q is claimed in the paper (Ex 1, Sec 8), but the proof does not
  cover it: Thm 3 needs a weight with a continuous derivative (Assumption E), and the fixed-q
  weight is a step. Its asymptotic linearity and a sup-t band over the grid from the same
  half-sample draws are derivations in the sources file, not published results. They ship only
  if the PR-5 review accepts them as standard steps; otherwise the fixed-q points are drawn
  without intervals and the note says why.
- No source gives a uniform band theorem. The paper states a one-sided null but reports a
  two-sided p-value.
- The cross-fitted (fold-average) route has no source for doubly robust scores (Imai and Li
  cover randomized trials with difference in means only), so it is refused. Route 2, the
  declared split, stays.
- Imai and Li's PAPE_p = p · TOC(p) confirms the q · ATE gain convention of V7.
- Weights and clusters appear only in grf's code (cluster half-sampling, weighted cumulative
  sums), with no theorem: they read experimental. Ratio scales have no source and are refused.
- EconML's `DRTester` cites no source for its band, uses a fixed-threshold estimand, and its TOC
  influence function is wrong except at TOC = 0; its Qini influence function is correct. It is
  a comparator for the Qini curve only, with the threshold difference reported.

**Route 2's reading.** The split route assesses the curve fitted on the training part, not the
curve the user fitted on all rows; the summary and the V7 subtitle say so.

**Paired comparison of two scores.** TOC_A(q) - TOC_B(q) and the difference of the areas, from
one set of paired bootstrap draws as grf does (`rank_average_treatment.R:237`, `251`), drawn as a
second panel of V7. Overlapping curves cannot answer "does the model score beat a simple risk
score?"; this does. Gated on the same source read, with study cell C below.

**Group effects for V8.** For a score from route 1 or 2, the effect within each quantile group of
S is a difference of two cumulative terms and gets intervals from the same inference. These are
the intervals EconML's `plot_cal` draws. They are not the bins of `CurveCalibration`, which rank
rows by a mixture of fold-specific refits and include a log-ratio scale; those stay descriptive.
Group effects on a ratio scale need their own influence function and are refused in PR-5.

**Method checklist.** An eligibility statement under `docs/roadmap.md` "Eligibility" (published
estimand; the split route is the published setting; the cross-fitted route only with a source);
a result object `TargetingCurve` with `summary()` and `to_frame()` in the X89 layout and a
`plot()`; a support label (supported only for the configurations the study measures,
experimental otherwise); a capability row; a row in the implementation validation grid; and the
technical-reference section with the study page.

**Evidence.** Exact checks on a finite-support law where the TOC is a known function of the law;
mutation controls for the sorting direction, the tie rule, the reference line (a q · ATE line
under the TOC convention must fail) and a score fitted in-sample. The registered study
`targeting-curves` has these cells, each able to fail for its own reason:

| cell | law | what it measures | fails when |
| --- | --- | --- | --- |
| H | heterogeneous, μ(s_q) far from the ATE at the grid points | coverage of pointwise intervals, band and areas | the quantile term is wrong or dropped |
| P | heterogeneous, a good score | the band's rejection rate of TOC ≡ 0, against a declared floor computed in the design test | the band has no power |
| U | heterogeneous, a useless score (TOC ≡ 0) | coverage at zero | the method reads noise as targeting gain |
| N | no heterogeneity | coverage and the type-I rate of the band | |
| D | discrete score with atoms at grid quantiles | coverage under random tie-breaking | the tie rule is wrong |
| S | route 2, the curve fitted on an independent training part per replicate | coverage on the evaluation part | the split leaks |
| C | two scores with a known TOC difference | coverage of the paired difference and of the area difference | the pairing is lost (an unpaired variance) |

Sizing follows the rules in `AGENT-BRIEF.md` ("Calibration cells need R sized for pass
probability", 0.90 or more for each calibration cell, computed in the design test) and the
project's study lessons (primary n at least 1,000; replicate budgets the smallest multiple of 400
with family-wise pass probability at least 0.95). An Opus medium design review checks the design
before the run, which happens in a separate Sonnet runner thread. EconML's `DRTester` (Python,
threshold rule matched or the difference reported) is a comparator in the study; grf's RATE
needs R, runs locally and never blocks.

### 5.2 Covariate balance

Descriptive, no inference: per covariate, the standardized mean difference raw and under the
fit's inverse-propensity weights (pooled-SD denominator as in cobalt's default), for binary point
treatments and each arm against the rest for more arms, using the first repeat's out-of-fold
propensities and the data's weights. Categorical covariates expand to their levels. It returns a
small result object `CovariateBalance` with `to_frame()` and `summary()` (the X89 layout) and a
`plot()` (V11). An exact test checks the weighted SMD against a hand computation, and a mutation
control flips the weights. No study: it reports a property of the data and the fitted weights,
not an estimate.

### 5.3 Derived accessors

Each is a public, documented accessor in the module that owns the numbers, with an exact test.
The plotting layer only reads them.

| accessor | module | test |
| --- | --- | --- |
| working-model fitted means and pointwise intervals at each level (V4) | `msm.py` (point treatment; the longitudinal MSM is out of V4's scope) | the interval is computed on the link scale from φ(a)ᵀβ̂ and φᵀ Σ φ (Σ from the coefficients' influence curves, with clusters and the fit's reference distribution) and both limits are mapped through the inverse link; tested on an identity and a logit MSM |
| per row and node, the used weight and the raw and bounded cumulative probabilities (V10) | `cleverly.longitudinal` | a thin read of `RegimenFit` and the diagnostics' weights, naming the horizon and repeat; the Kish effective n of the returned weights equals `LongitudinalStageRow.effective_n` |
| `lower` and `upper` on `ReplicationRecord` (V18) | `validation/simulation.py` | each record's limits reproduce its `covered` flag on difference, ratio, t-reference and bootstrap inference |

## 6. Tests

- Structural tests per plot, in the fast tier, on the Agg backend: the drawn line and collection
  data equal the object's numbers (`Line2D.get_xydata`, `PolyCollection` paths), titles, axis
  labels and legend texts match, the reference line is at the right value, and the axis scale is
  log for ratios. No pixel comparisons: they break on matplotlib releases, which the project
  does not pin.
- Honesty tests for section 4.3, each with a mutation control: a withheld-inference result draws
  no interval artist; a fit without a simultaneous band draws no band artist; swapping the band
  and the pointwise limits fails; a survival contrast plotted as `1 - x` fails; an experimental
  result without its note fails.
- Style tests: the palette in use equals the validated constant in order; no two axes in a
  figure share the same position (a twin overlays its parent; `sharex` siblings are allowed);
  every figure has a non-empty title and axis labels; the face colour is opaque; no axes holds
  more than three coloured entities (counted as in 4.2, not as artists).
- Reference tests: each reference line sits at its defined value (0 for TOC, q · ATE for the
  cumulative gain, the null for effects), with a mutation control for the wrong convention; V13's
  bold contour sits at the null and its robustness value matches the contour's kind.
- One test per remaining honesty rule, each with a mutation control: a descriptive plot without
  its "descriptive" note fails (rule 4); binding isotonic draws without hollow raw markers fail
  (rule 6); a refused view raises the fit's own reason (rule 7); an ensemble-risk artist on V15
  fails (rule 8); a fit with horizons (3, 6) draws no step artist between 3 and 6 (rule 2's
  exception); V13's colour-bar label names "no sampling error" (rule 9).
- V19: an exact check on a hand influence curve, and a mutation control that ranks rows instead
  of clusters on a clustered fit, which must fail.
- Dependency test: in the minimal-install CI job (`.github/workflows/ci.yml`, no `plot` extra),
  `import cleverly` does not import matplotlib, and a plot call raises the named `ImportError`.
- A render smoke for every function writes a PNG to `tmp_path` and closes the figure.
- Each `plot()` method carries a numpydoc Example (fast tier, explicit learners, Agg backend,
  figures closed). The Example assigns the return (`ax = result.plot()`) and prints a
  deterministic attribute (the title, or drawn values rounded), never an `Axes` repr, which
  changes across matplotlib releases.
- Notebook cells: `tests/unit/test_documentation_runtime.py:530-537` accepts any text output as
  the companion of an image, so a cell ending in `<Axes: ...>` would pass without publishing the
  plotted values. The first notebook PR extends that exclusion to `<Axes` reprs, and every plot
  cell prints the object's `to_frame()` or the drawn values.
- Only V7's study is a registered study. Everything else is presentation.

## 7. Documentation

- A tutorial notebook, "Plot results", with stored outputs at `docs/examples/plots.ipynb`
  (linked from the user guide), with a `check(namespace)` callback in
  `tests/unit/tutorial_semantics/` that asserts the printed values, so the slow refit test
  (`pytest -q tests/unit/test_documentation_runtime.py -k plots -m slow`, run in PR-6) covers it
  like the other tutorials (`tests/unit/tutorial_semantics/__init__.py:93-101`). It is a
  notebook because the docs build does not execute pages
  (`docs/conf.py:51`, `nb_execution_mode = "off"`) and the repo commits no image files. One short
  section per question, each with the code, the figure, the printed values (the image-cell rule)
  and how to read it, with the honesty rules in plain words, and the E-value explainer figure
  (3.3). The reader review of
  `docs/development/writing-for-readers.md` runs on it.
- Technical reference: the TOC and cumulative-gain estimand, estimator, inference and evidence go
  in `docs/technical-reference/conditional-effects.md` (statistician reader), with the study page.
- Notebooks: each tutorial notebook gets the plots that answer a question it already asks (for
  example V9 in the twins notebook replaces its hand-drawn histogram, V2 in the survival
  notebooks, V6 to V8 in the conditional-effects notebook, V13 where a notebook runs the
  omitted-variable bound). One notebook per PR in the later part, as X86 and X88 did. A notebook
  gets no plot that does not answer one of its questions.
- A visual review before each PR: the thread renders every new figure at 2x, and an Opus medium
  reviewer checks each against a checklist (title states a question, labels in words with units,
  no overlap or clipping, legend complete, intervals named, reference line present, readable in
  grey scale). Findings are fixed before the PR.
- The prose procedure of CLAUDE.md (`python -m tests.prose`, the ledger) and `nox -s docs` for
  every docs change.

## 8. Parts and PRs

Each part is one cleverly-tmle PR, with plan amendment, implementation review and the merge rule.
Parts after PR-1 build on PR-1 and touch their own modules, so they merge in any order.

| PR | content | model |
| --- | --- | --- |
| PR-1 | `cleverly.plotting` core: style, palette constant and validator output, labels from the vocabulary, the honesty helpers, the dependency check, V1 forest, V12 sensitivity family, V9 overlap; the roadmap section; tests | Opus (design calls in the core) |
| PR-2 | result curves: V2, V3, V4 with its `msm.py` accessor, V5, V6 | Sonnet |
| PR-3 | diagnostics: the `calibration` function with V8 (descriptive) and V16, V10 with its accessor, V11 with section 5.2, V15, V17, V18 with the `ReplicationRecord` limits, V19 | Sonnet |
| PR-4 | sensitivity maps: V13, V14 | Sonnet |
| PR-5 | targeting curves: section 5.1 (plan amendment against `X92-sources.md`, its own Opus review), `TargetingCurve`, V7, group-effect intervals added to V8 for held-out scores, the `targeting-curves` study (Python gates, then the PR); the grf comparator follows and never blocks | Opus for the statistics, Sonnet runner |
| PR-6 onward | the user-guide page, then one notebook per PR | Sonnet, Opus reader review |

Python studies gate PR-5; nothing else has a study.

## 9. Out of scope, decisions and risks

- **Smooth dose-response curve for a continuous treatment** (Kennedy, Ma, McHugh and Small,
  JRSS-B 2017; npcausal `ctseff`). It is a new estimator (not pathwise differentiable, with a
  bandwidth and its own interval theory), not a plot. Eric chose 2026-11-07 03:06Z (decision
  card): its own row, X93, right after X92, using the TMLE approach to the smooth curve, with
  Kennedy's estimator as a comparator only (Eric 03:34Z). X92 excludes the estimator; X93's result gets a
  `plot()` through V4's curve plotter when it lands.
- **Interactive plots** (plotly or an HTML backend): not now. Static matplotlib figures render in
  notebooks, the docs site and papers. A later row can add a backend behind the same functions.
- **Plots for P1 part (c) and X90**: those rows land first. PR-2 and PR-5 plot whatever their
  results hold when PR-2 starts; the plan amendment of each PR lists the objects on main then.
- Risk: matplotlib releases change defaults. The style sets every value it relies on, and tests
  read artists, not pixels.
- Risk: V7's interval theory. Section 5.1 ships intervals only where `X92-sources.md` supports
  them; the default is the source's bootstrap.
- Simulated confounding on the omitted-variable axes: rejected (review finding 3). They are
  different sensitivity models in different units.

## 10. Definition of done

Every plot in 3.2 ships with its tests, its honesty controls and a docstring example; the
targeting curves pass their registered study and carry the method checklist of 5.1; the user-guide page passes the reader review; the
notebooks that ask a question a plot answers show that plot; `docs/roadmap.md` loses the row when
the last PR merges.

## 11. Review record

Rev 1 review (`X92-plan-review.md`, Opus medium, REVISE). Every finding is adopted:

| finding | change in rev 2 |
| --- | --- |
| 1 Qini reference | one convention: cumulative gain G(q) against q · ATE (5.1, V7), test and mutation control (6) |
| 2 ensemble risk | V15 drops the ensemble line; honesty rule 8; the comparison moves to 3.3 |
| 3 simulated confounding on partial-R² axes | split into V14 on its own axes; rejected in 9 |
| 4 V13 contour kind | V13 and rule 9 name the quantity; test (6) |
| 5 data sources | V1, V2, V4, V5, V9, V10, V16, V17, V18 corrected; derived accessors in 5.3 |
| 6 V8 intervals | V8 descriptive; intervals only for held-out-score group effects (5.1) |
| 7 in-sample curve | route 2 (declared sample split), cross-fitted route only with a source (5.1) |
| 8 quantile term | the term written with μ(s_q); default is the source's bootstrap; grid-only bands; EconML's threshold rule noted (5.1) |
| 9 ties | random tie-breaking estimand, one inference rule, cell D (5.1) |
| 10 study controls | cells H, P, U, N, D, S; sizing rules cited (5.1) |
| 11 method checklist | added to 5.1; kept in the row as PR-5 because Eric asked for these curves here |
| 12 figures in the user guide | the page is a myst-nb notebook with stored outputs (7) |
| 13 `<Axes` companions | test tightening and printed values (6) |
| 14 twin test | position-based test (6) |
| 15 style | properties set on artists, one series cap, palette constant with validator output, opaque face, band kinds named (4.2) |
| 16 V6 modifiers | `at={...}` or refusal; band at grid points (V6) |
| 17 E-value plot | explainer figure only (3.3, 7) |
| 18 PR gaps | `calibration` and V8 in PR-3, dependency check in PR-1, `plot()` methods listed (4.1, 8) |
| 19 influence plot | added as V19 |

Rev 2 re-review (`X92-plan-review-2.md`, Opus medium, APPROVE WITH CHANGES; it judged that rev 3
needs no further review if it changes only what the findings list). Every finding is adopted:

| finding | change in rev 3 |
| --- | --- |
| N1 V19 sources | influence curve only, summed within clusters, relabelled, refusal without influence inference, tests (V19, 6) |
| N2 V13 cells | cells are the bound without sampling error; point RV only; no limit contour (V13, rule 9) |
| N3 default band | default is pointwise intervals and areas with no band; band only if the source licenses it; the source-read question list (5.1) |
| N4 refit coverage | the page is `docs/examples/plots.ipynb` with a tutorial callback and the slow refit test (7) |
| N5 step ribbon | exception written into rule 2 for fits that report every node; V3 has no band; test (4.3, V3, 6) |
| N6 refutations on V1 | dropped from V1 and recorded in 3.3 |
| N7 series cap | series defined as a coloured entity; small multiples with slot 1 and grey context; legend for interval kinds only (4.2, 6) |
| N8 V10 accessor | a thin read of the used weights and `RegimenFit` probabilities (V10, 5.3) |
| N9 V5 axis | one scalar family or fall back to V1 (V5) |
| N10 V4 link | link-scale interval mapped through the inverse link; identity and logit tests; point MSM only (V4, 5.3) |
| N11 V14 grids | two axes, small multiples or refusal, failed cells hatched, calibrations only on matching scales, "qualitative" (V14) |
| N12 paired comparison | paired TOC and area differences with study cell C (5.1) |
| N13 rule tests | one test per rule 2, 4, 6, 7, 8, 9; rule 3 covers band support (4.3, 6) |
| N14 titles | rule 1 allows quantity titles with the estimand in the subtitle; questions where natural (3.1, V4, V5, V10) |
| N15 slopes | V8 linear and V16 logistic slopes labelled (V8, V16) |
| partly resolved rev-1 items 4, 5, 8, 12, 15, 19 | closed by N2, N8 and N10, N3, N4, N7, N1 |

