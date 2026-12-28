# Applied: batches 01 to 05

Paths are under `tests/unit/` unless they start with `e2e/`.

## Removed (49 tests)

Batch 01
- test_adaptive_iptw_truncation::test_truncation_is_no_longer_an_operation_refusal
- test_arm_leverage_compositions::test_the_scope_sentence_names_the_continuous_treatment_exemption
- test_arm_leverage_compositions::test_the_continuous_time_engine_is_exempt_and_reads_its_follower_floor
- test_atmle_refusals::test_the_known_mechanism_companions_are_not_fields
- test_adaptive_iptw_refusals::test_r13_the_default_of_each_keyword_applies
- test_adaptive_iptw_status::test_the_status_text_states_the_condition_the_identity_pins
- test_assessment_contract::test_longitudinal_nuisance_capability_names_every_retained_artifact
- test_adaptive_iptw_repeats::test_the_hook_reads_the_known_mechanism
- test_arm_indexed_cvtmle_method_study::test_the_study_directory_is_the_registered_one

Batch 02
- test_band_defaults::test_the_multiplier_module_states_the_default
- test_band_t_reference_design::test_the_main_page_says_the_gains_gate_nothing
- test_balance_redraw_pass::test_the_longitudinal_bands_keep_their_own_count
- test_balance_redraw_pass::test_the_price_is_its_formula
- test_categorical_incremental_declaration::test_a_learner_that_raises_is_never_reached
- e2e/test_backends_and_api::test_the_top_level_namespace_is_importable
- e2e/test_backends_and_api::test_the_version_is_exposed
- test_bounded_cv_laws::test_the_retired_coefficient_sits_far_above_that_floor

Batch 03
- test_continuous_longitudinal_coarsen::test_the_memory_refusal_names_its_budget_and_the_default_ceiling (its copy stays in test_continuous_longitudinal_memory.py)
- test_causal_data::TestTheDiscretePathDidNotMove, 3 of its 4 tests; `test_the_default_is_the_arm_coded_path` moved to TestTreatmentEncoding
- test_cluster_jackknife::test_the_module_lists_every_public_name
- test_cluster_jackknife::test_ltmle_keeps_the_option
- test_cluster_limits::test_no_row_declares_the_old_qualifier
- test_causal_study::test_the_attributable_set_is_par_and_paf
- test_continuous_longitudinal::test_in_sample_fits_take_the_default_libraries
- test_categorical_ipsi_laws::test_the_raw_arm_order_is_not_the_sorted_order
- test_cluster_ratio_variance::test_a_fold_evaluated_fit_refuses_and_redirects
- test_cde_identification_contract::test_the_study_reaches_the_prefixes_through_the_module_that_owns_them
- test_continuous_longitudinal_design::test_the_budget_table_is_filled
- test_cluster_interval_floors::test_cluster_labels_are_the_requested_count
- test_collaborative_learner_messages::test_refute_annotates_every_accepted_point_declaration

Batch 04
- test_contrasts::test_the_numerical_gradient_is_not_good_enough_for_1e_12
- test_crossfit_leakage::test_the_grouped_split_is_what_makes_the_difference
- test_ctmle::test_an_ordering_cannot_name_an_unknown_covariate
- test_cost_warning::test_the_check_adds_one_preview_per_outermost_fit
- test_ctmle_cache_retention::test_dropping_entries_changes_no_output
- test_ctmle_cache_retention::test_scoring_fold_candidates_lazily_changes_no_output
- test_counterfactual_row_designs::test_no_design_reaches_the_outcome_cross_fit_whole
- test_ctmle_search_speed::test_candidate_treatment_risk_equals_the_per_row_formula (its weighted case moved to test_ctmle_multi_arm_selector)

Batch 05
- test_datasets_longitudinal::test_the_truth_is_deterministic
- test_datasets::test_truth_is_deterministic
- test_drtmle_crossfit::test_the_module_under_test_is_the_one_imported
- test_drtmle_crossfit::test_the_pooled_fit_builds_no_slabs
- test_drtmle_fit::test_the_bivariate_reduction
- test_curve_assessment::test_a_curve_without_its_fit_refuses
- test_dose_response_npcausal_design::test_the_seeds_are_no_registered_studys_seeds
- test_density_ratio_stack::test_stack_blocks_are_the_declared_size
- test_drift_retention::test_the_cache_is_empty_before_the_targeting_loop

## Redesigned

- test_atmle_parallel: three RSS bounds run each worker task in process under tracemalloc. Seen red: extra memory of 6 q^2 doubles a path, and 2 MB a selection. An extra 3 q^2 doubles a path still passes.
- test_adaptive_iptw_api: learner_folds, reference, screen with min_retain, nuisance_bound and n_jobs are read from results. The first four were seen red with the keyword dropped.
- test_adaptive_iptw_refusals: the cross-fit refusal and the preamble assert the facts, not the paragraphs.
- test_assessment_contract: the ambiguous-default rule goes through public rows and calls; the operations come from the signatures.
- test_arm_leverage_compositions: added `test_a_density_ratio_estimand_has_no_arm_to_correct_or_label` (a gap named by the review).
- test_bases: the leaf test keeps the rule and drops the standard-library list.
- test_blip_memory_guard: the kept node fits refuse at a budget of 1, and a refused declaration wins over the guard. Both seen red.
- test_band_rerun: `test_no_wave_runs_before_the_owner_binds_the_rule` checked nothing; it now runs on a plan copy with no rule.
- test_blip_projection_design: drops the verdict lines that test_sharding repeats.
- test_balance_over_time_continuous_bands: the mutation control uses `mutate`.
- test_causal_study: the reserved intercept no longer scans source.
- test_conditional_contrast, test_categorical_ipsi_declaration: refusals assert reason, setting and remedy, not paragraphs.
- test_composite_missing_data: public record assertions replace a source-line test.
- e2e/test_causal_workflow, test_contrast_conveniences, test_cross_fitted_longitudinal_msm: absent-name and not-None lines dropped.
- test_ctmle_slim_path: the no-output test keeps only the search that the recorded numbers lack.
- test_ctmle_oat_per_arm_parametric* (3 study designs): docstring and source reads dropped, declarations kept.
- test_ctmle_search_speed: counts column look-ups as rows double, with a control.
- test_counterfactual_row_designs: four spies became one count of whole designs, with the materialized fit as control.
- test_continuous_survival_settings_table: keywords are read by calling, not by regex or AST.
- test_density_reconstruction: the wall-time bound is gone.
- test_density_projection::test_history_rates: rates, window and minimum block count only. Seen red with the minimum dropped and with a wrong rate.
- test_documentation_api: Pages action names without versions.
- test_documentation_runtime: the slow job must run pytest with `-m slow`; the exact command is not pinned. PyYAML is not installed, so the file is still split as text.
- test_dose_response_npcausal_design: two `inspect.getsource` groups dropped; R text checks and pinned values kept.
- test_drtmle_foldwise_fix6_design: docstring and absent-name checks dropped.
- test_degenerate_weights_and_names: the constant's own value line dropped; the behaviour stays.

## Merged

- test_cox_blocks: three mutation controls use `mutate`.

## Rejected

- test_assessment_cache_budget::test_the_count_of_a_filled_cache...: already deterministic in a fresh interpreter; the replacement loses the claim about real answers.
- test_capability_row_predicates, three rule-table order tests: the order decides which refusal a user gets, and nothing else covers it.
- test_band_rerun::test_no_support_or_grid_source_reads_a_sidecar: errs on the safe side; a move gains nothing.
- test_blip_projection_design `study-tests` job checks: a move to test_sharding is another batch; kept in place.
- test_crowded_fits_registry::test_the_change_caps_the_rows_it_names: nothing else notices a deleted evidence row.
- test_ctmle_cache_retention::test_every_branch_ends_with_at_most_one_entry and test_ctmle_slim_path::test_only_the_selected_position_keeps_arrays: a traced-peak version needs a new design.
- Merge of early_interval_shards into survival_shards: the stand-ins differ in truths, counts and failed key.
- test_cv_targeting::test_a_pooled_fit_reports_no_cross_validated_variance_as_headline: the named cover checks the other fit's variance, not the pooled fit's headline.
- test_drift_retention::test_the_public_fit_is_the_baseline_fit: an oracle comparison of the whole public fit.

## Left for others

- test_atmle_parallel::test_the_worker_base_is_at_least_a_fresh_worker and test_available_memory::test_return_freed_heap_gives_back_pages_that_kept_arrays_pin read RSS and can only do so. To move them to a scheduled run, edit `.github/workflows`.
- `tests/canonical/atmle_equivalence.py` with test_atmle_equivalence_hook.py: the owner decides whether to retire them.
- test_categorical_incremental_design::test_each_case_cites_the_line_of_its_fit and test_support_rows::TestCases::test_each_source_names_a_line_of_an_existing_file: make `support_cases.py` (under `tests/studies`) cite `file.py::function`, then have both tests assert that the function exists and, for the six rows, holds `common.fit_point(` or `common.fit_longitudinal(`.
- test_cde_diagnostics:428: remove `direct_effect.describe` and its `__all__` entry with the test (coordinator).
- test_cde_diagnostics:382: assert on the `report.summary(detail="full")` row, then delete `_bound_label` (coordinator).
- Module-list copies in test_deep_ltmle_stack_design, test_dose_response_design and test_dose_response_npcausal_design (coordinator).
- `tests/ci-durations.json:1505` names the removed `test_ctmle_cache_retention.py::test_scoring_fold_candidates_lazily_changes_no_output[lasso]`: delete the line.

## Modules run

All 67 edited modules pass whole; `ruff check` and `ruff format --check` are clean. The `slow` tier was not run.

- test_adaptive_iptw_truncation: 56 passed
- test_arm_leverage_compositions: 64 passed
- test_atmle_refusals: 101 passed
- test_adaptive_iptw_status: 19 passed
- test_adaptive_iptw_repeats: 53 passed
- test_arm_indexed_cvtmle_method_study: 42 passed
- test_atmle_parallel: 25 passed
- test_adaptive_iptw_api and test_adaptive_iptw_refusals together: 105 passed
- e2e/test_backends_and_api.py: 51 passed, 16 warnings
- e2e/test_causal_workflow.py: 4 passed, 6 warnings
- test_assessment_contract.py: 149 passed, 11 warnings
- test_balance_over_time_continuous_bands.py: 8 passed
- test_balance_redraw_pass.py: 61 passed
- test_band_defaults.py: 16 passed
- test_band_rerun.py: 170 passed, 2 skipped
- test_band_t_reference_design.py: 40 passed, 8 warnings
- test_bases.py: 39 passed
- test_blip_memory_guard.py: 36 passed
- test_blip_projection_design.py: 61 passed, 1 skipped
- test_bounded_cv_laws.py: 64 passed, 6 warnings
- test_categorical_incremental_declaration.py: 33 passed
- test_categorical_ipsi_declaration.py: 30 passed
- test_categorical_ipsi_laws.py: 13 pas.ed
- test_causal_data.py: 171 passed
- test_causal_study.py: 143 passed, 20 warnings
- test_cde_identification_contract.py: ................................................
- test_cluster_interval_floors.py: 37 passed
- test_cluster_jackknife.py: 41 passed, 1 warning
- test_cluster_limits.py: 97 passed, 15 warnings
- test_cluster_ratio_variance.py: 19 passed, 11 warnings
- test_collaborative_learner_messages.py: 9 passed
- test_composite_missing_data.py: 144 passed, 32 warnings
- test_conditional_contrast.py: 99 passed, 12 warnings
- test_continuous_longitudinal.py: 89 passed
- test_continuous_longitudinal_coarsen.py: 16 passed, 1 warning
- test_continuous_longitudinal_design.py: 31 passed
- test_continuous_survival_settings_table.py: 4 passed
- test_contrast_conveniences.py: 82 passed, 8 warnings
- test_contrasts.py: 16 passed, 2 warnings
- test_cost_warning.py: 39 passed, 60 warnings
- test_counterfactual_row_designs.py: 101 passed, 35 warnings
- test_cox_blocks.py: 108 passed
- test_cross_fitted_longitudinal_msm.py: 42 passed, 11 warnings
- test_crossfit_leakage.py: 3 passed, 1 warning
- test_ctmle.py: 106 passed, 13 warnings
- test_ctmle_cache_retention.py: 7 passed
- test_ctmle_multi_arm_selector.py: 13 passed
- test_ctmle_oat_per_arm_parametric_crossfit_study_design.py: 29 passed
- test_ctmle_oat_per_arm_parametric_extensions_study_design.py: 50 passed
- test_ctmle_oat_per_arm_parametric_study_design.py: 30 passed
- test_ctmle_search_speed.py: 14 passed, 4 warnings
- test_ctmle_slim_path.py: 10 passed
- test_curve_assessment.py: 31 passed, 2 warnings
- test_datasets.py: 123 passed, 2 warnings
- test_datasets_longitudinal.py: 91 passed
- test_degenerate_weights_and_names.py: 8 passed
- test_density_projection.py: 34 passed
- test_density_ratio_stack.py: 65 passed
- test_density_reconstruction.py: 72 passed
- test_documentation_api.py: 391 passed, 48 warnings
- test_documentation_runtime.py: 323 passed, 24 deselected, 113 warnings
- test_dose_response_npcausal_design.py: 36 passed
- test_drift_retention.py: 37 passed
- test_drtmle_crossfit.py: 77 passed
- test_drtmle_fit.py: 89 passed
- test_drtmle_foldwise_fix6_design.py: 46 passed
