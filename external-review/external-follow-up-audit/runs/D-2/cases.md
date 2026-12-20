| Row | Matched case or mapped interval and observed n | Further citations | Review |
| --- | --- | --- | --- |
| T01.binary | case canonical-tmle/binary exact primary=1000<br>case full-refit-bootstrap-and-derived-contrasts/boot_ate_point_tmle stem interval_calibration=1000<br>case band-t-reference/ordinary_binary stem simultaneous_coverage=1000<br>t_band band-t-reference/simultaneous_coverage/ordinary_binary__t_band exact simultaneous_coverage=1000 | 1 | case_stem |
| T01.continuous | case canonical-tmle/continuous exact primary=1000 | 10 | — |
| T02.binary | case canonical-cvtmle/binary exact primary=1000<br>case default-simultaneous-bands/default_fit exact primary=1000<br>band default-simultaneous-bands/simultaneous_coverage/default_fit__simultaneous_band exact simultaneous_coverage=1000 | 7 | — |
| T02.continuous | case canonical-cvtmle/continuous exact primary=1000 | 10 | — |
| T03.binary | case fold-evaluated-cvtmle/binary exact primary=1000<br>case fold-targeted-cvtmle/binary exact primary=1000 | 0 | — |
| T03.continuous | case fold-evaluated-cvtmle/continuous exact primary=1000 | 5 | — |
| T04 | case fold-targeted-cvtmle/binary exact primary=1000 | 0 | — |
| T05.binary | case repeated-crossfit-tmle/binary exact primary=1000 | 7 | — |
| T05.continuous | case repeated-crossfit-tmle/continuous exact primary=1000 | 10 | — |
| T06 | case weighted-tmle/binary_biased_sample exact primary=2000 | 0 | — |
| T07 | case learned-weighted-tmle/continuous_selected_weighted_nuisances exact primary=2000 | 0 | — |
| T08 | case canonical-multi-arm-tmle/multi_arm_binary exact primary=1500 | 0 | — |
| T10.unweighted | case clustered-tmle/clustered_binary exact primary=2000<br>case clustered-unequal-cvtmle/unequal_informative exact primary=2000 | 6 | — |
| T10.cluster_average | case clustered-unequal-cvtmle/unequal_informative_cluster_average exact primary=2000 | 6 | — |
| T10.fold_evaluated | case clustered-unequal-cvtmle/cluster_robust_fold_evaluated_cluster_covariate exact — | 0 | case_no_positive, citation_no_positive, no_case_citation_overlap, no_exact_positive, study_unattached |
| T11.in_sample | case clustered-few-cluster-tmle/few_cluster_reference exact few_cluster_reference=100/200/300 | 0 | — |
| T11.stacked | case clustered-few-cluster-tmle/few_cluster_reference exact few_cluster_reference=100/200/300 | 0 | — |
| T11.fold_evaluated | case clustered-few-cluster-tmle/few_cluster_reference exact few_cluster_reference=100/200/300 | 0 | — |
| T12 | case clustered-in-sample-tmle/few_cluster_reference exact few_cluster_reference=1000/400/600 | 0 | — |
| T13 | case canonical-stratified-tmle/stratified_binary exact primary=2000<br>case band-t-reference/strata stem simultaneous_coverage=2000/8000<br>case band-t-reference/strata_n8000 stem simultaneous_coverage=8000<br>band canonical-stratified-tmle/simultaneous_coverage/strata__simultaneous_band exact simultaneous_coverage=2000<br>t_band band-t-reference/simultaneous_coverage/strata__t_band exact simultaneous_coverage=2000<br>t_band band-t-reference/simultaneous_coverage/strata_n8000__t_band exact simultaneous_coverage=8000 | 0 | case_stem |
| T14 | case canonical-stratified-tmle/stratified_binary exact primary=2000<br>case band-t-reference/crossfit_strata stem simultaneous_coverage=2000<br>band canonical-stratified-tmle/simultaneous_coverage/crossfit_strata__simultaneous_band exact simultaneous_coverage=2000<br>t_band band-t-reference/simultaneous_coverage/crossfit_strata__t_band exact simultaneous_coverage=2000 | 0 | case_stem |
| T15 | case canonical-stratified-incremental-msm/stratified_incremental exact primary=2000 | 0 | — |
| T16.logit_binary | case canonical-stratified-incremental-msm/interval_calibration/logit stem interval_calibration=2000 | 11 | case_stem, no_case_citation_overlap, no_exact_positive |
| T16.dose_logit | case canonical-stratified-incremental-msm/double_robustness/continuous_logit stem double_robustness=2000 | 20 | case_stem, no_case_citation_overlap, no_exact_positive |
| T16.dose_identity | case canonical-stratified-incremental-msm/double_robustness/continuous_identity stem double_robustness=2000 | 20 | case_stem, no_case_citation_overlap, no_exact_positive |
| T16.natural_course | case canonical-stratified-incremental-msm/interval_calibration/natural stem interval_calibration=2000 | 4 | case_stem, no_case_citation_overlap, no_exact_positive |
| T17 | case canonical-stratified-msm-identity/stratified_msm_identity exact primary=2000 | 0 | — |
| T18 | case point-msm/bounded_continuous_projection exact primary=2000<br>case band-t-reference/point_msm stem simultaneous_coverage=2000<br>t_band band-t-reference/simultaneous_coverage/point_msm__t_band exact simultaneous_coverage=2000 | 0 | case_stem |
| T19 | case deterministic-regimes/binary_dynamic_rule exact primary=2000 | 0 | — |
| T20 | case stochastic-regimes/binary_known_stochastic exact primary=2000 | 0 | — |
| T21 | case shift-policies/continuous_modified_policy exact primary=2000 | 0 | — |
| T22 | case policy-point-mtp/policy_point exact primary=2000 | 0 | — |
| T-point-shift-learned-density | case point-shift-learned-density/crossfit_learned_capped stem interval_calibration=3000 | 3 | case_stem, no_case_citation_overlap, no_exact_positive |
| T-point-mtp-tuning | case point-mtp-tuning/interval_calibration/population_quantile_tau2__correctly_specified exact interval_calibration=2000 | 0 | — |
| T-point-mtp-tuning.strata | case point-mtp-tuning/interval_calibration/population_quantile_stratum0_tau2__correctly_specified exact interval_calibration=6000 | 3 | — |
| T-point-mtp-tuning.missing | case point-mtp-tuning/interval_calibration/population_quantile_missing_tau2__correctly_specified exact interval_calibration=2000 | 0 | — |
| T-point-mtp-tuning.intermediate | case point-mtp-tuning/interval_calibration/population_quantile_level0_tau2__correctly_specified exact interval_calibration=2000 | 1 | — |
| T-point-mtp-tuning.atoms | case point-mtp-tuning/interval_calibration/population_quantile_atoms_tau2__correctly_specified exact interval_calibration=2000 | 0 | — |
| T-point-mtp-tuning.fitted | case point-mtp-tuning/interval_calibration/fold_average_fitted_tau2__correctly_specified exact interval_calibration=2000 | 0 | — |
| T23 | case incremental-interventions/binary_incremental_odds exact primary=2000 | 0 | — |
| T24 | case learned-rule-cvtmle/non_exceptional exact primary=2000<br>case learned-rule-cvtmle/misspecified_limit exact primary=2000 | 3 | — |
| T37.fold_targeted | case learned-rule-compositions/fold_targeted exact primary=2000 | 2 | — |
| T37.weighted | case learned-rule-compositions/weighted exact primary=2000 | 1 | — |
| T37.clustered | case learned-rule-compositions/clustered exact primary=2000 | 2 | — |
| T37.few_cluster | case learned-rule-compositions/clustered_few__declared exact interval_calibration=1020 | 0 | — |
| T38.split_mean | case learned-rule-split-mean/non_exceptional exact primary=2000<br>case learned-rule-split-mean/misspecified_limit exact primary=2000 | 2 | — |
| T39.blip | case learned-rule-learners/blip exact primary=2000 | 1 | — |
| T39.weighted_classification | case learned-rule-learners/weighted_classification exact primary=2000 | 1 | — |
| T40.binary | case fold-evaluated-strata/binary_unweighted exact primary=1000 | 12 | — |
| T40.continuous | case fold-evaluated-strata/unweighted exact primary=1000 | 21 | — |
| T40.binary_weighted | case fold-evaluated-strata/binary_weighted exact primary=1000 | 12 | — |
| T40.continuous_weighted | case fold-evaluated-strata/weighted exact primary=1000 | 12 | — |
| T41.binary | case learned-rule-strata/binary_steep exact primary=1000 | 12 | — |
| T41.continuous | case learned-rule-strata/unweighted exact primary=1000 | 7 | — |
| T41.binary_weighted | case learned-rule-strata/binary_steep_weighted exact primary=1000 | 4 | — |
| T41.continuous_weighted | case learned-rule-strata/weighted exact primary=1000 | 4 | — |
| T42.rows | case learned-rule-stacked/rows exact primary=2000 | 1 | — |
| T42.weighted | case learned-rule-stacked/weighted exact primary=2000 | 1 | — |
| T42.clustered | case learned-rule-stacked/clustered exact primary=2000 | 1 | — |
| T42.clustered_equal_sizes | case learned-rule-stacked/clustered exact primary=2000 | 1 | — |
| T43 | case learned-rule-in-sample/non_exceptional exact primary=2000<br>case learned-rule-in-sample/misspecified_limit exact primary=2000 | 3 | — |
| T44.fold_evaluated | case learned-rule-contrast/non_exceptional exact primary=2000 | 20 | — |
| T44.stacked | case learned-rule-contrast/misspecified_limit stem conservative_coverage=2000 | 25 | case_stem, no_case_citation_overlap, no_exact_positive |
| T58.combined.fold_evaluated | case learned-rule-contrast-comparators/non_exceptional exact primary=2000 | 26 | — |
| T58.combined.stacked | case learned-rule-contrast-comparators/misspecified_limit stem conservative_coverage=2000 | 37 | case_stem, no_case_citation_overlap, no_exact_positive |
| T58.stochastic.fold_evaluated | case learned-rule-contrast-comparators/misspecified_limit stem conservative_coverage=2000 | 37 | case_stem, no_case_citation_overlap, no_exact_positive |
| T58.stochastic.stacked | case learned-rule-contrast-comparators/non_exceptional exact primary=2000 | 26 | — |
| T58.natural_course.fold_evaluated | case learned-rule-contrast-comparators/non_exceptional exact primary=2000 | 26 | — |
| T58.natural_course.stacked | case learned-rule-contrast-comparators/misspecified_limit stem conservative_coverage=2000 | 37 | case_stem, no_case_citation_overlap, no_exact_positive |
| T46 | case learned-rule-optimal-value/non_exceptional exact primary=2000<br>case learned-rule-optimal-value/wrong_limit stem — | 1 | case_no_positive, case_stem, citation_no_positive |
| T47 | case learned-rule-intermediate/learned_z0 stem interval_calibration=2000 | 6 | case_stem, no_case_citation_overlap, no_exact_positive |
| T48 | case learned-rule-intermediate/known_z0 stem interval_calibration=2000 | 2 | case_stem, no_case_citation_overlap, no_exact_positive |
| T57.weighted | case learned-rule-optimal-compositions/weighted exact primary=2000 | 1 | citation_no_positive |
| T57.strata | case learned-rule-optimal-compositions/strata exact primary=2000 | 3 | — |
| T57.known_regimes | case learned-rule-optimal-compositions/known_regimes exact primary=2000 | 2 | — |
| T57.in_sample | case learned-rule-optimal-compositions/in_sample exact primary=2000 | 1 | — |
| T57.intermediate | case learned-rule-optimal-compositions/intermediate exact primary=2000 | 2 | — |
| T51 | case learned-rule-ep/non_exceptional exact primary=2000<br>case learned-rule-ep/misspecified_limit exact primary=2000<br>case learned-rule-ep-declared/S_nonexc_2k exact primary=2000<br>case learned-rule-ep-declared/S_misspec_2k exact primary=2000<br>case learned-rule-ep-declared/L_nonexc_2k exact primary=2000<br>case learned-rule-ep-declared/L_misspec_2k exact primary=2000 | 6 | — |
| T51.optimal | case learned-rule-ep/optimal_known_g__declared exact interval_calibration=16000<br>case learned-rule-ep-declared/optimal__S exact interval_calibration=16000 | 0 | — |
| T25 | case mar-tmle/binary_mar_observational exact primary=2000<br>case mar-natural-course-tmle/binary_mar_natural_course exact primary=2000<br>case mar-attributable-tmle/binary_mar_attributable exact primary=2000<br>band mar-attributable-tmle/simultaneous_coverage/attributable_binary__simultaneous_band exact simultaneous_coverage=2000 | 13 | — |
| T26.binary | case stacked-mar-arm-indexed-cvtmle/binary_stacked unresolved —<br>case stacked-mar-natural-course-cvtmle/binary_mar_natural_course_flexible exact primary=2000<br>case mar-attributable-tmle/binary_mar_attributable_cvtmle exact primary=2000<br>band stacked-mar-arm-indexed-cvtmle/simultaneous_coverage/l1__simultaneous_band exact simultaneous_coverage=2000<br>band mar-attributable-tmle/simultaneous_coverage/attributable_binary_cvtmle__simultaneous_band exact simultaneous_coverage=2000 | 5 | case_unresolved |
| T26.continuous | case stacked-mar-arm-indexed-cvtmle/continuous_stacked unresolved —<br>band stacked-mar-arm-indexed-cvtmle/simultaneous_coverage/l2__simultaneous_band exact simultaneous_coverage=2000 | 3 | case_unresolved, no_case_citation_overlap |
| T26.three_arm | case stacked-mar-arm-indexed-cvtmle/three_arm_stacked unresolved —<br>case mar-attributable-tmle/three_arm_mar_attributable_cvtmle exact primary=2000<br>band stacked-mar-arm-indexed-cvtmle/simultaneous_coverage/l3__simultaneous_band exact simultaneous_coverage=2000 | 9 | case_unresolved |
| T26.three_arm_continuous | case stacked-mar-arm-indexed-cvtmle/three_arm_continuous_stacked unresolved —<br>band stacked-mar-arm-indexed-cvtmle/simultaneous_coverage/l4__simultaneous_band exact simultaneous_coverage=2000 | 5 | case_unresolved, no_case_citation_overlap |
| T27.continuous | case mar-natural-course-tmle/continuous_mar_natural_course exact primary=2000<br>case mar-attributable-tmle/continuous_mar_attributable exact primary=2000 | 1 | — |
| T29.three_arm | case mar-attributable-tmle/three_arm_mar_attributable exact primary=2000<br>band mar-attributable-tmle/simultaneous_coverage/attributable_three_arm__simultaneous_band exact simultaneous_coverage=2000 | 6 | — |
| T29.weighted | case mar-attributable-tmle/binary_mar_attributable_weighted exact primary=2000<br>band mar-attributable-tmle/simultaneous_coverage/attributable_weighted__simultaneous_band exact simultaneous_coverage=2000 | 0 | — |
| T29.clustered | case mar-attributable-tmle/binary_mar_attributable_clustered exact primary=2000<br>band mar-attributable-tmle/simultaneous_coverage/attributable_clustered__simultaneous_band exact simultaneous_coverage=2000 | 0 | — |
| T30 | case cde-tmle/binary_cde_z0_mar exact primary=2000<br>case default-simultaneous-bands/cde_z0 stem —<br>case band-t-reference/cde_z0 stem simultaneous_coverage=2000/8000<br>case band-t-reference/cde_z0_n8000 stem simultaneous_coverage=8000<br>t_band band-t-reference/simultaneous_coverage/cde_z0__t_band exact simultaneous_coverage=2000<br>t_band band-t-reference/simultaneous_coverage/cde_z0_n8000__t_band exact simultaneous_coverage=8000 | 5 | case_no_positive, case_stem, study_unattached |
| T31 | case known-treatment-mechanism/binary_q_correct exact primary=2000<br>case known-treatment-mechanism/ate__known_g__q_wrong__percentile exact bootstrap_coverage=500 | 5 | — |
| T31.incremental | case known-treatment-mechanism/ey_ipsi__known_g__incremental exact known_mechanism_accuracy=2000 | 0 | — |
| T32 | case known-treatment-mechanism/ate__known_g__q_wrong__cv exact known_mechanism_accuracy=2000 | 0 | — |
| T33.density | case vector-mtp/point_vector_mixed exact primary=2000 | 1 | — |
| T33.classifier | case vector-mtp/point_vector_classifier__correctly_specified exact interval_calibration=2000 | 0 | — |
| T34 | case vector-mtp/point_vector_categorical exact primary=2000 | 0 | — |
| D01 | case canonical-drtmle/both_correct exact primary=3000 double_robustness=1500 | 11 | — |
| D02 | case canonical-multi-arm-drtmle/multi_arm_binary_drtmle exact primary=2000 | 0 | — |
| D03 | case canonical-stratified-drtmle/stratified_both_correct exact primary=2000 | 0 | — |
| D04 | case clustered-unequal-cvtmle/unequal_informative exact primary=2000 | 3 | — |
| D05 | case clustered-few-cluster-tmle/few_cluster_reference exact few_cluster_reference=100/200/300 | 0 | — |
| D06.none | case known-treatment-mechanism-drtmle/guard_none exact primary=2000 | 0 | — |
| D06.q | case known-treatment-mechanism-drtmle/guard_q exact primary=2000 | 0 | — |
| D06.g | case known-treatment-mechanism-drtmle/guard_g exact primary=2000 | 0 | — |
| D06.qg | case known-treatment-mechanism-drtmle/guard_qg exact primary=2000<br>case drtmle-one-wrong/q_wrong_g_known exact primary=4000 | 3 | — |
| D06.none_three_arm | case known-treatment-mechanism-drtmle/guard_none_three_arm unresolved — | 5 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| D07.estimated_g | case drtmle-one-wrong/q_wrong_g_glm stem one_wrong_inference=4000.0 | 6 | case_stem, no_case_citation_overlap, no_exact_positive |
| D08 | case mar-drtmle/binary_mar_randomized exact primary=2000<br>case drtmle-one-wrong/mar_q_wrong_pi_slow stem — | 0 | case_no_positive, case_stem, citation_no_positive, study_unattached |
| D09 | case multi-arm-mar-drtmle/three_arm_mar_randomized exact primary=2000<br>band multi-arm-mar-drtmle/simultaneous_coverage/arms__simultaneous_band exact simultaneous_coverage=2000 | 0 | — |
| D10.outcome | case composite-missing-drtmle/binary_observational_mar exact primary=2000 | 0 | — |
| D10.outcome_treatment | case composite-missing-drtmle/binary_mar_outcome_and_treatment exact primary=2000 | 0 | — |
| D10.three_arm | case composite-missing-drtmle/three_arm_mar_outcome_and_treatment exact primary=2000 | 0 | — |
| D10.tmle_outcome_treatment | case composite-missing-drtmle/binary_mar_outcome_and_treatment exact primary=2000 | 0 | — |
| D10.tmle_three_arm | case composite-missing-drtmle/three_arm_mar_outcome_and_treatment exact primary=2000 | 0 | — |
| D11 | case drtmle-one-wrong/q_wrong_g_glm_cf stem one_wrong_inference=4000.0<br>case drtmle-foldwise/treatment_correct exact primary=3000<br>case drtmle-foldwise-n1500/both_correct exact primary=1500 | 11 | case_stem |
| D12 | case multi-arm-drtmle-foldwise/multi_arm_binary_drtmle exact primary=2000<br>case drtmle-foldwise/double_robustness/multi_arm_drtmle__treatment_correct exact double_robustness=2000 | 1 | — |
| D13 | case stratified-drtmle-foldwise/stratified_both_correct exact primary=2000<br>case drtmle-foldwise/double_robustness/marginal_ate__stratified exact double_robustness=2000 | 19 | — |
| C01.greedy | case canonical-ctmle-selector/binary_greedy exact primary=2000 | 0 | — |
| C02.greedy | case canonical-multi-arm-ctmle-selector/multi_arm_selector_greedy exact primary=1500 | 0 | — |
| C01.ordered | case canonical-ctmle-selector/binary_ordered exact primary=2000 | 0 | — |
| C02.ordered | case canonical-multi-arm-ctmle-selector/multi_arm_selector_ordered exact primary=1500 | 0 | — |
| C01.discrete | case canonical-ctmle-selector/binary_discrete exact primary=2000 | 0 | — |
| C02.discrete | case canonical-multi-arm-ctmle-selector/multi_arm_selector_discrete exact primary=1500 | 0 | — |
| C03 | case canonical-ctmle-oat/binary exact primary=1000 | 0 | — |
| C03.stacked | case canonical-ctmle-oat/crossfit_overfitting exact crossfit_overfitting=500 | 0 | — |
| C04 | case canonical-multi-arm-ctmle-oat/multi_arm_binary_oat exact primary=1500 | 0 | — |
| C05.binary | case ctmle-oat-per-arm/binary_active exact primary=1500 | 1 | — |
| C05.three_arm | case ctmle-oat-per-arm/three_arm_active exact primary=1500 | 1 | — |
| C05.binary_stacked | case ctmle-oat-per-arm/interval_calibration exact — | 0 | case_no_positive, citation_no_positive, no_case_citation_overlap, no_exact_positive, study_unattached |
| C05.three_arm_stacked | case ctmle-oat-per-arm/simultaneous_coverage exact — | 0 | case_no_positive, citation_no_positive, no_case_citation_overlap, no_exact_positive, study_unattached |
| C05.weighted_stacked | case ctmle-oat-per-arm/binary_weighted__correctly_specified exact — | 0 | case_no_positive, citation_no_positive, no_case_citation_overlap, no_exact_positive, study_unattached |
| C05.repeated | case ctmle-oat-per-arm/binary_repeats__correctly_specified exact — | 0 | case_no_positive, citation_no_positive, no_case_citation_overlap, no_exact_positive, study_unattached |
| C06.strata | case ctmle-oat-per-arm-strata-missing/strata exact primary=2250 | 0 | — |
| C06.missing_outcome | case ctmle-oat-per-arm-strata-missing/missing_outcome exact primary=2250<br>case ctmle-oat-per-arm-strata-missing/natural_course_insample unresolved — | 1 | case_unresolved |
| C06.missing_outcome_stacked | case ctmle-oat-per-arm-strata-missing/missing_outcome_crossfit unresolved — | 1 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| C06.strata_missing_stacked | case ctmle-oat-per-arm-strata-missing/strata_missing unresolved — | 1 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| C06.weighted_strata_missing_stacked | case ctmle-oat-per-arm-strata-missing/weighted_strata_missing unresolved — | 1 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| C06.three_arm_missing | case ctmle-oat-per-arm-strata-missing/three_arm_missing exact primary=2250 | 0 | — |
| C06.missing_treatment | case ctmle-oat-per-arm-strata-missing/missing_treatment exact primary=2250 | 0 | — |
| C10.in_sample | case ctmle-derivative/in_sample exact interval_calibration=2000 | 2 | — |
| C10.stacked | case ctmle-derivative/cross_fitted exact interval_calibration=2000 | 1 | — |
| C10.multi_arm | case ctmle-derivative/multi_arm exact interval_calibration=2000 | 1 | — |
| C10.missing_outcome | case ctmle-derivative/missing_outcome exact interval_calibration=2000 | 1 | — |
| C10.clustered | case ctmle-derivative/cluster_robust exact clustered_inference=2000 | 0 | — |
| C11.binary | case ctmle-oat-per-arm-parametric/binary_active__ate__corrected exact interval_calibration=1500<br>case ctmle-oat-per-arm-parametric-extensions/binary_population__par__corrected exact interval_calibration=1500<br>band ctmle-oat-per-arm-parametric-extensions/simultaneous_coverage/binary_population__simultaneous_band exact simultaneous_coverage=1500 | 2 | — |
| C11.bounded | case ctmle-oat-per-arm-parametric/bounded_outcome__ate__corrected exact interval_calibration=1500 | 0 | — |
| C11.stacked | case ctmle-oat-per-arm-parametric-crossfit/crossfit_1500__ate__corrected exact interval_calibration=1500 | 15 | — |
| C11.repeated | case ctmle-oat-per-arm-parametric-crossfit/repeats__ate__corrected exact interval_calibration=1500 | 2 | — |
| C11.k_arms | case ctmle-oat-per-arm-parametric-extensions/three_arm__ey_0__corrected exact interval_calibration=1500<br>band ctmle-oat-per-arm-parametric-extensions/simultaneous_coverage/three_arm__simultaneous_band exact simultaneous_coverage=1500 | 18 | — |
| C11.weighted | case ctmle-oat-per-arm-parametric-extensions/weighted__ate__corrected exact interval_calibration=1500 | 7 | — |
| C11.weighted_stacked | case ctmle-oat-per-arm-parametric-extensions/weighted_crossfit__ate__corrected exact interval_calibration=1500 | 2 | — |
| C11.stacked_k_arms | case ctmle-oat-per-arm-parametric-extensions/three_arm_crossfit__ate_1_vs_0__corrected exact interval_calibration=1500<br>band ctmle-oat-per-arm-parametric-extensions/simultaneous_coverage/three_arm_crossfit__simultaneous_band exact simultaneous_coverage=1500 | 6 | — |
| C11.stacked_k_arms_weighted | case ctmle-oat-per-arm-parametric-extensions/composition__ate_0_vs_1__corrected exact interval_calibration=1500 | 4 | — |
| C09.lasso | case canonical-ctmle-sequences/binary_lasso exact primary=2000 | 0 | — |
| C09.learners | case canonical-ctmle-sequences/binary_learners exact primary=2000 | 0 | — |
| T35.in_sample | case categorical-incremental/point_in_sample exact primary=8000 | 0 | — |
| T35.cross_fitted | case categorical-incremental/point_crossfit exact primary=8000 | 8 | — |
| T35.known | case categorical-incremental/point_known_t_a stem interval_calibration=4000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| T35.strata | case categorical-incremental/point_stratified_t_a_v1 stem interval_calibration=4000 mechanism_targeting=4000 | 2 | case_stem, no_case_citation_overlap, no_exact_positive |
| AI.known_arms.targeted | case adaptive-iptw/pd_arms unresolved —<br>band adaptive-iptw/simultaneous_coverage/known_band__simultaneous_band exact simultaneous_coverage=2000 | 5 | case_unresolved |
| AI.known_arms.one_step | case adaptive-iptw/pd_arms_one_step unresolved — | 5 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.known_regimes.targeted | case adaptive-iptw/pd_regimes unresolved — | 5 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.known_regimes.one_step | case adaptive-iptw/pd_regimes_one_step unresolved — | 5 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.known_weighted | case adaptive-iptw/wt_known unresolved — | 3 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.known_clustered | case adaptive-iptw/cl_known unresolved — | 3 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.known_stratified | case adaptive-iptw/st_known unresolved — | 3 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.points.cross_fit | case adaptive-iptw/p_rate unresolved — | 14 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.points.in_sample | case adaptive-iptw/p_insample unresolved — | 3 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.points_three_arm | case adaptive-iptw/m_rate unresolved — | 10 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.points_missing_outcome.cross_fit | case adaptive-iptw/c_l1 unresolved —<br>case adaptive-iptw/cn stem targeting_necessity=2000 | 8 | case_stem, case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.points_missing_outcome.in_sample | case adaptive-iptw/c_l1_insample unresolved — | 3 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.points_composite_three_arm.cross_fit | case adaptive-iptw/c_l3 unresolved — | 5 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.points_composite_three_arm.in_sample | case adaptive-iptw/c_l3_insample unresolved — | 5 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.points_weighted | case adaptive-iptw/wt_estimated unresolved — | 3 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.points_clustered | case adaptive-iptw/cl_estimated unresolved — | 3 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.points_stratified | case adaptive-iptw/st_estimated unresolved — | 3 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.points_regime | case adaptive-iptw/pd_regimes_estimated unresolved — | 7 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.points_regime_missing.in_sample | case adaptive-iptw/rm stem targeting_necessity=3000 | 5 | case_stem, no_case_citation_overlap, no_exact_positive |
| AI.points_regime_missing.cross_fit | case adaptive-iptw-regime-missing-crossfit/rm_cf stem targeting_necessity=3000 | 4 | case_stem, no_case_citation_overlap, no_exact_positive |
| AI.points_regime_missing_treatment.cross_fit | case adaptive-iptw-regime-missing-crossfit/ma_regime_cf unresolved — | 1 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.points_missing_treatment.cross_fit | case adaptive-iptw/ma_crossfit unresolved — | 3 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.points_missing_treatment.in_sample | case adaptive-iptw/ma_arms unresolved —<br>case adaptive-iptw/ma_regime unresolved — | 4 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.known_arms.targeted.repeated | case adaptive-iptw-repeats/pd_repeats_arms unresolved — | 5 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.known_arms.one_step.repeated | case adaptive-iptw-repeats/pd_repeats_arms_one_step unresolved — | 5 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.known_regimes.targeted.repeated | case adaptive-iptw-repeats/pd_repeats_regimes unresolved — | 5 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.known_regimes.one_step.repeated | case adaptive-iptw-repeats/pd_repeats_regimes_one_step unresolved — | 5 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| AI.points.cross_fit.repeated | case adaptive-iptw-repeats/p_correct_repeats unresolved — | 3 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| T49 | case conditional-projection/obs_4k exact primary=4000<br>case projection-evidence/band_obs_4k stem simultaneous_coverage=4000<br>projection_band projection-evidence/simultaneous_coverage/band_obs_4k__simultaneous_band exact simultaneous_coverage=4000 | 18 | case_stem |
| T49.known | case conditional-projection/trial_2k stem interval_calibration=2000 | 5 | case_stem, no_case_citation_overlap, no_exact_positive |
| T49.arms3 | case conditional-projection/multi_4k stem interval_calibration=4000 | 3 | case_stem, no_case_citation_overlap, no_exact_positive |
| T49.weighted | case conditional-projection/weighted_sl_2k stem interval_calibration=2000 | 3 | case_stem, no_case_citation_overlap, no_exact_positive |
| T49.clustered | case conditional-projection/clustered_4k stem interval_calibration=4000<br>case projection-evidence/band_clustered_4k stem simultaneous_coverage=4000<br>projection_band projection-evidence/simultaneous_coverage/band_clustered_4k__simultaneous_band exact simultaneous_coverage=4000 | 3 | case_stem |
| T49.missing | case conditional-projection/obs_missing_4k stem interval_calibration=4000 | 6 | case_stem, no_case_citation_overlap, no_exact_positive |
| T50 | case conditional-projection/crr_4k stem interval_calibration=4000<br>case projection-evidence/band_crr_4k stem simultaneous_coverage=4000<br>projection_band projection-evidence/simultaneous_coverage/band_crr_4k__simultaneous_band exact simultaneous_coverage=4000 | 6 | case_stem |
| T50.missing | case conditional-projection/obs_missing_crr_4k stem interval_calibration=4000 | 3 | case_stem, no_case_citation_overlap, no_exact_positive |
| T49.in_sample | case projection-compositions/insample_2k stem interval_calibration=2000 | 6 | case_stem, no_case_citation_overlap, no_exact_positive |
| T49.in_sample.missing_treatment | case projection-compositions/mtreat_4k exact primary=4000 | 2 | — |
| T49.in_sample.missing_both | case projection-compositions/mtreat_both_4k stem interval_calibration=4000 | 2 | case_stem, no_case_citation_overlap, no_exact_positive |
| T49.strata | case projection-compositions/strata_4k stem interval_calibration=4000 | 9 | case_stem, no_case_citation_overlap, no_exact_positive |
| T49.repeats | case projection-compositions/rep3_obs_4k stem interval_calibration=4000<br>case projection-evidence/band_rep3_4k stem simultaneous_coverage=4000<br>projection_band projection-evidence/simultaneous_coverage/band_rep3_4k__simultaneous_band exact simultaneous_coverage=4000 | 3 | case_stem |
| T50.in_sample | case projection-compositions/insample_crr_2k stem interval_calibration=2000 | 6 | case_stem, no_case_citation_overlap, no_exact_positive |
| T50.in_sample.missing_treatment | case projection-compositions/mtreat_crr_4k stem interval_calibration=4000 | 2 | case_stem, no_case_citation_overlap, no_exact_positive |
| T50.strata | case projection-compositions/strata_crr_4k stem interval_calibration=4000 | 9 | case_stem, no_case_citation_overlap, no_exact_positive |
| T50.repeats | case projection-compositions/rep3_crr_4k stem interval_calibration=4000 | 3 | case_stem, no_case_citation_overlap, no_exact_positive |
| T49.intermediate | case projection-evidence/cde_4k exact primary=4000 | 8 | — |
| T49.pooled | case projection-evidence/pooled_4k stem interval_calibration=4000 | 3 | case_stem, no_case_citation_overlap, no_exact_positive |
| T50.intermediate | case projection-evidence/cde_crr_4k stem interval_calibration=4000 | 4 | case_stem, no_case_citation_overlap, no_exact_positive |
| T50.pooled | case projection-evidence/pooled_crr_4k stem interval_calibration=4000 | 3 | case_stem, no_case_citation_overlap, no_exact_positive |
| T49.drtmle.known | case projection-methods/dr_known_4k exact primary=4000 | 4 | — |
| T49.drtmle | case projection-methods/dr_both_4k stem bias=4000.0 | 2 | case_stem, no_case_citation_overlap, no_exact_positive |
| T49.ctmle_oat | case projection-methods/ctmle_points_4k stem bias=4000.0 | 2 | case_stem, no_case_citation_overlap, no_exact_positive |
| T52.scaled_var.newton.binary | case option-stopping-point/interval_calibration/binary_sv_newton__widened exact interval_calibration=2000 | 0 | — |
| T52.scaled_var.newton.continuous | case option-stopping-point/interval_calibration/continuous_sv_newton__widened exact interval_calibration=2000 | 0 | — |
| T52.scaled_var.one_step.binary | case option-stopping-point/interval_calibration/binary_sv_one_step__widened exact interval_calibration=2000 | 0 | — |
| T52.scaled_var.one_step.continuous | case option-stopping-point/interval_calibration/continuous_sv_one_step__widened exact interval_calibration=2000 | 0 | — |
| T52.sample_size.newton.binary | case option-stopping-point/interval_calibration/binary_ss_newton__widened exact interval_calibration=2000 | 0 | — |
| T52.sample_size.newton.continuous | case option-stopping-point/interval_calibration/continuous_ss_newton__widened exact interval_calibration=2000 | 0 | — |
| T52.sample_size.one_step.binary | case option-stopping-point/interval_calibration/binary_ss_one_step__widened exact interval_calibration=2000 | 0 | — |
| T52.sample_size.one_step.continuous | case option-stopping-point/interval_calibration/continuous_ss_one_step__widened exact interval_calibration=2000 | 0 | — |
| T53.in_sample.binary | case option-outcome-by-arm/binary_in_sample unresolved — | 3 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| T53.in_sample.continuous | case option-outcome-by-arm/continuous_in_sample unresolved — | 3 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| T53.stacked.binary | case option-outcome-by-arm/binary_stacked unresolved — | 2 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| T53.stacked.bounded | case option-outcome-by-arm/bounded_stacked unresolved — | 2 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| C12.greedy | case option-patience/patience_bias/lc1_greedy exact patience_bias=2000 | 1 | — |
| T54.in_sample | case option-treatment-adjustment/lda_in_sample unresolved — | 2 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| T54.stacked | case option-treatment-adjustment/lda_stacked unresolved — | 1 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| T56 | case known-mechanism-sample-weights/sample_correct unresolved — | 5 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| T55.in_sample | case known-score-att/s_known_score unresolved — | 9 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| T55.stacked | case known-score-att/s_known_score_stacked unresolved — | 2 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| T55.binary | case known-score-att/b2_wrong_known_score unresolved — | 2 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| T55.arms3 | case known-score-att/b3_wrong_known_score unresolved — | 4 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| T59.linearized_in_sample_brr | case replicate-weight-tmle/A15 stem replicate_variance=600 | 3 | case_stem, no_case_citation_overlap, no_exact_positive |
| T59.linearized_in_sample_fay | case replicate-weight-tmle/A15 stem replicate_variance=600 | 3 | case_stem, no_case_citation_overlap, no_exact_positive |
| T59.linearized_in_sample_jkn | case replicate-weight-tmle/A15 stem replicate_variance=600 | 3 | case_stem, no_case_citation_overlap, no_exact_positive |
| T59.linearized_in_sample_bootstrap | case replicate-weight-tmle/A31 stem replicate_variance=1240 | 2 | case_stem, no_case_citation_overlap, no_exact_positive |
| T59.linearized_stacked_brr | case replicate-weight-tmle/B15 stem replicate_variance=600 | 3 | case_stem, no_case_citation_overlap, no_exact_positive |
| T59.linearized_stacked_fay | case replicate-weight-tmle/B15 stem replicate_variance=600 | 3 | case_stem, no_case_citation_overlap, no_exact_positive |
| T59.linearized_stacked_jkn | case replicate-weight-tmle/B15 stem replicate_variance=600 | 4 | case_stem, no_case_citation_overlap, no_exact_positive |
| T59.linearized_stacked_bootstrap | case replicate-weight-tmle/B31 stem replicate_variance=1240 | 4 | case_stem, no_case_citation_overlap, no_exact_positive |
| T59.linearized_stacked_jk1 | case replicate-weight-tmle/U stem replicate_variance=620 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| T59.refit_in_sample_brr | case replicate-weight-tmle/A15 stem replicate_variance=600 | 4 | case_stem, no_case_citation_overlap, no_exact_positive |
| T59.refit_in_sample_fay | case replicate-weight-tmle/A15 stem replicate_variance=600 | 4 | case_stem, no_case_citation_overlap, no_exact_positive |
| T59.refit_in_sample_jkn | case replicate-weight-tmle/A15 stem replicate_variance=600 | 4 | case_stem, no_case_citation_overlap, no_exact_positive |
| T-two-phase-tmle.shift.declared | case two-phase-tmle/augmented_declared_shift stem interval_calibration=4000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| T-two-phase-tmle.shift.fitted | case two-phase-tmle/augmented_parametric_shift stem interval_calibration=4000 | 2 | case_stem, no_case_citation_overlap, no_exact_positive |
| T-two-phase-tmle.case-cohort.declared | case two-phase-tmle/augmented_declared_case_cohort stem interval_calibration=4000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| T-two-phase-tmle.case-cohort.fitted | case two-phase-tmle/augmented_parametric_case_cohort stem interval_calibration=4000 | 2 | case_stem, no_case_citation_overlap, no_exact_positive |
| T-case-control.design-i | case case-control-known-prevalence/case_control_design_i_j1_ate stem interval_calibration=2000 | 8 | case_stem, no_case_citation_overlap, no_exact_positive |
| T-case-control.design-ii | case case-control-known-prevalence/case_control_design_ii_j2_ate stem — | 1 | case_no_positive, case_stem, citation_no_positive, no_case_citation_overlap, no_exact_positive |
| RZ01 | case riesz-point/interval_calibration/D-both_ate_n2000__declared exact interval_calibration=2000.0<br>case riesz-direct/interval_calibration/dl_point__D-sieve_ate_n4000__declared exact interval_calibration=4000.0<br>case riesz-weak-overlap/coverage_floor/direct_moderate exact coverage_floor=2000.0 | 5 | citation_no_positive |
| RZ02 | case riesz-direct/interval_calibration/dl_mar__D-sieve_ate_n4000__declared exact interval_calibration=4000.0 | 3 | citation_no_positive |
| RZ03 | case riesz-direct/interval_calibration/dl_mtp__D-sieve_smooth_n4000__declared exact interval_calibration=4000.0 | 3 | — |
| G01 | case canonical-ltmle/censored_end_of_study exact primary=2000<br>case full-refit-bootstrap-and-derived-contrasts/ratio_end_of_study unresolved —<br>band canonical-ltmle/simultaneous_coverage/regimens__simultaneous_band exact simultaneous_coverage=2000 | 17 | case_unresolved |
| G02 | case canonical-ltmle-crossfit/censored_end_of_study exact primary=2000<br>case full-refit-bootstrap-and-derived-contrasts/boot_crossfit unresolved — | 17 | case_unresolved, no_case_citation_overlap |
| G03 | case weighted-ltmle/selected_censored_end_of_study exact primary=2000 | 1 | no_case_citation_overlap |
| G04 | case weighted-ltmle-crossfit/selected_censored_end_of_study exact primary=2000 | 1 | no_case_citation_overlap |
| G05.cross_fitted | case clustered-cross-fitted-ltmle/clustered_end_of_study exact primary=4000<br>band clustered-cross-fitted-ltmle/simultaneous_coverage/clustered_regimens__simultaneous_band exact simultaneous_coverage=4000 | 4 | — |
| G05.in_sample | case full-refit-bootstrap-and-derived-contrasts/boot_clustered unresolved — | 1 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| G06 | case clustered-few-cluster-tmle/few_unequal_informative_j20 exact primary=200 | 4 | no_case_citation_overlap |
| G07 | case few-cluster-cross-fitted-ltmle/few_equal_j20 exact primary=800 | 4 | no_case_citation_overlap |
| G08.in_sample | case default-simultaneous-bands/categorical_ltmle stem simultaneous_coverage=2000<br>case band-t-reference/categorical_ltmle stem simultaneous_coverage=2000/8000<br>case band-t-reference/categorical_ltmle_n8000 stem simultaneous_coverage=8000<br>case canonical-categorical-ltmle/categorical_end_of_study exact primary=2000<br>case stochastic-categorical-ltmle/categorical_policy_end_of_study exact primary=2000<br>band stochastic-categorical-ltmle/simultaneous_coverage/primary__simultaneous_band exact simultaneous_coverage=2000<br>t_band band-t-reference/simultaneous_coverage/categorical_ltmle__t_band exact simultaneous_coverage=2000<br>t_band band-t-reference/simultaneous_coverage/categorical_ltmle_n8000__t_band exact simultaneous_coverage=8000 | 5 | case_stem, no_case_citation_overlap, study_unattached |
| G08.cross_fitted | case band-t-reference/categorical_ltmle_crossfit stem simultaneous_coverage=2000<br>case canonical-categorical-ltmle-crossfit/categorical_end_of_study exact primary=2000<br>case stochastic-categorical-ltmle/crossfit stem crossfit_overfitting=1000<br>t_band band-t-reference/simultaneous_coverage/categorical_ltmle_crossfit__t_band exact simultaneous_coverage=2000 | 5 | case_stem, no_case_citation_overlap |
| G10.continuous | case longitudinal-mtp/mtp_continuous exact primary=2000<br>case mtp-boundaries/boundaries_ltmle exact primary=5000<br>case mtp-policy-variance/p4_ltmle__option exact policy_calibration=4000<br>band longitudinal-mtp/simultaneous_coverage/primary__simultaneous_band exact simultaneous_coverage=2000<br>policy_weighted mtp-policy-variance/policy_calibration/p4_ltmle__option exact policy_calibration=4000<br>policy_weighted mtp-policy-variance/policy_variance/boundaries_ltmle_p4__ey__option exact policy_variance=5000<br>policy_weighted mtp-policy-variance/policy_variance/boundaries_ltmle_p4__ate__option exact policy_variance=5000 | 17 | — |
| G10.continuous_cross_fitted | case longitudinal-mtp/mtp_continuous_crossfit exact primary=2000 | 6 | no_case_citation_overlap |
| G10.categorical | case longitudinal-mtp/mtp_categorical exact primary=2000 | 6 | no_case_citation_overlap |
| G10.rr_tilt | case longitudinal-mtp/rr_tilt exact primary=2000 | 6 | no_case_citation_overlap |
| G10.continuous_atoms | case mtp-boundaries/atom_ltmle exact primary=5000 | 6 | no_case_citation_overlap |
| G11 | case canonical-ltmle-survival/censored_survival_curve exact primary=2000<br>band canonical-ltmle-survival/simultaneous_coverage/all_reported__simultaneous_band exact simultaneous_coverage=2000<br>band canonical-ltmle-survival/simultaneous_coverage/curve_always__simultaneous_band exact simultaneous_coverage=2000 | 3 | — |
| G11.nodes4 | case full-refit-bootstrap-and-derived-contrasts/derived_survival unresolved — | 4 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| G12 | case canonical-ltmle-survival-crossfit/censored_survival_curve exact primary=2000 | 3 | no_case_citation_overlap |
| G12.nodes4 | case full-refit-bootstrap-and-derived-contrasts/derived_crossfit unresolved — | 2 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| G13.in_sample | case canonical-ltmle-competing/censored_competing_risk_curve exact primary=4000<br>band canonical-ltmle-competing/simultaneous_coverage/all_reported__simultaneous_band exact simultaneous_coverage=32000<br>band canonical-ltmle-competing/simultaneous_coverage/curve_always__simultaneous_band exact simultaneous_coverage=32000 | 2 | no_case_citation_overlap |
| G13.cross_fitted | case canonical-ltmle-competing-crossfit/censored_competing_risk_curve exact primary=4000 | 2 | no_case_citation_overlap |
| G14.survival | case point-treatment-survival/survival exact primary=2000<br>band point-treatment-survival/simultaneous_coverage/all_reported__simultaneous_band exact simultaneous_coverage=2000 | 10 | no_case_citation_overlap |
| G14.competing | case point-treatment-survival/competing exact primary=2000 | 1 | no_case_citation_overlap |
| G14.three_arm | case point-treatment-survival/three_arm_t3 stem interval_calibration=2000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G14.continuous_time | case point-treatment-survival/continuous_t4 stem interval_calibration=2000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G14.end_of_study | case point-treatment-survival/end_of_study stem interval_calibration=2000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G15 | case point-treatment-survival/weighted_t5 stem — | 0 | case_no_positive, case_stem, citation_no_positive, no_case_citation_overlap, no_exact_positive, study_unattached |
| G16 | case point-treatment-survival/clustered_t5 stem clustered_inference=2000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G17.survival | case point-treatment-survival-crossfit/survival exact primary=2000<br>band point-treatment-survival-crossfit/simultaneous_coverage/all_reported__simultaneous_band exact simultaneous_coverage=2000 | 4 | no_case_citation_overlap |
| G17.three_arm | case point-treatment-survival-crossfit/three_arm exact primary=2000 | 0 | citation_no_positive, no_case_citation_overlap |
| G18.stochastic | case point-treatment-survival-policies/policy exact primary=2000 | 1 | no_case_citation_overlap |
| G18.policy | case point-treatment-survival-policies/mtp exact primary=2000 | 1 | no_case_citation_overlap |
| G30.survival | case point-survival-hazard/survival exact primary=2000<br>case point-survival-curve/survival_t5_per_horizon unresolved —<br>band point-survival-hazard/simultaneous_coverage/all_reported__simultaneous_band exact simultaneous_coverage=2000 | 20 | case_unresolved, no_case_citation_overlap |
| G30.competing | case point-survival-hazard/competing exact primary=2000 | 1 | no_case_citation_overlap |
| G31.survival | case point-survival-curve/survival_t5 stem double_robustness=2000 interval_calibration=2000 power=2000 root_n_and_efficiency=2000/8000 root_n_rate=8000 targeting_necessity=2000<br>band point-survival-curve/simultaneous_coverage/all_reported__simultaneous_band exact simultaneous_coverage=2000<br>band point-survival-curve/simultaneous_coverage/curve_arm0__simultaneous_band exact simultaneous_coverage=2000<br>band point-survival-curve/simultaneous_coverage/curve_arm1__simultaneous_band exact simultaneous_coverage=2000 | 10 | case_stem, no_case_citation_overlap |
| G31.competing | case point-survival-curve/competing_t4 stem interval_calibration=2000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G31.three_arm | case point-survival-curve/rule_t3 stem interval_calibration=2000 | 2 | case_stem, no_case_citation_overlap, no_exact_positive |
| G31.weighted | case point-survival-curve/weighted_t5 stem interval_calibration=2000 | 2 | case_stem, no_case_citation_overlap, no_exact_positive |
| G31.weighted_per_horizon | case point-survival-curve/weighted_t5_per_horizon stem interval_calibration=2000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G31.clustered | case point-survival-curve/clustered_t5 stem clustered_inference=2000 | 2 | case_stem, no_case_citation_overlap, no_exact_positive |
| G31.clustered_per_horizon | case point-survival-curve/clustered_t5_per_horizon stem clustered_inference=2000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G31.isotonic | case point-survival-curve/isotonic_t2 stem interval_calibration=2000<br>case isotonic-binding/interval_calibration/projected_t1__correctly_specified exact interval_calibration=2000 | 3 | case_stem |
| G32.survival | case point-survival-curve-crossfit/survival_t5 stem double_robustness=2000 interval_calibration=2000<br>band point-survival-curve-crossfit/simultaneous_coverage/all_reported__simultaneous_band exact simultaneous_coverage=2000<br>band point-survival-curve-crossfit/simultaneous_coverage/curve_arm0__simultaneous_band exact simultaneous_coverage=2000<br>band point-survival-curve-crossfit/simultaneous_coverage/curve_arm1__simultaneous_band exact simultaneous_coverage=2000 | 5 | case_stem, no_case_citation_overlap |
| G32.survival_per_horizon | case point-survival-curve-crossfit/survival_t5_per_horizon stem interval_calibration=2000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G32.competing | case point-survival-curve-crossfit/competing_t4 stem interval_calibration=2000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G19 | case longitudinal-msm/censored_regimen_projection exact primary=2500 | 2 | no_case_citation_overlap |
| G20 | case cross-fitted-longitudinal-msm/cross_fitted_regimen_projection exact primary=2500<br>band cross-fitted-longitudinal-msm/simultaneous_coverage/cross_fitted_msm__simultaneous_band exact simultaneous_coverage=2500 | 3 | no_case_citation_overlap |
| G21 | case known-node-mechanisms/smart_q_correct exact primary=2000 | 0 | — |
| G27 | case longitudinal-repeated-outcome/censored_repeated_outcome exact primary=3000<br>band longitudinal-repeated-outcome/simultaneous_coverage/all_reported__simultaneous_band exact simultaneous_coverage=8000 | 28 | — |
| G37.in_sample | case longitudinal-repeated-ipsi/in_sample unresolved —<br>band longitudinal-repeated-ipsi/simultaneous_coverage/all_reported__simultaneous_band exact simultaneous_coverage=8000 | 25 | case_unresolved |
| G37.cross_fitted | case longitudinal-repeated-ipsi/crossfit unresolved — | 25 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| G37.bounded | case longitudinal-repeated-ipsi/continuous unresolved — | 25 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| G23.in_sample | case longitudinal-sdr/sdr_end_of_study exact primary=2000 | 8 | no_case_citation_overlap |
| G23.cross_fitted | case band-t-reference/six_regimens stem simultaneous_coverage=2000<br>case longitudinal-sdr/sdr_end_of_study_crossfit exact primary=2000<br>band longitudinal-sdr/simultaneous_coverage/six_regimens__simultaneous_band exact simultaneous_coverage=2000<br>t_band band-t-reference/simultaneous_coverage/six_regimens__t_band exact simultaneous_coverage=2000 | 8 | case_stem, no_case_citation_overlap |
| G24.survival.in_sample | case longitudinal-sdr/sdr_survival exact primary=2000 | 1 | no_case_citation_overlap |
| G24.survival.cross_fitted | case longitudinal-sdr/survival stem interval_calibration=2000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G24.competing | case longitudinal-sdr/competing stem interval_calibration=2000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G24.mtp.in_sample | case longitudinal-sdr/sdr_mtp exact primary=2000<br>case mtp-boundaries/boundaries_sdr exact primary=5000<br>case mtp-policy-variance/p4_sdr__option exact policy_calibration=4000<br>policy_weighted mtp-policy-variance/policy_calibration/p4_sdr__option exact policy_calibration=4000<br>policy_weighted mtp-policy-variance/policy_variance/boundaries_sdr_p4__ey__option exact policy_variance=5000<br>policy_weighted mtp-policy-variance/policy_variance/boundaries_sdr_p4__ate__option exact policy_variance=5000 | 1 | — |
| G24.mtp.in_sample_atoms | case mtp-boundaries/atom_sdr exact primary=5000 | 1 | — |
| G24.mtp.cross_fitted | case longitudinal-sdr/mtp stem interval_calibration=2000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G24.policy.in_sample | case longitudinal-sdr/sdr_policy exact primary=2000 | 1 | no_case_citation_overlap |
| G24.policy.cross_fitted | case longitudinal-sdr/policy stem interval_calibration=2000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G24.msm | case longitudinal-sdr/msm stem interval_calibration=2000 | 2 | case_stem, no_case_citation_overlap, no_exact_positive |
| G25 | case longitudinal-sdr/weighted stem weighted_calibration=2000/2400 | 2 | case_stem, no_case_citation_overlap, no_exact_positive |
| G26.clusters_200 | case longitudinal-sdr/clusters_200 stem clustered_calibration=2000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G26.clusters_20 | case longitudinal-sdr/clusters_20 stem clustered_calibration=2000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G33.cross_fitted | case longitudinal-incremental/contrast_x2 stem interval_calibration=48000 mechanism_term_necessity=48000 root_n_and_efficiency=64000/96000 root_n_rate=96000 single_robustness=48000/96000 targeting_necessity=96000 type_i_error=4000<br>band longitudinal-incremental/simultaneous_coverage/nine_tilts__simultaneous_band exact simultaneous_coverage=5000 | 14 | case_stem |
| G33.in_sample | case longitudinal-incremental/contrast_x2_in_sample stem interval_calibration=48000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G33.known | case longitudinal-incremental/known_x2 stem interval_calibration=48000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G33.two_nodes | case longitudinal-incremental/no_positivity stem interval_calibration=48000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G34.in_sample | case longitudinal-incremental-dropout/dropout_contrast_x2_in_sample stem interval_calibration=48000 | 6 | case_stem, no_case_citation_overlap, no_exact_positive |
| G34.cross_fitted | case longitudinal-incremental-dropout/dropout_contrast_x2 stem interval_calibration=48000 | 7 | case_stem, no_case_citation_overlap, no_exact_positive |
| G34.survival.in_sample | case longitudinal-incremental-dropout/survival_contrast_x2_h3_in_sample stem interval_calibration=48000 | 16 | case_stem, no_case_citation_overlap, no_exact_positive |
| G34.survival.cross_fitted | case longitudinal-incremental-dropout/survival_grid stem simultaneous_coverage=48000<br>band longitudinal-incremental-dropout/simultaneous_coverage/survival_grid__simultaneous_band exact simultaneous_coverage=48000 | 17 | case_stem |
| G34.competing | case longitudinal-incremental-dropout/competing_contrast_x2_h3 stem — | 0 | case_no_positive, case_stem, citation_no_positive, no_case_citation_overlap, no_exact_positive, study_unattached |
| G34.msm | case longitudinal-incremental-dropout/msm_log_delta stem interval_calibration=48000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G34.weighted | case longitudinal-incremental-dropout/weighted_contrast_x0_5 stem interval_calibration=48000 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G34.clustered | case longitudinal-incremental-dropout/mean_x2__cluster_robust exact clustered_inference=8000 | 0 | — |
| G38.in_sample | case longitudinal-repeated-sdr/interval_calibration exact interval_calibration=32000/8000<br>band longitudinal-repeated-sdr/simultaneous_coverage/all_reported__simultaneous_band exact simultaneous_coverage=32000 | 0 | — |
| G38.cross_fitted | case longitudinal-repeated-sdr/interval_calibration exact interval_calibration=32000/8000 | 0 | — |
| G38.continuous | case longitudinal-repeated-sdr/interval_calibration exact interval_calibration=32000/8000 | 0 | — |
| G28.d2.gcomp | case sequential-baselines/d2_ice exact primary=8000 | 0 | — |
| G28.d2.ipw.hajek | case sequential-baselines/d2_hajek exact primary=8000 | 0 | — |
| G28.d2.ipw.horvitz_thompson | case sequential-baselines/d2_ht exact primary=8000 | 0 | — |
| G28.g.gcomp | case sequential-baselines/g_ice exact primary=8000 | 0 | — |
| G28.g.ipw.hajek | case sequential-baselines/g_hajek exact primary=8000 | 0 | — |
| G28.g.ipw.horvitz_thompson | case sequential-baselines/g_ht exact primary=8000 | 0 | — |
| G29.g1 | case parametric-gformula/nice_g1 stem interval_calibration=2000 root_n_and_efficiency=2000/4000/8000 root_n_rate=8000 | 9 | case_stem, citation_no_positive, no_case_citation_overlap, no_exact_positive |
| G29.g2_g5 | case parametric-gformula/nice_g2 stem interval_calibration=2000 monte_carlo_accounting=2000 root_n_and_efficiency=2000/4000/8000 root_n_rate=8000<br>case parametric-gformula/nice_g5 stem interval_calibration=2000 monte_carlo_accounting=2000 | 18 | case_stem, no_case_citation_overlap, no_exact_positive |
| G29.g3 | case parametric-gformula/nice_g3 stem interval_calibration=2000 root_n_and_efficiency=2000/4000/8000 root_n_rate=8000 | 9 | case_stem, no_case_citation_overlap, no_exact_positive |
| G29.g4 | case parametric-gformula/nice_g4 stem interval_calibration=2000 monte_carlo_accounting=2000 root_n_and_efficiency=2000/4000/8000 root_n_rate=8000 | 9 | case_stem, no_case_citation_overlap, no_exact_positive |
| G42.two_nodes | case structural-nested-mean/s2 exact primary=2000<br>case structural-nested-mean-repeated/s2_k5 unresolved — | 95 | case_unresolved, no_case_citation_overlap |
| G42.three_nodes | case structural-nested-mean/s3 exact primary=2000 | 6 | no_case_citation_overlap |
| G42.categorical | case structural-nested-mean/k exact primary=2000 | 13 | no_case_citation_overlap |
| G42.dose | case structural-nested-mean/c exact primary=2000 | 11 | no_case_citation_overlap |
| G42.covariate_feature | case structural-nested-mean/l exact primary=2000<br>case structural-nested-mean-repeated/l_k5 unresolved — | 12 | case_unresolved, no_case_citation_overlap |
| G42.weighted | case structural-nested-mean/s2w exact primary=2000 | 4 | no_case_citation_overlap |
| G42.clustered | case structural-nested-mean/s2c exact primary=2000 | 4 | no_case_citation_overlap |
| G42.repeated | case structural-nested-mean-repeated/s2 exact primary=2000 | 100 | citation_no_positive, no_case_citation_overlap |
| G42.repeated_covariate_feature | case structural-nested-mean-repeated/l exact primary=2000 | 24 | citation_no_positive, no_case_citation_overlap |
| G35.density | case vector-mtp/longitudinal_vector_mixed exact primary=2000 | 1 | — |
| G35.classifier | case vector-mtp/longitudinal_vector_classifier__correctly_specified exact interval_calibration=2000 | 0 | — |
| G36.density | case vector-mtp/longitudinal_vector_ordered_density__correctly_specified exact interval_calibration=2000 | 0 | — |
| G36.classifier | case vector-mtp/longitudinal_vector_ordered_classifier exact primary=2000 | 1 | — |
| G39.ltmle.tau2 | case mtp-pricing/pricing_ltmle_tau2 exact primary=5000<br>case mtp-policy-variance/pricing_ltmle_tau2__option unresolved —<br>policy_weighted mtp-policy-variance/policy_variance/pricing_ltmle_tau2__ey__option exact policy_variance=5000<br>policy_weighted mtp-policy-variance/policy_variance/pricing_ltmle_tau2__ate__option exact policy_variance=5000 | 2 | case_unresolved |
| G39.sdr.tau2 | case mtp-pricing/pricing_sdr_tau2 exact primary=5000<br>case mtp-policy-variance/pricing_sdr_tau2__option unresolved —<br>policy_weighted mtp-policy-variance/policy_variance/pricing_sdr_tau2__ey__option exact policy_variance=5000<br>policy_weighted mtp-policy-variance/policy_variance/pricing_sdr_tau2__ate__option exact policy_variance=5000 | 0 | case_unresolved |
| G39.ltmle.tau3 | case mtp-pricing/pricing_ltmle_tau3 exact primary=5000 | 4 | — |
| G39.sdr.tau3 | case mtp-pricing/pricing_sdr_tau3 exact primary=5000 | 0 | — |
| G39.ltmle.tau3_cross_fitted | case mtp-pricing/crossfit_ltmle_learned_classifier_tau3__correctly_specified exact interval_calibration=2000 | 0 | — |
| G39.sdr.tau3_cross_fitted | case mtp-pricing/crossfit_sdr_learned_classifier_tau3__correctly_specified exact interval_calibration=2000 | 0 | — |
| G39.ltmle.tau3_revenue | case mtp-pricing/revenue_learned_classifier_tau3__correctly_specified exact interval_calibration=2000 | 0 | — |
| G39.ltmle.tau5 | case mtp-pricing/pricing_ltmle_tau5 exact primary=5000<br>case mtp-policy-variance/pricing_ltmle_tau5__option unresolved —<br>policy_weighted mtp-policy-variance/policy_variance/pricing_ltmle_tau5__ey__option exact policy_variance=5000<br>policy_weighted mtp-policy-variance/policy_variance/pricing_ltmle_tau5__ate__option exact policy_variance=5000 | 5 | case_unresolved |
| G39.sdr.tau5 | case mtp-pricing/pricing_sdr_tau5 exact primary=5000<br>case mtp-policy-variance/pricing_sdr_tau5__option unresolved —<br>policy_weighted mtp-policy-variance/policy_variance/pricing_sdr_tau5__ey__option exact policy_variance=5000<br>policy_weighted mtp-policy-variance/policy_variance/pricing_sdr_tau5__ate__option exact policy_variance=5000 | 2 | case_unresolved |
| G39.ltmle.tau3_cross_fitted_censored | case mtp-pricing-censored/censored_crossfit_ltmle_tau3__correctly_specified exact interval_calibration=2400 | 1 | — |
| G39.sdr.tau3_cross_fitted_censored | case mtp-pricing-censored/censored_crossfit_sdr_tau3__correctly_specified exact interval_calibration=2400 | 1 | — |
| G40.tau2 | case mtp-pricing/up_learned_density_tau2__correctly_specified exact — | 0 | case_no_positive, citation_no_positive, no_case_citation_overlap, no_exact_positive, study_unattached |
| G40.tau3 | case mtp-pricing/up_learned_density_tau3__correctly_specified exact — | 0 | case_no_positive, citation_no_positive, no_case_citation_overlap, no_exact_positive, study_unattached |
| G40.tau5 | case mtp-pricing/up_learned_density_tau5__correctly_specified exact interval_calibration=2000 | 0 | — |
| G41.ltmle | case mtp-tuning/population_quantile_ltmle exact primary=2000 | 2 | — |
| G41.sdr | case mtp-tuning/population_quantile_sdr exact primary=2000 | 0 | — |
| G41.ltmle_cross_fitted | case mtp-tuning/population_dose_quantile_crossfit_tau2__correctly_specified exact interval_calibration=2000 | 2 | — |
| G41.ltmle_cross_fitted_classifier | case mtp-tuning/population_dose_quantile_crossfit_classifier_tau2__correctly_specified exact interval_calibration=2000 | 0 | — |
| G41.ltmle_atoms | case mtp-tuning-extensions/interval_calibration/population_quantile_atoms__correctly_specified exact interval_calibration=2000 | 2 | — |
| G41.ltmle_cross_fitted_atoms | case mtp-tuning-extensions/interval_calibration/fold_average_quantile_atoms__correctly_specified exact interval_calibration=2000 | 0 | — |
| G41.ltmle_cross_fitted_fitted | case mtp-tuning-extensions/interval_calibration/fold_average_fitted__correctly_specified exact interval_calibration=2000 | 0 | — |
| G41.ltmle_cross_fitted_stopping | case mtp-tuning-extensions/interval_calibration/fold_average_stopping__correctly_specified exact interval_calibration=2000 | 0 | — |
| G41.ltmle_repeated_classifier | case mtp-tuning-extensions/interval_calibration/population_quantile_repeats__correctly_specified exact interval_calibration=2000 | 0 | — |
| G44.law_d.tmle | case longitudinal-repeated-crossfit/law_d_ltmle exact primary=8000<br>band longitudinal-repeated-crossfit/simultaneous_coverage/d_ltmle__simultaneous_band exact simultaneous_coverage=8000 | 14 | — |
| G44.law_d.sdr | case longitudinal-repeated-crossfit/law_d_sdr exact primary=8000<br>band longitudinal-repeated-crossfit/simultaneous_coverage/d_sdr__simultaneous_band exact simultaneous_coverage=8000 | 14 | — |
| G44.law_s | case longitudinal-repeated-crossfit/law_s exact primary=8000<br>band longitudinal-repeated-crossfit/simultaneous_coverage/s_ltmle__simultaneous_band exact simultaneous_coverage=8000 | 14 | — |
| G44.law_c | case longitudinal-repeated-crossfit/law_c exact primary=8000<br>band longitudinal-repeated-crossfit/simultaneous_coverage/c_ltmle__simultaneous_band exact simultaneous_coverage=8000 | 14 | — |
| G44.law_m | case longitudinal-repeated-crossfit/law_m exact primary=8000<br>band longitudinal-repeated-crossfit/simultaneous_coverage/m_ltmle__simultaneous_band exact simultaneous_coverage=8000 | 14 | — |
| G44.law_i | case longitudinal-repeated-crossfit/law_i unresolved —<br>band longitudinal-repeated-crossfit/simultaneous_coverage/i_ipsi__simultaneous_band exact simultaneous_coverage=80000 | 19 | case_unresolved |
| G45.mean_model | case survival-node-bounds/mean_model exact primary=2000 | 6 | no_case_citation_overlap |
| G45.hazard_model | case survival-node-bounds/hazard_model exact primary=2000 | 4 | no_case_citation_overlap |
| G43.cross_fitted | case categorical-incremental/longitudinal_dropout_contrast_t_a stem interval_calibration=16000 | 6 | case_stem, no_case_citation_overlap, no_exact_positive |
| G43.complete | case categorical-incremental/longitudinal_contrast_t_a stem interval_calibration=16000 | 6 | case_stem, no_case_citation_overlap, no_exact_positive |
| G46.tmle.binary_k3 | case long-horizon-ltmle/binary_k3 exact primary=4000 | 0 | — |
| G46.tmle.binary_k4 | case long-horizon-ltmle/binary_k4 exact primary=16000 | 0 | — |
| G46.tmle.binary_k5 | case long-horizon-ltmle/binary_k5 exact primary=76000<br>case long-horizon-ltmle/k5__simultaneous_band exact simultaneous_coverage=76000<br>band long-horizon-ltmle/simultaneous_coverage/k5__simultaneous_band exact simultaneous_coverage=76000 | 2 | — |
| G46.tmle.binary_k5_msm | case long-horizon-ltmle/binary_k5_msm exact primary=96000 | 0 | — |
| G46.tmle.categorical_k3 | case long-horizon-categorical-ltmle/categorical_k3 exact primary=28000 | 0 | — |
| G46.tmle.categorical_k4 | case long-horizon-categorical-ltmle/categorical_k4 exact primary=128000<br>case long-horizon-categorical-ltmle/categorical_k4_high exact primary=108000<br>case long-horizon-categorical-ltmle/categorical_k4_static exact primary=124000 | 0 | — |
| G46.tmle.categorical_k5 | case long-horizon-categorical-ltmle/categorical_k5 exact primary=116000<br>case long-horizon-categorical-ltmle/categorical_k5_mix exact primary=96000<br>case long-horizon-categorical-ltmle/categorical_k5_static exact primary=124000<br>case long-horizon-categorical-ltmle/categorical_k5_switch exact primary=72000<br>case long-horizon-categorical-ltmle/categorical_k5_high exact primary=64000<br>case long-horizon-categorical-ltmle/k5__simultaneous_band exact simultaneous_coverage=64000 | 8 | — |
| G46.tmle.categorical_k5_crossfit | case long-horizon-categorical-ltmle/categorical_k5_crossfit exact primary=116000 | 0 | — |
| G46.sdr.sdr_binary_k3 | case long-horizon-sdr/sdr_binary_k3 exact primary=4000 | 0 | — |
| G46.sdr.sdr_binary_k4 | case long-horizon-sdr/sdr_binary_k4 exact primary=16000 | 0 | — |
| G46.sdr.sdr_binary_k5 | case long-horizon-sdr/sdr_binary_k5 exact primary=76000 | 0 | — |
| G46.sdr.sdr_categorical_k5 | case long-horizon-sdr/sdr_categorical_k5 exact primary=116000<br>case long-horizon-sdr/sdr_categorical_k5_mix exact primary=96000<br>case long-horizon-sdr/sdr_categorical_k5_static exact primary=124000<br>case long-horizon-sdr/sdr_categorical_k5_switch exact primary=72000<br>case long-horizon-sdr/sdr_categorical_k5_high exact primary=64000<br>case long-horizon-sdr/sdr_policy_k5 exact primary=44000<br>case long-horizon-sdr/sdr_policy_k5_mix exact primary=96000<br>case long-horizon-sdr/sdr_policy_k5_taper exact primary=76000 | 8 | — |
| G46.sdr.sdr_categorical_k5_crossfit | case long-horizon-sdr/sdr_categorical_k5_crossfit exact primary=116000 | 0 | — |
| G46.sdr.sdr_categorical_k3 | case long-horizon-sdr/categorical_respond_vs_ref__k3__known_mechanism exact interval_calibration=4000 | 0 | — |
| G46.sdr.sdr_categorical_k4 | case long-horizon-sdr/categorical_respond_vs_ref__k4__known_mechanism exact interval_calibration=12000<br>case long-horizon-sdr/respond_vs_ref__k4__n_4000 exact — | 0 | case_no_positive, citation_no_positive |
| G46.tmle.categorical_k5_learned | case long-horizon-categorical-ltmle/third_arm__k5__binary_complement exact — | 0 | case_no_positive, citation_no_positive, no_case_citation_overlap, no_exact_positive, study_unattached |
| G46.sdr.sdr_categorical_k5_learned | case long-horizon-sdr/third_arm__k5__binary_complement exact — | 0 | case_no_positive, citation_no_positive, no_case_citation_overlap, no_exact_positive, study_unattached |
| G47 | case learned-regimen-ltmle/two_node exact primary=2000 | 5 | — |
| G47.three_node | case learned-regimen-ltmle-three-node/three_node exact primary=3200<br>case learned-regimen-ltmle-three-node-adaptive/adaptive_three_node exact primary=3200 | 6 | — |
| G48.in_sample | case eliminated-competing-events/ltmle_time_varying exact primary=16000 | 10 | citation_no_positive |
| G48.cross_fitted | case eliminated-competing-events/ltmle_time_varying_crossfit exact primary=16000 | 0 | — |
| G48.hazard | case eliminated-competing-events/hazard_held_baseline exact primary=16000 | 2 | citation_no_positive |
| G49.in_sample | case separable-effects/in_sample exact primary=16000 | 4 | — |
| G49.cross_fitted | case separable-effects/cross_fitted exact primary=16000 | 1 | — |
| G50.in_sample | case survival-ctmle/or15_qcorrect exact point_only=1000 | 12 | — |
| G50.cross_fitted | case survival-ctmle/or10_qcorrect_crossfit exact point_only=1000 | 0 | — |
| G51.estimated | case survival-dr-tmle/both_1k exact primary=1000 | 9 | — |
| G51.declared | case survival-dr-tmle/known_1k exact primary=1000 | 6 | — |
| G60.survival | case hazard-msm/survival exact primary=2000<br>band hazard-msm/simultaneous_coverage/survival_logit_coefficients__simultaneous_band exact simultaneous_coverage=2000 | 26 | — |
| G60.competing | case hazard-msm/competing exact primary=2000 | 9 | — |
| G61.levels | case hazard-mtp/levels exact primary=2000<br>band hazard-mtp/simultaneous_coverage/levels_curve__simultaneous_band exact simultaneous_coverage=2000 | 15 | — |
| G61.density | case hazard-mtp/gaussian_density exact primary=2000<br>band hazard-mtp/simultaneous_coverage/gaussian_density_curve__simultaneous_band exact simultaneous_coverage=2000 | 5 | — |
| G61.classifier | case hazard-mtp/gaussian_classifier exact primary=2000 | 3 | — |
| G61.cross_fitted | case hazard-mtp/gaussian_crossfit stem double_robustness=2000 interval_calibration=2000 | 3 | case_stem, no_case_citation_overlap, no_exact_positive |
| G61.vector | case hazard-mtp/vector exact primary=2000 | 3 | — |
| G64 | case known-mechanism-sample-weights/ltmle_sample unresolved — | 2 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| G67.linearized_in_sample_brr | case replicate-weight-ltmle/L31 stem replicate_variance=2480 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G67.linearized_in_sample_jkn | case replicate-weight-ltmle/L31 stem replicate_variance=2480 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G67.refit_in_sample_brr | case replicate-weight-ltmle/L31 stem replicate_variance=2480 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G67.refit_in_sample_jkn | case replicate-weight-ltmle/L31 stem replicate_variance=2480 | 1 | case_stem, no_case_citation_overlap, no_exact_positive |
| G62.three_node | case hazard-multinode/base exact primary=2000<br>band hazard-multinode/simultaneous_coverage/base_curve__simultaneous_band exact simultaneous_coverage=2000 | 20 | no_case_citation_overlap |
| G62.four_node | case hazard-multinode/four exact primary=2000<br>band hazard-multinode/simultaneous_coverage/four_curve__simultaneous_band exact simultaneous_coverage=2000 | 5 | no_case_citation_overlap |
| G62.msm | case hazard-multinode/msm exact primary=2000 | 4 | no_case_citation_overlap |
| G63.held.in_sample | case hazard-time-varying/one_cause exact primary=2000<br>band hazard-time-varying/simultaneous_coverage/one_cause_curve__simultaneous_band exact simultaneous_coverage=2000 | 16 | no_case_citation_overlap |
| G63.held.competing | case hazard-time-varying/competing exact primary=2000<br>band hazard-time-varying/simultaneous_coverage/competing_curve__simultaneous_band exact simultaneous_coverage=2000 | 3 | no_case_citation_overlap |
| G63.held.mtp | case hazard-time-varying/three_arm exact primary=2000 | 3 | no_case_citation_overlap |
| G63.held.cross_fitted | case hazard-time-varying/crossfit stem interval_calibration=2000 | 2 | case_stem, no_case_citation_overlap, no_exact_positive |
| G63.multinode.in_sample | case hazard-time-varying-multinode/multinode exact primary=2000<br>band hazard-time-varying-multinode/simultaneous_coverage/multinode_curve__simultaneous_band exact simultaneous_coverage=2000 | 26 | — |
| G63.multinode.cross_fitted | case hazard-time-varying-multinode/crossfit stem interval_calibration=2000 | 2 | case_stem, no_case_citation_overlap, no_exact_positive |
| G55.scaled_var.end_of_study | case option-stopping-ltmle/interval_calibration/l3_sv_newton__widened exact interval_calibration=2000 | 0 | — |
| G55.scaled_var.survival | case option-stopping-ltmle/interval_calibration/l4_sv_one_step__widened exact interval_calibration=2000 | 0 | — |
| G55.sample_size.end_of_study | case option-stopping-ltmle/interval_calibration/l3_ss_newton__widened exact interval_calibration=2000 | 0 | — |
| G55.sample_size.survival | case option-stopping-ltmle/interval_calibration/l4_ss_one_step__widened exact interval_calibration=2000 | 0 | — |
| G56.ltmle.in_sample | case option-ratio-trim/ltmle_in_sample_right_trim95 unresolved — | 1 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| G56.ltmle.cross_fitted | case option-ratio-trim/ltmle_stacked_right_trim95 unresolved — | 1 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| G56.sdr.in_sample | case option-ratio-trim/sdr_in_sample_right_trim95 unresolved — | 1 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| G56.sdr.cross_fitted | case option-ratio-trim/sdr_stacked_right_trim95 unresolved — | 1 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| G65.iterative.in_sample | case option-ratio-trim-hazard/iterative_in_sample_right_trim95 stem — | 2 | case_no_positive, case_stem, no_case_citation_overlap, no_exact_positive |
| G65.iterative.cross_fitted | case option-ratio-trim-hazard/iterative_stacked_right_trim95 stem — | 2 | case_no_positive, case_stem, no_case_citation_overlap, no_exact_positive |
| G65.one_step.in_sample | case option-ratio-trim-hazard/one_step_in_sample_right_trim95 stem — | 2 | case_no_positive, case_stem, no_case_citation_overlap, no_exact_positive |
| G65.one_step.cross_fitted | case option-ratio-trim-hazard/one_step_stacked_right_trim95 stem — | 2 | case_no_positive, case_stem, no_case_citation_overlap, no_exact_positive |
| G57 | case option-markov-order/lf1_order1 unresolved — | 4 | case_unresolved, no_case_citation_overlap, no_exact_positive |
| G66.end_of_study.two_nodes | case blip-projection/p_cf stem simultaneous_coverage=4000 | 6 | case_stem, no_case_citation_overlap, no_exact_positive |
| G66.end_of_study.categorical | case blip-projection/k_cf stem simultaneous_coverage=4000 | 9 | case_stem, no_case_citation_overlap, no_exact_positive |
| G66.end_of_study.three_nodes | case blip-projection/s_cf stem simultaneous_coverage=4000 | 8 | case_stem, no_case_citation_overlap, no_exact_positive |
| G66.pre_node_censoring.three_nodes | case blip-projection/q_cf stem simultaneous_coverage=16000 | 8 | case_stem, no_case_citation_overlap, no_exact_positive |
| G66.pre_node_censoring.two_nodes | case blip-projection/n_sl stem simultaneous_coverage=4000 | 6 | case_stem, no_case_citation_overlap, no_exact_positive |
| G66.survival | case blip-projection/v_cf stem simultaneous_coverage=16000 | 6 | case_stem, no_case_citation_overlap, no_exact_positive |
| RZ04 | case riesz-regimen/interval_calibration/A-both_contrast_n2000__declared exact interval_calibration=2000.0 | 14 | — |
| RZ05 | case riesz-regimen/interval_calibration/D-both_contrast_n2000__declared exact interval_calibration=2000.0 | 14 | — |
| G68 | case deep-ltmle-stack/risk_always_t5__stacked_initial exact standardized_bias=2000 | 8 | citation_no_positive |
