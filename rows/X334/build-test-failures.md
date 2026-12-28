# X334: tests that the first build breaks

Library commit `ffab8a242`, Python 3.13, Windows, lean checkout. 230 test files that name the interval, variance or covariance readers ran. Failures from absent study data are left out. The 311 tests below fail on that commit and pass on its base `ad1a0f395` with the base's own tests.

| Tests | First error | Where |
| --- | --- | --- |
| 163 | `IndexError`: index 0 or 1 is out of bounds for axis 1 with size 0 | `longitudinal/estimator.py:6090`, `_regimen_record`, called from `_estimates` |
| 101 | `ValueError`: this treatment mechanism was never fitted | `estimators/_nuisance.py:367`, `bounded` (first read at line 432) |
| 8 | `KeyError`: arm nan is not one of the arms | `estimators/_nuisance.py:305`, called from `_point_records`, `estimators/tmle.py:12499` |
| 39 | assertions, most of them a label that reads `experimental` where the test expects `supported` | see the list |

## The tests

- `tests/unit/test_arm_leverage.py::test_a_riesz_fit_takes_the_label_without_a_count`
- `tests/unit/test_attributable_mar_stack.py::TestEachCoordinateIsTheShippedEstimator::test_every_arm_mean_of_a_three_arm_fit_is_the_arm_only_fit[in-sample]`
- `tests/unit/test_attributable_mar_stack.py::TestEachCoordinateIsTheShippedEstimator::test_every_arm_mean_of_a_three_arm_fit_is_the_arm_only_fit[stacked]`
- `tests/unit/test_attributable_mar_stack.py::TestEachCoordinateIsTheShippedEstimator::test_the_joint_ey_obs_is_the_scalar_fit[in-sample]`
- `tests/unit/test_attributable_mar_stack.py::TestEachCoordinateIsTheShippedEstimator::test_the_joint_ey_obs_is_the_scalar_fit[stacked]`
- `tests/unit/test_attributable_mar_stack.py::TestEachCoordinateIsTheShippedEstimator::test_the_joint_ey_obs_is_the_scalar_fit_with_weights_or_clusters[id]`
- `tests/unit/test_attributable_mar_stack.py::TestEachCoordinateIsTheShippedEstimator::test_the_joint_ey_obs_is_the_scalar_fit_with_weights_or_clusters[weights]`
- `tests/unit/test_attributable_mar_stack.py::TestTheStackedCovarianceRule::test_the_scalar_stacked_fit_keeps_the_second_moment`
- `tests/unit/test_attributable_mar_stack.py::TestTheStackedCovarianceRule::test_the_two_rules_satisfy_the_exact_relation`
- `tests/unit/test_boundary_node_variance.py::test_a_bootstrap_that_ignores_the_node_is_caught`
- `tests/unit/test_boundary_node_variance.py::test_a_clustered_contrast_sums_both_regimens_inside_each_unit`
- `tests/unit/test_boundary_node_variance.py::test_a_clustered_node_counts_clusters_and_sums_within_them[iterated_mean-unit_weights]`
- `tests/unit/test_boundary_node_variance.py::test_a_clustered_node_counts_clusters_and_sums_within_them[iterated_mean-weighted]`
- `tests/unit/test_boundary_node_variance.py::test_a_fit_outside_the_reach_keeps_the_constant_node_status[gcomp]`
- `tests/unit/test_boundary_node_variance.py::test_a_fit_outside_the_reach_keeps_the_constant_node_status[ipw]`
- `tests/unit/test_boundary_node_variance.py::test_a_fit_outside_the_reach_keeps_the_constant_node_status[isotonic]`
- `tests/unit/test_boundary_node_variance.py::test_a_fit_outside_the_reach_keeps_the_constant_node_status[repeats]`
- `tests/unit/test_boundary_node_variance.py::test_a_fit_outside_the_reach_keeps_the_constant_node_status[sdr]`
- `tests/unit/test_boundary_node_variance.py::test_a_fit_without_a_flagged_node_is_unchanged`
- `tests/unit/test_boundary_node_variance.py::test_a_fit_without_a_flagged_node_matches_the_pre_supplement_commit[iterated_mean]`
- `tests/unit/test_boundary_node_variance.py::test_a_ratio_weights_each_regimen_by_its_absolute_gradient`
- `tests/unit/test_boundary_node_variance.py::test_a_wrong_weight_in_the_coefficient_is_caught[clusters-omitted]`
- `tests/unit/test_boundary_node_variance.py::test_a_wrong_weight_in_the_coefficient_is_caught[clusters-squared]`
- `tests/unit/test_boundary_node_variance.py::test_a_wrong_weight_in_the_coefficient_is_caught[rows-omitted]`
- `tests/unit/test_boundary_node_variance.py::test_a_wrong_weight_in_the_coefficient_is_caught[rows-squared]`
- `tests/unit/test_boundary_node_variance.py::test_an_unclustered_static_contrast_adds_the_two_supplements`
- `tests/unit/test_boundary_node_variance.py::test_counting_every_row_moves_the_bound`
- `tests/unit/test_boundary_node_variance.py::test_counting_rows_in_a_clustered_fit_fails_the_clustered_witness`
- `tests/unit/test_boundary_node_variance.py::test_removing_the_supplement_returns_the_plugin_variance`
- `tests/unit/test_boundary_node_variance.py::test_the_all_ones_mirror_carries_its_term_through_a_contrast`
- `tests/unit/test_boundary_node_variance.py::test_the_band_leaves_a_supplemented_estimate_out_and_refuses_it_by_name`
- `tests/unit/test_boundary_node_variance.py::test_the_bootstrap_of_a_supplemented_estimate_is_a_diagnostic_and_leaves_the_band`
- `tests/unit/test_boundary_node_variance.py::test_the_frame_reports_both_variance_parts`
- `tests/unit/test_boundary_node_variance.py::test_the_range_logit_interval_carries_the_supplemented_variance`
- `tests/unit/test_boundary_node_variance.py::test_the_score_audit_keeps_the_curve_scale`
- `tests/unit/test_boundary_node_variance.py::test_the_supplement_is_the_binomial_bound_over_the_fitted_rows[1-iterated_mean-unit_weights]`
- `tests/unit/test_boundary_node_variance.py::test_the_supplement_is_the_binomial_bound_over_the_fitted_rows[1-iterated_mean-weighted]`
- `tests/unit/test_boundary_node_variance.py::test_the_supplement_is_the_binomial_bound_over_the_fitted_rows[2-iterated_mean-unit_weights]`
- `tests/unit/test_boundary_node_variance.py::test_the_supplement_is_the_binomial_bound_over_the_fitted_rows[2-iterated_mean-weighted]`
- `tests/unit/test_boundary_node_variance.py::test_two_flagged_nodes_add_inside_a_cluster_and_apart_on_rows[False]`
- `tests/unit/test_boundary_node_variance.py::test_two_flagged_nodes_add_inside_a_cluster_and_apart_on_rows[True]`
- `tests/unit/test_g14_width.py::test_live`
- `tests/unit/test_g14_width.py::test_other_views_and_removed_pairs`
- `tests/unit/test_hazard_mtp.py::test_the_influence_curve_is_the_iterated_mean_curve[categorical-spec0-zero-iterative]`
- `tests/unit/test_hazard_mtp.py::test_the_influence_curve_is_the_iterated_mean_curve[categorical-spec0-zero-one_step]`
- `tests/unit/test_hazard_mtp.py::test_the_weight_is_the_iterated_mean_clever_weight[categorical-density]`
- `tests/unit/test_influence_gateaux_attributable_mar.py::TestTheResponseScoreWitnesses::test_w1_the_natural_path_term_is_the_parent_term`
- `tests/unit/test_learned_rule_fold_covariance.py::test_a_fit_without_the_term_differs_in_the_variance_alone[stacked-ate_learned_rule[learned rule vs all]]`
- `tests/unit/test_learner_assessment_longitudinal.py::test_t1_learners_run_on_each_supported_real_fit[ltmle_held]`
- `tests/unit/test_learner_assessment_longitudinal.py::test_t1_learners_run_on_each_supported_real_fit[ltmle_restricted]`
- `tests/unit/test_learner_assessment_longitudinal.py::test_t2_a_share_one_refit_reproduces_each_supported_real_fit[ltmle_held]`
- `tests/unit/test_learner_assessment_longitudinal.py::test_t2_a_share_one_refit_reproduces_each_supported_real_fit[ltmle_restricted]`
- `tests/unit/test_learner_assessment_longitudinal.py::test_t8_the_movement_entries_on_each_supported_real_fit[ltmle_held]`
- `tests/unit/test_learner_assessment_longitudinal.py::test_t8_the_movement_entries_on_each_supported_real_fit[ltmle_restricted]`
- `tests/unit/test_longitudinal_negative_controls.py::TestFutureTreatment::test_a_held_design_has_no_later_treatment`
- `tests/unit/test_longitudinal_ratio_trim_hazard.py::TestTheObservedArmIdentity::test_the_hazard_weight_is_the_iterated_mean_weight[bounds0]`
- `tests/unit/test_longitudinal_ratio_trim_hazard.py::TestTheObservedArmIdentity::test_the_hazard_weight_is_the_iterated_mean_weight[bounds1]`
- `tests/unit/test_longitudinal_ratio_trim_hazard.py::TestTheObservedArmIdentity::test_the_hazard_weight_is_the_iterated_mean_weight[bounds2]`
- `tests/unit/test_longitudinal_ratio_trim_hazard.py::TestTheRecords::test_every_engine_files_the_iterated_mean_trim[backward]`
- `tests/unit/test_longitudinal_ratio_trim_hazard.py::TestTheRecords::test_every_engine_files_the_iterated_mean_trim[msm]`
- `tests/unit/test_longitudinal_ratio_trim_hazard.py::TestTheRecords::test_every_engine_files_the_iterated_mean_trim[mtp]`
- `tests/unit/test_longitudinal_ratio_trim_hazard.py::TestTheRecords::test_every_engine_files_the_iterated_mean_trim[shared]`
- `tests/unit/test_longitudinal_ratio_trim_hazard.py::TestTheRecords::test_the_support_frame_reports_the_trimmed_share_per_node`
- `tests/unit/test_longitudinal_ratio_trim_hazard.py::test_a_trimmed_held_fit_reads_its_support_row`
- `tests/unit/test_longitudinal_repeats.py::test_each_draw_carries_the_eliminated_cause[competing_learner]`
- `tests/unit/test_longitudinal_repeats.py::test_each_draw_carries_the_eliminated_cause[eliminate]`
- `tests/unit/test_longitudinal_repeats.py::test_each_draw_carries_the_x33_option[node_bounds]`
- `tests/unit/test_longitudinal_repeats.py::test_each_draw_carries_the_x33_option[ratio_trim]`
- `tests/unit/test_longitudinal_repeats.py::test_each_draw_reproduces_a_single_draw_fit[time_to_event]`
- `tests/unit/test_longitudinal_repeats.py::test_one_repeat_is_bit_for_bit_today[ltmle]`
- `tests/unit/test_longitudinal_repeats.py::test_one_repeat_is_bit_for_bit_today[sdr]`
- `tests/unit/test_longitudinal_repeats.py::test_repeats_on_a_hazard_or_projected_curve_are_computed_and_experimental[isotonic]`
- `tests/unit/test_longitudinal_repeats.py::test_time_to_event_study_repeats_reach_the_engine`
- `tests/unit/test_longitudinal_score_label.py::test_a_fit_that_met_its_declared_rule_keeps_its_label`
- `tests/unit/test_measured_targets.py::TestDerivedEstimates::test_a_contrast_is_experimental_even_where_it_rebuilds_a_measured_difference`
- `tests/unit/test_measured_targets.py::TestDerivedEstimates::test_the_evalue_reads_the_label_of_its_ratio`
- `tests/unit/test_measured_targets.py::TestDerivedEstimates::test_the_levels_a_contrast_records_are_checked_as_levels`
- `tests/unit/test_measured_targets.py::TestLaterReaders::test_a_replay_at_the_fitted_bound_reproduces_the_labels`
- `tests/unit/test_measured_targets.py::TestLaterReaders::test_a_replay_past_the_bound_states_both_reasons`
- `tests/unit/test_measured_targets.py::TestLaterReaders::test_the_figure_notes_name_the_measured_targets`
- `tests/unit/test_measured_targets.py::TestLaterReaders::test_the_sparse_note_reaches_the_record_before_the_check`
- `tests/unit/test_measured_targets.py::TestLaterReaders::test_the_table_and_the_summary_show_the_label`
- `tests/unit/test_measured_targets.py::TestMutations::test_a_dropped_part_of_the_rule_moves_a_pinned_label[components_unchecked]`
- `tests/unit/test_measured_targets.py::TestMutations::test_a_dropped_part_of_the_rule_moves_a_pinned_label[declared_kind]`
- `tests/unit/test_measured_targets.py::TestMutations::test_a_dropped_part_of_the_rule_moves_a_pinned_label[regimens]`
- `tests/unit/test_measured_targets.py::TestMutations::test_a_dropped_part_of_the_rule_moves_a_pinned_label[statistic]`
- `tests/unit/test_measured_targets.py::TestMutations::test_a_dropped_part_of_the_rule_moves_a_pinned_label[visit]`
- `tests/unit/test_measured_targets.py::TestPlans::test_a_held_node_is_never_read`
- `tests/unit/test_measured_targets.py::TestPlans::test_a_reversed_difference_is_the_measured_one`
- `tests/unit/test_measured_targets.py::TestPlans::test_a_subset_of_visits_keeps_each_visits_own_label`
- `tests/unit/test_measured_targets.py::TestPlans::test_an_unscored_separable_arm_is_experimental`
- `tests/unit/test_measured_targets.py::TestPlans::test_swapped_labels_do_not_move_the_supported_targets`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_a_fully_measured_curve_keeps_every_label[G14.survival]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_a_fully_measured_curve_keeps_every_label[G30.survival]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_a_fully_measured_curve_keeps_every_label[G31.survival]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_a_fully_measured_curve_keeps_every_label[G32.survival]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_a_fully_measured_curve_keeps_every_label[G61.levels]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_a_fully_measured_curve_keeps_every_label[G62.three_node]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_a_fully_measured_curve_keeps_every_label[G63.held.mtp]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_a_fully_measured_curve_keeps_every_label[G63.multinode.in_sample]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_a_measured_band_keeps_its_support[G62.three_node]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_only_the_measured_targets_read_supported[G14.continuous_time]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_only_the_measured_targets_read_supported[G14.end_of_study]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_only_the_measured_targets_read_supported[G14.three_arm]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_only_the_measured_targets_read_supported[G15]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_only_the_measured_targets_read_supported[G31.competing]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_only_the_measured_targets_read_supported[G31.three_arm]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_only_the_measured_targets_read_supported[G31.weighted]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_only_the_measured_targets_read_supported[G31.weighted_per_horizon]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_only_the_measured_targets_read_supported[G32.competing]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_only_the_measured_targets_read_supported[G32.survival_per_horizon]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_only_the_measured_targets_read_supported[G61.cross_fitted]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_only_the_measured_targets_read_supported[G63.held.cross_fitted]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_only_the_measured_targets_read_supported[G63.multinode.cross_fitted]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_only_the_measured_targets_read_supported[G65.one_step.in_sample]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_the_check_moves_no_number[G15]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_the_check_moves_no_number[G31.competing]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_the_check_moves_no_number[G61.cross_fitted]`
- `tests/unit/test_measured_targets.py::TestStudyFits::test_the_reason_names_what_the_row_measured`
- `tests/unit/test_missingness_tilt_targeted.py::TestWhatKeepsTheDiagnostic::test_an_excluded_fit_keeps_the_diagnostic[DRTMLE]`
- `tests/unit/test_natural_course_crossfit.py::test_a_validation_fold_without_a_response_kind_still_fits[nonresponse]`
- `tests/unit/test_natural_course_crossfit.py::test_a_validation_fold_without_a_response_kind_still_fits[response]`
- `tests/unit/test_natural_course_crossfit.py::test_each_signed_fold_remainder_matches_its_exact_expansion`
- `tests/unit/test_natural_course_crossfit.py::test_odd_near_balanced_folds_use_whole_sample_row_weighting`
- `tests/unit/test_natural_course_crossfit.py::test_one_common_fluctuation_moves_every_stacked_row`
- `tests/unit/test_natural_course_crossfit.py::test_outcome_and_response_fits_are_independently_out_of_fold_and_aligned`
- `tests/unit/test_natural_course_crossfit.py::test_pooled_score_eif_and_variance_match_the_stacked_rows_exactly`
- `tests/unit/test_natural_course_crossfit.py::test_the_audited_engine_cell_records_generated_unstratified_folds`
- `tests/unit/test_natural_course_crossfit.py::test_the_in_sample_estimator_keeps_the_centered_variance`
- `tests/unit/test_natural_course_crossfit.py::test_the_stacked_curve_is_mean_zero_so_the_rules_differ_by_n_minus_one_over_n[2]`
- `tests/unit/test_natural_course_crossfit.py::test_the_stacked_curve_is_mean_zero_so_the_rules_differ_by_n_minus_one_over_n[3]`
- `tests/unit/test_outcome_by_arm.py::TestTheOutcomeSiteOfFitNuisances::test_a_missing_outcome_and_a_missing_treatment_together`
- `tests/unit/test_outcome_by_arm.py::TestTheOutcomeSiteOfFitNuisances::test_a_missing_treatment_trains_on_recorded_rows_and_reads_arm_zero_where_unrecorded`
- `tests/unit/test_plotting_core.py::test_the_key_takes_as_many_columns_as_fit_over_its_axes`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[balance-ltmle_restricted]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[balance-riesz_mar_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[balance-riesz_point_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[balance-riesz_point_repeats]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[balance-riesz_point_withheld]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[balance-time_to_event_boundary_node_iterated]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[balance-time_to_event_ltmle]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[balance-time_to_event_restricted_contrast_study]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[balance-time_to_event_restricted_study]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[curve-ltmle_restricted]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[curve-riesz_mar_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[curve-riesz_point_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[curve-riesz_point_repeats]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[curve-riesz_point_withheld]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[curve-time_to_event_boundary_node_iterated]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[curve-time_to_event_ltmle]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[curve-time_to_event_restricted_contrast_study]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[curve-time_to_event_restricted_study]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[influence-ltmle_restricted]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[influence-riesz_mar_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[influence-riesz_point_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[influence-riesz_point_repeats]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[influence-riesz_point_withheld]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[influence-time_to_event_boundary_node_iterated]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[influence-time_to_event_ltmle]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[influence-time_to_event_restricted_contrast_study]`
- `tests/unit/test_plotting_result_matrix.py::test_a_display_limit_bounds_the_drawing_and_nothing_else[influence-time_to_event_restricted_study]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[balance-ltmle_restricted]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[balance-riesz_mar_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[balance-riesz_point_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[balance-riesz_point_repeats]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[balance-riesz_point_withheld]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[balance-time_to_event_boundary_node_iterated]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[balance-time_to_event_ltmle]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[balance-time_to_event_restricted_contrast_study]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[balance-time_to_event_restricted_study]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[bootstrap-ltmle_restricted]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[bootstrap-riesz_mar_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[bootstrap-riesz_point_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[bootstrap-riesz_point_repeats]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[bootstrap-riesz_point_withheld]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[bootstrap-time_to_event_boundary_node_iterated]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[bootstrap-time_to_event_ltmle]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[bootstrap-time_to_event_restricted_contrast_study]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[bootstrap-time_to_event_restricted_study]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[calibration-ltmle_restricted]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[calibration-riesz_mar_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[calibration-riesz_point_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[calibration-riesz_point_repeats]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[calibration-riesz_point_withheld]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[calibration-time_to_event_boundary_node_iterated]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[calibration-time_to_event_ltmle]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[calibration-time_to_event_restricted_contrast_study]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[calibration-time_to_event_restricted_study]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[curve-ltmle_restricted]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[curve-riesz_mar_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[curve-riesz_point_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[curve-riesz_point_repeats]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[curve-riesz_point_withheld]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[curve-time_to_event_boundary_node_iterated]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[curve-time_to_event_ltmle]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[curve-time_to_event_restricted_contrast_study]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[curve-time_to_event_restricted_study]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[forest-ltmle_restricted]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[forest-riesz_mar_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[forest-riesz_point_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[forest-riesz_point_repeats]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[forest-riesz_point_withheld]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[forest-time_to_event_boundary_node_iterated]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[forest-time_to_event_ltmle]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[forest-time_to_event_restricted_contrast_study]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[forest-time_to_event_restricted_study]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[influence-ltmle_restricted]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[influence-riesz_mar_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[influence-riesz_point_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[influence-riesz_point_repeats]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[influence-riesz_point_withheld]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[influence-time_to_event_boundary_node_iterated]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[influence-time_to_event_ltmle]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[influence-time_to_event_restricted_contrast_study]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[influence-time_to_event_restricted_study]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[learners-ltmle_restricted]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[learners-riesz_mar_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[learners-riesz_point_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[learners-riesz_point_repeats]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[learners-riesz_point_withheld]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[learners-time_to_event_boundary_node_iterated]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[learners-time_to_event_ltmle]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[learners-time_to_event_restricted_contrast_study]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[learners-time_to_event_restricted_study]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[overlap-ltmle_restricted]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[overlap-riesz_mar_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[overlap-riesz_point_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[overlap-riesz_point_repeats]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[overlap-riesz_point_withheld]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[overlap-time_to_event_boundary_node_iterated]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[overlap-time_to_event_ltmle]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[overlap-time_to_event_restricted_contrast_study]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[overlap-time_to_event_restricted_study]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[repeats-ltmle_restricted]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[repeats-riesz_mar_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[repeats-riesz_point_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[repeats-riesz_point_repeats]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[repeats-riesz_point_withheld]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[repeats-time_to_event_boundary_node_iterated]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[repeats-time_to_event_ltmle]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[repeats-time_to_event_restricted_contrast_study]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[repeats-time_to_event_restricted_study]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[weights-ltmle_restricted]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[weights-riesz_mar_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[weights-riesz_point_direct]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[weights-riesz_point_repeats]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[weights-riesz_point_withheld]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[weights-time_to_event_boundary_node_iterated]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[weights-time_to_event_ltmle]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[weights-time_to_event_restricted_contrast_study]`
- `tests/unit/test_plotting_result_matrix.py::test_each_plot_draws_or_refuses_each_family[weights-time_to_event_restricted_study]`
- `tests/unit/test_plotting_result_matrix.py::test_every_public_result_class_has_a_family_or_a_reason`
- `tests/unit/test_plotting_result_matrix.py::test_no_plot_crashes_on_a_capability_sweep_kind[ltmle_boundary_node_iterated]`
- `tests/unit/test_plotting_result_matrix.py::test_no_plot_crashes_on_a_capability_sweep_kind[ltmle_isotonic]`
- `tests/unit/test_plotting_result_matrix.py::test_no_plot_crashes_on_a_capability_sweep_kind[ltmle_restricted]`
- `tests/unit/test_plotting_result_matrix.py::test_no_plot_crashes_on_a_capability_sweep_kind[natural_course]`
- `tests/unit/test_plotting_result_matrix.py::test_no_plot_crashes_on_a_capability_sweep_kind[replicate_survival_brr]`
- `tests/unit/test_plotting_result_matrix.py::test_no_plot_crashes_on_a_capability_sweep_kind[riesz:direct-appendix-tuning]`
- `tests/unit/test_plotting_result_matrix.py::test_no_plot_crashes_on_a_capability_sweep_kind[riesz:direct-ate]`
- `tests/unit/test_plotting_result_matrix.py::test_no_plot_crashes_on_a_capability_sweep_kind[riesz:direct-fixed-dictionary]`
- `tests/unit/test_plotting_result_matrix.py::test_no_plot_crashes_on_a_capability_sweep_kind[riesz:direct-mar]`
- `tests/unit/test_plotting_result_matrix.py::test_no_plot_crashes_on_a_capability_sweep_kind[riesz:direct-repeats]`
- `tests/unit/test_plotting_result_matrix.py::test_no_plot_crashes_on_a_capability_sweep_kind[riesz:direct-saturated]`
- `tests/unit/test_plotting_result_matrix.py::test_no_plot_crashes_on_a_capability_sweep_kind[study_time_to_event_restricted]`
- `tests/unit/test_plotting_result_matrix.py::test_no_plot_crashes_on_a_capability_sweep_kind[study_time_to_event_restricted_contrast]`
- `tests/unit/test_point_memory_guard.py::test_the_traced_peak_lies_in_the_bound[missing_treatment-10000-400]`
- `tests/unit/test_point_vector_treatment.py::test_w12_a_missing_tuple_equals_a_missing_precombined_column`
- `tests/unit/test_replicate_weights.py::test_t13_the_default_solver_and_the_sweep_kinds_raise_no_centring_warning`
- `tests/unit/test_replicate_weights_longitudinal.py::test_m3_the_shipped_sweep_fits_raise_no_centring_warning[fit_replicate_survival_brr]`
- `tests/unit/test_replicate_weights_longitudinal.py::test_t22_an_isotonic_survival_fit_at_many_psus_attaches_no_cluster_band[linearized]`
- `tests/unit/test_replicate_weights_longitudinal.py::test_t22_an_isotonic_survival_fit_at_many_psus_attaches_no_cluster_band[refit]`
- `tests/unit/test_replicate_weights_longitudinal.py::test_t22_mutation_leave_the_unprojected_levels_unstamped`
- `tests/unit/test_replicate_weights_longitudinal.py::test_t25_the_competing_risk_total_reads_the_replicate_records`
- `tests/unit/test_riesz_longitudinal.py::test_a_repeated_point_ate_reports_the_median_rule[direct]`
- `tests/unit/test_riesz_mar.py::test_a_direct_member_is_zero_at_another_arms_state`
- `tests/unit/test_riesz_mar.py::test_a_direct_missing_outcome_fit_fits_no_observation_model`
- `tests/unit/test_riesz_mar.py::test_a_direct_policy_with_a_missing_outcome_reads_experimental`
- `tests/unit/test_riesz_mar.py::test_a_member_nonzero_at_another_arms_state_fails_the_longhand_check`
- `tests/unit/test_riesz_mar.py::test_the_missingness_tilt_refuses_a_direct_fit_with_its_cause`
- `tests/unit/test_riesz_persistence.py::test_a_point_round_trip_keeps_every_artifact[direct]`
- `tests/unit/test_riesz_persistence.py::test_a_point_round_trip_keeps_every_artifact[mar-direct]`
- `tests/unit/test_riesz_persistence.py::test_a_point_round_trip_keeps_every_artifact[repeats]`
- `tests/unit/test_riesz_persistence.py::test_a_riesz_result_with_no_stage_record_is_refused`
- `tests/unit/test_riesz_persistence.py::test_a_stage_plugin_its_estimate_does_not_give_is_refused[direct]`
- `tests/unit/test_riesz_persistence.py::test_a_stage_plugin_its_estimate_does_not_give_is_refused[repeats]`
- `tests/unit/test_riesz_persistence.py::test_a_stored_estimate_or_curve_the_stages_do_not_give_is_refused`
- `tests/unit/test_riesz_persistence.py::test_another_storage_order_is_refused`
- `tests/unit/test_riesz_persistence.py::test_eager_training_support_reproduces_the_complete_fit[arm]`
- `tests/unit/test_riesz_persistence.py::test_eager_training_support_reproduces_the_complete_fit[missing]`
- `tests/unit/test_riesz_persistence.py::test_support_round_trip_and_mutation[False]`
- `tests/unit/test_riesz_persistence.py::test_support_round_trip_and_mutation[True]`
- `tests/unit/test_riesz_persistence.py::test_the_stored_direct_representer_reproduces_its_arrays_after_a_load`
- `tests/unit/test_riesz_persistence.py::test_the_unmutated_artifacts_pass`
- `tests/unit/test_riesz_refusals.py::test_riesz_targeting_group_and_keyword_on_the_same_ate[estimate]`
- `tests/unit/test_simultaneous_cell_design.py::test_the_composite_primary_rows_feed_the_fit_exit_artifact`
- `tests/unit/test_simultaneous_cell_design.py::test_the_composite_study_publishes_exactly_its_declared_cells`
- `tests/unit/test_small_sample_scale.py::test_a_composite_fit_reads_the_rows_with_a_recorded_treatment`
- `tests/unit/test_sparse_influence.py::TestTheFit::test_a_hazard_or_isotonic_fit_is_not_told_to_bootstrap[isotonic]`
- `tests/unit/test_support_label.py::TestAWithheldStatusWinsOverAShownOne::test_a_constant_node_at_fifteen_clusters`
- `tests/unit/test_support_label.py::TestAWithheldStatusWinsOverAShownOne::test_a_contrast_of_the_constant_node_parameter`
- `tests/unit/test_support_label.py::TestAWithheldStatusWinsOverAShownOne::test_the_single_tier_mutant_fails_each_witness`
- `tests/unit/test_survival_guard_support.py::test_a_declared_correction_without_first_visit_censoring_reads_its_row`
- `tests/unit/test_survival_guard_support.py::test_a_declared_empty_guard_keeps_native_statuses_at_a_constant_node`
- `tests/unit/test_survival_guard_support.py::test_a_key_without_the_estimated_visits_would_read_the_declared_row`
- `tests/unit/test_survival_guard_support.py::test_an_in_sample_empty_guard_reads_the_in_sample_row`
- `tests/unit/test_survival_guard_support.py::test_both_guards_read_the_declared_row_when_every_factor_is_declared[1000]`
- `tests/unit/test_survival_guard_support.py::test_both_guards_read_the_declared_row_when_every_factor_is_declared[4000]`
- `tests/unit/test_survival_guard_support.py::test_the_class_engine_would_cite_the_corrected_study`
- `tests/unit/test_survival_guard_support.py::test_the_study_route_labels_an_empty_guard_as_the_fit`
- `tests/unit/test_survival_guard_support.py::test_the_two_guards_cite_different_studies[crossfit_1k]`
- `tests/unit/test_survival_guard_support.py::test_the_two_guards_cite_different_studies[crossfit_4k]`

## After the repair, library commit `575534839`

The 311 tests above pass. Six more tests, in files that the 230 did not include, fail on this commit and pass on the base. Each also fails when run alone.

| Test | What it reads |
| --- | --- |
| `test_longitudinal_memory_guard.py::test_the_prediction_bounds_the_traced_peak_and_a_dropped_term_breaks_it[one_node]` | the traced peak is 20,697,025 bytes, the prediction 19,817,836 |
| the same test, `[end_of_study]` | 9,684,227 bytes, the prediction 9,044,482 |
| `test_longitudinal_memory_guard.py::test_the_two_cause_survival_bound` | 9,720,116 bytes, the prediction 9,695,763 |
| `test_survival_memory.py::test_the_memory_test_sees_a_whole_stack_built_twice[iterated_mean]` | the pooled excess is .094, the test asks for at least .5 |
| the same test, `[hazard]` | .846, the test asks for at least 1.0 |
| `test_longitudinal_mixed_node_sites.py::test_every_level_set_read_sits_in_a_reviewed_function` | `_initial_predictions` of `longitudinal/hazard.py` reads the treatment levels and is not on the reviewed list |

The first five measure memory in longitudinal fits.

## After the separable step and a merge of main

Checked on library commit `0010c88af` and on a local merge of it with main at `7c945f6e0`.

These four fail on `0010c88af` itself. Its own runs did not include their files. They pass on main.

| Test | What fails |
| --- | --- |
| `test_learned_rule_bound_limits.py::TestTheSplitMeanLimitScale::test_a_refused_split_mean_has_no_limit_scale` | the fit itself: `mean_over_splits` raises a `RuntimeError`, because the splits of `ate_learned_rule[always 1 vs learned rule]` have different statuses or support records |
| `test_summary_contract.py::test_a_summary_has_a_heading_a_table_and_fits_the_width[full-longitudinal:ipsi]` and `[short-longitudinal:ipsi]` | a line of the summary is 81 characters wide, the limit is 78 |
| `test_inference_status_registry.py::TestVarianceSourcesAreDocumented::test_every_variance_source_is_named_where_the_page_routes_them` | `inference.md` does not name `"hidden_variance"` where it routes the variance sources |

These four cases came with main and fail only on the merge. Each expects `interval_scale == "mover"` and reads `"skew_t"`.

- `test_optimal_rule_regret.py::TestTheIntervalContainsTodays::test_the_scales_are_the_ones_named`
- `test_optimal_rule_regret.py::TestTheBandAndTheLimits::test_a_moved_mover_contrast_keeps_the_allowance`
- `test_unseen_history_status.py::test_a_shown_contrast_can_read_a_withheld_mean[influence_curve]` and `[policy_weighted]`
