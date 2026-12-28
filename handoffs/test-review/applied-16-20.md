# Applied: batches 16 to 20

By finding (95): 53 removed, 34 redesigned, 3 merged, 1 rejected, 4 left for others.

Paths are under `tests/unit/`. One line per finding. `git diff` holds the detail.

## Removed

Batch 16
- test_riesz_refusals::test_a_built_shipping_row_is_available_and_nothing_else_is.
- test_riesz_longitudinal::test_the_regimen_row_is_built.
- test_repeated_outcome_study_route::test_wc_the_listing_withholds_every_kind_outside_the_allowlist.
- test_rule_and_intervention_declarations: ::test_the_declaration_is_the_last_field, ::test_the_record_calls_the_one_predicate, ::test_every_site_calls_the_one_refusal.
- The module-list copies in test_riesz_{direct,point,weak_overlap,regimen}_design and test_score_assessment_design. No listed or declared gap covers the five studies, so the two registry checks imply each copy.
- test_riesz_direct::test_the_direct_condition_names_assumption_7_and_no_learner.
- test_repeated_outcome_sdr_mutations::test_the_reference_counts_eleven_controls. Every control stays.

Batch 17
- test_sensitivity_argument_edges: the three `evalue_from_rr` tests.
- test_simulated_confounding_survival::test_the_refusal_texts_name_their_own_argument.
- test_simulated_confounding::test_the_public_result_protocol_declares_a_family_and_no_data.
- test_shift_fit: ::test_the_parameters_are_named_by_the_policy_not_by_an_arm, ::test_support_dispatches_to_the_density_ratio_report.
- test_sensitivity_summaries::test_the_tipping_gamma_stays_a_number.
- test_sdr_repeated_method_study: ::test_the_regeneration_driver_skips_the_properties_on_request, ::test_the_study_seeds_are_unique, ::test_each_clause_the_module_uses_has_a_witness_in_the_binding_table (the differential job makes the same three checks for this subject).
- test_separable_effects_design: ::test_the_seed_streams_are_this_studys_own, ::test_the_record_lists_every_study_specific_module.
- test_sequential_baselines_design::test_the_seeds_are_the_studys_own: the first two assertions only. The `LARGE_SEED` check stays, renamed ::test_the_large_sample_seed_is_the_studys_own.
- test_sequential_baselines_repeats::test_the_refusal_does_not_reach_the_cross_fitted_engines.
- test_simulated_confounding_continuous::test_t14i_the_sweep_runs_the_row_on_both_continuous_kinds.
- test_sensitivity_limit_causes::test_every_note_text_of_a_cause_has_its_slots. No other test read the cause in the width note or the limit in the strength note, so two tests of printed notes now do.
- test_sensitivity_units::test_both_capability_rows_name_equal_strengths; test_shift_submodel::test_the_identification_text_limits_what_a_cap_secures.

Batch 18
- test_split_plan: ::test_the_permutation_leaves_a_cell_below_the_supplied_fold_count, both bootstrap refusals, ::test_a_hand_built_plan_is_refused_at_declaration_before_any_learner, ::test_only_a_split_plan_is_accepted, ::test_a_repeat_count_below_one_is_refused_at_declaration.
- test_stratified_refusals: the two natural-course tests; module docstring corrected.
- test_stochastic_regime_densities: ::test_the_declaration_is_the_last_field, ::test_every_site_calls_the_one_refusal.
- test_structural_nested_mean: ::test_the_floor_is_on_by_default, ::test_the_single_split_fold_floor_is_five; test_structural_repeats::test_the_repeat_threshold_is_pinned.
- test_structural_memory_guard::test_the_nuisance_regressions_hand_their_folds_n_jobs.
- test_stopping_rule_longitudinal::test_the_sdr_and_ipsi_lists_name_the_rule, and the same two lines in test_step_bound.
- test_stopping_rule: ::test_a_longitudinal_design_carries_a_declared_rule_to_the_engine, ::test_the_warning_template, ::test_the_default_rule_fits_the_same_as_leaving_it_out.
- test_stopping_rule_report: the two template tests.
- test_step_bound: ::test_the_one_step_group_refuses_the_bound and the two default-fit tests.
- test_structural_nested_mean_comparator::test_the_driver_reads_the_pin_from_the_study_module.
- test_structural_few_rows::test_the_status_texts_name_the_two_cases_of_the_structural_model.

Batch 19
- test_support_rows: ::test_the_counts, ::test_each_case_slug_is_evidence_of_its_row, ::test_the_cases_cover_the_studies_the_rows_name.
- test_support_dispositions::test_the_help_text_names_the_draft_option; test_support_measurement::test_the_help_text_names_every_option.
- test_treatment_covariates::test_the_text_is_the_pinned_one.
- test_treatment_covariates_collaborative::test_the_theorem_page_has_the_one_wrong_table_behind_the_line.

Batch 20
- test_weight_summaries: ::test_the_bounded_fixture_moves_different_shares_by_node, ::test_node_weights_is_unchanged and its pasted baseline.
- test_weighted_ltmle_method_study::test_property_efficiency_bounds_are_finite_and_nonzero; its equal-keys line moved to the next test.
- test_weight_calibration::test_a_supported_point_fit_is_not_refused.
- tests/e2e/test_variants.py::TestWeightsAndClusters::test_observation_weights_change_the_estimate; its score check moved to ::test_sampling_weights_move_the_estimate_to_the_population.

## Redesigned

Batch 16
- test_riesz_direct, the empty-level refusal: the wall-time bound is now a spy that fails if an unbounded problem is solved. The proposed patch (no solve at all) is wrong: the untreated member has a minimizer and is solved first. Renamed `..._is_refused_before_its_solve`.
- test_riesz_direct::test_only_active_fold_support_is_live and test_riesz_persistence::test_eager_training_support_reproduces_the_complete_fit: sort counts are upper bounds; the stride line is gone; every equality stays.
- test_replicate_weights: ::test_t19_refit_limits_refuse_with_the_route calls both operations on a BRR refit fit; ::test_t14_fit_refusals_beside_replicates compares the refusal records and replaces the constant test; ::test_t19_the_backstop_withholds_a_narrow_estimate checks `supplies_inference` and replaces the status test.
- test_rm19_one_sided_increment_diagnostic: the source grep is now ::test_step_av_runs_the_counting_step_and_the_rule_of_v2, which runs `condition_part_a`; the all-manifests loop is gone.
- test_riesz_{direct,point,regimen,weak_overlap}_design::test_the_declared_run_form_regenerates_the_study runs the driver as `__main__` with `run` recorded.
- test_repeated_outcome_subclasses::test_the_refusal_names_the_kinds_of_the_allowlist and test_restricted_mean_estimand::test_rg5_rg6_rg7_the_method_table match short phrases.

Batch 17
- tests/e2e/test_sensitivity_and_validation.py::test_the_interval_search_follows_the_targeted_limit and test_sensitivity_multi_arm::test_the_tipping_point_reads_a_multi_arm_name require a crossing and check its value.
- test_simulated_confounding: the pinned rule table is now ::test_a_fit_that_breaks_two_rules_hears_the_first (four orders that matter); the count search is gone.
- test_shared_nuisances: a counting treatment learner (4 fits shared, 8 per level) replaces the flag. The `CTMLE` half is removed, not redesigned: `CTMLE` refuses an intermediate, so nothing reaches that flag.
- test_sequential_design (removed field names) and test_sharding (second literal): the named lines dropped.

Batch 18
- test_structural_repeats: the preview equals the unclustered plan and 22/5 of the five-fold plan; the split-spread plot checks the 11 estimates and the median line.
- test_structural_memory_guard: the order is checked by a refused fit under `max_memory_bytes=1`.
- test_step_bound and test_stopping_rule: refusal identity, reason and the typed keywords replace whole messages.

Batch 19
- test_targeting_failures::test_the_iteration_cap_is_named: checked nothing; now one bound-limited row cannot converge in one iteration and does at the default cap.
- test_survival_ctmle_planned_work: `greedy_rule` fails if called, in place of the timer.
- test_survival_ctmle and test_survival_ctmle_retention: the `greedy_rule` mutants are switches of one copy, which equals the shipped rule on the scripted table and on a fit. All controls kept. The `path` mutant stays a source edit.
- test_survival_node_bounds_design: calls `hazard_exceedance` on four cases.
- test_support_rows::test_the_hazard_row_states_that_its_bounds_rarely_bind reads the share from `properties.csv`.
- test_survival_calibration_{local,continuous}_registry: pages flattened once.
- test_summary_and_message_accuracy: two tests became one on the raised message.
- test_treatment_covariates_collaborative: the docstring search and the constant-equals-copy line dropped.

Batch 20
- test_x141_p3_traced: hashes dropped; three problems added (line search exhausted, singular Hessian, zero weight), each checked to reach its exit.
- test_x26_red_cells_reading and test_x94_sc_reading: the pages' phrases are built from the committed readings.
- test_vector_density_route::test_parallel_workers_each_count_a_copy_of_the_designs: a refusal at two workers in memory that fits one.
- test_vector_study_spine: only the method-level refusal kept, as ::test_the_classifier_route_refuses_density_bins_on_the_method.

## Merged

- test_sdr_repeated_method_study::test_the_fit_sets_emit_exactly_the_declared_cells: one pass through `generate_property_rows`; the direct form is compared on one fit set.
- test_serialization: two loaded-result tests are now ::test_a_loaded_result_recomputes_what_the_artifact_leaves_out.
- test_split_plan: the one-fold conflict is a case of the shared table; the disabled case was there already.

## Rejected

- test_weight_calibration, the two division scans (batch 20): a narrower scan that recognises a probability by its name would pass a membership divisor under a new name. That loosens a guard on the weights.

## Left for others

- docs/technical-reference/validation-methods.md:3367: the page names a removed test. Replace the first sentence with: "`test_a_fit_that_breaks_two_rules_hears_the_first` in `tests/unit/test_simulated_confounding.py` checks the orders of the fit-wide table that matter."
- docs/technical-reference/longitudinal-tmle.md:3752: change "the eleven mutation controls" to "the mutation controls".
- tests/diagnostics/x141_p3_c1/traced.py: delete `shipped_sources`, its `__all__` entry, `import inspect` and `from cleverly.fluctuation import _stacked`. In the module docstring, say that the unit test "checks the copies against the shipped functions bit for bit" in place of "pins the copies to the shipped functions' source and checks them bit for bit".
- tests/studies/support_cases.py (batch 19, `test_each_source_names_a_line_of_an_existing_file`): store each case's `source` as `file::function`. Then the test in test_support_rows.py asserts that the file defines the function.
- src/cleverly/_support.py (batch 19, `test_every_point_treatment_qualifier_has_its_own_words`): declare `POINT_QUALIFIERS`, a frozenset of the names `point_key` adds, and have `point_key` raise on an undeclared name. Then test_summary_contract.py iterates over it, and `_point_qualifiers` goes.
- Library, found here: the free function `simulated_confounding(result)` on a regimen `riesz_tmle` fit gives the longitudinal censoring refusal (F13), and `result.sensitivity.simulated_confounding()` gives the Riesz one (R2). `sensitivity/simulated_confounding.py:2181` enters the longitudinal route before the fit-wide rules. Fix: at the top of that branch, raise `_fit_wide_refusal(result)` when it is not None. Then the Riesz case of `test_a_fit_that_breaks_two_rules_hears_the_first` can use the public call.
- tests/ci-durations.json still lists removed and renamed tests: refresh it.
- Kept for the coordinator, untouched: test_weight_intake.py (both rows of batch 20) and test_sdr_repeated_method_study.py::test_the_module_list_holds_every_study_specific_import.
- Other batches: test_regimen_rule_declarations.py (:203, :897) has the same last-field and identity tests as the ones removed here.

## Mutations and runs

Each new or changed check below went red under a patched defect, set by a pytest plugin outside the tree: the unbounded solve, extra sorts, a wrong driver study, a lost refit refusal, a lost V2 rule, a reversed rule order, a fixed or missing tipping point, both note slots, the guard before the refusal, a one-split preview, shifted plot points, a wrong failure name, a narrowed or unmasked hazard witness, a rule that accepts ties, shifted committed readings (five page checks), workers' copies not counted, a dropped trace flag, a wrong zero-weight exit, per-level nuisance fits, a search in the preview, a shifted direct fit and a missing declared cell. Phrase-only and trimmed checks were not mutated.

All 69 edited modules pass (one pytest process at a time). No failure remains. The first run of test_simulated_confounding.py had one failure, in the new test, which showed the library item above; the module passes since. `ruff check` and `ruff format` are clean. The merged SDR test takes about 6 s here with one BLAS thread; the CI table lists 423 s, which I did not reproduce, so the saving is unmeasured.
