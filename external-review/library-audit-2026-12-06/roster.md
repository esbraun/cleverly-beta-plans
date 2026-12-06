# Audit roster

Rev 1, 2026-12-06

Thirty-three rows, X145 to X177. Each row owns the symbols [symbol-map.md](symbol-map.md) gives
it, the implementation families below, and the source modules named, on every result family its
support rows allow. Types refer to [README.md](README.md#3-checklists-by-method-type); every row
also runs the common checklist C1 to C7. "Feeds" names the scaling row that receives its scale
evidence (README section 7).

## Rows

| row | title | types | owns | extra focus | feeds | wave |
| --- | --- | --- | --- | --- | --- | ---: |
| X145 | Audit harness and reference workloads | (harness) | `harness/` here: the synthetic generator with truths, the instrumented L0 and CatBoost L1 wrappers, the time and memory recorder, the n and p ladders, a pilot of noise and CatBoost cost | measures nothing for a verdict; publishes a one-page "how to run a cell" for every row | | 0 |
| X146 | Learners, cross-fitting and the user-learner contract | T14 | `learners/` (not `torch/`, not densities), `SuperLearner`, `ModelSpec`, `CrossFitting`, `SplitPlan`, screeners, folds, `keep_learners`, `thread_limit` | CatBoost, LightGBM and pipeline learners through every `ModelSpec` slot; NNLS and `nnloglik` metalearners; `cleverly_learner_family` and B2 | X138 | 1 |
| X147 | Study API, data ingestion, results and saved artifacts | T14 | `study.py`, `data/`, `methods.py` option objects, `CausalResult`, `ParameterEstimate`, `available_methods`, `planned_fits`, `PlannedFits`, `Provenance`, `Replayability`, `save`/`load`/`serialize`, exceptions and warnings | the C3 input list on the study API; frame mutation; save and load size and round trip; `planned_fits` accuracy across routes | X136 | 1 |
| X148 | Inference plumbing | T14 | `inference/`: delta method, influence covariance, bootstrap, multiplier bands, cluster, cluster jackknife, replicate, sparse influence, node and policy variance | each against a hand computation; few-cluster floors; band draw cost at n = 100k | | 1 |
| X149 | Point TMLE: core targets and targeting options | T1 | `estimators/tmle.py`, `targeting.py`, `fluctuation/`, `targets/`; means, ATE, RR, OR, multi-arm, ATT, ATC; CV-TMLE and repeated splits | the default path of the library: R0 and R1 are its headline cells | X136 | 1 |
| X150 | Point designs: known mechanisms, missing data, samples and weights | T1 | known treatment mechanism, two-phase and case-control, missing outcomes and CDE, natural course, PAR and PAF, `TrialATE`, weights, clusters, `ReplicateDesign`, backdoor and explicit adjustment (`data/known_mechanism.py`, `estimators/two_phase.py`, `direct_effect.py`, `data/replicates.py`, `data/weighting.py`) | declared mechanisms never replaced by learned ones; replicate variance at R0 | X136 | 1 |
| X151 | Collaborative TMLE and DR-TMLE | T1, T2 | `estimators/ctmle.py`, `_ctmle_derivative.py`, `drtmle.py` | greedy search size and cache at p = 100 and 300; DR-TMLE fit multiplier | X140 | 3 |
| X152 | Adaptive TMLE with external data, and adaptive IPTW | T2 | `estimators/atmle.py`, `atmle_result.py`, `_trial_family.py`, `iptw.py` | working-model dictionary width; the IPTW auxiliary role and redirection | X141 | 3 |
| X153 | Riesz-representer TMLE, point and longitudinal | T3 | `riesz/` | dictionary width J^d; analytic against direct on a known law | X141 | 3 |
| X154 | Continuous modified treatment policies and densities | T4 | MTP estimands, `interventions/` policy classes (shift, scale, quantile, boundary, piecewise, fitted, joint, sets), `check_policy_support`, `ConditionalDensity`, `learners/density.py`, `density_ratio.py`, `_tuned_policies.py` | binned density and the sparse route at p = 100; vector treatments | X142 | 2 |
| X155 | Incremental and known stochastic interventions | T4 | `IncrementalMean`, `IncrementalEffect`, `IPSIMethod`, `interventions/incremental.py`, `IPSISet`, categorical incremental, `RiskRatioTilt`, `Stochastic`, `Randomizer`, `longitudinal/ipsi.py` | delta = 1 identity; longitudinal IPSI at 5 nodes | X137 | 2 |
| X156 | Dose-response curve and MSM projections | T5 | `dose_response.py`, `estimators/dose_response.py`, `msm.py`, point and longitudinal MSM projections | band cost at n = 100k; `DoseSecondOrder` copies | X142 | 3 |
| X157 | Conditional effects and the EP learner | T5 | `EPMethod`, `ConditionalContrast`, `estimators/ep.py`, `bases.py`, `effect_curves.py`, `effect_modification.py` | sieve and tensor bases at p = 100; heterogeneity test level | X141 | 2 |
| X158 | Targeting curves, external scores and exposure ranking | T5 | `targeting_curves.py`, `assess_score`, `targeting_curve`, `exposure_ranking.py`, `rank_exposures`, `rank_exposures_plan` | ranking 100 candidate exposures: fits kept per candidate | X136 | 3 |
| X159 | Learned and optimal treatment rules | T6 | learned and optimal rule value and contrast, `interventions/learned.py`, `_rule_learners.py`, `LearnedRuleSplit`, `RegimeSet`, `Rule`, deterministic and dynamic point regimes | rule-fold separation; degenerate rules | X136 | 3 |
| X160 | Mediation | T7 | `estimators/mediation.py` and its `_mediation_*` modules, `MediatedTreatment`, the three mediation estimands | coordinate with X5's thread (open comparators); five-column mediator at R0 | X136 | 3 |
| X161 | LTMLE: end of study, regimes, MSMs and panel ingestion | T8 | `longitudinal/estimator.py`, `data.py`, `panel.py`, `regimen.py`, `msm.py`, `weights.py`, `_memory_guard.py`, `_fit_cache.py`, `LongitudinalTreatment`, `LongPanel`, `DynamicRegimen`, `NodeRule`, regime mean and contrast | one-node equals point; memory guard against measured peak at 5 nodes | X137 | 1 |
| X162 | SDR, repeated outcomes and longitudinal shift interventions | T8, T4 | `longitudinal/sdr.py`, `drift.py`, `frequency.py`, `ratio_trim.py`, `joint.py`, `Repeated`, `LongitudinalRepeat`, the classifier density-ratio route for longitudinal MTPs | ratio trimming reported; repeated outcomes at 5 nodes | X137 | 4 |
| X163 | Learned regimens, separable effects, blip projections and the SNMM | T8, T6 | `longitudinal/learned.py`, `separable.py`, `blip.py`, `_blip_features.py`, `structural.py` | blip kron design width; separable refusals | X137, X141 | 4 |
| X164 | Non-TMLE longitudinal auxiliaries | T8 | `GComputationMethod`, `IPWMethod`, `ParametricGFormulaMethod`, `longitudinal/sequential.py`, `gformula.py`, `baselines.py`, point g-computation and IPW | each names its auxiliary role and redirects as the decisions say (2026-11-14); g-formula projection cost | X137 | 4 |
| X165 | Deep LTMLE and the torch layer | T8 | `learners/torch/`, the Deep LTMLE joint learner and its fit path | coordinate with X94's thread (paused, part D open); padding cost; both levels of torch access | X137 | 4 |
| X166 | Discrete-time survival and competing risks | T9 | `TimeToEvent` point survival, `longitudinal/hazard.py`, `hazard_backward.py`, `pooled_hazards.py`, drift-corrected survival TMLE, hazard targeting beyond a held baseline treatment, longitudinal survival and competing risks | 20 intervals at R0; pooled hazard stacks | X137 | 1 |
| X167 | Survival C-TMLE, the risk-curve C-TMLE and SurvivalDRTMLE | T9, T2 | `longitudinal/collaborative.py`, `SurvivalCTMLE`, `SurvivalSelection`, the survival DR-TMLE route | 2p^2 targeting solves at p = 100; guard | X140 | 4 |
| X168 | Continuous-time survival and competing risks | T9 | `survival/` engine, `cox.py`, `CoxHazard`, `ContinuousSurvivalTMLE`, its result methods (curve, ratio, RMST), bootstrap, exact times (`_chunked.py`, `_memory.py`, `_targeting.py`) | coordinate with X6's thread; tens of thousands of distinct times at n = 100k (X139's fixes hold) | | 3 |
| X169 | Continuous-time longitudinal TMLE | T9, T8 | `survival/longitudinal*.py`, `_longitudinal_*`, `ContinuousLongitudinalTMLE` and its data, record and result | irregular visits at n = 100k | | 4 |
| X170 | Refutation: row-set and noise tests | T10 | `refute()` with `placebo`, `random_common_cause`, `subset` (and the ladder), `negative_control_outcome`, `bootstrap_measurement_error`, `bootstrap_stability`; `planned_refits`, checkpoints and progress; `validation/refute.py`, `_sampled_refute.py`, `_refute_checkpoint.py`, `_subsample_ladder.py` | the default three tests on every result family; per-draw copies | X143 | 1 |
| X171 | Refutation: generated-outcome and structural tests | T10 | `dummy_outcome`, `simulated_outcome`, `plasmode`, `future_treatment`, `reassignment`; outcome laws, `EquivalenceBands`, reassignment laws; longitudinal, survival, continuous-survival, Markov, band and level placebos (`validation/_*placebo.py`, `_structural_refute.py`, `_continuous_survival_refute.py`, `_longitudinal_plasmode.py`, `_reassignment*.py`) | each test fails on a planted violation | X143 | 4 |
| X172 | Omitted-variable sensitivity and simulated confounding | T11 | `omitted_variable_bounds`, `robustness_value`, elements, contour, `benchmark`, confounder grids and observed-covariate calibration, `simulated_confounding` in every form (`sensitivity/omitted_variable.py`, `_simulated_confounding_*.py`, `_second_order.py`, `_mechanism_stack.py`) | published worked examples by hand; benchmark-covariate copies of X | X143 | 2 |
| X173 | Other sensitivity, positivity and balance | T11 | e-value, marginal sensitivity bounds (and the quantile LP), tipping gamma, missingness tilt, positivity report, truncation curve, covariate balance and balance over time, node weights, tested balance bands; `SensitivityFacade` and its `run_all` | quantile LP at n = 100k; balance copies | X143 | 2 |
| X174 | Diagnostics and nuisance validation tools | T12 | `DiagnosticsFacade` (support, nuisance models, influence, tuning, score equations, corrections, learners, `run_all`), `score_check`, `nuisance_diagnostics`, `learners()` and `LearnerAssessment`, inverse-weight calibration, censored PIT and risk calibration, density checks, `assess()`, `validate()`, `CoverageStudy` and its checkpoints, the assessment cache | fail-or-nothing rule; non-TMLE redirection; `run_all` cost at R1; coordinate with X131 and X132 threads | X143 | 2 |
| X175 | Plots: result displays | T13 | `plotting.forest`, `curve`, `sensitivity`, `confounding`, `zipper`, `notes`, `style`, `result.plot()` | every result family in the plot-result matrix | | 2 |
| X176 | Plots: diagnostic displays | T13 | `plotting.overlap`, `targeting`, `weights`, `balance`, `calibration`, `learners`, `repeats`, `bootstrap`, `influence` | per-row drawing at n = 100k; balance plot height at p = 300 | X143 | 2 |
| X177 | Catalog, support-label and docs cross-check, and the datasets | C1, C5 across the library | `_support_rows.py` against `available_methods()`, `capabilities`, the implementation matrix, the validation grid, `docs/user-guide/capabilities.md` and the refusal pages; the shipped datasets and their truth functions | every support row has a registered study cell; every refusal the docs list refuses; every truth function checked by independent simulation | | 4 |

## Implementation families

Each family of the [implementation matrix](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/index.md#implementation-matrix)
and the row that audits it.

| family | row |
| --- | --- |
| Counterfactual means; ATE; risk and odds ratios; multi-arm contrasts | X149 |
| ATT and ATC | X149 |
| Known treatment mechanism | X150 |
| Two-phase and case-control samples | X150 |
| Natural-course mean, PAR, and PAF | X150 |
| Missing outcomes and controlled direct effects | X150 |
| Deterministic and dynamic regimes | X159 (point), X161 (longitudinal) |
| Known stochastic regimes | X155 |
| Value of a learned treatment rule | X159 |
| Continuous modified treatment policies | X154 |
| Modified treatment policies on a vector treatment | X154 |
| Continuous policies at declared boundaries, with learned and tuned inputs | X154 |
| Incremental propensity-score interventions | X155 |
| Incremental interventions over time | X155 |
| Categorical incremental interventions | X155 |
| Point and longitudinal MSM projections | X156 |
| Conditional effects on a declared basis | X157 |
| Targeting curves of a priority score | X158 |
| External scores | X158 |
| Longitudinal end-of-study TMLE | X161 |
| Sequentially doubly robust longitudinal estimation | X162 |
| Sequential g-computation and IPW over time | X164 |
| Structural nested mean model | X163 |
| Blip projections | X163 |
| Parametric g-formula over time | X164 |
| Longitudinal survival and competing risks | X166 |
| Longitudinal repeated outcomes, `IPSI` | X155 |
| Longitudinal repeated outcomes, `SDR` | X162 |
| Longitudinal evidence at three to five decisions | X161 |
| Longitudinal repeated outcomes | X162 |
| Point-treatment survival | X166 |
| Hazard targeting beyond a held baseline treatment | X166 |
| Collaborative TMLE | X151 |
| Collaborative TMLE of a risk curve | X167 |
| Drift-corrected survival TMLE | X166 |
| Continuous-time survival and competing risks | X168 |
| Continuous-time longitudinal TMLE | X169 |
| Riesz-representer TMLE | X153 |
| DR-TMLE | X151 |
| Adaptive-propensity IPTW | X152 |
| Adaptive TMLE for a trial with external data | X152 |
| Smoothed dose-response curve | X156 |
| Static interventional and natural mediation effects | X160 |
| Incremental mediation effects | X160 |
| Cross-fitting and CV-TMLE | X146 (plans), X149 (targets) |
| Nuisance learners | X146 |
| Targeting and fitting options | X149 |
| Inference, diagnostics, and sensitivity | X148, X174, X172, X173 |
| Survey replicate-weight variances | X150 (point), X148 (plumbing); LTMLE, SDR, IPSI and binned-survival replicate variances in X161, X162, X155, X166 |
