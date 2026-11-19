# Fit-budget map: point-treatment estimation routes in cleverly

Repo: /home/user/cleverly-tmle, branch claude/project-thread-ld3koj (= origin/main ace81996).
Method: read-only code reading (no .venv exists, nothing was run). Line numbers are approximate
anchors to the definition named; re-check the exact line before quoting. Anything I could not
trace to a definite count is marked UNCLEAR.

Paths are relative to src/cleverly/.

## 0. Global primitives

Definition of a "top-level fit": one `.fit` on a clone through `fit_learner`
(learners/_fitting.py:220-264). A preview should count these. A SuperLearner is ONE top-level fit
but runs internally M*L_eff + M_kept fits per ensemble (learners/super_learner.py `fit` 290-410:
`_cross_validate` ~490-520, final refit ~399). For K>2 classes it runs K one-vs-rest ensembles
(`_fit_one_vs_rest` ~440-480). Default library has 3 candidates, lasso with internal cv=5
(learners/library.py `default_library` 32). Internal sklearn fit counts of candidates: UNCLEAR.

Symbols used below:

- F = effective outer folds = min(n_folds, n, n_clusters) (learners/crossfit.py `resolve_n_folds`
  1134, `make_folds` 1210, `random_partition` 1273, `CrossFitPlan` 1415).
  `cross_fit=False` -> `Folds.single`, F = 1 (one fit on all rows, predict in-sample).
  Defaults: n_folds=10, learner_folds=5, repeats=1 (methods.py `CrossFitting` 541).
- R = repeats. Each repeat redraws the partition and refits everything (tmle.py `_repeat_draws`
  4391). Total = R * (per-pass count).
- B = n_bootstrap. Bootstrap is a FULL refit per replicate (tmle.py `_fit_single` bootstrap block
  ~2677, `_bootstrap_point_estimates` 6776, inference/bootstrap.py `run_bootstrap` 739). Cost
  roughly B * R * per-pass count (when bootstrap resamples with cross-fitting on) plus the point
  fit. Replicates that raise are DROPPED (`_run_draws`), so the realized count can be lower
  than B*passes; the nominal count is an upper bound. Some contracts refuse bootstrap (arm-indexed
  missing-outcome contract tmle.py ~3261, ~3434; effect_modification refuses repeats>1 and
  n_bootstrap, tmle.py ~4176-4182).
- K = arms (treatment levels), S = strata (if stratified nuisances).

Role = key of `fit_nuisances` (estimators/_nuisance.py 2156-2845):

| role | where | fits per fold |
| --- | --- | --- |
| treatment (propensity) | 2400-2540 | 1 SL fit pooled multinomial (SL internally K ensembles when K>2). Skipped when mechanism known (`treatment_probabilities`) or natural-course regime (tmle.py `_is_natural_course` 385) |
| treatment observation | 2568 | +1 (when treatment can be missing) |
| missingness (outcome) | 2594 | +1 (when outcome has NaN) |
| intermediate | 2625 | CDE/mediator only |
| outcome | 2745 / 2760 | pooled: 1; `outcome_by_arm`: K (one per arm, `_fit_outcome_by_arm` 1664, `_fit_arm_models` 1504) |

Screening (`screen_treatment`, `_screened` 1397) is one extra screening fit per treatment-model
fit (UNCLEAR whether per fold or once; check `_screened`). Companion fits (`cross_fit_companion`
1091-1313) skip a fit and return `ConstantFit` when the target column is constant in the
training fold (1169-1190): data-dependent skip.

Clustered data: F = min(n_folds, n_clusters). Does not change per-fold role counts.

Fit sites outside `fit_learner`: `fit_on_rows` (_nuisance.py 1358) and `cross_fit_predictions`
(996) funnel into it; tuner boundary learner `model.fit` (interventions/tuning.py 470/478);
`WorkingDictionary.fit` in atmle (atmle.py ~2024); ATMLE/CTMLE lasso solvers are in-house
(atmle.py 143-540; ctmle `_lasso_propensities` 4314) and are not learner fits;
`variable_importance` calls `estimator.fit` once per candidate (variable_importance.py 282-470).
`records_fit` (_warnings.py:305) adds no fits.

## 1. Entry point and dispatch

`IdentifiedEffect.estimate` (study.py ~6406) dispatches to `_estimate_point` (6643),
`_estimate_effect_curve` (6483), `_estimate_trial` (6550). `_estimate_point` selects an engine
from the method. `available_methods` (study.py ~5824-6130) says which methods apply to which
functional. Refusals: `_adaptive_iptw_refusal` ~6150, `_unused_ratio_refusal` ~6560.

Method classes (methods.py): TMLEMethod 1091, EPMethod 1376, CollaborativeTMLEMethod 1521,
DRTMLEMethod 1755, AdaptiveIPTWMethod 1903, AdaptiveTMLEMethod 2075, `_BaselineMethod` 2382,
GComputationMethod 2458, IPWMethod 2510, IPSIMethod 2686.
Settings classes: ModelSpec 431, CrossFitting 541, Targeting 626 (max_iter=20), Inference 777.

## 2. Point TMLE (TMLEMethod; ATE/EY/ATT/ATC/RR/OR/PAR/PAF)

Engine: estimators/tmle.py `fit` 1648 -> `_prepare_shared` 1861 -> `_fit_single` 2433 ->
`_fit_nuisances` 4533 -> `_nuisances` 4822 -> `fit_nuisances`. `estimator_kwargs`
methods.py 1230.

Formula (top-level learner fits), per repeat, per bootstrap pass:

    fits_pass = F * ( T_treat + T_obs + T_miss + T_out )
      T_treat = 1  (0 if treatment_probabilities known, or natural-course regime)
      T_obs   = 1 if treatment has missing values else 0
      T_miss  = 1 if outcome has missing values else 0
      T_out   = 1 pooled ; K if outcome_by_arm
    total = (1 + B) * R * fits_pass      (B = 0 without bootstrap)

- cross_fit=False -> F=1.
- Multi-arm (K>2): treatment is still ONE top-level fit (a SuperLearner would run K internal
  ensembles). Outcome is pooled (1) unless outcome_by_arm (K).
- ATT/ATC/RR/OR/PAR/PAF reuse the same nuisances; the functional changes only the fluctuation
  (no new learner fits). Evidence: single `_nuisances` call per pass.
- Targeting (fluctuation loop, max_iter=20) uses no learner fits for plain TMLE.
  `needs_reduction` (targeting.py 1273) is false for base TMLE.
- Strata: UNCLEAR whether stratified designs multiply by S in base TMLE; `_stratified_column`
  (reduced.py) is in the reduced-regression path only. Treat strata as multiplying reduced
  regressions (see DRTMLE section), not base nuisances, unless proven otherwise.
- Known `treatment_probabilities`: treatment fit skipped (T_treat=0).
- Missing outcome with a reduced-regression route:
  `fit_missing_outcome_reduced` (reduced.py 321) and `_solve_missing_outcome_reduction`
  (targeting.py ~2400-2520) add reduced regressions; per-round counts UNCLEAR.
- `fold_evaluation`: UNCLEAR (not traced); likely changes which fold predictions are used, not
  the count.
- Composite (missing treatment/outcome) route needs cross_fit=False except adaptive_iptw
  (composite.py `missing_data_route` 96, `missing_treatment_refusal` 480-600), so F=1 there.
- Data-dependent multipliers: ConstantFit skips (1169-1190); failed SL candidates (internal);
  dropped bootstrap replicates. Nominal upper bound exists from declared settings (F, R, B, K,
  roles).

## 3. CDE

Nuisances shared across levels in base TMLE (one `fit_nuisances` including the intermediate
role), so fits = base formula + F for the intermediate model. Bootstrap runs per level, so the
bootstrap multiplier is (#levels) * B * ... UNCLEAR on exact per-level repetition; treat the
upper bound as (1 + levels*B) * R * fits_pass.

## 4. MTP / continuous dose / policy functionals

Files: interventions/policy.py `evaluate_by_classifier` 4303, `_evaluate_vector` ~4450,
`evaluate_vector_density` 4532; learners/density.py `fit_conditional_density` 940-1100;
learners/density_ratio.py `classifier_ratio` 51-175; interventions/joint_density.py ~1380-1600.

- Density route (conditional density of the dose given covariates): ONE pooled discrete-time
  hazard fit per fold (density.py ~1021-1034), NOT one per bin (`_long_expansion` 642 stacks bins
  as rows; `default_density_bins` 98 sets bin count which affects rows not fits).
  Fits = F * 1 (+ outcome F * T_out, + missingness).
- `ratio="classifier"`: one classifier fit per policy branch per fold (`classifier_ratio` one fit
  per call per fold). Fits = F * (#policy branches).
- Vector density / joint density (cell classifier, per-dose density, atom classifier,
  joint_density.py ~1380-1600): exact per-dose count UNCLEAR; nominal = F * (1 cell classifier
  + 1 density + 1 atom classifier) per dose component, to be confirmed.
- Tuned policies: tuner fits at `_tuned_policies.py` 555 and 704, `resolve_point_policies` 627;
  `fit_tuner` (tuning.py 425) fits the boundary learner at 470/478. Tuner cost is outside
  `fit_nuisances` and is additive.

## 5. IPSI point

IPSIMethod (methods.py 2686) is a policy-style functional on the TMLE engine. Same nuisance roles
as point TMLE with treatment as a Bernoulli propensity; no extra learner fits beyond the
treatment model unless the shift needs a classifier ratio. UNCLEAR whether a separate
estimator class is used; verify before relying.

## 6. Learned rule

interventions/learned.py `LearnedRule` 406, `learned_rule_treat` 876, `_data_refusal` 2356,
`refuse_learned_rule_composition` 2816; interventions/_rule_learners.py `fit_fold_rule` 320,
`ep_fold_curve` 456, `_size_step_nuisance` 607, `rule_learner_treat` 627 with INNER_FOLDS=5.
The rule is learned per outer fold, with 5 inner folds for size selection:
base nuisances + rule learning F * (inner passes). Exact count per rule learner UNCLEAR; the
nominal bound is F * INNER_FOLDS * (fits per `_size_step_nuisance`). TMLE `_inner_rule_nuisances`
(tmle.py 4735) refits nuisances inside each outer fold.

## 7. Dose response and effect curves

- `DoseResponseTMLE` (dose_response.py 486, `_fit_prepared` 633-735) is NOT reachable from
  `estimate`.
- `_estimate_effect_curve` (study.py 6483) -> conditional/projection effect curves.
  `effect_modification` refuses repeats>1 and n_bootstrap (tmle.py ~4176-4182). Fits are the base
  nuisance formula with R=1, B=0. msm-axis specifics: UNCLEAR.

## 8. CollaborativeTMLEMethod (CTMLE)

estimators/ctmle.py: `_nuisances` 2726, `_nested_partition` ~3000, `_derivative_nuisances`
~3050-3170, `_outcome_adaptive_nuisances` ~3190, `_cross_fit_outcome_adaptive` ~3380-3575,
`_Selector` 3863 (`_fit_propensity_with` 3944, `build_path` 4177, `indexed_propensities` 4218,
`_lasso_propensities` 4314, `_forward_path` 4424, `_ordering` 4512, `cross_validate` 4573,
`_cross_validate_patient` 4641, `_nested_folds` 4720, `_selection_base` 4733),
`_per_arm_factor_specs` 4985, `_fit_per_arm_factors` 5045.

Structure: outcome model fit as in base TMLE; propensity chosen along a candidate path of size
C (data-dependent for greedy/patient strategies; bounded above by the declared candidate set /
covariate count), with selection folds V_s and nested n_inner+1 fits per candidate. Formula
(nominal): fits ~ F * (T_out + T_miss + V_s * (n_inner+1) * C_path) ; "oat" (per-arm) multiplies
the propensity part by per-arm factor count K. Worst-case path length: bounded by the number of
candidate propensity specifications declared or covariates available; exact bound per strategy
UNCLEAR. Lasso-path strategies use the in-house solver (no learner refits). Data dependence:
early stopping/patience cuts the path, so the realized count <= nominal.

## 9. DRTMLEMethod

estimators/drtmle.py `_nuisances` 910, `_fit_reduced` 1219, `_foldwise` 722;
estimators/_nuisance.py `fit_inner_designs` 2903 (leave-two-out designs F(F-1)/2),
estimators/reduced.py `fit_reduced` 442, targeting.py `solve_with_reduction` ~1690-2330
(`DEFAULT_MAX_OUTER=50` ~195).

Formula (nominal): base nuisances + inner designs F(F-1)/2 * (base roles) + reduced regressions
K * families * F * S per round. The alternation refits reduced regressions each round, up to 50
rounds (data-dependent): nominal upper bound = 50 * K * families * F * S. The exact composite
route per-round refit count is UNCLEAR. cross_fit=False -> F=1 (and composite requires
cross_fit=False).

## 10. AdaptiveIPTWMethod

estimators/iptw.py `ConstantDesignGuard` 433-490, refusals R10/R16 ~225-245, `_nuisances` 1209,
`_specs` 1261, `_solve_key` 1364, `_retarget_detailed` 1492; `fit_fold_mechanisms` (_nuisance.py
3072).

Formula: base roles + fold mechanisms cost F^2 (each outer fold's mechanism is cross-fit across
the others), + per-key reduced regression refits up to max_iter per key (data-dependent,
nominal bound max_iter * keys * ...). Exact keys count UNCLEAR. Guard may raise on constant
design (a refusal, not a skip).

## 11. EPMethod / EPEstimator

estimators/ep.py `EPEstimator` 1014 (`_nuisances` 1149, `_curve_at` 1154, `_cross_validate` 1175,
`fit` 1217), `final_stage` 352, `cross_validated_risks` 444, INNER_FOLDS=5 (87).
Formula: outer pass fits = F * (roles) ; in "cv" selection mode, plus F inner 5-fold passes
shared across candidate sizes: + F * 5 * (roles). Non-cv mode: outer pass only. Nominal exact
within-size cost: UNCLEAR for non-nuisance steps (the size sweep reuses nuisances).

## 12. AdaptiveTMLEMethod / ATMLE

estimators/atmle.py `_nuisances_on` 1576-1655, `fit_adaptive_tmle` 1727-1957,
`stratified_partition` 1959, `_select` 2011; atmle_result.py `_outer_folds` 782,
`fit_trial_effect` 816. `estimator_kwargs` methods.py 2220 (`inner_folds` = learner_folds).
Formula: 5 top-level fits per `_nuisances_on` call; cv form makes F(F+1)/2 calls (F outer folds
+ F(F-1)/2 leave-two-out pairs): fits = 5 * F(F+1)/2 * R. Lambdas come from the in-house lasso
(no learner refits). Route through `_estimate_trial` (study.py 6550).

## 13. GComputationMethod, IPWMethod

`_BaselineMethod` 2382, GComputationMethod 2458, IPWMethod 2510. No point route:
`available_methods` offers them only for non-point functionals (resolved), so no point fit count.
IPSIMethod: see section 5.

## 14. variable_importance

variable_importance.py 282-470: one `estimator.fit` per candidate variable, so
total = (#candidates) * (that estimator's fits per pass).

## 15. Skips and data-dependent variability

- ConstantFit when training column constant (_nuisance.py 1169-1190): fit skipped.
- Known treatment mechanism / natural-course regime: treatment fit skipped.
- Failed SL candidates drop out (internal; top-level count unchanged).
- Dropped bootstrap replicates (`_run_draws`).
- Targeting loops (max_iter=20; DRTMLE up to 50 rounds): count only for routes with reduction.
- Seeds: partitions depend on seed but F does not, except via min(n_folds, n, n_clusters).

## 16. UNCLEAR items (not resolved)

1. DRTMLE composite-route per-round refit count.
2. msm-axis effect curve specifics.
3. Exact per-dose vector-density count (joint_density.py).
4. Internal sklearn fit counts of default lasso candidates.
5. Exact patience early-stop count in CTMLE.
6. Whether `screen_treatment` costs per fold or once; strata multiplier in base TMLE;
   `fold_evaluation`.
7. Exact learned-rule per-rule-learner counts and IPSI estimator class.
Every line number above is an approximate anchor; confirm before quoting.
