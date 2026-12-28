# Applied: batches 06 to 10

The modules touched held 2,443 test functions and now hold 2,358 (85 fewer). Paths are under `tests/unit/`. "Finding" means the row of `batch-NN.md`.

## Removed
Batch 06
- `test_empty_baseline_refusal::test_the_roadmap_holds_the_part_the_refusal_names`
- `test_estimand_floors`: `test_the_record_order_decides`, `test_a_design_is_frozen`, `test_both_labels_are_estimand_floor_statuses`
- `test_estimated_weight_status::test_the_status_text_names_each_row_for_its_estimator`
- `test_evalue_pages::test_the_reference_limits_the_one_link_rule_to_a_single_factor`
- `test_ep_cate_design`, `test_ep_crr_design`: `test_the_comparison_lives_in_ep_hte3`
- `test_evidence_framework::test_the_scheme_it_replaced_collides_across_studies`
- `test_estimator_contract`: `test_exemption_entries_are_live`, `test_the_beginner_facing_root_is_pinned`

Batch 07
- `test_few_cluster_reference::test_the_frame_stays_pandas`
- `test_generated_outcome_refutation::test_the_threshold_is_four_hundred`
- `test_harness_failures::test_the_drift_test_covers_the_failure_functions`
- `test_hazard_refusals`: the H1, H2 (two) and H7 "now fits" tests, and `test_h12_the_untargeted_engines_take_no_curve_option`
- `test_hazard_targeting_rules`: `test_r_c4_the_refusal_precedes_the_data_and_every_learner`, `test_the_rules_are_accepted_at_construction`, `test_the_one_step_walk_accepts_iterate_and_stopping`, `test_the_hazard_walk_calls_no_point_treatment_solver`
- `test_fold_policy_rules::test_the_recorded_plan_still_names_no_strata`

Batch 08
- `test_ipsi_repeated_method_study::test_an_older_plan_is_stamped_once_and_only_without_an_n_override`
- `test_known_mechanism_study_design::test_the_runners_and_their_regenerators_exist`
- `test_inference_status_registry`: `test_no_count_is_written_by_hand_in_the_module`, `test_the_documented_names_are_the_leaf_objects`, `test_the_page_lists_every_member_once`, `test_a_withheld_record_states_no_shown_reason`
- `test_inference`: `test_cluster_sums_add_up`, `test_cluster_sums_handle_a_matrix`, `test_clustering_widens_the_bands`
- `test_intervention_kind_refusals::test_no_message_calls_an_intervention_something_else`
- `test_ipsi_fit`: positivity-still-reports, default-bound, axis-on-config and missingness-fitted tests
- `test_influence_gateaux_longitudinal_policy::test_fingerprint_helper_is_the_values_digest_without_a_policy`

Batch 09
- nine copies of `test_the_named_streams_are_distinct_from_every_registered_study`; ten copies of `test_the_record_seeds_are_unused`. The three-node design keeps its pilot-label assertion as `test_the_record_seeds_are_no_pilot_label`; the optimal-value seed note is a comment now. Covers: `test_evidence_framework.py`, `test_study_seed_roots.py`.
- `test_learned_rule_ovb_limits_design::test_the_manifest_lists_every_module_the_study_imports`
- `test_learned_rule_contrast_comparators_design`: `test_the_family_at_the_pilot_values` (with `plug_in_family`), `test_the_study_is_registered_after_its_declared_run`
- `test_learned_rule_arms_design::test_every_arm_probability_is_at_least_0_15`
- `test_learned_rule_intermediate_harness::test_the_two_levels_have_different_optimal_rules`
- `test_learned_rule_learners::test_fold_targeting_runs` (its finite-SE check moved to the fold-targeting and repeats label test)
- `test_learned_rule_optimal_compositions`: `test_the_targets_are_fold_evaluated_stratum_targets`, `test_the_contrast_is_a_contrast_target`

Batch 10
- `test_learners`: `test_the_fold_count_is_capped_at_the_rarest_cell`, `test_the_default_can_leave_a_fold_with_no_events` (class docstring rewritten), `test_a_failing_candidate_is_dropped_not_fatal`, `test_string_presets_are_refused`, `test_explicit_pairs_pass_through`, `test_the_classification_lasso_predicts_as_the_l1_penalty_form`
- `test_learner_assessment_longitudinal::test_t11_the_user_guide_example_runs`
- `test_longitudinal_masks::test_the_masks_line_up_with_the_recursion`
- `test_longitudinal_design_rows::test_a_fit_matches_the_values_recorded_before_the_change`: only the `n_jobs=2` cases; `test_worker_processes_get_the_same_fit` covers them bit for bit

## Redesigned
"Red" names the deliberate break that made the new check fail. "No break run" means that no such proof was made.
- 06 `test_estimator_contract`: the typed-methods test is cut to `test_the_default_drtmle_update_order`. No break run.
- 06 `test_eliminated_competing_law` (three tests): logging learners replace the patch of `_retention_factor`. Red: swapped competing learner.
- 06 `test_evalue_part_g`: `test_no_other_analysis_reads_one_half_as_no_intermediate` replaces a function-identity check. Red: `declares_intermediate` always False.
- 06 `test_ep_contract`: five literal measured cases with study names replace the copy of the private table. No break run.
- 06 `test_duck_typed_learners`: learned-rule and adaptive-IPTW fits are compared with the scikit-learn fits. Red: scaled duck predictions.
- 06 `test_estimated_weight_status`, `test_evalue_pages`, `test_ep_contract`: sentence checks dropped. No break run.
- 06 `test_examples_navigation` (two tests, renamed): row order no longer matters. No break run.
- 07 `test_fit_warnings`: the source scan and its witness moved to the new `test_fit_warnings_sites.py` (static tier by its name); the location test no longer reads a private name.
- 07 `test_fold_evaluated_cluster_refusal`: named parts replace full paragraphs. Red: text stripped (15 tests).
- 07 `test_hazard_refusals`: type, reason and named parts replace paragraph copies. Red: every message stripped (44 of 57 fail).
- 07 `test_fold_policy_rules::test_no_cross_fitted_fit_runs_under_a_balancing_policy`: counting learners replace a private recorder. Red: refusal removed.
- 07 `test_harness_failures`: the stem pattern is read out of `study_harness.R`. Red: end anchor dropped (2 cases).
- 07 `test_hazard_walk_blocks`: golden values compared at `1e-9` on every CPU, and bit for bit where the platform matches, in place of a skip. Red: walk perturbed by 1e-7 (the walk test only; the fits test did not detect it). Not yet seen on the CI runners' CPUs.
- 08 `test_lean_checkout::test_the_differential_lists_a_study_whose_rows_are_left_out`. Red: refusing row predicate.
- 08 `test_ipsi_e2e` R3, R4, R6, R7 and `test_inference` second-moment refusal: reason, names and remedy replace paragraphs. Red: R6 guard removed, and every message stripped (R3, R4, R6, R7). No break run for the second-moment refusal.
- 09 `test_learned_retention`: no patch of three private functions. Red: learned record flipped (3 tests). The claim that the recursion carries only codes is no longer tested.
- 09 `test_learned_rule_intermediate` bootstrap test: learner spy and fit count. No break run.
- 09 `test_learned_rule_optimal` replay test: public `capability("simulated_confounding")`. Red: replay not recognised.
- 09 refusal texts in `test_learned_rule_{contrast_study,natural_course,bound,refusals}`: named parts. Red with every message stripped: `contrast_study` and `natural_course`. No break run for `bound` and `refusals`.
- 10 `test_learner_assessment::test_drift_states_its_blind_spot_when_it_gives_no_reading` replaces the source count in `test_learner_assessment_point_design`; it reaches the planned, both failed and the refused paths. Red: each of the three statuses.
- 10 `test_learner_assessment`: ladder, subsample, band-place and rung-direction tests drop exact sentences. Red for the band test: sentence left unchanged. No break run for the others.
- 10 `test_longitudinal_markov_order::test_the_identification_states_the_restriction`: orders 0 and 1 name the order and the window length; the pinned paragraph is gone. Order 2 is refused on the three-node design, so it is not a case. Red: window off by one.
- 10 `test_longitudinal_data` (three tests): the remedy offers `n_folds=1`, and the in-sample one offers no fold advice. The in-sample test still calls the private check. Red: remedy removed (first two).
- 10 `test_learners::test_the_mechanism_record_reads_either_layout_of_c`: sets `C_` itself, without the deprecated keyword. Red: scalar layout unread.
- 10 `test_long_horizon_studies`: the two retired-stub checks dropped.

## Merged
- 06 `test_ep_sieve_reuse::test_the_family_is_evaluated_once_per_set_of_rows` into `test_the_size_step_evaluates_the_basis_once_per_set_of_rows`.
- 07 the floor-text line dropped from three hazard design modules; the rest is left for others.
- 08 `test_ipsi_repeated_method_study`: two size tests into `test_the_pilot_rules_applied_...`; `test_inference`: two selector-strategy tests into one; `test_inference_status_registry::test_the_floor_table_names_the_estimate_tables` into `test_the_reason_states_the_floor_and_the_threshold_it_applies`.
- 09 the arms, in-sample and contrast harness fit declarations into their design modules; the `RULE_CLASS` key-set lines in `test_learned_rule_learners` and `test_learned_rule_ep` dropped.

## Rejected
- 06 `test_execute_notebook::test_the_stamp_carries_exactly_the_keys_this_module_witnesses`: it requires a named witness for each new digest, which nothing else does.
- 06 the two `test_ep_hte3_comparator` checks: a package check is provenance, and the runner settings are the study's declared ones.
- 10 `test_longitudinal_design_rows` recorded values at `n_jobs=1`: a comparison with recorded numbers; whether to drop it is the owner's choice.

## Left for others
- `docs/technical-reference/longitudinal-tmle.md:1570` names the removed `test_the_hazard_walk_calls_no_point_treatment_solver`: delete that name and "and no point-treatment solver runs". Lines 1721 and 1827: `test_hazard_refusals.py` fits only the design H11 refused now, so drop H1, H2 and H7 from "fits of the designs". Lines 1721, 1827 and 1976: "by type and message" becomes "by type and named parts".
- `docs/technical-reference/scope-and-refusals.md:225`, `:725`, `:800`: `test_hazard_refusals.py` checks named parts, not each full text; its "now fits" tests for H1, H2 and H7 are gone (the exactness tests of `test_hazard_multinode.py`, `test_hazard_time_varying*.py` and `test_hazard_mtp.py` fit them).
- `tests/ci-durations.json:1695`, `:1696`: delete (removed H2 tests). `:1651`: change the module to `test_fit_warnings_sites.py`.
- `tests/studies/ipsi_repeated_properties.py:1518`: delete `declared_sizes()`, whose only caller was a removed test.
- `tests/canonical/ipsi_repeated/pilot.py`: delete `stamp` (`:294`), its parser (`:465`), its branch (`:507`) and its README section.
- `fits_differ_reading` in `tests/studies/hazard_{mtp,multinode,time_varying}_properties.py`: move to one shared study module, then keep one test.
- `test_inference::test_the_diagnostic_names_are_one_table`: drop it once the omitted-variable and fold-report frame tests (other batches) hold their published column names as literals.
- `test_longitudinal_calibration_registry` `:475`, `:597`: generate one table of cells and rates from `gates.csv` into the page, then compare the table and drop the phrase checks.
- Owner: keep or drop `PRE_CHANGE` in `test_learned_rule_arms.py:286` and in `test_longitudinal_design_rows.py`.
- Owner: `test_long_horizon_pilots.py` report-text tests (`:657` is budgeted at 36 s), if that pilot driver will not run again.
- Coordinator, as the brief says: `test_learners::test_equality_ignores_the_origin` (`Folds` equality) and the copies of `test_the_module_list_holds_every_study_specific_import`.

## Modules run
Each edited module ran whole, alone, without `-n`; all are green. `ruff check` and `ruff format --check` pass on them. The `static` tier and the full suite were not run.

- `test_duck_typed_learners.py`: 11 passed, 11 warnings
- `test_eliminated_competing_law.py`: 75 passed
- `test_empty_baseline_refusal.py`: 5 passed
- `test_ep_cate_design.py`: 41 passed
- `test_ep_contract.py`: 87 passed
- `test_ep_crr_design.py`: 30 passed
- `test_ep_sieve_reuse.py`: 44 passed
- `test_estimated_weight_status.py`: 17 passed, 2 warnings
- `test_estimator_contract.py`: 77 passed, 2 warnings
- `test_evalue_pages.py`: 4 passed, 2 warnings
- `test_evalue_part_g.py`: 103 passed, 37 warnings
- `test_evidence_framework.py`: 90 passed
- `test_examples_navigation.py`: 8 passed
- `test_hazard_refusals.py`: 57 passed, 2 warnings
- `test_few_cluster_reference.py`: 83 passed, 49 warnings
- `test_generated_outcome_refutation.py`: 105 passed, 12 warnings
- `test_harness_failures.py`: 536 passed
- `test_hazard_targeting_rules.py`: 27 passed
- `test_fold_policy_rules.py`: 81 passed, 24 warnings
- `test_fit_warnings.py`: 13 passed, 2 warnings
- `test_fit_warnings_sites.py`: 2 passed
- `test_hazard_mtp_study_design.py`: 77 passed, 1 skipped, 1 warning
- `test_hazard_multinode_study_design.py`: 61 passed, 1 skipped
- `test_hazard_time_varying_study_design.py`: 76 passed, 1 skipped
- `test_fold_evaluated_cluster_refusal.py`: 37 passed, 27 warnings
- `test_hazard_walk_blocks.py`: 35 passed
- `test_ipsi_repeated_method_study.py`: 53 passed
- `test_known_mechanism_study_design.py`: 20 passed
- `test_inference_status_registry.py`: 129 passed
- `test_inference.py`: 157 passed
- `test_intervention_kind_refusals.py`: 46 passed
- `test_ipsi_fit.py`: 28 passed
- `test_influence_gateaux_longitudinal_policy.py`: 56 passed, 6 warnings
- `test_ipsi_e2e.py`: 54 passed, 1 warning
- `test_lean_checkout.py`: 8 passed
- `test_learned_regimen_three_node_design.py`: 24 passed
- `test_learned_retention.py`: 8 passed
- `test_learned_rule_arms_design.py`: 31 passed
- `test_learned_rule_arms_harness.py`: 38 passed, 1 skipped
- `test_learned_rule_bound.py`: 38 passed, 6 warnings
- `test_learned_rule_contrast_comparators_design.py`: 33 passed
- `test_learned_rule_contrast_design.py`: 27 passed
- `test_learned_rule_contrast_harness.py`: 27 passed
- `test_learned_rule_contrast_study.py`: 44 passed
- `test_learned_rule_ep.py`: 79 passed
- `test_learned_rule_in_sample_design.py`: 26 passed
- `test_learned_rule_in_sample_harness.py`: 31 passed
- `test_learned_rule_intermediate.py`: 135 passed, 31 warnings
- `test_learned_rule_intermediate_design.py`: 26 passed
- `test_learned_rule_intermediate_harness.py`: 30 passed
- `test_learned_rule_learners.py`: 55 passed
- `test_learned_rule_natural_course.py`: 36 passed
- `test_learned_rule_optimal.py`: 53 passed
- `test_learned_rule_optimal_compositions.py`: 116 passed
- `test_learned_rule_optimal_compositions_design.py`: 38 passed
- `test_learned_rule_optimal_value_design.py`: 27 passed
- `test_learned_rule_ovb_limits_design.py`: 77 passed
- `test_learned_rule_refusals.py`: 94 passed
- `test_learned_rule_stacked_design.py`: 21 passed
- `test_learned_rule_strata_design.py`: 26 passed
- `test_learners.py`: 100 passed, 29 warnings
- `test_learner_assessment_longitudinal.py`: 111 passed
- `test_longitudinal_masks.py`: 15 passed, 6 warnings
- `test_learner_assessment_point_design.py`: 23 passed
- `test_longitudinal_markov_order.py`: 77 passed, 6 warnings
- `test_longitudinal_data.py`: 82 passed, 4 warnings
- `test_long_horizon_studies.py`: 15 passed
- `test_longitudinal_design_rows.py`: 29 passed
- `test_learner_assessment.py`: 41 passed
- `test_estimand_floors.py`: 136 passed
