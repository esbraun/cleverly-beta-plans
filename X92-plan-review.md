# X92 plan review (revision 1)

Reviewer: Opus, medium effort, 2026-11-07. Plan: `X92-plan.md` rev 1. Code: cleverly-tmle main
fd2bfb5e. Library sources spot-checked under the planning scratchpad (`grf/r-package/grf/R/plot.R`,
`grf/.../rank_average_treatment.R`, `econml/validate/{results,utils}.py`, `concrete/R/doConcrete.R`,
`survtmle/R/plots.R`).

## Verdict: REVISE

The structure is right: one optional matplotlib layer, a written selection rule, a drop list with
reasons, honesty rules with mutation controls, artist-level tests instead of pixel tests, and the one
new statistic (TOC/Qini) fenced behind a source read and a study. The survey claims I spot-checked
are accurate (grf's TOC has `ylab = ""` and dashed pointwise limits, `plot.R:155-191`; EconML
`plot_uplift` has `err_type` None/`ucb2`/`ucb1`, `results.py:193-244`; concrete's weight plot has
the `5/(sqrt(n) log n)` line, `doConcrete.R:238`; survtmle's `type = c("iso","raw")`,
`plots.R:57`).

But the catalog's "holds" column is wrong for about a third of the rows, and three kept plots
would draw something misleading as specified (Qini reference line, the Super Learner ensemble
comparison, simulated-confounding cells on the partial-R² axes). Section 5.1 also has an internal
contradiction on the Qini definition and on ties, and its study design has a control that is blind
to the term it is meant to catch. All of these are local text fixes. Section 5.1 stays a draft in
any case: `X92-sources.md` does not exist yet in the plans folder, so I could not check it against
the source, which is what the plan itself asks (`X92-plan.md:206-210`).

## Findings

### 1. BLOCKER: the Qini curve's random-targeting reference contradicts its own definition

Evidence: `X92-plan.md:214` defines `Q(q) = q · TOC(q)`, which is already "gain over random" and
is 0 under random targeting. `X92-plan.md:97` then draws "the random-targeting reference (0 for TOC,
the line q·ATE for Qini)". The line `q·ATE` is the random reference only for the *cumulative gain*
convention `G(q) = q · E[τ | top q]` (causalml / scikit-uplift). EconML uses `q·TOC(q)` with
y-label "Gain over Random" and a zero reference (`econml/validate/utils.py:92-94`,
`results.py:234`). As written, the plot puts the reference line in the wrong place by `q·ATE`, so a
useless score would look as though it beats random by exactly the ATE.

Fix: pick one convention and say so in the estimand, the axis label and the reference. I recommend
`G(q) = q · E[τ(X) | F_S(S) ≥ 1-q]` with reference `q · ATE` and label "Extra outcomes per person
treated, cumulative". This reads directly for marketing users, and the area between `G` and the
reference is `∫ q·TOC(q) dq`, which is grf's QINI RATE. Otherwise keep `q·TOC(q)` with a zero
reference. Add an artist test that the reference line is at the defined value, plus a mutation
control (a reference at `q·ATE` under the `q·TOC` convention must fail).

### 2. BLOCKER: V15 compares the ensemble with the best candidate on a risk that favours the ensemble by construction

Evidence: `SuperLearnerDiagnostics.ensemble_cv_risk` is `_risk(kept_predictions @ coefficients,
target, ...)` (`src/cleverly/learners/super_learner.py:318`). The weights were fitted to those same
level-one cross-validated predictions, so the meta-learner step is in-sample. Under a convex
meta-learner that minimises the same loss, the result is ≤ `min(cv_risk)` almost by construction.
V15 claims to show "whether the ensemble beats the best candidate" (`X92-plan.md:105`). That is the
question R's `plot.CV.SuperLearner` answers with *nested* cross-validation, and this object cannot
answer it.

Fix: draw the candidates' cross-validated risks and the weights, and drop the claim. Either (a) do
not draw the ensemble line, or (b) draw it with the label "ensemble, weights fitted on these
predictions (optimistic)" and say in the subtitle that it is not an out-of-sample comparison. A
nested-CV ensemble risk would be a new computation with refits, and it breaks the layer's
"pure, no refit" rule (`X92-plan.md:151`), so it belongs elsewhere if anyone wants it. The C-TMLE
panel (`CTMLESelection.cv_risk`, `src/cleverly/estimators/ctmle.py:1255`) is fine as specified.

### 3. BLOCKER: V13 puts simulated-confounding cells on the partial-R² axes of the omitted-variable bound

Evidence: `contour_data` returns cells over `cf_d`, `cf_y` (partial R², `[0,1)` and `[0,1]`), with
column `value` (`src/cleverly/sensitivity/omitted_variable.py:3448-3481`).
`SimulatedConfoundingResult.grid` is a `ConfounderStrengthGrid` of signed linear perturbation
strengths and binomial flip probabilities (`src/cleverly/sensitivity/simulated_confounding.py:46-59`).
These are different sensitivity models in different units, and drawing them "on the same axes"
(`X92-plan.md:103`) asserts an equivalence nobody has derived.

Fix: V13 draws the omitted-variable contour only. Simulated confounding gets its own plot over its
own strength axes, or none. Under rule 3 it answers the same question as V13 for a different model,
so justify it or drop it in 3.3. If it is kept, its axis labels name its own units, and its
`calibrations` (observed-confounder benchmarks) are marked the way benchmarks are on V13.

### 4. MAJOR: V13's bold "conclusion changes" contour is the point bound, not the confidence limit

Evidence: `contour_data(bound="lower"|"upper")` cells hold "which end of the bias-adjusted interval
each cell reports" (`omitted_variable.py:3466-3467`). Under `assume_consistent_mechanism=True`,
"the point values remain, and no limit does" (`:3472`). The plan draws "the contour where the
conclusion changes drawn bold" and "the robustness value on the diagonal" (`X92-plan.md:103`)
without saying which. sensemakr keeps the estimate contour and the t-value contour separate.

Fix: state what the cells are (the bias-adjusted bound with or without sampling error) and say so in
the colour-bar label. Mark the robustness value of the matching kind (`RV_q` against `RV_{q,α}`).
When the object holds point values only, mark it with the note line (honesty rule 1). Add a test
that the bold contour level equals the null and that the marked RV matches the contour's kind.

### 5. MAJOR: several "holds" claims are wrong or name the wrong object

Each of these is either a wrong reference or a hidden new computation. The plan must name the real
source and move any computation into the owning module, with a test, not into the plotting layer.

| plot | plan says | code on fd2bfb5e | fix |
| --- | --- | --- | --- |
| V9 (`:99`) | "the fit's propensity arrays (`PropensityArrays`)" | `PropensityArrays` is a C-TMLE *input* (user-supplied candidate predictions, `estimators/ctmle.py:538-560`). The fit's per-row propensities are `result.nuisance.propensity` (out-of-fold, untruncated, `estimators/_nuisance.py:561-568`), and they are per repeat. | Name `result.repeats[r].nuisance.propensity`. Say which draw is drawn when `repeats > 1` (first, or all draws pooled with a note). Weight the histograms by `data.weights`. Refuse continuous treatments, whose propensity is an `(n, 0)` placeholder. |
| V10 (`:100`) | per-node cumulative mechanism products "(holds)", box of log-weights | `LongitudinalStageRow` holds only `max_weight`, `effective_n` and `share_truncated` per node (`validation/longitudinal.py:121-133`). Per-row cumulative products are recomputed by `cumulative(data, plan, bounds)` (`longitudinal/sequential.py:401-421`) per regimen, fold and repeat. | Mark V10 as a derived computation. Add a public accessor in `cleverly.longitudinal` that returns the per-row bounded and raw cumulative weights per node, with its own exact test. Either way, say which products are drawn (raw or bounded, ratio-trimmed or not). |
| V4 (`:94`) | the working-model line "with its band" (holds) | MSM coefficients are `ParameterEstimate`s with `influence_curve` (`inference/influence.py:644`). A band for the fitted line at each level is a linear combination of their ICs, which is a new computation (covariance rule, clusters, reference df). | Declare it as a derived pointwise interval (or a sup-t band over the levels if wanted), computed in `msm.py` with a test against `predict`-style delta arithmetic. Label it "95% pointwise interval of the working model". |
| V5 (`:95`) | "a set of `ModifiedTreatmentPolicyEffect` fits over declared shifts" | One request holds a sequence of policies, and one IPSI request a sequence of δ (`study.py:2307-2320`, `2371-2412`). A joint band exists only from one fit with `simultaneous=True`, which is refused on repeated fits (`estimators/tmle.py:553`). | Take one fit over the grid. Draw a joint band only from that fit's `SimultaneousBands`, never across separate fits, and add a mutation test that stitching separate fits draws no band. |
| V17 (`:107`) | "`repeat_spread()` per-repeat estimates" | `repeat_spread` returns the SD per estimand only (`inference/results.py:641-665`). Per-repeat points are `RepeatFit.psi` (`estimators/_nuisance.py:942`), with no per-repeat intervals. | Read `result.repeats[r].psi`. Draw points only, with the reported combined estimate and interval as the reference. |
| V18 (`:108`) | replications' intervals "(holds)" | `ReplicationRecord` stores `estimate`, `std_error`, `inference_estimate`, `covered` and `alpha`, but no interval limits (`validation/simulation.py:111-123`). Rebuilding `est ± z·se` can disagree with `covered` on ratio scales, under a t reference or for bootstrap inference. | Add `lower` and `upper` to `ReplicationRecord` (no compatibility needed). Alternatively, rebuild with the exact rule and assert, per record, that the drawn interval's coverage equals `covered`. A mismatch refuses. |
| V16 (`:106`) | "with binomial intervals" | Calibration bins hold `bin`, `n`, `mean_predicted` and `mean_observed`, computed with weights (`validation/nuisance.py:1340-1362`). No interval is held. | This contradicts honesty rule 4 (`X92-plan.md:193`). Either draw no interval with the note "descriptive", or compute weighted (Kish-n) Wilson intervals in `validation/nuisance.py` as a declared new quantity with a test. The bins come from cross-fitted predictions, so say so. |
| V2 (`:92`) | at-risk row "from the support report" | Counts are `LongitudinalDiagnostics.rows[].n_followed` per regimen and node (`validation/longitudinal.py:127`, `206-207`): units that followed the regimen and stayed uncensored, which in survival can include units that already had the event. | Name the source. Do not label it "at risk", which a survival reader reads as Kaplan–Meier at-risk. Use "Following regimen, uncensored". |
| V1, 3.3 (`:117`) | "the summary prints both" initial and targeted; `show_initial=True` | I found no initial plug-in in the point-treatment summary, only a weighted-mean table in one method (`estimators/_method_summary.py:912`). The initial plug-in has no valid interval. | Drop `show_initial`, or define it as a point only and name its source field. |

### 6. MAJOR: V8 intervals do not come "from the same machinery" as the TOC

Evidence: `X92-plan.md:224-226` says calibration bins are "the same quantity on a band of q" and get
intervals from 5.1. `CurveCalibration` bins are quantile bins of *out-of-fold refits* of the curve,
so each fold has its own score (`_curve_assessment.py:56-70`). On the ratio scale the bin value is a
log ratio of mean pseudo-outcomes. Section 5.1's estimand is for one fixed held-out score on the
difference scale. Ranking rows by a mixture of K fold-specific scores is not the TOC of any one
score.

Fix: V8 ships descriptive (no intervals) in PR-3 or PR-5, as rule 4 requires. Intervals for bins
need either a held-out score (then they are GATEs of a band of q, as in EconML's `plot_cal`) or the
cross-fitting estimand of item 7. On the log-ratio scale they need their own IF. Put that in 5.1
explicitly, or defer it.

### 7. MAJOR: the main CATE use case has no TOC path, because the user's own curve is in-sample

Evidence: 5.1 requires "a score S fitted on other rows" and refuses the `PREDICTION_PREFIX` column
(`X92-plan.md:212-213`, `227-228`; `study.py:4606-4610`, `4666-4669`). A data scientist who fits an
`EffectCurveResult` on their data, which is the ask's "qini and uplift curves for cate", can never
plot its TOC. grf and EconML handle this with an explicit train/evaluation split (grf's
`rank_average_treatment_effect` takes priorities "for the units used to train the evaluation
forest", `rank_average_treatment.R:21`; EconML reads `cate_preds_train` and `cate_preds_val`,
`utils.py:51-52`).

Fix: add the path in 5.1. Either (a) a declared sample split (fit the curve on one part, evaluate on
the other) with the cost stated, or (b) the cross-fitted estimand (the average over folds of
fold-specific TOCs, as in Imai and Li's cross-fitting setting), which needs its own statement and
source support. Name which one `X92-sources.md` must cover. Without one of them the plot answers a
question few users can ask.

### 8. MAJOR: section 5.1 pointwise linearization needs a nonparametric quantity, and the null law cannot detect the term

Evidence: `X92-plan.md:217-220` calls the quantile term "a standard plug-in and delta-method step".
For `θ(q) = E[Γ 1{S ≥ s_q}]/q − ATE`, the term is `−μ(s_q)(1{S ≥ s_q} − q)/q` with
`μ(s) = E[τ(X) | S = s]`. Estimating its variance needs `μ` at a point, which is a local
regression with a tuning choice. grf avoids this with a half-sample bootstrap
(`rank_average_treatment.R:242`, `248`). EconML avoids it by fixing the threshold from the training
predictions' quantiles (`utils.py:84`, `90`), which is a different estimand, and its TOC IF
(`utils.py:99`) is exact only when `μ(s_q) = ATE`. Also, Yadlowsky et al.'s limit theory covers
RATE functionals (smooth weightings of the TOC). Whether it covers the TOC at a single q, and a sup
over a grid, is exactly what the source read must settle.

Fix: in 5.1, (a) write the IF with the `μ(s_q)` term and name how `μ(s_q)` would be estimated, or
default to the source's bootstrap for pointwise and uniform statements. (b) State the estimand
choice (top-q fraction of the evaluation sample against a fixed threshold) and that EconML
estimates the fixed-threshold version, so its comparison must match it or state the difference
(`docs/architecture-invariants.md:42`). (c) Declare the grid and its lower end (grf uses q from 0.1
to 1). The band is "uniform over the drawn grid", and the ribbon must not interpolate a uniform
claim between grid points (the same applies to V6 and `CurveBand`, which is "over a declared finite
grid", `effect_curves.py:159`).

### 9. MAJOR: ties are averaged and refused at the same time

Evidence: `X92-plan.md:216` says ties are "averaged within the tie, as grf does", and `:228-229`
refuses "a discrete score with mass at the quantile ... for the pointwise interval". grf's averaging
plus fractional observations (`rank_average_treatment.R:469-470`, `489-502`) defines the estimand
as random tie-breaking. That estimand is well defined and linear in q across an atom, and grf
bootstraps it without refusal.

Fix: define the estimand under random tie-breaking. Then decide on one source-backed rule for
inference at atoms (the bootstrap covers it, and the IF route fails there). Keep a refusal only if
the chosen inference route needs it, and test both on a discrete-score law.

### 10. MAJOR: the targeting-curves study needs controls that can fail for the right reason

Evidence: `X92-plan.md:230-237`. Under null heterogeneity `μ(s) = ATE` for all s, so the
quantile-term mutation ("the quantile term dropped") gives the same variance and passes. This is
the case CLAUDE.md warns about ("exact-law checks are blind to terms that vanish at the truth"). The
null law also checks coverage. It does not show "a band can reject", which needs power.

Fix: add (a) a heterogeneous law where `μ(s_q)` is far from the ATE at the grid points, on which the
dropped-term mutation must under-cover; (b) a power cell (a good score on a heterogeneous law) with a
stated rejection-rate floor for the band excluding 0; (c) a useless-score cell on a heterogeneous
law (TOC ≡ 0, coverage); (d) a discrete-score cell for item 9; and (e) the score fitted on an
independent training sample per replicate, as well as a fixed known score. Cite where the sizing
rule ("pass probability ≥ 0.95, primary n ≥ 1,000") is written. I could not find it in
`docs/development/method-benchmarking.md`.

### 11. MAJOR: the TOC/Qini estimator is a new method, and the plan does not treat it as one

Evidence: `X92-plan.md:24` says "the row changes no estimate", while 5.1 adds a new estimand with
intervals. The plan lists a study and a tech-reference section (`:274-275`), but not the support
label (supported or experimental), the capability row, the result object's `summary()` and
`to_frame()` (X89 layout), or the implementation validation grid row that
`docs/development/testing-strategy.md:75` points to. The entry route is `docs/roadmap.md:280-297`
(eligibility).

Fix: give 5.1 the method checklist: an eligibility statement (established, or a natural extension),
a result object with summary and frame, a support label, a capability row, a validation-grid row,
and tech-ref evidence. Consider splitting it into its own roadmap row that X92's V7 consumes, as was
done for continuous dose-response (`:306-310`). That keeps the plotting PRs presentation-only.

### 12. MAJOR: the user-guide page has no way to hold its figures

Evidence: `docs/conf.py:51` sets `nb_execution_mode = "off"`, and no committed PNGs exist under
`docs/`. A Markdown page "with the code, the figure and how to read it" (`X92-plan.md:270-273`) needs
either a notebook with stored outputs or committed images plus a regeneration script.

Fix: make "Plot results" a myst-nb notebook with stored outputs (the image-cell rule then applies,
item 13), or commit PNGs from a script with a test that the script's figures match the page's
references. Name the choice in the plan.

### 13. MINOR: returning `Axes` defeats the notebook image-cell rule without printing values

Evidence: `tests/unit/test_documentation_runtime.py:530-537` accepts any non-image output as a
companion except text that starts with `<Figure` or `Figure(`. A cell ending in
`cleverly.plotting.overlap(result)` emits `<Axes: title={...}>`, which passes without publishing the
plotted values. The plan's own intent (`X92-plan.md:263-265`) is that values print.

Fix: in the PR that adds plots to notebooks, extend the exclusion to `<Axes` reprs (an honest
tightening, not gaming), and have each plot cell print the object's `to_frame()` or the drawn
summary. In docstring Examples, assign the return (`ax = ...`) and print a deterministic attribute
(the title, or drawn y-values rounded), not the reprs, which change across unpinned matplotlib
releases. Set `MPLBACKEND=Agg` for the doctest tier and close figures.

### 14. MINOR: the "no twin axes" test as written would flag the legitimate shared-x panels

Evidence: `X92-plan.md:260-261` tests via `ax.get_shared_x_axes`, but V2, V10, V12 and V15 use
shared-x panels by design (`:180-181`).

Fix: assert that no two axes in a figure have the same `get_position()` bounds (a twin overlays its
parent), or check matplotlib's twinned-axes grouping, and allow `sharex` siblings.

### 15. MINOR: style details

- `rc_context` inside the call (`X92-plan.md:160`): some rcParams are read at draw or save time
  (`savefig.*`, `figure.facecolor`, some text settings), after the context has exited. Set the
  properties the style relies on explicitly on the figure and artists, and test those properties.
- The series limits disagree: "at most three series on one axes" (`:165`), "at most four series also
  carry direct end labels" (`:171`), and "several scores on one axes" for V7 (`:97`). Pick one cap.
  A V2 fit with more than three regimens then folds to small multiples while keeping
  colour-follows-entity.
- The palette validator (`validate_palette.js`) is an external tool. Commit the palette as a
  constant with the validator output in the PR. "Dark steps" do not apply to static PNGs, but the
  pydata theme has a dark mode, so set an opaque white figure face colour rather than a
  transparent one.
- Honesty rule 2 should name both band kinds and their labels: `simultaneous` (multiplier) and
  `bootstrap_band` (studentized sup-t, `longitudinal/estimator.py:1712`). Say which is drawn when a
  fit has both.

### 16. MINOR: V6 with more than one continuous modifier is undefined

Evidence: `X92-plan.md:96` draws "the curve over one modifier", with small multiples only for a
categorical second modifier. A projection over two continuous modifiers needs the others held at
declared values, and that choice changes the plotted quantity. `EffectCurveResult.predict(...,
interval=True)` gives pointwise Wald intervals at given rows, and an EP curve refuses intervals
(`effect_curves.py:447-470`).

Fix: require `at={...}` values for the other continuous modifiers, or refuse. Draw `CurveBand` only
at its grid points.

### 17. MINOR: V14 barely passes rule 2

Evidence: `X92-plan.md:104`. The bias-plot curve `RR_EU·RR_UD/(RR_EU+RR_UD−1) = RR` is a fixed
hyperbola determined by one number, so the figure shows nothing the E-value and the formula do not.
Its value is teaching.

Fix: keep it in the user guide as an explainer figure and drop it from the API, or record in 3.2 why
it passes. If kept, say when the E-value used an approximate conversion from a non-ratio scale.

### 18. MINOR: PR table gaps

- V8's descriptive version is assigned to no PR. The `calibration` function serves V8 and V16
  (`X92-plan.md:139`) but is split between PR-3 and PR-5, so the "merge in any order" claim
  (`:291`) fails there. Put `calibration` and descriptive V8 in PR-3, and let PR-5 add intervals.
- Add to PR-1 a check in the minimal-install job (`.github/workflows/ci.yml:209`, which installs no
  `plot` extra) that `import cleverly` does not import matplotlib, and that a plot call raises the
  named `ImportError`.
- PR-1 adds `plot()` methods across many modules. List them in this plan rather than in the PR-1
  amendment, so PR-2 to PR-5 know which methods they own.

### 19. MINOR: a candidate plot worth one line in 3.3

The influence-curve distribution (per-row contributions to the estimate's variance, from
`ParameterEstimate.influence_curve`, or the `group_score_load` concentration already in
`PositivityReport`) shows when a few rows carry the standard error. This is the estimator-side
reason a Wald interval can mislead, and V17's bootstrap histogram covers it only when a bootstrap
ran. Either add it, or record why it is dropped.

## What is fine as written

The selection rule and the drop list (uplift and lift, treatment balance, the CATE histogram,
ROC/AUC of the propensity, and trees are all dropped for good reasons). Also fine: survival views
only through `curve(scale=)` (rule 5, `estimator.py:2742`), isotonic raw markers from
`isotonic_moves` (`estimator.py:1756`), V12 over `TruncationCurve`, `MarginalSensitivityBounds` and
`MissingnessTilt`, V11 as a descriptive computation with an exact test and a flipped-weights
control, pure functions returning `Axes`/`Figure`, no pixel tests, and deferring continuous
dose-response to its own row.
