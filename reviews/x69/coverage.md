# X69 item C: coverage

Rev 1, 2026-10-30. cleverly-tmle `origin/main` df133299. Plan: `X69-plan.md` rev 2, sections 3 to 5.
Method: TRACKER rows, `git log --merges`, `grep` of `src/cleverly` for public names, and a heading-aware
grep of `README.md` and `docs/` (generated pages, `_build/`, `roadmap.md`, `references.md`, release
notes and study pages excluded). Anchors are GitHub/MyST slugs of the nearest heading.

Cell marks: **P** present, **M** missing, **p** partial, **n/a** not applicable (reason given).
Paths: `ug/` = `docs/user-guide/`, `tr/` = `docs/technical-reference/`, `me/` = `tr/method-evidence/`,
`s&r` = `tr/scope-and-refusals.md`, `vm` = `tr/validation-methods.md`, `lt` = `tr/longitudinal-tmle.md`.

## 1. Method list

Pre-#296 rows: the B0 merge note (#296) names X16, X14, X26, X21, X32 as BP rows and X22, X31 under
B1/B2. All of them merged after #296 and are already in orders 9-15. X30 (#312) and X32 (#305) are
kept as plan section 3 lists them. X4 (#284/#293), X15, X17, X29 and RM36-RM41 are out. X84 (audit, no code change)
and X86/X88 (notebooks, reviewed in X68) are listed for completeness only.

| row | method or contract | merged cleverly-tmle PRs | public names added or changed |
| --- | --- | --- | --- |
| RM44 (0d) | truncation curve refuses pairs the fit refuses on a declared known mechanism | #311 | `truncation_curve()` (point and longitudinal), `TruncationCurve`; `invalid_declaration` refusal |
| RM45 (0e) | support frame on baselines; `dataclasses.replace` on design objects | #318 | support frame drops `epsilon`/`converged` on untargeted baselines; `replace` round-trips `PointTreatment`, `TimeToEvent`, `LongitudinalTreatment`, `LongPanel` (repeated/unhashable keys refused) |
| RM46 (0f) | DR-TMLE known-mechanism support report | #322 | support report group diagnostic (score-load split); estimates unchanged |
| RM47 (0g) | OVB benchmark hand-off | #337 | `omitted_variable_bounds(benchmark=)`, `BenchmarkResult.gain_y/gain_d`, `cf_y = 1` accepted |
| RM42a/b (17, 17b) | refusal reason codes, support label and rows | #303; #344, #347, #350 | refusal `reason_code`s, `support_label` on every estimate, support rows (`_support_rows`) |
| RM43 (18) | hard-stop review | #298 | none (verdict page `tr/hard-stop-review.md`) |
| X16 (9) | C-TMLE candidate sequences | #308, #376 | `CollaborativeTMLEMethod(strategy="lasso"/"learners", lambdas=)` |
| X30 (9b) | C-TMLE0 derivative covariate | #312, #378 | `strategy="derivative"`, `lambdas=` |
| X14 (11) | hazard-based and monotone survival | #310 | `survival_model="hazard"`, `targeting="one_step"`, isotonic projection, `HazardBounds` |
| X19 (12) | incremental interventions over time | #342 (#302, #345) | `IPSI`, `IPSIMethod`, `IncrementalEffect` on longitudinal data |
| X32 (12b) | `LTMLE` repeated outcomes | #305 (#302) | `Repeated`, `make_longitudinal_repeated` |
| X32b (12c) | repeated outcomes for SDR and IPSI | #306, #354, #370, #382 | `Repeated` on `SDR`, `IPSI` |
| X22 (13) | targeting and fitting options | #353, #361 | `stopping=`, `step_bound=`, `step_search=`, `iterate=`, `outcome_by_arm=`, `patience=`, `treatment_adjustment=` |
| X33 (13b) | fitting options; survival node bounds | #380 | `ratio_trim=`, `markov_order=`, `hazard_pooling="pooled"`, `node_bounds=`, `NodeBound` |
| X21 (14, +X34) | adaptive-propensity IPTW | #395 | `AdaptiveIPTW`, `AdaptiveIPTWMethod` |
| X31 (14c) | continuous vector components at a node | #335, #346 | `JointPolicy`, vector `treatment=[...]` nodes |
| X26 (15) | plug-in OVB limits, declared mechanism | #368 | `nu2_estimator="plugin"`, `plugin_interval*`, `plugin_std_error`, `assume_consistent_mechanism=`, `mechanism_learner=` (G2d #453) |
| X38 (19) | long-panel adapter, policy history | #297 | `LongitudinalData.from_long_panel/to_long_panel`, `LongPanel`, `PanelLayout`, `each_node`, `NodeRule` |
| X39 (20) | longitudinal evidence, 3-5 decisions | #358, #475 | none (studies, support rows G46) |
| X40 (21) | continuous-policy validation, declared support | #359 (on #335) | `DoseQuantile`, `LinearQuantileRegression`, `SupportBoundary`, `ratio="classifier"`, mixed-law contract |
| X41 (22) | sequential g-computation and IPW | #309 | `SequentialGComputation`, `SequentialIPW`, `GComputationMethod`/`IPWMethod` longitudinal routes |
| X42 (23) + RM44 | applied tutorials | #315 (offers); pricing notebook first committed in 0f7434bf | `cleverly.datasets.offers`, `datasets.pricing`; `sequential-offers.ipynb`, `sequential-pricing.ipynb` |
| X43 (24) | categorical incremental policies | #367 | `Incremental({level: factor})` (point and IPSI, K > 2) |
| X46 (25) | repeated cross-fitting, longitudinal | #372, #374 | `repeats=` on `LTMLE`/`SDR`/`IPSI`, `LongitudinalRepeat` |
| X79 (25b) | repeat-stability control | #387 | none (study family rule) |
| X44 (26) | structural nested mean | #363 | `StructuralNestedMean`, `StructuralNestedMeanResult`, `snmm()` |
| X45 (27) | parametric g-formula | #352, #356 | `ParametricGFormula`, `ParametricGFormulaMethod`, `MonteCarloWarning` |
| X58 (28) | per-arm OAT C-TMLE intervals, parametric outcome | #314, #357, #364 | `strategy="oat"` per-arm with `ParametricOutcome`/`ParametricMechanism`; K >= 3, `ey_obs`/`par`/`paf`, band |
| X82 (31) | refutation and sensitivity for every estimator | #392, #393, #397, #402, #404, #406, #407, #417, #420, #422, #425, #430, #431, #434, #441, #446, #447, #450, #453, #473 (+ notebook PRs #423, #435, #437, #438 under X86) | `refute()`/`RefutationResult`, `evalue()`/`EValue`, `omitted_variable_bounds`/`SensitivityBounds`, `marginal_sensitivity_bounds`/`MarginalSensitivityBounds` (`sensitivity.marginal_bounds`), `simulated_confounding`, `missingness_tilt`, `tipping_gamma`, band-rank placebo, calibration-slope rule, `diagnostics.run_all`/`sensitivity.run_all` |
| X83 (32) | DR-TMLE fold-wise reduced regressions | #492, #494, #495 (#497) | `DRTMLE(reduced_crossfit="foldwise")` default (was `"nested"`), `reduced_mechanism_residual_learner=` |
| X84 (33) | fold-leak audit | none (plans repo) | none |
| X89 (36) | readable result summaries | #474, #477, #480 to #491, #498, #500 to #510 (threads 39l9xp, f82vgb, 8wj1qh, d8edpw, nq62h3, 6b6pte) | `summary()` and `_repr_html_` on every result/report; `cleverly._summary` layer; `MethodAvailabilities` (#482, #485) |

36 rows (34 methods or contracts once X84 and RM43 are counted as contract-only).

## 2. Coverage per method

| row | (a) user-guide path | (b) technical entry | (c) evidence row | (d) refusals |
| --- | --- | --- | --- | --- |
| RM42 | P `ug/results-assessment.md#read-the-support-label`, `ug/capabilities.md#why-a-request-can-be-refused` | P `s&r#how-to-read-a-refusal`, `tr/evidence.md` | n/a contract (support-row tests) | P `s&r#how-to-read-a-refusal` |
| RM43 | n/a | P `tr/hard-stop-review.md` | n/a | P `tr/hard-stop-review.md` |
| RM44 | P `ug/results-assessment.md#diagnostics` (truncation curve) | P `lt#known-node-mechanisms`, `tr/point-treatment-tmle.md#known-treatment-mechanism`, `vm#truncation-stability` | n/a descriptive; `tr/evidence.md#descriptive-longitudinal-truncation-replay` | p refusal stated in the two entries only; not in `s&r` or the `vm#truncation-stability` rule table |
| RM45 | M `dataclasses.replace` on design objects not in `ug/data-design.md` | p `tr/msm-projections.md#baseline-strata` only | n/a defect fix | M repeated/unhashable-key refusal of `replace` not in `s&r` |
| RM46 | n/a | p `tr/dr-tmle/diagnostics.md#diagnostics-to-inspect` does not name the known-mechanism group diagnostic | n/a (estimates unchanged) | n/a |
| RM47 | p `ug/results-assessment.md#sensitivity-analysis` shows `benchmark()`, not `benchmark=` hand-off | P `vm#omitted-variable-limits-and-their-coverage-evidence` (gain table) | n/a exact arithmetic (unit tests) | P `s&r#not-written-yet` OVB rows |
| X16 | P `ug/methods-learners.md#a-lasso-grid-that-starts-at-a-cross-validated-penalty` | P `tr/collaborative-tmle.md#candidate-sequences` | P `me/c-tmle-candidate-sequences.md` | P `s&r#a-different-question`, `#targeting-and-fitting-option-refusals` |
| X30 | P `ug/methods-learners.md#c-tmle0-a-derivative-covariate-with-an-interval` | P `tr/collaborative-tmle.md#c-tmle0-the-derivative-covariate` | P `me/ctmle-derivative.md` | P `s&r#a-different-question`, `#wrong-by-construction` |
| X14 | P `ug/longitudinal.md#a-survival-curve-that-never-decreases`, `#a-baseline-treatment-and-a-time-to-event-outcome` | P `lt#hazard-based-survival-targeting`, `lt#the-isotonic-projection` | p `me/point-survival-hazard.md`, `point-survival-curve.md`, `point-survival-curve-crossfit.md`; no study with a binding isotonic projection | P `s&r#hazard-and-isotonic-survival-refusals` |
| X19 | P `ug/longitudinal.md#estimate-an-incremental-intervention-over-time` | P `lt#incremental-interventions-over-time` | P `me/longitudinal-incremental-interventions.md`, `-dropout.md` | P `lt#ipsi-refusals`, `s&r#not-written-yet` |
| X32, X32b | P `ug/longitudinal.md#repeated-outcomes` | P `lt#repeated-outcomes`, `lt#sdr-on-a-repeated-outcome`, `lt#ipsi-on-a-repeated-outcome` | P `me/repeated-outcome-longitudinal-tmle.md`, `repeated-outcome-sdr.md`, `repeated-outcome-ipsi.md` | P `s&r#not-written-yet`, `#a-different-question` |
| X22 | P `ug/methods-learners.md#targeting-and-bounds` | P `tr/point-treatment-tmle.md#stopping-rules-step-bound-and-best-iterate`, `#estimator-options`, `#per-arm-outcome-regression`, `#treatment-mechanism-covariates`; `tr/collaborative-tmle.md#patience`; `lt#targeting-options-at-each-node` | p `tr/evidence.md#targeting-and-fitting-options` (exact tests, witnesses, R fixtures; no registered study) | P `s&r#targeting-and-fitting-option-refusals`, `#experimental-compositions` |
| X33 | M no user-guide path for `ratio_trim=`, `markov_order=`, `hazard_pooling=`, `node_bounds=` | P `lt#ratio-trimming`, `lt#markov-order`, `lt#pooled-censoring`, `lt#node-bounds` | p `me/survival-node-bounds.md` (node_bounds + pooled); `ratio_trim`, `markov_order` exact tests only | P `s&r#targeting-and-fitting-option-refusals` |
| X21 | p `ug/methods-learners.md#method-presets` (one paragraph), `ug/capabilities.md#shipped-analysis-families` | P `tr/adaptive-iptw.md` | P `me/adaptive-iptw.md` | P `s&r#adaptiveiptw-refusals`, `tr/adaptive-iptw.md#refusals` |
| X31 | P `ug/estimands.md#modified-treatment-policies` (`JointPolicy` row), `ug/longitudinal.md#declare-temporal-roles` | P `lt#vector-nodes-with-a-continuous-component`, `tr/point-treatment-tmle.md#vector-treatments` | P `me/vector-modified-treatment-policies.md` | P `s&r#vector-treatments` |
| X26 | P `ug/results-assessment.md#sensitivity-analysis` (`nu2_estimator="plugin"`) | P `vm#plug-in-limits-and-the-learner-rule`, `vm#the-point-bound-under-an-assumed-consistent-mechanism` | P `me/omitted-variable-bound-plugin-standard-error.md` | P `s&r#not-written-yet` (plug-in rows) |
| X38 | P `ug/longitudinal.md#read-a-long-panel` and subsections, `#what-the-reader-refuses` | P `lt#long-panel-input` | n/a data adapter (exact round-trip tests) | P `s&r#wrong-by-construction`, `ug/longitudinal.md#what-the-reader-refuses` |
| X39 | P `ug/longitudinal.md#long-horizons` | p no section in `lt`; mentioned only in `lt#long-panel-input` | P `me/long-horizon-longitudinal-tmle.md`, `long-horizon-categorical-longitudinal-tmle.md`, `long-horizon-sequentially-doubly-robust-estimation.md` | n/a (no new refusal) |
| X40 | p `ug/estimands.md#modified-treatment-policies` covers caps; tuned caps (`DoseQuantile`, `LinearQuantileRegression`, `SupportBoundary`) and `ratio="classifier"` absent | P `lt#limits-of-the-continuous-policy-evidence`, `tr/point-treatment-tmle.md#modified-treatment-policies`, `#vector-treatments` | P `me/mtp-boundaries.md`, `mtp-pricing.md`, `mtp-tuning.md` | P `s&r#vector-treatments` |
| X41 | P `ug/longitudinal.md#report-the-sequential-baselines`, `ug/methods-learners.md#use-glm-for-the-sequential-baselines` | P `tr/sequential-baselines.md` | P `me/sequential-baselines.md` | P `tr/sequential-baselines.md#refusals`, `s&r#not-written-yet` |
| X42 | p `ug/longitudinal.md#read-a-long-panel` and `#report-the-sequential-baselines` link the offers notebook; pricing notebook not linked from the user guide | P `lt#what-this-solves`, `lt#modified-treatment-policies-at-a-node` (pricing), `tr/sequential-baselines.md` (offers) | n/a tutorials (`me/mtp-pricing.md` backs pricing) | n/a |
| X43 | P `ug/estimands.md#incremental-propensity-score-interventions`, `ug/longitudinal.md#estimate-an-incremental-intervention-over-time` | P `tr/point-treatment-tmle.md#incremental-propensity-score-interventions`, `lt#the-incremental-estimand` | P `me/categorical-incremental.md` | P `s&r#where-a-multi-valued-treatment-is-supported`, `#wrong-by-construction` |
| X46 | P `ug/longitudinal.md#repeat-the-fold-draws` | P `lt#repeated-fold-draws` | P `me/repeated-cross-fitted-longitudinal.md` | P `s&r#not-written-yet`, `tr/sequential-baselines.md#refusals` |
| X79 | n/a | n/a (contributor) `docs/development/method-benchmarking.md#rule-per-family` | P `me/repeated-cross-fitting.md`, `me/repeated-cross-fitted-longitudinal.md` | n/a |
| X44 | P `ug/longitudinal.md#estimate-structural-blips` | P `tr/structural-dynamic-effects.md` | P `me/structural-nested-mean.md` | P `tr/structural-dynamic-effects.md#refusals`, `s&r#not-written-yet` |
| X45 | P `ug/longitudinal.md#simulate-the-parametric-g-formula`, `ug/methods-learners.md#use-glm-for-the-parametric-g-formula` | P `tr/parametric-gformula.md` | P `me/parametric-gformula.md` | P `tr/parametric-gformula.md#refusals`, `s&r#not-written-yet` |
| X58 | M no user-guide path; `ug/methods-learners.md#method-presets` says `"oat"` refuses intervals | P `tr/collaborative-tmle.md#parametric-per-arm-intervals`, `#the-per-arm-outcome-adaptive-design`, `#baseline-strata-and-missing-data-in-the-per-arm-design` | P `me/outcome-adaptive-per-arm-c-tmle-parametric.md`, `-parametric-crossfit.md`, `-parametric-extensions.md` | P `s&r#missing-outcome-arm-indexed-contract`, `#where-a-multi-valued-treatment-is-supported` |
| X82 refute | P `ug/results-assessment.md#diagnostics`; M longitudinal refute and band-rank placebo absent from `ug/longitudinal.md#diagnostics` | P `vm#refutation-operations` and its `####` subsections (`#longitudinal-refutation`, `#adaptive-propensity-iptw-refutation`, `#structural-nested-mean-refutation`, `#verdicts-and-evidence`) | P `me/refuter-calibration-point.md`, `-longitudinal.md`, `-band.md` | P `s&r#not-written-yet` |
| X82 E-value | P `ug/results-assessment.md#sensitivity-analysis`; M longitudinal (hazard regimen ratio) | P `vm#e-value`, `tr/evidence.md#post-fit-functionals-of-reported-estimates` | P `me/evalue-limit-coverage.md` | P `s&r#not-written-yet` |
| X82 OVB (G, G2b, G2d) | P `ug/results-assessment.md#sensitivity-analysis` | P `vm#omitted-variable-bounds-robustness-value-benchmark-and-contours` and subsections | P `me/ovb-limit-coverage.md`, `omitted-variable-bound-standard-error.md` | P `s&r#not-written-yet` |
| X82 marginal bounds (H1) | M not in `ug/results-assessment.md#sensitivity-analysis` | P `vm#marginal-sensitivity-model-bounds` | P `me/marginal-bound-limit-coverage.md` | p scope table in `vm#marginal-sensitivity-model-bounds` only; no `s&r` row or pointer |
| X82 simulated confounding | P `ug/results-assessment.md#sensitivity-analysis` | P `vm#simulated-common-cause-stress-surface` | n/a no interval claim (`vm` says so; unit tests) | P `s&r#wrong-by-construction`, `#adaptiveiptw-refusals` |
| X82 missingness tilt | P `ug/results-assessment.md#sensitivity-analysis` | P `vm#missingness-tilt-and-tipping-gamma` | n/a plug-in spread is a diagnostic, not an interval | P `s&r#not-written-yet` |
| X82 calibration slope | P `ug/results-assessment.md#read-a-calibration-slope-finding` | P `vm#calibration-slope-rule` | P `me/calibration-slope-warning.md` | n/a |
| X83 | p `ug/methods-learners.md#declared-learner-candidates` and `#two-fold-layers` do not say reduced regressions are fold-wise by default | P `tr/dr-tmle/targeting.md` (fold-leak, foldwise sections), `tr/dr-tmle/index.md#variations` | P `me/dr-tmle-foldwise.md` | P `tr/dr-tmle/supported-estimands.md#refused-by-name` |
| X84 | n/a | n/a | n/a (audit) | n/a |
| X89 | P `ug/results-assessment.md#reading-a-summary` | n/a output layer | n/a | n/a |

Count: 36 method rows in section 1; 40 coverage rows above (X82 split into 7). Cells marked M: 6; p: 13.

## 3. Pages that name X82, X83, X89 objects

Owning item in brackets. Each listed section gets all four checks for that method.

**X82** (`refute`, `evalue`, `omitted_variable_bounds`/`omitted_confounding`, `BenchmarkResult`, `robustness_value`, `marginal_sensitivity_bounds`/`marginal_bounds`, `simulated_confounding`, `missingness_tilt`, `tipping_gamma`, band-rank, `run_all`):

| page | sections | item |
| --- | --- | --- |
| `docs/workflow.md` | `#6-assess-estimation-quality` | U1 |
| `ug/results-assessment.md` | `#run-the-assessment-battery`, `#diagnostics`, `#read-a-calibration-slope-finding`, `#sensitivity-analysis`, `#persistence-and-replayability` | U2 |
| `ug/estimands.md` | `#learned-treatment-rules` | U2 |
| `ug/longitudinal.md` | `#bootstrap-for-sparse-regimens`, `#diagnostics` | U2 |
| `lt` | `#the-full-refit-bootstrap` | T1 |
| `tr/point-treatment-tmle.md` | `#learned-rules`, `#vector-treatments` | T2 |
| `tr/collaborative-tmle.md` | `#validation-issues-special-to-this-method`, `#baseline-strata-and-missing-data-in-the-per-arm-design` | T2 |
| `tr/cv-tmle.md` | `#reusable-outer-split-plans`, `#the-refusals-a-caller-can-meet` | T2 |
| `vm` | `#calibration-slope-rule`, `#the-ambiguous-default-estimand`, all of `#sensitivity-to-untestable-assumptions` (OVB and its 5 subsections, `#standard-error-of-the-omitted-variable-bound`, `#plug-in-limits-and-the-learner-rule`, `#simulated-common-cause-stress-surface`, `#e-value` + 2, `#marginal-sensitivity-model-bounds`, `#missingness-tilt-and-tipping-gamma`, `#the-scope-rule`), all of `#refutation-and-simulation-you-run` (`#refutation-operations` + 8 `####`, `#coverage-studies`) | T3a |
| `tr/inference.md` | `#inference-status` | T3a |
| `s&r` | `#not-written-yet`, `#adaptiveiptw-refusals`, `#wrong-by-construction`, `#a-different-question` | T3b |
| `tr/evidence.md` | `#the-table`, `#estimator-variants-over-registered-targets`, `#post-fit-functionals-of-reported-estimates` | T3b |
| `tr/hard-stop-review.md` | `#estimands-and-compositions`, `#sensitivity-bounds` | T3b |
| `tr/adaptive-iptw.md` | `#result-surface` | T4 |
| `tr/dr-tmle/diagnostics.md`, `tr/dr-tmle/supported-estimands.md` | `#diagnostics-to-inspect`; `#supported-with-conditions`, `#refused-by-name` | T4 |
| `tr/msm-projections.md` | `#baseline-strata` | T4 |
| `tr/structural-dynamic-effects.md` | `#assessment-and-refutation` | T4 |
| `docs/api/sensitivity-validation.md`, `docs/api/object-index.rst` | `#sensitivity`, `#validation` | A |
| `docs/architecture-invariants.md` | `#public-causal-workflow` | D |
| `docs/development/example-notebooks.md` | `#sensitivity-analysis-for-each-kind-of-fit`, `#refit-cells-and-the-slow-tier` | D |
| `docs/development/testing-strategy.md` | `#the-slow-tier` | D |
| `docs/development/writing-for-readers.md` | `#library-words-and-their-plain-replacements` | D |

**X83** (`foldwise`, `reduced_crossfit`, `reduced_mechanism_residual_learner`; plus DR-TMLE reduced-regression text):

| page | sections | item |
| --- | --- | --- |
| `ug/methods-learners.md` | `#declared-learner-candidates` (line 163), `#two-fold-layers` | U2 |
| `ug/results-assessment.md` | `#diagnostics` (line 487), `#persistence-and-replayability` | U2 |
| `vm` | `#truncation-stability` | T3a |
| `s&r` | `#not-written-yet` | T3b |
| `tr/evidence.md` | `#estimator-variants-over-registered-targets` | T3b |
| `tr/hard-stop-review.md` | `#collaborative-and-doubly-robust-compositions`, `#cross-fitting-bootstrap-and-clusters` | T3b |
| `tr/index.md` | `#implementation-matrix` | T3b |
| `tr/dr-tmle/index.md` | `#variations` | T4 |
| `tr/dr-tmle/targeting.md` | `#reduced-regression-cross-fitting`, `#the-fold-leak-of-the-pooled-construction`, `#the-argument-for-the-foldwise-construction`, `#limits-of-the-foldwise-construction`, `#cost-of-the-foldwise-construction`, `#the-canonical-cvfolds-mapping` | T4 |
| `tr/dr-tmle/nuisance-conditions.md` | `#what-the-nuisances-must-satisfy` | T4 |
| `tr/dr-tmle/supported-estimands.md` | `#refused-by-name`, `#supported-with-conditions` | T4 |
| `tr/dr-tmle/theorem.md` | `#a-known-treatment-mechanism`, `#a-data-adaptive-mechanism` | T4 |
| `tr/adaptive-iptw.md` | `#contract`, `#validation` | T4 |

**X89** (`.summary()`, `_repr_html_`, printed summaries):

| page | sections | item |
| --- | --- | --- |
| `README.md` | `#quickstart` | U1 |
| `docs/getting-started/quickstart.md` | `#the-question-and-the-estimand`, `#estimate-the-effect`, `#check-the-fit` | U1 |
| `docs/workflow.md` | `#4-inspect-identification`, `#6-assess-estimation-quality` | U1 |
| `ug/results-assessment.md` | `#reading-a-summary`, `#run-the-assessment-battery`, `#read-the-support-label`, `#diagnostics`, `#read-a-calibration-slope-finding`, `#sensitivity-analysis` | U2 |
| `ug/longitudinal.md` | `#write-one-rule-for-every-node`, `#survival-outcomes`, `#bootstrap-for-sparse-regimens`, `#report-the-sequential-baselines`, `#estimate-structural-blips`, `#simulate-the-parametric-g-formula` | U2 |
| `ug/estimands.md`, `ug/methods-learners.md` | `#learned-treatment-rules`; `#c-tmle0-a-derivative-covariate-with-an-interval` | U2 |
| `lt` | `#targeting-options-at-each-node`, `#node-bounds`, `#one-baseline-treatment-held-over-the-nodes`, `#time-to-event-input`, `#long-panel-input`, `#a-node-with-no-event` | T1 |
| `tr/point-treatment-tmle.md` | `#what-the-result-reports`, `#learned-rules` | T2 |
| `tr/collaborative-tmle.md` | `#candidate-sequences`, `#c-tmle0-the-derivative-covariate` (printed block), `#the-per-arm-outcome-adaptive-design`, `#validation-issues-special-to-this-method` | T2 |
| `vm` | `#positivity-and-overlap`, `#truncation-stability`, `#calibration-slope-rule`, `#the-status-contract`, `#simulated-common-cause-stress-surface`, `#coverage-studies` | T3a |
| `tr/inference.md` | `#covariance-rules`, `#inference-status`, `#few-clusters` | T3a |
| `s&r` | `#not-written-yet`, `#experimental-compositions` | T3b |
| `tr/dr-tmle/diagnostics.md`, `tr/parametric-gformula.md`, `tr/sequential-baselines.md`, `tr/structural-dynamic-effects.md` | `#diagnostics-to-inspect`; `#what-this-solves` (each) | T4 |
| `docs/api/study-design.md` | `#study-design-and-identification` | A |
| `docs/architecture-invariants.md`, `docs/development/contributing.md`, `docs/development/example-notebooks.md`, `docs/development/writing-for-readers.md` | `#public-causal-workflow`, `#parallelism-and-performance`; summary-layer text; `#the-protocol-step`, `#rules-for-code-cells`; `#rules` | D |

Wide reach, other methods: X22 options are named in `docs/architecture-invariants.md#option-defaults-keep-the-shipped-code-path` (D) and `tr/dr-tmle/targeting.md#the-exits-under-a-declared-stopping-rule` (T4); X33 in `tr/parametric-gformula.md#refusals`, `tr/sequential-baselines.md#refusals`, `tr/structural-dynamic-effects.md#refusals` (T4); RM44 `truncation_curve` in `tr/collaborative-tmle.md`, `tr/dr-tmle/targeting.md#where-the-truncations-are`, `tr/msm-projections.md#baseline-strata` (T2, T4).

## 4. Gaps by owning item

| item | file#anchor | method | what is missing |
| --- | --- | --- | --- |
| U1 | `README.md#quickstart`, `getting-started/quickstart.md#estimate-the-effect`, `#check-the-fit`, `workflow.md#4-inspect-identification`, `#6-assess-estimation-quality` | X89 | correctness: printed output and the words used to describe it must match the X89 summary format (title, header block, table, numbered notes) |
| U2 | `ug/methods-learners.md#method-presets` (lines 72-75) | X58 | says `"oat"` refuses intervals; per-arm OAT with `ParametricOutcome`/`ParametricMechanism` reports an interval when `per_arm_parametric_support` admits it. Add the path (in sample, cross-fitted, K >= 3, `par`/`paf`, band) and link `tr/collaborative-tmle.md#parametric-per-arm-intervals` |
| U2 | `ug/methods-learners.md#targeting-and-bounds` (or `ug/longitudinal.md`) | X33 | no user path for `ratio_trim=`, `markov_order=`, `hazard_pooling="pooled"`, `node_bounds=`; link `lt#ratio-trimming`, `#markov-order`, `#pooled-censoring`, `#node-bounds` |
| U2 | `ug/estimands.md#modified-treatment-policies` | X40 | tuned caps (`DoseQuantile`, `LinearQuantileRegression`, `SupportBoundary`) and `ratio="classifier"`; link `me/mtp-tuning.md`, `lt#limits-of-the-continuous-policy-evidence` |
| U2 | `ug/results-assessment.md#sensitivity-analysis` | X82 H1 | marginal sensitivity model bounds (`sensitivity.marginal_bounds`, Gamma) absent; link `vm#marginal-sensitivity-model-bounds` |
| U2 | `ug/results-assessment.md#sensitivity-analysis` | RM47 | `omitted_confounding(benchmark=)` hand-off of a `BenchmarkResult` not shown |
| U2 | `ug/longitudinal.md#diagnostics` (line 1122) | X82 | "Point-only sensitivity formulas remain unavailable" omits what X82 ships on longitudinal fits: `refute()` (placebo, subset, negative control; band-rank placebo), E-value on a hazard-LTMLE regimen risk ratio, simulated confounding. Check the sentence and link `vm#longitudinal-refutation`, `me/refuter-calibration-longitudinal.md`, `me/refuter-calibration-band.md`, `me/evalue-limit-coverage.md` |
| U2 | `ug/methods-learners.md#declared-learner-candidates` (line 163), `#two-fold-layers` | X83 | correctness: the reduced-regression refit statement against the fold-wise default; say reduced regressions are cross-fitted fold-wise by default (`tr/dr-tmle/targeting.md#reduced-regression-cross-fitting`) |
| U2 | `ug/data-design.md#point-treatment` or `ug/longitudinal.md#read-a-long-panel` | RM45 | `dataclasses.replace` on `PointTreatment`/`TimeToEvent`/`LongitudinalTreatment`/`LongPanel` and its refusal (low priority) |
| U2 | `ug/longitudinal.md` (MTP over time; no section) | X42, X40 | `sequential-pricing.ipynb` is not linked from the user guide (low priority; cross-link only) |
| U2 | `ug/methods-learners.md#method-presets` | X21 | partial: one paragraph; check it states when the interval is reported (`tr/adaptive-iptw.md#when-an-interval-is-reported`) |
| T1 | `lt#validation-issues-special-to-this-method` (or a subsection) | X39 | no statement of the three-to-five-decision evidence scope (K 3-5, BCa supported only on static plans at K 3 and 4, reporting row `sdr_categorical_k5_switch` under X39-below-tail-size); link the three `me/long-horizon-*` pages |
| T1 | `lt#the-isotonic-projection` | X14 | correctness: "No registered study measures a projected fit yet" vs `me/point-survival-curve.md` `isotonic_t2` cell (non-binding diagnostic); state it precisely |
| T1 | `lt#validation-issues-special-to-this-method` | X82 | no cross-link to longitudinal refutation and E-value (`vm#longitudinal-refutation`, `vm#e-value`) |
| T1 | sections listed in section 3 (X89) | X89 | correctness of quoted summary text |
| T2 | `tr/collaborative-tmle.md#c-tmle0-the-derivative-covariate` (printed block), `#candidate-sequences`, `#the-per-arm-outcome-adaptive-design` | X89 | correctness of quoted summary text |
| T3a | `vm#truncation-stability` (rule table, line 243) | RM44 | the known-mechanism `invalid_declaration` refusal is in the entries only; add a row or a link to `lt#known-node-mechanisms` and `tr/point-treatment-tmle.md#known-treatment-mechanism` |
| T3b | `s&r#not-written-yet` or `#a-different-question` | X82 H1 | no row or pointer for the marginal-bounds scope table in `vm#marginal-sensitivity-model-bounds` |
| T3b | `s&r#a-different-question` (line 599) | X82 | correctness: "`res.sensitivity` ... on an `LTMLE` result: `implementation_gap` for a sensitivity operation" vs X82 longitudinal E-value (hazard LTMLE ratio, `me/evalue-limit-coverage.md`) and simulated confounding on longitudinal fits |
| T3b | `s&r#wrong-by-construction` | RM44 | known-mechanism truncation-curve refusal (`invalid_declaration`) absent |
| T3b | `s&r#wrong-by-construction` | RM45 | `replace` with repeated or unhashable keys refused: absent |
| T4 | `tr/dr-tmle/diagnostics.md#diagnostics-to-inspect` | RM46 | known-mechanism support report group diagnostic (score-load split by block) not described (low priority) |
| A | `docs/api/object-index.rst` and a hand-written API page (`methods.md` or `study-design.md`) | X44, X41, X45, core | user guide imports `cleverly.longitudinal.StructuralNestedMean`, `SequentialGComputation`, `SequentialIPW`, `ParametricGFormula`, `LTMLE`; none is indexed (only the `*Method` presets are). X44 has no preset, so `StructuralNestedMean`, `StructuralNestedMeanResult`, `snmm` have no API entry at all |
| D | `docs/development/method-benchmarking.md#rule-per-family` | X79 | correctness only: check the repeat_stability three-arm rule against `me/repeated-cross-fitting.md` and `me/repeated-cross-fitted-longitudinal.md` (no coverage gap) |

Gap counts: U1 1, U2 11, T1 4, T2 1, T3a 1, T3b 4, T4 1, A 1, D 1 (25).

### Roadmap notes for the coordinator (missing evidence rows; not doc fixes)

| method | what has no registered study | where the docs say so |
| --- | --- | --- |
| X22 | `stopping=`, `step_bound=`, `step_search=`, `iterate=`, `outcome_by_arm=`, `patience=`, `treatment_adjustment=`: exact tests, witnesses and R parity fixtures only; labelled experimental (studies under X76) | `tr/evidence.md#targeting-and-fitting-options` |
| X33 | `ratio_trim=`, `markov_order=` (and `hazard_pooling="pooled"` outside the survival-node-bounds design) | `tr/evidence.md#targeting-and-fitting-options` ("No registered study covers `ratio_trim=` or `markov_order=`") |
| X14 | isotonic projection with a binding projection (the only cell is non-binding) | `lt#the-isotonic-projection`, `me/point-survival-curve.md` |

Not counted as missing (no interval or repeated-sampling claim, or exact arithmetic): X38, RM44, RM47, X82 simulated confounding and missingness tilt, X89, RM42/43/45/46, X84. Pending R comparators (X14, X19, X21, X31, X32, X33, X39, X40) are labelled in the grid and are not missing rows.

## 5. Sections that get all four checks, per item

| item | sections |
| --- | --- |
| U1 | `README.md#quickstart`; `getting-started/quickstart.md#estimate-the-effect`, `#check-the-fit`, `#the-question-and-the-estimand`; `workflow.md#4-inspect-identification`, `#6-assess-estimation-quality` |
| U2 | `ug/results-assessment.md#reading-a-summary`, `#run-the-assessment-battery`, `#read-the-support-label`, `#diagnostics`, `#read-a-calibration-slope-finding`, `#sensitivity-analysis`, `#persistence-and-replayability`; `ug/capabilities.md#shipped-analysis-families`, `#why-a-request-can-be-refused`; `ug/methods-learners.md#method-presets`, `#c-tmle0-a-derivative-covariate-with-an-interval`, `#a-lasso-grid-that-starts-at-a-cross-validated-penalty`, `#declared-learner-candidates`, `#use-glm-for-the-sequential-baselines`, `#use-glm-for-the-parametric-g-formula`, `#two-fold-layers`, `#targeting-and-bounds`; `ug/estimands.md#learned-treatment-rules`, `#modified-treatment-policies`, `#incremental-propensity-score-interventions`; `ug/longitudinal.md#declare-temporal-roles`, `#read-a-long-panel` (+4 subsections incl. `#long-horizons`), `#survival-outcomes`, `#bootstrap-for-sparse-regimens`, `#repeated-outcomes`, `#a-baseline-treatment-and-a-time-to-event-outcome`, `#a-survival-curve-that-never-decreases`, `#report-the-sequential-baselines`, `#estimate-structural-blips`, `#simulate-the-parametric-g-formula`, `#estimate-an-incremental-intervention-over-time`, `#repeat-the-fold-draws`, `#diagnostics` |
| T1 | `lt#targeting-options-at-each-node`, `#node-bounds`, `#repeated-outcomes`, `#modified-treatment-policies-at-a-node`, `#limits-of-the-continuous-policy-evidence`, `#vector-nodes-with-a-continuous-component`, `#one-baseline-treatment-held-over-the-nodes`, `#time-to-event-input`, `#long-panel-input`, `#a-node-with-no-event`, `#hazard-based-survival-targeting`, `#the-isotonic-projection`, `#known-node-mechanisms`, `#the-full-refit-bootstrap`, `#ratio-trimming`, `#markov-order`, `#pooled-censoring`, `#repeated-fold-draws`, `#sdr-on-a-repeated-outcome`, all of `#incremental-interventions-over-time` (`#the-incremental-estimand` to `#ipsi-limitations`), `#validation-issues-special-to-this-method` |
| T2 | `tr/point-treatment-tmle.md#estimator-options`, `#stopping-rules-step-bound-and-best-iterate`, `#per-arm-outcome-regression`, `#treatment-mechanism-covariates`, `#known-treatment-mechanism`, `#learned-rules`, `#modified-treatment-policies`, `#vector-treatments`, `#incremental-propensity-score-interventions`, `#what-the-result-reports`; `tr/collaborative-tmle.md#patience`, `#treatment-mechanism-covariates-and-the-candidate-pool`, `#the-targeting-options-on-a-collaborative-fit`, `#candidate-sequences`, `#c-tmle0-the-derivative-covariate`, `#the-per-arm-outcome-adaptive-design`, `#parametric-per-arm-intervals`, `#baseline-strata-and-missing-data-in-the-per-arm-design`, `#validation-issues-special-to-this-method`; `tr/cv-tmle.md#reusable-outer-split-plans`, `#the-refusals-a-caller-can-meet` |
| T3a | `vm#positivity-and-overlap`, `#truncation-stability`, `#calibration-slope-rule`, `#the-status-contract`, `#the-ambiguous-default-estimand`, every section under `#sensitivity-to-untestable-assumptions` and `#refutation-and-simulation-you-run` (listed in section 3); `tr/inference.md#covariance-rules`, `#inference-status`, `#few-clusters` |
| T3b | `s&r#how-to-read-a-refusal`, `#not-written-yet`, `#targeting-and-fitting-option-refusals`, `#adaptiveiptw-refusals`, `#experimental-compositions`, `#hazard-and-isotonic-survival-refusals`, `#a-different-question`, `#wrong-by-construction`, `#where-a-multi-valued-treatment-is-supported`, `#vector-treatments`; `tr/evidence.md#the-table`, `#estimator-variants-over-registered-targets`, `#targeting-and-fitting-options`, `#longitudinal-estimands-outside-the-target-registry`, `#descriptive-longitudinal-truncation-replay`, `#post-fit-functionals-of-reported-estimates`; `tr/hard-stop-review.md` (whole page, RM43); `tr/index.md#implementation-matrix`; `tr/natural-extension-verdicts.md#the-verdicts`; `me/validation-grid.md` prose outside generated blocks |
| T4 | `tr/dr-tmle/targeting.md` (X83 sections in section 3, `#the-exits-under-a-declared-stopping-rule`, `#where-the-truncations-are`), `tr/dr-tmle/index.md#variations`, `tr/dr-tmle/nuisance-conditions.md#what-the-nuisances-must-satisfy`, `tr/dr-tmle/supported-estimands.md#supported-with-conditions`, `#refused-by-name`, `tr/dr-tmle/theorem.md#a-known-treatment-mechanism`, `#a-data-adaptive-mechanism`, `tr/dr-tmle/diagnostics.md#diagnostics-to-inspect`; `tr/adaptive-iptw.md` (whole page, X21); `tr/sequential-baselines.md` (whole, X41); `tr/structural-dynamic-effects.md` (whole, X44); `tr/parametric-gformula.md` (whole, X45); `tr/msm-projections.md#baseline-strata` |
| A | `docs/api/methods.md#estimation-methods`, `docs/api/sensitivity-validation.md#sensitivity`, `#validation`, `docs/api/interventions.md#interventions`, `docs/api/study-design.md#study-design-and-identification`, `docs/api/results-assessment.md#results-and-assessment`, `docs/api/datasets.md` (offers, pricing), `docs/api/object-index.rst` |
| D (correctness only) | `docs/development/method-benchmarking.md#rule-per-family`, `docs/development/example-notebooks.md#sensitivity-analysis-for-each-kind-of-fit`, `#refit-cells-and-the-slow-tier`, `docs/development/testing-strategy.md#the-slow-tier`, `docs/architecture-invariants.md#public-causal-workflow`, `#option-defaults-keep-the-shipped-code-path`, `#longitudinal-survival-and-competing-risks`, `#targets-interventions-and-variants`, `docs/development/contributing.md` (summary-layer text) |
