# X310 fold axis: report

Branch `claude/x310-fold-axis` in `/home/user/wt-axis`. Commits 55869e40, 0afa7dcb and the later ones in `git log origin/main..`.

## Key options
| fit | option | reading |
|---|---|---|
| single split, pooled targeting (point stacked, longitudinal, blip, single-split structural) | `single_split_folds` | at least |
| `cv_evaluation=True` or `targeting_scheme="fold"` | `evaluation_folds` | exact |
| repeated, median | `outer_folds`, `repeats` | exact; at least and odd |
| repeated, mean (learned-rule value) | `outer_folds`, `mean_repeats` | exact; at least, no parity |
| in sample | none | |

The count is the realized one. Table: `src/cleverly/_support_folds.py`, keyed by row id, raises on a missing or extra id.

## Values
- **10** (99): T02.binary T02.continuous T03.binary T03.continuous T10.fold_evaluated T14 T16.natural_course T24 T37.fold_targeted T37.weighted T37.clustered T37.few_cluster T38.split_mean T39.blip T39.weighted_classification T42.rows T42.weighted T42.clustered T42.clustered_equal_sizes T44.fold_evaluated T44.stacked T58.combined.fold_evaluated T58.combined.stacked T58.stochastic.fold_evaluated T58.stochastic.stacked T58.natural_course.fold_evaluated T58.natural_course.stacked T46 T47 T48 T57.weighted T57.strata T57.known_regimes T57.intermediate T51 T51.optimal T26.binary T26.continuous T26.three_arm T26.three_arm_continuous D01 D03 D11 D13 AI.known_arms.targeted AI.known_arms.one_step AI.known_regimes.targeted AI.known_regimes.one_step AI.known_weighted AI.known_clustered AI.known_stratified AI.points.cross_fit AI.points_missing_outcome.cross_fit AI.points_composite_three_arm.cross_fit AI.points_weighted AI.points_clustered AI.points_stratified AI.points_regime AI.points_regime_missing.cross_fit AI.points_regime_missing_treatment.cross_fit AI.points_missing_treatment.cross_fit AI.known_arms.targeted.repeated AI.known_arms.one_step.repeated AI.known_regimes.targeted.repeated AI.known_regimes.one_step.repeated AI.points.cross_fit.repeated T49 T49.known T49.arms3 T49.clustered T49.missing T50 T50.missing T49.strata T49.repeats T50.strata T50.repeats T49.pooled T50.pooled T54.stacked RZ01 RZ02 RZ03 G42.three_nodes G42.categorical G42.dose G42.weighted G42.clustered G47 G47.three_node G51.estimated G51.declared G66.end_of_study.two_nodes G66.end_of_study.categorical G66.end_of_study.three_nodes G66.pre_node_censoring.three_nodes G66.survival RZ04 RZ05
- **5** (114): T05.binary T05.continuous T10.unweighted T10.cluster_average T11.stacked T11.fold_evaluated T-point-mtp-tuning.fitted T40.binary T40.continuous T40.binary_weighted T40.continuous_weighted T41.binary T41.continuous T41.binary_weighted T41.continuous_weighted T32 D02 D04 D05 D12 C03.stacked C05.binary_stacked C05.three_arm_stacked C05.weighted_stacked C05.repeated C06.missing_outcome_stacked C06.strata_missing_stacked C06.weighted_strata_missing_stacked C10.stacked C10.clustered C11.stacked C11.repeated C11.weighted_stacked C11.stacked_k_arms C11.stacked_k_arms_weighted T35.cross_fitted T35.known T35.strata AI.points_three_arm T49.weighted T49.intermediate T50.intermediate T53.stacked.binary T53.stacked.bounded T56 T55.stacked T59.linearized_stacked_jk1 G02 G04 G05.cross_fitted G07 G08.cross_fitted G10.continuous_cross_fitted G12 G12.nodes4 G13.cross_fitted G17.survival G17.three_arm G32.survival G32.survival_per_horizon G32.competing G20 G37.cross_fitted G23.cross_fitted G24.survival.cross_fitted G24.competing G24.mtp.cross_fitted G24.policy.cross_fitted G24.msm G25 G26.clusters_200 G26.clusters_20 G33.cross_fitted G33.known G33.two_nodes G34.cross_fitted G34.survival.cross_fitted G34.competing G34.msm G34.weighted G34.clustered G38.cross_fitted G42.two_nodes G42.covariate_feature G39.ltmle.tau3_cross_fitted G39.sdr.tau3_cross_fitted G39.ltmle.tau3_cross_fitted_censored G39.sdr.tau3_cross_fitted_censored G41.ltmle_cross_fitted G41.ltmle_cross_fitted_classifier G41.ltmle_cross_fitted_atoms G41.ltmle_cross_fitted_fitted G41.ltmle_cross_fitted_stopping G41.ltmle_repeated_classifier G44.law_d.tmle G44.law_d.sdr G44.law_s G44.law_c G44.law_m G44.law_i G43.cross_fitted G43.complete G46.tmle.categorical_k5_crossfit G46.sdr.sdr_categorical_k5_crossfit G61.cross_fitted G64 G63.held.cross_fitted G63.multinode.cross_fitted G56.ltmle.cross_fitted G56.sdr.cross_fitted G65.iterative.cross_fitted G65.one_step.cross_fitted G66.pre_node_censoring.two_nodes G68
- **3**: T-point-shift-learned-density
- **2** (10): T04 T59.linearized_stacked_brr T59.linearized_stacked_fay T59.linearized_stacked_jkn T59.linearized_stacked_bootstrap G42.repeated G42.repeated_covariate_feature G48.cross_fitted G49.cross_fitted G50.cross_fitted
- Repeats: 3, except 5 for T38.split_mean and every AI repeated row, 11 for G42.repeated*.

## Mixed rows: claim trace
- **T03.binary = 10 (exact), against the plan.** The plan reads it as a two-fold row. Every fit of `fold-targeted-cvtmle` targets by fold at two folds and is held by T04, so no T03.binary cell ran two. The row no longer cites that study and its two-fold support case is gone.
- D11 = 10: all cited regimes ran 10; only the uncited `ate__k5` ran 5. D12 = 5, D13 = 10.
- G33.cross_fitted = 5: its two-fold primary scenario licenses no claim.
- G42.two_nodes, G42.covariate_feature = 5: the k5 cells of the repeated study all pass and carry every claim. The other single-split G42 rows ran 10 only.
- C03.stacked, C05.* = 5: the cross-fitted property cells ran 5.
- AI.points_three_arm = 5 (law M). The other AI rows are 10.
- G66.pre_node_censoring.two_nodes = 5: the learned-nuisance scene. The other G66 rows are 10.
- T59 = realized count per design, capped by the PSUs of the smallest stratum: 2 for BRR, Fay, JKn, bootstrap; 5 for JK1.
- T10.fold_evaluated = 10 (`COVARIATE_FOLDS`).
- Projection rows T49/T50 = 10, against `fold-counts.md`, which says 5: the studies pass `folds=None`, the default 10. Only T49.weighted and T49/T50.intermediate ran 5.

## Enumerations the plan asks for
- **Rows narrowed to an exact count** (`evaluation_folds`): 33 rows. At 10: T03.*, T10.fold_evaluated, T24, T37.*, T39.*, T44.fold_evaluated, T46-T48, T51*, T57.*, T58.*.fold_evaluated. At 5: T11.fold_evaluated, T40.*, T41.*. At 2: T04.
- **Bootstrap kinds**: no cross-fitted row licenses one. Every bootstrap row is in sample (T01.binary, T31, T49/T50.in_sample, G01, G11.nodes4, G46.*). The plan's example (G02 bootstrap at 5) does not hold.
- **Band kinds on a fold row**, which must keep their count if line 6 of the gated study extends the pointwise claim: at 10 T02.binary, T14, T26.*, AI.known_arms.targeted, T49, T49.clustered, T50, T49.repeats (repeated); at 5 C11.stacked_k_arms, G05, G08, G17.survival, G20, G23, G32.survival, G33.cross_fitted, G34.survival, and G44.* (repeated).
- **Mean-combined repeated rows**: T38.split_mean only.

## Decisions
1. The single-split structural (SNMM) key carries the axis too.
2. T03.binary = 10 (above).
3. `TMLE._realized_n_folds` computes the count before the draw, so planned fits and fits agree; tests check it against the drawn folds under cluster, PSU, two-phase and row caps.
4. A frozen refit keys the count of its frozen folds.
5. Split options are not compared when the splitting itself differs. On a tie, the row that differs only in its split options is the nearest, whatever the other row differs in. (Corrected: at b52d6e02 this failed when the other row also differed on `options`, so 28 rows one fold short named another row. Fixed in the remediation, M3.)
6. Mediation (at least 10) and dose-response (at least 5) labels come from their own support functions, which now take `n_folds` in place of `cross_fitted`.
7. The C-TMLE per-arm preflight condition (exactly five folds, repeats 1 or 3) stays: the stacked variance solves equations inside each held-out fold, which the training-size argument does not reach.

## Consequences to review
- **T02 ran 10 folds only.** A five-fold stacked `TMLE` of a plain ATE now reads experimental. This is the largest user-visible change.
- **No cross-fitted `rank_exposures` run can read supported now.** Its family-wise error study ran five folds, `exposure_ranking_support` wants exactly five, and it also wants every row's estimate supported, which needs T02 at ten. The study's own configuration therefore reads experimental although its claim passed. Code left alone and documented. Ways out: measure the ranking at 10 folds, or T02 at 5.
- `effect_curves.score_assessment_support` read only `cross_fitted`. The remediation (M1) gave it and its two siblings a fold floor.
- `docs/user-guide/longitudinal.md` said the 12-clinic example reads `supported`. It read experimental on main too (G07 needs 20 clusters). Corrected.

## Edits to shared tests and helpers
Reason unless stated: the test asserts a supported label or a row id, and its fit used fewer folds than the row's study for speed. It now uses the row's count.
- `tests/studies/support_cases.py`: T03.binary fold-targeted two-fold case removed (no cell); T14, T16.natural_course, D01, D11, D03 cases corrected from 5 to the 10 their studies ran.
- Signature changes only: test_support_key, test_hazard_time_varying, test_known_node_support_keys, three test_hazard_*_study_design, test_mediation_refusals, test_incremental_tilt_range_support, test_truncation_label.
- test_structural_support: two key assertions gain `single_split_folds: 5`.
- `_capability_sweep_support.py`: three mediation fits 2 -> 10; `fit_iptw_regime_missing_crossfit` takes `n_folds`. `_tuned_sweep_kinds.py`: the fitted-policy fit 2 -> 5.
- To 10: test_adaptive_iptw_repeats, test_adaptive_iptw_support, test_few_cluster_reference, test_in_sample_donsker_gate, test_learned_rule_{arms, compositions, contrast, contrast_study, ep, intermediate, learners, natural_course, optimal, refusals, split_mean, stacked}, test_longitudinal_learned_regimen(_k), test_mediation_{incremental, result}, test_outcome_tail_grid, test_projection_compositions, test_riesz_{direct, longitudinal}. Repeats also went to 5 in arms and split_mean.
- To 5: test_cde_projection, test_dose_response, test_fold_evaluated_strata_refusals, test_plotting_diagnostics, test_score_label, test_support_label, test_truncation_label (blip).
- New expectation: test_oat_per_arm_crossfit_support, repeats=2 now matches no row (even count); label unchanged.
- test_support_rows: new witness that some study case realizes each row's count, plus four controls.
- `tests/docs_map.py`: the new module joins the support-label area.

## Tutorials
Re-executed: point-treatment-tmle, cross-fitting, survey-nonresponse, ranking-exposures, model-based-over-time, randomized-pilot, treatment-rules.
- Kept at five folds, reading experimental, with the reason in the text: the first five. The 400-draw checks of model-based-over-time ran at five folds, so changing its fit would have broken them.
- randomized-pilot's comparison went to 10 folds (T32, AI at 10), and its range is now 0.144 to 0.152. treatment-rules' mean over splits went from 3 to 5; its group values read experimental, because T41 ran five folds and the page ten.

## Docs
No waiver needed: `tests.docs_impact` passes. New section "The fold count in the support label" in `technical-reference/cv-tmle.md`; the user guide (`reading-output.md`) says the count reaches the label.

## Whole-key tests
Tests that pin a whole key or a declared row now read the fold option: test_joint_stack, test_joint_seam, test_riesz_support, test_structural_nested_mean_design, test_structural_nested_mean_repeated_design, test_learned_rule_optimal_compositions_design, test_point_shift_learned_density_design, test_learned_regimen_ltmle_design. Study declarations are unchanged; the tests stamp them with `with_measured_splits` or check the count apart. The repeated fixture in `summary_fixtures/point_tmle.py` went from 3 to 5 folds.

## Validation
- ruff format and check, mypy (368 files), `tests.docs_impact` and `tests.prose` clean. `sphinx-build -W` clean at 0afa7dcb; no doc changed after it.
- `test_support*.py`, structural support, docs_map and test tiers pass on the final tree.
- About 250 other test files that read labels, summaries, rows or keys were run, some only through a `-k` filter on support, row, key and label names. Every failure they showed was fixed and rerun, except one: `test_plotting_x106.py::test_a_refusal_dropped_from_the_check_is_caught`, which also fails on the base commit 4b1b2f40.
- Notebooks: fast tier 322 of 323, the one failure fixed and rerun; slow tier 21 of 24, the three failures were changed notebooks, and all 7 changed notebooks then passed.
- Doctests of the changed modules pass. Links, API, prose, settings, examples, docs_impact tests: no failure.
- Hand mutations, on a copy of the tree so running jobs could not import them; the original's hash did not move. (a) equality in place of at-least and (b) fold options dropped from the point key: tests fail. (c) dropped from the blip key: passed at first, so a blip test was added, and it now fails.

## Not run
- The full and fast suites, as told. The rest of the cross-fitted test files that name no label, row or key were not run.
- `test_method_evidence.py`: about 3,600 of 16,414 tests, no failure, then stopped for time; its `variable-importance` tests all pass (the only evidence page edited).

## Remediation

Review: `fold-axis-review.md`. No finding was refuted.

| finding | what was done | commit |
|---|---|---|
| M1 | The score assessment, targeting curve and EP labels take the ATE or nuisance fit's realized `n_folds`. Floors beside their tables: `SCORE_MEASURED_FOLDS` 10, `TARGETING_MEASURED_FOLDS` 10, `EP_MEASURED_FOLDS` 5. The reason gives both numbers. The in-sample score composition is unchanged. Tests fit one fold short and at the floor, and check each constant against its studies' settings | 5983402b |
| M2 | False fold and repeat clauses removed from the 8 limits, the roadmap, `cv-tmle.md`, the 11 evidence pages and the two study comments. Also found and fixed: `longitudinal-tmle.md` (G43), `point-treatment-tmle.md` (T35), `projection-compositions.md`, `targeting-curves.md`, and the README of `learned_regimen_ltmle` and `learned_rule_contrast`. A test reads every stamped row's limits | 38271f45, e5660149 |
| M3 | The tie goes to the row that differs only in its splits, unless the current nearest already does. Tested with the T53 input, and for all cross-fitted rows, in both table orders | e5660149 |
| M4 | Fits one fold short: dose-response at 4 and 5, mediation at 9 (its existing test covers 10) | 5983402b |
| m1 | The point key counts distinct partitions among the frozen splits (`row_partition`, moved from `structural.py` to `learners/crossfit.py`). Mixed fold counts key a tuple, which no row equals | e5660149 |
| m2 | The blip test reads G66.end_of_study.two_nodes (10) and G66.pre_node_censoring.two_nodes (5) | e5660149 |
| m3 | The limit reads "Measured with one split of at least N folds" | e5660149 |
| m4 | Not done: it asks for edits to the plan and `fold-counts.md`, outside this task | |
| n1, n2 | Rewrapped | 77636a04 |
| n3 | Decision 5 above corrected | |

- **Repeats.** The three M1 functions need no repeat count: each public entry refuses `repeats` above 1 before any learner.
- **Other label functions.** The two continuous-time survival labels require the default `n_folds=10`, `rank_exposures` requires exactly 5, and adaptive TMLE is always experimental. None ignores the fold count.
- **Known limit of m1.** Copies beside at least two other splits, such as (a, a, a, b, c), count as three splits, although the median is then split a's. Only a hand-built `frozen_folds` reaches it.
- **Tutorials.** No notebook changed: every EP, score and targeting call in them uses the default 10 folds.

Further shared-test edits:
- Signature (`cross_fitted` to `n_folds`, or `n_folds` added): test_score_assessment_tmle, test_targeting_curves, test_truncation_label, test_ep_contract.
- Two folds to the studies' five: four fits of test_ep_contract that read a label (the study-layer label, the continuous curve, the narrow bound, the constant schedule).
- `_fit` of test_dose_response and `_trial_effect`, `_in_scope_curve` of the score and curve tests accept `n_folds`.
- Text only: test_oat_per_arm_crossfit_support, test_learned_rule_arms, test_learned_rule_split_mean, test_longitudinal_learned_regimen, test_projection_compositions.
- No threshold or assertion was weakened.
- The targeting fold-floor check sits in test_targeting_curves_design, which already imports the study and has a CI tier (0b95e1bd).

Remediation validation: ruff, mypy, docs_impact, prose and `sphinx-build -W` clean. test_support_fold_axis 1002 passed; the six label test files, two batches of 39 and 27 modules, and six doctest modules pass, after a fix and rerun of the failures they showed (a two-fold EP fit, the CI tier of test_targeting_curves). A filtered test_method_evidence: 1585 passed, 379 skipped. test_documentation_runtime -k conditional: 10 passed. Not run: the full and fast suites, the slow notebook tier, the earlier hand mutations.
