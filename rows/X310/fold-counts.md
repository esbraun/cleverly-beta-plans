# X310 fold counts of the existing support rows (cleverly-tmle fbfcb136)

**Corrected 2026-12-22** (`fold-axis-report.md`, `fold-axis-review.md`). T49 and T50 rows ran 10 folds, the
default, except T49.weighted, T49.intermediate and T50.intermediate at 5: this table took the Super
Learner's inner folds. T03.binary ran 10 only; its two-fold fits target by fold and belong to T04.
The shipped values are in `src/cleverly/_support_folds.py`.

Read-only trace from source; no test or study was run. Row lines are `src/cleverly/_support_rows.py`; declarations are under `tests/studies/`.
"Folds" = outer folds fitted with one split by the study behind the row. `R=` marks repeats. A row is in scope if `key.splitting != ("in_sample",)`:
**224 rows (136 point, 88 longitudinal)**, including AdaptiveIPTW, RieszTMLE, SNMM and BlipProjection. Only `G42.repeated*` carry a fold axis (`outer_folds=2`, `repeats=11`, `_support_rows.py:6880`).

## 1. Support rows

| rows (line) | estimator | study | folds | R | declaration |
|---|---|---|---|---|---|
| **Below 5 folds** | | | | | |
| T04 (403) | TMLE fold-targeted | fold-targeted-cvtmle | **2** | - | fold_targeted_cvtmle.py:40 |
| T03.binary (9152) | TMLE fold-evaluated | fold-evaluated-cvtmle + fold-targeted-cvtmle | 10 and **2** | - | fold_evaluated_cvtmle.py:95; fold_targeted_cvtmle.py:40 |
| T-point-shift-learned-density (727) | TMLE shift | point-shift-learned-density | **3** | - | _point_shift_learned_density_law.py:113,173 |
| T59.linearized_stacked_{brr,fay,jkn} (4716) | TMLE replicate | replicate-weight-tmle | **2** (B15/31/63); jkn also **3** (S3) | - | replicate_weight_tmle.py:347 (n_folds=5), :412 realized V=min(5, PSUs per stratum) |
| T59.linearized_stacked_bootstrap (4716) | TMLE replicate | same | **2** (B31/63), **3** (S3), 5 (U) | - | same |
| T59.linearized_stacked_jk1 (4716) | TMLE replicate | same | 5 (U) | - | same |
| G48.cross_fitted (7693) | LTMLE eliminated events | eliminated-competing-events | **2** | - | eliminated_competing_events.py:110 |
| G49.cross_fitted (7775) | LTMLE separable | separable-effects | **2** | - | separable_effects.py:93 |
| G50.cross_fitted (7844) | SurvivalCTMLE (points only) | survival-ctmle | **2** (one cell, OR 10) | - | survival_ctmle.py:157 |
| G42.repeated, .repeated_covariate_feature (6937, 6943) | SNMM | structural-nested-mean-repeated | **2** (key holds it) | 11 | structural_nested_mean_repeated.py:116-117 |
| G33.cross_fitted, .known, .two_nodes (6016-6041) | IPSI | longitudinal-incremental | cited cells 5; study primary also fits **2** | - | canonical_longitudinal_incremental.py:111; longitudinal_incremental_properties.py:134 |
| **Point TMLE at 5 or 10** | | | | | |
| T02.binary, .continuous (9150-1) | TMLE stacked | canonical-cvtmle (+default-simultaneous-bands) | 10 | - | canonical_cvtmle.py:47; default_bands.py:308 |
| T03.continuous (9153) | TMLE fold-evaluated | fold-evaluated-cvtmle | 10 | - | fold_evaluated_cvtmle.py:95 |
| T05.binary, .continuous (9155-6) | TMLE | repeated-crossfit-tmle | 5 | 3 | repeated_crossfit.py:36-37 |
| T10.unweighted, .cluster_average (2064, 3350); D04 (2141) | TMLE / DRTMLE | clustered-tmle, clustered-unequal-cvtmle | 5 | - | canonical_clustered_tmle.py:34; clustered_unequal_cvtmle.py:83 |
| T10.fold_evaluated (2918) | TMLE | clustered-unequal-cvtmle | cited cell 10 (study primary 5) | - | clustered_unequal_properties.py:81,225; clustered_unequal_cvtmle.py:83 |
| T11.stacked, .fold_evaluated (3261, 3354); D05 (2151) | TMLE / DRTMLE | clustered-few-cluster-tmle | 5 | - | clustered_few_cluster_tmle.py:124 |
| T14 (568); T16.natural_course (665) | TMLE | canonical-stratified-tmle (+band-t-reference); canonical-stratified-incremental-msm | 10 | - | tmle.py:1815 default (stratified_tmle_properties.py:16); stratified_incremental_msm_properties.py:211 |
| T-point-mtp-tuning.fitted (811) | TMLE tuned MTP | point-mtp-tuning | 5 | - | canonical_point_mtp_tuning.py:290 |
| T24 (842); T37.* (861-906); T39.* (990); T42.* (1265); T44.* (1412); T46-48 (1518-1628); T51* (1831-76); T57.* (1774); T58.* (1497) | TMLE learned rule | learned-rule-{cvtmle, compositions, learners, stacked, contrast, optimal-value, intermediate, ep, ep-declared, optimal-compositions, contrast-comparators} | 10 | - | _learned_rule_law.py:66 (base.N_FOLDS); e.g. learned_rule_cvtmle.py:97 |
| T38.split_mean (950) | TMLE learned rule | learned-rule-split-mean | 10 | 5 | learned_rule_split_mean.py:105-106 |
| T40.* (1079); T41.* (1163) | TMLE with strata | fold-evaluated-strata; learned-rule-strata | 5 | - | _fold_evaluated_strata_law.py:72; learned_rule_strata.py:195 |
| T26.* (2066-7, 9365-7) | TMLE MAR | stacked-mar-arm-indexed-cvtmle, stacked-mar-natural-course-cvtmle, mar-attributable-tmle | 10 | - | canonical_mar_arm_indexed_cvtmle.py:41; canonical_mar_natural_course_cvtmle.py:191; canonical_mar_attributable.py:63 |
| T32 (2026) | TMLE known g | known-treatment-mechanism | 5 | - | canonical_known_mechanism.py:298 |
| T35.* (3540-62) | TMLE/IPSI point tilt | categorical-incremental | 5 | - | categorical_incremental_common.py:41,149 |
| T49*, T50* except .repeats (4052-3, 3367) | TMLE projection | conditional-projection, projection-evidence, projection-compositions | 5 | - | conditional_projection.py:685; projection_evidence.py:93 |
| T49.repeats, T50.repeats (4378, 4053) | TMLE projection | projection-compositions, projection-evidence | 5 | 3 | projection_compositions.py:452; projection_evidence.py:298 |
| T53.stacked.* (4521); T55.stacked (4782); T56 (4621) | TMLE | option-outcome-by-arm; known-score-att; known-mechanism-sample-weights | 5 | - | _option_by_arm_law.py:73; known_score_att_law.py:67; known_sample_weights_law.py:107 |
| T54.stacked (4598) | TMLE | option-treatment-adjustment | 10 (shipped default) | - | _option_adjustment_laws.py:282 |
| **DRTMLE / C-TMLE / AIPTW / Riesz point** | | | | | |
| D01, D03 (2087, 2122) | DRTMLE | canonical-drtmle; canonical-stratified-drtmle | 10 | - | canonical_drtmle.py:48; canonical_stratified_drtmle.py:55 |
| D02 (2104) | DRTMLE | canonical-multi-arm-drtmle | 5 | - | canonical_multi_arm_drtmle.py:38 |
| D11, D13 (2274, 2307) | DRTMLE foldwise | drtmle-foldwise, -n1500, -one-wrong, stratified- | 10 (foldwise k5 arm 5) | - | drtmle_foldwise.py:148; drtmle_foldwise_properties.py:665; drtmle_one_wrong.py:673 (default) |
| D12 (2285) | DRTMLE foldwise | multi-arm-drtmle-foldwise, drtmle-foldwise | 5 in cited cells (study also 10) | - | canonical_multi_arm_drtmle.py:38; multi_arm_drtmle_properties.py:226 |
| C03.stacked, C05.*stacked (2414-71) | CTMLE OAT | canonical-ctmle-oat; ctmle-oat-per-arm | 5 (property cells; primaries in sample) | - | ctmle_oat_properties.py:191; ctmle_oat_per_arm_properties.py:371,424 |
| C05.repeated (2481) | CTMLE OAT | ctmle-oat-per-arm | 5 | 3 | ctmle_oat_per_arm_properties.py:14,424 |
| C06.*stacked (2508-29) | CTMLE OAT | ctmle-oat-per-arm-strata-missing | 5 | - | canonical_ctmle_oat_per_arm_strata_missing.py:410 |
| C10.stacked, .clustered (2573, 2597) | CTMLE derivative | ctmle-derivative | 5 | - | canonical_ctmle_derivative.py:286 |
| C11.stacked, .weighted_stacked, .stacked_k_arms* (2659-2826) | CTMLE parametric | ctmle-oat-per-arm-parametric-{crossfit,extensions} | 5 | - | ..._crossfit.py:120; ..._extensions.py:134 |
| C11.repeated (2685) | CTMLE parametric | ...-parametric-crossfit | 5 | 3 | ..._crossfit.py:120-121 |
| AI.* except rows below (3690-3904) | AdaptiveIPTW | adaptive-iptw, adaptive-iptw-regime-missing-crossfit | 10 | - | canonical_adaptive_iptw.py:82; regime_missing_crossfit.py:363 |
| AI.points_three_arm (3780) | AdaptiveIPTW | adaptive-iptw | 5 (law M cells) | - | canonical_adaptive_iptw.py:83,459,892 |
| AI.*.repeated (3923-51) | AdaptiveIPTW | adaptive-iptw-repeats | 10 | 5 | adaptive_iptw_repeats.py:99,499 |
| RZ01-03 (4961-96) | RieszTMLE | riesz-point, riesz-direct, riesz-weak-overlap | 10 | - | riesz_point.py:251; riesz_direct.py:239; riesz_weak_overlap.py:169 |
| **Longitudinal / survival at 5 or 10** | | | | | |
| G02 (5362); G12 (5519); G13.cross_fitted (5543) | LTMLE | canonical-ltmle-{,survival-,competing-}crossfit (+full-refit-bootstrap) | 5 | - | canonical_ltmle_crossfit.py:209; ..survival..:229; ..competing..:88 |
| G12.nodes4 (5527) | LTMLE | full-refit-bootstrap-and-derived-contrasts | 5 | - | canonical_full_refit_bootstrap.py:79-80 |
| G04 (2974); G05.cross_fitted (3369); G07 (3267) | LTMLE | weighted-, clustered-, few-cluster-cross-fitted-ltmle | 5 | - | canonical_weighted_ltmle_crossfit.py:102; clustered_crossfit_ltmle.py:92; few_cluster_crossfit_ltmle.py:166 |
| G08.cross_fitted (3105) | LTMLE categorical | canonical-categorical-ltmle-crossfit, stochastic-categorical-ltmle, band-t-reference | 5 | - | categorical_longitudinal_common.py:26 |
| G10.continuous_cross_fitted (5458) | LTMLE MTP | longitudinal-mtp | 5 | - | canonical_longitudinal_mtp.py:174 |
| G17.survival, .three_arm (2995, 5629); G32.* (5782-805) | LTMLE survival | point-treatment-survival-crossfit; point-survival-curve-crossfit | 5 | - | canonical_point_survival_crossfit.py:49; ..curve..:52 |
| G20 (5825) | LTMLE MSM | cross-fitted-longitudinal-msm | 5 | - | canonical_crossfit_longitudinal_msm.py:74 |
| G23.cross_fitted (3107); G24.* cross-fitted, G25, G26.* (3375, 5908-80) | SDR | longitudinal-sdr (+band-t-reference) | 5 | - | canonical_longitudinal_sdr.py:165,212; longitudinal_sdr_properties.py:417 |
| G34.* (3025, 3377, 6052-84) | IPSI dropout | longitudinal-incremental-dropout | 5 | - | canonical_longitudinal_incremental_dropout.py:94-96 |
| G37.cross_fitted (5889); G38.cross_fitted (6123) | IPSI / SDR | longitudinal-repeated-ipsi; -sdr | 5 | - ("repeated" = repeated treatment) | canonical_ipsi_repeated.py:93; canonical_sdr_repeated.py:182 |
| G39.*tau3_cross_fitted[_censored] (6425, 6442) | LTMLE, SDR MTP | mtp-pricing, -censored | 5 | - | mtp_pricing_properties.py:124; mtp_pricing_censored_properties.py:100 |
| G41.ltmle_cross_fitted* (3304-18) | LTMLE tuned | mtp-tuning, -extensions | 5 | - | mtp_tuning_properties.py:78; canonical_mtp_tuning_extensions.py:122 |
| G41.ltmle_repeated_classifier (3309) | LTMLE tuned | mtp-tuning-extensions | 5 | 3 | same:122, :29 |
| G42.two_nodes, .covariate_feature (6915, 6927) | SNMM | structural-nested-mean (+-repeated k5 arm) | 10 (and 5 arm) | - | canonical_structural_nested_mean.py:201; ..repeated.py:119 |
| G42.three_nodes, .categorical, .dose, .weighted, .clustered (6923-34, 3378) | SNMM | structural-nested-mean | 10 | - | canonical_structural_nested_mean.py:201 (law N only: 5, :202) |
| G43.cross_fitted, .complete (7152-8) | IPSI categorical | categorical-incremental | 5 | - | categorical_incremental_common.py:41 |
| G44.* (3379, 6237-62) | LTMLE, SDR, IPSI | longitudinal-repeated-crossfit | 5 | 3 | longitudinal_repeated_crossfit.py:78,80 |
| G46.tmle./.sdr. categorical_k5 (7495) | LTMLE, SDR | long-horizon-categorical-ltmle; long-horizon-sdr | 5 | - | canonical_long_horizon_categorical_ltmle.py:185; ..sdr.py:167 |
| G47, G47.three_node (7548, 7591) | LTMLE learned regimen | learned-regimen-ltmle{,-three-node,-three-node-adaptive} | 10 | - | _learned_regimen_law.py:80; _learned_regimen_k3_law.py:76 |
| G51.estimated, .declared (7886, 7900) | SurvivalDRTMLE | survival-dr-tmle | 10 | - | survival_dr_tmle.py:77 |
| G56.*.cross_fitted; G65.*.cross_fitted (8512+, 8553+) | LTMLE, SDR trim | option-ratio-trim{,-hazard} | 5 | - | _option_trim_law.py:69; _option_trim_hazard_law.py:72 |
| G61.cross_fitted (3312); G63.held./.multinode. (8349, 8425) | LTMLE hazard | hazard-mtp; hazard-time-varying{,-multinode} | 5 | - | canonical_hazard_mtp.py:101; canonical_hazard_time_varying.py:86; ..multinode.py:82 |
| G64 (8112) | LTMLE weights | known-mechanism-sample-weights | 5 | - | known_sample_weights_law.py:613 |
| G68 (3011) | LTMLE deep stack | deep-ltmle-stack | 5 | - | deep_ltmle_crossfit.py:94 (deep_ltmle_stack.py:89) |
| G66 end_of_study.*, pre_node_censoring.three_nodes, survival (7101-23) | BlipProjection | blip-projection | 10 | - | blip_projection.py:133,961 |
| G66.pre_node_censoring.two_nodes (7118) | BlipProjection learned | blip-projection | 5 | - | blip_projection.py:173,1032 |
| RZ04, RZ05 (8626, 8632) | RieszLTMLE | riesz-regimen | 10 | - | riesz_study_tools.py:64; riesz_regimen.py:327 |

## 2. Fold-resolution sites (paths under `src/cleverly`)

| class | default n_folds | where the split is realized: fit / refit / planned |
|---|---|---|
| TMLE | 10, own (estimators/tmle.py:1815) | `_folds` :7443, `_repeat_draws` :7475; fit :2435; refit(frozen_folds) :3696, set at :3842-3850; `_planned_fits` :2695, state :2785 (tmle.py:1389 is the `split_plan` doc) |
| CTMLE | inherited 10 | TMLE sites; `_repeat_draws` override estimators/ctmle.py:3113 (selection split :3278, :3301 is separate) |
| DRTMLE | inherited 10 | TMLE sites; foldwise refuses n_folds<3, estimators/drtmle.py:887-895 |
| AdaptiveIPTW; RieszTMLE | inherited 10 | TMLE sites (estimators/iptw.py:941; riesz/engine.py:191) |
| two-phase designs (TMLE) | inherited | estimators/two_phase.py:1230 `cohort_folds` (own stratified draw, frozen :1256) |
| DoseResponseTMLE | **5**, own (estimators/dose_response.py:1443) | inner engine `TMLE._folds`: planned :1617, fit :1705; no frozen_folds refit found |
| fit_adaptive_tmle / ATMLE | **5** (estimators/atmle.py:3425; method `CrossFitting(n_folds=5)`, methods.py:2837) | `stratified_partition` atmle.py:4190; atmle_result.py:841 `_outer_folds`; form="cv" refuses <3 |
| MediationTMLE | 10, own (estimators/mediation.py:909) | `_folds` :1564 (`_mediation_nuisance.py:241`); fit :1115; refit :1478-1526; planned :1190 |
| LTMLE, SDR, IPSI | 10, own signature (longitudinal/estimator.py:11896, :12237, :12564) | `_draws` :11389, `_folds` :11454; fit :7695; refit :10516 (frozen :10589); planned :8620, IPSI :12669 |
| SurvivalDRTMLE; SurvivalCTMLE | 10 (longitudinal/drift.py:1683); **1** (collaborative.py:1944) | inherited `_SequentialEstimator` sites |
| RieszLTMLE | inherited LTMLE 10 | same (riesz/longitudinal.py:768) |
| SequentialGComputation / SequentialIPW (not TMLE) | 1 (estimator.py:12853, `_Baseline`) | same |
| BlipProjection | 10, own (longitudinal/blip.py:945) | `_folds` :1672; fit :1032; refit :1685 (frozen :1743-1749); planned :1759 |
| StructuralNestedMean | 10, own (longitudinal/structural.py:1476) | `_folds` :2014, `_draws` :2028; refit :2234; planned :2344; floor :218, :3135 (refusal) |
| ContinuousSurvivalTMLE | 10, own (survival/engine.py:794) | own `_stratified_folds` :644 (used :1850); frozen labels/`FoldPlan` :1238, refit :1134; planned :1059 |
| ContinuousLongitudinalTMLE | 10, own (survival/longitudinal.py:773) | `unit_folds` :1948 (`_longitudinal_nuisance.py:384`); refit :1022 takes no frozen folds; planned :925, :961 |
| method spec `CrossFitting` | 10 (methods.py:730) | passed to the engines above |
| EPEstimator | not traced | estimators/ep.py: planned :1850, refit :1957 |

## Contradictions and complications

1. **T59 runs 2 (and 3) folds while requesting 5**: design strata cap V=min(n_folds, min PSUs per stratum) (tmle.py:7456-7468; LTMLE does the same). The axis must hold the realized count, and a 2-fold floor here is a cap the user did not choose.
2. A smallest-fold-count rule reads a row by its minimum: T03.binary's study set is {2, 10}, G33's is {2, 5}, although the cited cells of G33 are at 5. Decide whether "study" or "cited cells" counts. The same applies to T10.fold_evaluated (cells 10, study 5), D12 and D11/D13 (10 and a 5 arm).
3. Rows with mixed counts by cell: T03.binary, T59 bootstrap/jkn, G66 (10 vs 5 by row), AI (10 vs 5 by row). One value per row is a floor, not what every cell ran.
4. Rows below 5 beyond the plan's known T03.binary/T04: G48, G49, G50, T-point-shift, T59, G42.repeated (already keyed). G50 is points-only.
5. Which engine splits matters: ContinuousSurvival/ContinuousLongitudinal have their own draws and no rows here; DoseResponse, ATMLE and Mediation also have no cross-fitted support rows found.
6. In-sample keys can cite cross-fitted evidence (C-TMLE and OAT primaries are in sample while their `.stacked` rows rest on property cells).
7. Limits of this trace: counts read from declarations and row cell names, not from committed artifacts; property modules that compute fold counts, and cluster or stratum caps other than T59's, were not exhaustively checked. 
