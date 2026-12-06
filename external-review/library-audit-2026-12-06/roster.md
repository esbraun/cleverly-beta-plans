# Audit roster

Rev 3, 2026-12-06

Thirty-nine rows, X145 to X183. Each row owns the symbols and source modules that
[symbol-map.md](symbol-map.md) gives it, the implementation families and tutorials below, on
every result family its support rows allow. Types refer to
[README.md](README.md#3-checklists-by-method-type); every row also runs the common checklist C1
to C7. "Feeds" names the scaling rows that receive its scale evidence (README section 7). Paths
are relative to cleverly-tmle `src/cleverly/`.

## Rows

| row | title | types | owns | extra focus | feeds | wave |
| --- | --- | --- | --- | --- | --- | ---: |
| X145 | Audit harness, composition fuzzer and support cross-check | (tools) | `harness/` in this folder: the synthetic generator with truths, oracle learners, the instrumented L0 and L1 wrappers, the subprocess cell runner and recorder, the ladders; the composition fuzzer; the automated cross-check of support rows against the validation grid, `available_methods`, `capabilities` and the implementation matrix | a pilot of noise and CatBoost cost; the TMLE against one-step ladder check of C2 with its controls, statistically reviewed before use; a one-page "how to run a cell"; asserts wrapped and unwrapped learners take the same route on every route; judges nothing itself | | 0 |
| X146 | Learners, cross-fitting and the user-learner contract | T14 | `learners/` (not `torch/` or the densities), `SuperLearner`, `ModelSpec`, `CrossFitting`, `SplitPlan`, screeners, folds, `keep_learners`, `thread_limit`, `utils/parallel.py` and memory helpers | CatBoost, LightGBM and pipeline learners in every `ModelSpec` slot; NNLS and `nnloglik`; `nuisance_class` and B2; `n_jobs` | X138 | 1 |
| X147 | Study API and data ingestion | T14 | `study.py`, `protocol.py`, `methods.py` option objects, `_planned_fits.py`, `data/` containers, `utils/`, exceptions; `identify`, `estimate`, `available_methods`, `planned_fits` | the C3 input list on the study API, including polars, Arrow and nullable dtypes; frame mutation; `planned_fits` against counted fits on every route; README examples and the quickstart | X136 | 1 |
| X148 | Result surfaces, summaries and saved artifacts | T14 | `CausalResult`, `TMLEResult` surface, `ParameterEstimate`, `_summary/`, `provenance.py`, `Replayability`, `save`, `load`, `estimators/serialize.py`, `_saved_version.py`, `_refusal.py`, `_warnings.py` | summary text against the numbers and labels on every family; save size and load peak at R0; `VersionMismatchWarning` as the whole contract | X136 | 1 |
| X149 | Inference plumbing | T14 | `inference/`: delta method, influence covariance, bootstrap, multiplier bands, cluster, cluster jackknife, replicate, sparse influence, node and policy variance | each against a hand computation; band draw cost at n = 100k | | 1 |
| X150 | Point TMLE: core targets and targeting options | T1 | `estimators/tmle.py`, `estimators/targeting.py`, `estimators/_nuisance.py`, `reduced.py`, `composite.py`, `_strata.py`, `_oat_stack.py`, `fluctuation/`, `targets/`; means, ATE, RR, OR, multi-arm, ATT, ATC; CV-TMLE and repeated splits | the default path of the library: R0 and R1 are its headline cells | X136 | 1 |
| X151 | Point sampling designs | T1 | two-phase and case-control (`estimators/two_phase.py`), weights (`data/weighting.py`), clusters and the few-cluster floors, `ReplicateDesign` (`data/replicates.py`) | declared sampling never replaced by a learned one; replicate variance at R0 | X136 | 3 |
| X152 | Point estimand extensions | T1 | known mechanism (`data/known_mechanism.py`), missing outcomes, CDE (`estimators/direct_effect.py`), natural course, PAR and PAF (`targets/population_intervention.py`), `TrialATE`, backdoor and explicit adjustment, `utils/bounds.py` | declared mechanisms never replaced by learned ones | X136 | 3 |
| X153 | Collaborative TMLE and DR-TMLE | T1, T2 | `estimators/ctmle.py`, `_ctmle_derivative.py`, `drtmle.py` | greedy search size and cache at p = 100 and 300; the DR-TMLE fit multiplier | X140 | 3 |
| X154 | Adaptive TMLE with external data, and adaptive IPTW | T2 | `estimators/atmle.py`, `atmle_result.py`, `_atmle_summary.py`, `_trial_family.py`; `AdaptiveIPTWMethod` (`estimators/iptw.py` is X166's module) | working-model dictionary width; the IPTW auxiliary role and redirection | X141 | 3 |
| X155 | Riesz-representer TMLE, point and longitudinal | T3 | `riesz/` | dictionary width J^d; analytic against direct on a known law | X141 | 3 |
| X156 | Continuous modified treatment policies and densities | T4 | MTP estimands, `interventions/` policy classes and support checks, `learners/density.py`, `learners/density_ratio.py`, `estimators/_tuned_policies.py`, `_ratio_route.py` | binned density and the sparse route at p = 100; vector treatments | X142 | 2 |
| X157 | Incremental and known stochastic interventions | T4 | `IncrementalMean`, `IncrementalEffect`, `IPSIMethod`, `interventions/incremental.py`, `IPSISet`, categorical incremental, `RiskRatioTilt`, `Stochastic`, `Randomizer`, `longitudinal/ipsi.py` | delta = 1 identity; longitudinal IPSI at 5 nodes | X137 | 3 |
| X158 | Dose-response curve and MSM projections | T5 | `dose_response.py`, `estimators/dose_response.py`, `msm.py`, point and longitudinal MSM projections | band cost at n = 100k; `DoseSecondOrder` copies | X142 | 2 |
| X159 | Conditional effects and the EP learner | T5 | `EPMethod`, `ConditionalContrast`, `estimators/ep.py`, `bases.py`, `effect_curves.py`, `effect_modification.py`, `TMLEResult.heterogeneity_test` and `effect_curve` | sieve and tensor bases at p = 100; heterogeneity test level | X141 | 2 |
| X160 | Targeting curves, external scores and exposure ranking | T5 | `targeting_curves.py`, `_pooled_targeting.py`, `assess_score`, `targeting_curve`, `exposure_ranking.py`, `rank_exposures`, `rank_exposures_plan` | ranking 100 candidate exposures: fits kept per candidate | X136 | 3 |
| X161 | Learned and optimal treatment rules | T6 | learned and optimal rule value and contrast, `interventions/learned.py`, `interventions/_rule_learners.py`, `LearnedRuleSplit`, `RegimeSet`, `Rule`, point regimes | rule-fold separation; degenerate rules | X136 | 4 |
| X162 | Mediation | T7 | `estimators/mediation.py` and `_mediation_*`, `data/mediation_data.py`, `MediatedTreatment`, the three mediation estimands | coordinate with X5's thread; five-column mediator at R0 | X136 | 4 |
| X163 | LTMLE: end of study, regimes, MSMs and panel ingestion | T8 | `longitudinal/` (estimator, data, panel, regimen, msm, memory guard, fit cache, policy variance), `LongitudinalTreatment`, `LongPanel`, `DynamicRegimen`, `NodeRule`, regime mean and contrast, `LongitudinalResult` surface | memory guard against measured peak at 5 nodes; one-node against point within SE | X137 | 1 |
| X164 | SDR and repeated outcomes | T8 | `longitudinal/sdr.py`, `frequency.py`, `Repeated`, `LongitudinalRepeat` | repeated outcomes at 5 nodes | X136, X137 | 4 |
| X165 | Learned regimens, separable effects, blip projections and the SNMM | T8, T6 | `longitudinal/learned.py`, `separable.py`, `blip.py`, `_blip_*`, `structural.py` | blip kron design width; separable refusals | X137, X141 | 4 |
| X166 | Non-TMLE auxiliaries | T8 | `GComputationMethod`, `IPWMethod`, `ParametricGFormulaMethod`, `longitudinal/sequential.py`, `gformula.py`, `baselines.py`, `estimators/iptw.py`, point g-computation and IPW, the longitudinal MTP memory guard | each names its auxiliary role and redirects as the decisions say (2026-11-14); g-formula projection cost | X137, X142 | 5 |
| X167 | Deep LTMLE and the torch layer | T8 | `learners/torch/`, `longitudinal/joint.py`, the Deep LTMLE fit path | coordinate with X94's thread; padding cost; both levels of torch access | X137 | 5 |
| X168 | Discrete-time survival and competing risks | T9 | `TimeToEvent` point survival, `longitudinal/hazard.py`, `hazard_backward.py`, `pooled_hazards.py`, `drift.py`; drift-corrected survival TMLE, hazard targeting beyond a held baseline treatment, longitudinal survival and competing risks, `LongitudinalResult.curve`, `rmst`, `rmtl`, `incidence_total` | 20 intervals at R0; pooled hazard stacks | X137 | 1 |
| X169 | Survival C-TMLE, the risk-curve C-TMLE and SurvivalDRTMLE | T9, T2 | `longitudinal/collaborative.py`, `SurvivalCTMLE`, `SurvivalSelection`, `SurvivalDRTMLE` | 2p^2 targeting solves at p = 100; the guard | X140 | 5 |
| X170 | Continuous-time survival and competing risks | T9 | `survival/` engine, `cox.py`, `CoxHazard`, `select_hazard`, `StratifiedNelsonAalen`, `ContinuousSurvivalTMLE` and its result methods (curve, ratio, RMST, RMTL), `_chunked.py`, `_memory.py`, `_targeting.py` | coordinate with X6's thread; tens of thousands of distinct times at n = 100k (X139's fixes hold) | | 4 |
| X171 | Continuous-time longitudinal TMLE | T9, T8 | `survival/longitudinal.py`, `longitudinal_result.py`, `_longitudinal_*`, `ContinuousLongitudinalTMLE`, its data, record and result | irregular visits at n = 100k | | 5 |
| X172 | Refutation: row-set and noise tests | T10 | `refute()` with `placebo`, `random_common_cause`, `subset` and its ladder, `negative_control_outcome`, `bootstrap_measurement_error`, `bootstrap_stability`; `planned_refits`, checkpoints and progress (`validation/refute.py`, `_sampled_refute.py`, `_refute_checkpoint.py`, `_subsample_ladder.py`) | the default three tests on every result family; per-draw copies | X143 | 1 |
| X173 | Refutation: generated-outcome tests | T10 | `dummy_outcome`, `simulated_outcome`, `plasmode`, `reassignment`; outcome laws, `EquivalenceBands`, reassignment laws (`validation/_point_generated.py`, `_reassignment*.py`, `simulation.py`, `outcome_processes.py`) | each test's documented alternative only | X143 | 4 |
| X174 | Refutation: longitudinal and survival structural tests | T10 | `future_treatment`; Markov, band and level placebos; longitudinal plasmode; the continuous-survival refute (`validation/_*placebo.py`, `_structural_refute.py`, `_continuous_survival_refute.py`, `_longitudinal_plasmode.py`, `validation/longitudinal.py`) | anticipation and leakage witnesses | X143 | 5 |
| X175 | Omitted-variable sensitivity and simulated confounding | T11 | omitted-variable bounds, robustness value, elements, contour, `benchmark`, confounder grids, observed-covariate calibration, `simulated_confounding` in every form (`sensitivity/omitted_variable.py`, `_simulated_confounding_*.py`, `_second_order.py`, `_mechanism_stack.py`) | published worked examples by hand; benchmark-covariate copies of X | X143 | 2 |
| X176 | Sensitivity bounds | T11 | e-value, marginal sensitivity bounds and the quantile LP, tipping gamma, missingness tilt (`sensitivity/evalue.py`, `marginal.py`, `missingness.py`, `_rule_bound.py`) | the quantile LP at n = 100k | X143 | 2 |
| X177 | Positivity, truncation and balance | T11 | positivity report, truncation curve, covariate balance and balance over time, node weights, tested balance bands, `SensitivityFacade` and its `run_all` | balance copies at p = 300 | X143 | 2 |
| X178 | Diagnostics core | T12 | `DiagnosticsFacade` (support, nuisance models, influence, tuning, score equations, corrections, `run_all`), `score_check`, `correction_check`, `nuisance_diagnostics`, `assess()`, `validate()`, the assessment cache, `CoverageStudy` and its checkpoints, `assessment.py` | `run_all` cost at R1; refits skipped unless asked | X143 | 2 |
| X179 | Nuisance validation tools | T12 | `learners()` and `LearnerAssessment` (X130), inverse-weight calibration (X132), censored PIT and risk calibration (X131), density checks | fail-or-nothing rule; non-TMLE redirection; coordinate with the X131 and X132 threads | X142, X143 | 4 |
| X180 | Plots: result displays | T13 | `plotting.forest`, `curve`, `sensitivity`, `confounding`, `zipper`, `notes`, `style` | every result family in the plot-result matrix | | 2 |
| X181 | Plots: diagnostic displays | T13 | `plotting.overlap`, `targeting`, `weights`, `balance`, `calibration`, `learners`, `repeats`, `bootstrap`, `influence`, `result.plot()` | per-row drawing at n = 100k; balance plot height at p = 300 | X143 | 2 |
| X182 | Catalog, support-label and docs cross-check | C1, C5 | `_support.py`, `_support_rows.py`, `_inference_status.py`, `_declarations.py`; reads X145's cross-check against the validation grid, `available_methods()`, `capabilities`, the implementation matrix, `docs/user-guide/capabilities.md` and the refusal pages | every `supported` row has a registered study cell; every refusal the docs list refuses; label text library-wide | | 1 |
| X183 | Shipped datasets and their truths | C1, C2 | `datasets/` | each truth function checked by an independent simulation; protocols load and fit | | 4 |

## Waves

The coordinator starts as many rows at once as usage allows, about eight, in wave order, and
starts later rows as threads free up.

| wave | rows | why |
| ---: | --- | --- |
| 0 | X145 | the harness, the fuzzer and the support cross-check every row starts from |
| 1 | X146, X147, X148, X149, X150, X163, X168, X172, X182 | shared infrastructure, label honesty and the default paths most users run |
| 2 | X156, X158, X159, X175, X176, X177, X178, X180, X181 | the first diagnostics and plots users run; HTE, MTPs, dose-response |
| 3 | X151, X152, X153, X154, X155, X157, X160 | the remaining point families |
| 4 | X161, X162, X164, X165, X170, X173, X179, X183 | rules, mediation, the remaining longitudinal families, continuous-time survival |
| 5 | X166, X167, X169, X171, X174 | auxiliaries, Deep LTMLE, survival C-TMLE, continuous-time longitudinal, structural refutations |

## Implementation families

Each family of the [implementation matrix](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/index.md#implementation-matrix)
and the row that audits it.

| family | row |
| --- | --- |
| Counterfactual means; ATE; risk and odds ratios; multi-arm contrasts | X150 |
| ATT and ATC | X150 |
| Known treatment mechanism | X152 |
| Two-phase and case-control samples | X151 |
| Natural-course mean, PAR, and PAF | X152 |
| Missing outcomes and controlled direct effects | X152 |
| Deterministic and dynamic regimes | X161 (point), X163 (longitudinal) |
| Known stochastic regimes | X157 |
| Value of a learned treatment rule | X161 |
| Continuous modified treatment policies | X156 |
| Modified treatment policies on a vector treatment | X156 |
| Continuous policies at declared boundaries, with learned and tuned inputs | X156 |
| Incremental propensity-score interventions | X157 |
| Incremental interventions over time | X157 |
| Categorical incremental interventions | X157 |
| Point and longitudinal MSM projections | X158 |
| Conditional effects on a declared basis | X159 |
| Targeting curves of a priority score | X160 |
| External scores | X160 |
| Longitudinal end-of-study TMLE | X163 |
| Sequentially doubly robust longitudinal estimation | X164 |
| Sequential g-computation and IPW over time | X166 |
| Structural nested mean model | X165 |
| Blip projections | X165 |
| Parametric g-formula over time | X166 |
| Longitudinal survival and competing risks | X168 |
| Longitudinal repeated outcomes, `IPSI` | X157 |
| Longitudinal repeated outcomes, `SDR` | X164 |
| Longitudinal evidence at three to five decisions | X163 |
| Longitudinal repeated outcomes | X164 |
| Point-treatment survival | X168 |
| Hazard targeting beyond a held baseline treatment | X168 |
| Collaborative TMLE | X153 |
| Collaborative TMLE of a risk curve | X169 |
| Drift-corrected survival TMLE | X168 |
| Continuous-time survival and competing risks | X170 |
| Continuous-time longitudinal TMLE | X171 |
| Riesz-representer TMLE | X155 |
| DR-TMLE | X153 |
| Adaptive-propensity IPTW | X154 |
| Adaptive TMLE for a trial with external data | X154 |
| Smoothed dose-response curve | X158 |
| Static interventional and natural mediation effects | X162 |
| Incremental mediation effects | X162 |
| Cross-fitting and CV-TMLE | X146 (plans), X150 (targets) |
| Nuisance learners | X146 |
| Targeting and fitting options | X150 |
| Inference, diagnostics, and sensitivity | X149, X175 to X178 |
| Survey replicate-weight variances | X151 (point), X149 (plumbing); LTMLE, SDR, IPSI and binned-survival replicate variances in X163, X164, X157, X168 |

## Tutorials

Each notebook in cleverly-tmle `docs/examples/` is a promise: its row runs it (the slow-tier
command of CLAUDE.md, cloud timeouts as in project memory) and checks each claim its text makes
as part of C1.

| notebook | row |
| --- | --- |
| point-treatment-tmle, cross-fitting, twins-causal-inference | X150 |
| learner-choice | X146 |
| sampling-weights, survey-nonresponse | X151 |
| population-impact, randomized-pilot | X152 |
| collaborative-tmle | X153 |
| trial-with-external-data | X154 |
| interventions, sequential-pricing | X156 |
| schedules-and-intensity | X157 |
| dose-response, msm-projections | X158 |
| conditional-effects, subgroup-effects | X159 |
| ranking-exposures | X160 |
| treatment-rules | X161 |
| discharge-to-readmission | X162 |
| weekly-outcomes, sequential-offers | X163 |
| two-decision-rules, separable-effects | X165 |
| model-based-over-time | X166 |
| longitudinal-survival | X168 |
| exact-event-times | X170 |
| plots | X180 |

The README examples and `docs/getting-started/` go to X147.
