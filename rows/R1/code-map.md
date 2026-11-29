# R1 code map

Rev 1, 2026-11-29. cleverly-tmle main at 305c37c. `S` = `src/cleverly/`. A read-only survey for
the R1 plan; the plan cites code at its own base commit and re-reads what it designs against.

## Findings that sharpen the roadmap text

- No allowlist decoder exists: `S estimators/serialize.py` is cloudpickle in a gzip/joblib stream
  (`_write` ~L97, `_read`, `save`, `load`, `dumps`, `loads`); the only gate is `_check_result`
  (L58-72), an isinstance check over result classes. Version handling is warn-only
  (`S _saved_version.py`). The "lost `alpha_star` or stage order is a load error" contract is new
  code: a post-load validator, not migration code.
- `CausalResult` is `S study.py:276` (runtime-checkable protocol; `estimate` only under
  TYPE_CHECKING, L318-326). `S protocol.py:37` is `StudyProtocol`.
- `riesz_tmle` is already a reserved refused method name: `S study.py:6924-6933` (point and
  longitudinal), `:6960-6969` (dose-response), `:6997-7010` (continuous survival), `:7016-7040`
  (trial), each `MethodAvailability("riesz_tmle", False, Refusal(IMPLEMENTATION_GAP, ...,
  roadmap="R1"))`; display name `S _summary/vocabulary.py:208`. Pinned by
  `tests/unit/test_causal_study.py:947-958`, `test_capability_row_predicates.py:2279`,
  `test_conditional_contrast.py:149`, `docs/user-guide/capabilities.md:146-147`,
  `docs/technical-reference/scope-and-refusals.md:790`, `conditional-effects.md:861`,
  `docs/architecture-invariants.md:201`.
- No direct Riesz learner, minimum-distance solver or dictionary Gram routine exists in `src/`.
- `docs/references.md:2067-2082` already cites Chernozhukov, Newey and Singh (2022) eqs (2.4),
  (2.5), (3.1)-(3.3), (3.6), (3.7), and pins RieszCML at **45e8d277** (sources.md read 892c9b0).
- Longitudinal order: `S longitudinal/sequential.py:5032` loops `range(horizon, 0, -1)`;
  `steps.reverse()` at `:5073` (single fold) and `:5968` (pooled cross-fit); `steps[0]` is node 1;
  `psi = np.average(retained[0].value, weights=data.weights)` (`:4741`).

## Point TMLE

- Estimands in `S study.py`: `ATE` 2364, `CounterfactualMean` 2520, `RiskRatio` 2630,
  `OddsRatio` 2658, `RegimeMean` 2673, `RegimeContrast` 2709; outcome missingness is the design
  role `PointTreatment.missingness` (L534+). `_point_target` 4109, `_point_functional` 4879
  (`BackdoorMeanContrast` 3782), `IdentifiedEffect._estimate_point` 7880, `_point_engine` 7914,
  `_point_parameter_keys` 7992; method dispatch `constructors` in `_method` (L7838-7870).
- Targets: `S targets/__init__.py:52` `TARGETS`, `register` 59; `S targets/base.py` `Target` 279,
  `TargetContext` 409, `.means` ~558, `.finish` 668; `S targets/builtin.py` `_ey` 613,
  `_difference_against_reference` 683, `_ratio_contrasts` 983, `_rr` 1009, `_or` 1013,
  `_ey_policy` 915, `_ate_policy` 925, `BUILTIN_TARGETS` 1061.
- Engine `TMLE` `S estimators/tmle.py:970` (`__init__` 1497, `fit` 1956); variants `DRTMLE`
  (`drtmle.py:768`) and `CTMLE` override `_nuisances`, `_reduction`, `_corrections`,
  `_targeted_draw`. Flow: `_fit_single` 3701, `_repeat_draws` 5822, `_nuisances` 6288
  (`fit_nuisances`, `S estimators/_nuisance.py:2420`), `_submodel` 7140, `_solve` 7259 /
  `_solve_by_fold` 7575, `_estimates_for` 7794, `_combine_repeats` 4214;
  `_assessment_method = "tmle"` L1321.
- Nuisances: `NuisanceEstimates` (`_nuisance.py:706`), `Propensity` 177 (`.bounded` 315,
  `.truncate`), `InitialFit` (`S fluctuation/iterative.py:191`: `.observed`, `.arms`, [0,1] scale),
  `UnfittedPropensity` (`_nuisance.py:358`, NaN, accessors raise: the "never fabricate a
  propensity" precedent).
- Clever covariate: `build_submodel` (`S estimators/targeting.py:394`) -> `submodel_for`
  (`S fluctuation/submodel.py:1478`); `Submodel` 197 (`observed (n,k)`, `arms`, `column_for`,
  `max_abs` 329); `mean_submodel` 399-482: observed column `1{A=a}/(g_a pi_a q_a)` (= alpha),
  arm block `1/(g_a pi_a q_a)` (= alpha_star); `mtp_submodel` 888; `register_submodel` 1391;
  `weighted_form` 1543. `S sensitivity/omitted_variable.py:2275-2290`: "the clever covariate is
  the Riesz representer".
- Fluctuation: `solve_fluctuation` (`iterative.py:558`; kind logistic/linear, `target_weights`,
  `alpha=0.9995` shrink, `observed` mask, `weights`, `carry`), `apply_logistic` 1360, `Fluctuation`
  345 (`epsilon`, `targeted`, `score`, `converged`, `failure`); `solve_submodel`
  (`targeting.py:585`); `OutcomeScaler` (`S utils/bounds.py:202`). `S fluctuation/reduced.py` is
  the DR-TMLE reduced submodel.
- Targeted curve: `counterfactual_means` (`S inference/influence.py:3348`):
  `IC_a = w*(h_a*(Y - Q*_obs) + Q*_a - psi_a)`, reads `fluctuation.targeted`; `_residual` 3298;
  `natural_course_mean` 3323, `policy_means` 3815, `regime_means` 3935, `ICParts` 4367;
  `make_estimate` 2752; `ParameterEstimate` 1073. Variance `influence_variance`
  (`S inference/cluster.py:135`; cluster sums), `cross_validated_variance` 168,
  `tmle.py:_validation_weights` 7316.
- Weights: mean-one Hájek (`S data/causal_data.py:333`, `S data/weighting.py:138-160`); cluster
  refusals `fold_evaluated_cluster_refusal` (`tmle.py:822`), `_preflight_cluster_validation_folds`
  (5905).
- Contrasts: `log_ratio_influence`, `log_odds_ratio_influence` (`S inference/delta.py:684/701`);
  `TMLEResult.covariance` (`S estimators/base.py:853` -> `results.py:estimate_covariance` 406),
  `contrast` 961 (`smooth_contrast` 457), `ratio` 1049 (`ratio_contrast` 1157).

## Point MTP

`ModifiedTreatmentPolicy` (`study.py:3248`), `ModifiedTreatmentPolicyEffect` 3287; `PolicySet`
(`S interventions/policy.py:4216`: `shifted`, `ratio (n,C)` = representer at observed A,
`ratio_at (n,C,C)` = representer at the shifted value, the alpha_star analogue); ratio route
`S _ratio_route.py` (`resolve_ratio` 130, classifier default for continuous dose, density with
`density_bins`/known mechanism); `classifier_ratio` (`S learners/density_ratio.py:82`);
`ConditionalDensity` (`S learners/density.py:1021`).

## Longitudinal

`SequentialStep` (`sequential.py:693`: `time`, `at_risk`, `pseudo_outcome`, `initial`,
`targeted`, `clever` = cumulative weight `numerator / cumulative[:, t-1]`, `fluctuation`,
policy fields `marginal`, `targeted_by_arm`); `Mechanism` 308 (`cumulative` 447, bounds the
cumulative prefix, CalcCumG); `fit_regimen` 4929, `_fit_regimen_crossfit` 5708, `prepare_node`
3895, `_fluctuate_node` 4048 (intercept-only logistic with the cumulative weight as loss weight,
as `ltmle::UpdateQ`, not a clever-covariate regression), `_targeted_step` 5086,
`_finish_regimen_fit` 4714 (`IC = steps[0].value - psi + sum_t clever*(pseudo_outcome -
targeted)`), `RegimenFit` 882. `_longitudinal_engine` (`study.py:8133`), `LTMLE`
(`S longitudinal/estimator.py:9728`), `LongitudinalResult` 2052, repeats median at 6759.

## Folds and repeats

`S learners/crossfit.py`: `Folds` 399, `FoldOrigin` 367, `SplitPlan` 526 (`verify` 827,
`validate` 964: rows, fingerprint, `check_integrity` 1082, `missing_training_support` 1045),
`make_folds` 1211, `CrossFitPlan` 1417. Repeats are positional (`RepeatFit.seed`,
`_nuisance.py:1076`). `median_estimates` (`influence.py:3133`, `_median_adjusted_variance` 2992),
`median_covariance` (`results.py:789`), `refuse_after_repeats` (`S exceptions.py:332`).
`cross_fit_predictions` (`_nuisance.py:1139`, `predict_designs`).

## Results, support, refusals, methods

`TMLEResult` (`S estimators/base.py:493`, frozen dataclass; `save` 1356, `__getstate__` 1332);
`Provenance` (`S provenance.py:143`); `Support`/`SupportKey`/`SupportRow` (`S _support.py:130,
319, 1640`; `point_key` 1167, `classify_point_fit` 2362, `record_fit` 2308); rows in
`S _support_rows.py`; `S _inference_status.py:STATUS_RECORDS`; `S _refusal.py` (`RefusalReason`,
`Refusal`); `S exceptions.py` (`CleverlyError` 70, `CapabilityError` 144); `MethodAvailability`
(`S methods.py:311`), `TMLEMethod` 1463, `DRTMLEMethod` 2175, `EstimationMethod` 1036,
`SHORTCUTS` 1108, `ENGINE_ONLY` 1356; `_method_refusal` (`study.py:4712`).

## Assessment and sensitivity

`S assessment.py`: `AssessmentCapability` 273, `_FAMILY_METHODS` 351, `ASSESSMENT_CAPABILITIES`
542, `Replayability` 2212 (field `evaluate_stored_representer`, False for every family),
precedent refusal 5823-5830. Positivity diagnostics read `result.nuisance.propensity`
(`S sensitivity/positivity.py:683,782,914,1011`; `_group_submodel` 1053; `truncation_axis` 1234).
OVB: `_riesz_representer` (`omitted_variable.py:2275`), `nu2` doubly-robust route L1844-1850,
plug-in route reads `treatment_fits` (L1923; `_mechanism_stack.py`).

## Tests and infrastructure

- Sweep: `tests/unit/test_sweep_coverage.py` `universe()`; `KINDS` in
  `tests/unit/_capability_sweep_support.py` (`Kind` L3082), `UNSWEPT` L72 with
  `Exemption(reason, owner)` (owner may be `R1`); `test_capability_row_sweep.py`.
- Plot matrix `tests/unit/test_plotting_result_matrix.py`: `FAMILIES` L419, `EXPECTED` L593.
- Docs map `tests/docs_map.py`: `IN_SCOPE`, `PUBLISHED` L94, `AREAS` L201, `_area` L188,
  `INTERNAL` L131; `tests/docs_impact.py`.
- Studies: `tests/studies/evidence/registry.py` `StudyRecord`, `descriptions.py`,
  `docs/development/method-benchmarking.md` "Adding a method row" (L688), staleness L593-690,
  `tests/unit/test_method_evidence.py`, validation grid
  `docs/technical-reference/method-evidence/validation-grid.md`.
- Evidence manifest `docs/technical-reference/evidence.md` with `tests/unit/test_registry.py`
  `TestEvidenceManifest`; finite-support laws `tests/discrete_law*.py` (mean, MAR, policy point,
  longitudinal, shift), `tests/unit/test_influence_gateaux*.py`, `test_remainder*.py`.

## Learners and bases

sklearn-style interface (`S learners/library.py:~100`, `S learners/_fitting.py`: `fit_learner`
238, `predict_mean` 286); `SuperLearner`, `GLM` (`glm.py:75`), `ParametricOutcome`; the only L1
solver is the private binomial `S learners/_l1_logistic.py` (`penalty_path` 826, `cv_penalty`
931, `kkt_residual` 218). Stateless bases in `S bases.py` (`Basis` 400, `Linear` 672, `BSpline`
850, `Indicators` 947, `Additive` 1111, `Tensor` 1222) suit a fixed Riesz dictionary.
