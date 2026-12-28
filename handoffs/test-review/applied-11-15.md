# Applied: batches 11 to 15

Line numbers are those of the findings. `[NN]` is the batch.

## Removed
- [11] test_longitudinal_truncation_refit `test_repeats_is_the_only_appended_constructor_slot`
- [11] e2e/test_ltmle `test_the_signature_defaults_to_the_sample_size_rule`
- [11] test_marginal_sensitivity `test_the_module_names_one_owner`
- [11] test_longitudinal_memory_guard `test_ltmle_sdr_ipsi_the_drift_fit_and_survival_ctmle_run_a_guard`
- [11] test_longitudinal_node_bounds `test_the_hazard_walk_accepts_the_keyword`, `test_the_pinned_text_is_exact_for_one_regimen`
- [11] test_longitudinal_mtp_design, test_longitudinal_sdr_design, test_longitudinal_repeated_crossfit_design `test_the_study_draws_from_its_own_seeds`
- [11] test_longitudinal_mtp_design, test_mar_attributable_design `test_no_two_families_share_a_declared_stream` (checked: the general gate exempts neither study)
- [11] test_longitudinal_ratio_trim `test_the_record_holds_the_pinned_texts`
- [11] test_ltmle_bootstrap `test_the_designs_the_old_constant_licensed_map_to_rows_with_bootstrap`
- [12] test_msm_projection_weights `test_the_declaration_is_the_last_field`
- [12] test_msm_design_declaration `test_every_site_calls_the_one_refusal`
- [12] test_oat_per_arm_support `test_the_status_is_a_parameter_status`, `test_three_arms`
- [12] test_method_engine_options `test_every_new_field_has_its_same_name_shortcut`
- [12] test_multi_arm `test_every_row_gets_exactly_one_out_of_fold_prediction`, `test_training_and_validation_rows_are_disjoint`
- [12] test_msm `test_a_registered_link_is_accepted`
- [13] test_plasmode_refutation `TestPlasmodeScope::test_a_weighted_fit_is_refused`
- [13] test_plots_guide `test_the_plots_guide_borrows_the_module_docstrings_functions`
- [13] test_omitted_variable_standard_error `test_the_helper_runs_once_for_each_conditional_parameter_and_never_otherwise`
- [13] test_outcome_adaptive_per_arm `test_the_sklearn_learner_fits_take_the_generated_design_status`
- [13] test_outcome_by_arm `test_the_config_records_the_setting`, `test_every_engine_takes_the_keyword`
- [13] test_patience `test_every_selector_strategy_accepts_a_patience`
- [13] test_parallel_budget `test_the_studies_keep_their_measured_setting`
- [13] test_omitted_variable_refusals `test_the_declared_order_is_the_one_the_rules_assume`, `test_a_fitted_mechanism_refuses_too`
- [14] test_plotting_diagnostics `test_importing_the_plotting_package_does_not_import_matplotlib`, `test_every_figure_renders_to_a_png`
- [14] test_plotting_core `test_forest_subtitle_promises_no_table`, `test_forest_title_is_short_and_descriptive`
- [14] test_plotting_weights `test_the_kish_helper_agrees_with_the_accessor`, both `test_render_smoke`
- [14] test_plotting_evalue `test_png_render`, `test_a_contour_keyword_is_not_taken`
- [14] test_point_tuned_caps `test_the_point_kernel_bandwidth_is_the_shared_rule`
- [14] test_point_memory_guard `test_a_vector_treatment_still_refuses_the_budget`, `test_an_unguarded_engine_refuses_the_budget_by_name`, `test_ctmle_refuses_the_budget_at_its_fit` (the cover in test_method_engine_options now matches the engine's name)
- [14] test_policy_point_exact `test_r9_a_continuous_randomizer`
- [14] test_plotting_x106 `test_balance_selection_on_a_fit_matches`
- [15] test_regimen_rule_declarations `test_the_declaration_is_the_last_field`, `test_every_site_calls_the_one_refusal`
- [15] test_refute_learned_rule `test_no_refit_test_meets_a_learned_rule_stop`
- [15] test_refutation_gate `test_the_generated_outcome_tests_are_not_default`
- [15] test_registry `test_every_module_a_row_names_exists`, `test_every_registered_target_names_a_registered_fluctuation`
- [15] test_refusals `test_the_ledger_is_not_empty`, `test_every_kind_is_a_refusal_reason`, `test_a_real_refusal_says_what_the_derivation_would_need`
- [15] test_refusal_codes `test_the_scan_sees_a_known_hit`, `test_no_alternative_is_a_sentence`
- [15] test_repeated_outcome_container `test_repeated_is_exported_from_the_root_package`
- [15] test_projection_wald `test_wald_scans_once_per_call`
- [15] test_repeated_outcome `test_w1_runs_over_thirteen_compositions_of_each_kind`
- [14] test_plotting_curves, both `test_a_png_renders` (every figure is in `all_figures`, which the style and layout test draws)

## Redesigned
- [11] test_longitudinal_option_fixtures:97 (proposed as a removal): kept the check that every comparator has a registered fixture, since a lost registration would drop its parity test silently; dropped the hand copy.
- [11] test_longitudinal_policy_plumbing, seven refusals: facts, not paragraphs.
- [11] test_longitudinal_repeats:1075, 1085, 1345: setting and value matched, three classes kept.
- [11] test_longitudinal_ratio_trim_hazard:816: text copy dropped.
- [11] test_longitudinal_memory_guard:115 and 2241: phrase guard dropped; "up to 3.5 times", bins and remedies matched.
- [11] test_longitudinal_repeats:121: `describe` dropped from the record and `describe_config` deleted (`_longitudinal_repeats_support.py`, `_longitudinal_repeats_golden.py`). Every other field of the record was compared with the old one and is equal.
- [11] test_longitudinal_repeats:2037: the design named for a keyword must now pass that keyword, away from its default. Four keywords their designs pass at the default are listed. This found two rows naming a wrong design (`multiplier_kind`, `band_scale`), now corrected. Tables of result members, capabilities and study fields dropped. Shown red on a wrong design.
- [11] test_longitudinal_score_label:130 fits `SDR`; :145 uses a repeated fit whose second draw alone is unsolved, with a control that reads the first draw only.
- [11] test_longitudinal_node_bounds:397: one draw equals the bounded fit on its resample, and not the unbounded one.
- [12] test_mtp_declared_support:289 (checked nothing): both refusals reached and matched, the binary dose added.
- [12] test_method_evidence:3925: phrases dropped; the counts, rates and intervals of the survival page and "23 of the 25 shapes" are rendered from the committed rows.
- [12] test_method_evidence:6553 and 6580: moved to the new `test_ci_scope_sites.py` (`static` by its name). It runs the `decide` and verdict scripts with a stub `git` and `gh`. Five mutations of the scripts were red. PyYAML is not installed, so jobs are split by indent.
- [12] test_method_evidence:6591: `tier_of` line only.
- [12] test_mtp_pricing_design:604: runs `study._replicate`; the witness is kept.
- [12] test_natural_course_cvtmle_method_study:24: all 19 fragments kept, matched without regard to spacing. Dropping some would weaken the check of a rerun's runner.
- [12] test_mediation_static_reference:264, test_mtp_pricing_censored_reference:203: `hasattr` lines dropped.
- [12] test_oat_per_arm_crossfit_support:273, 365, 369, 384: limits tested at 20/21 folds and 29/30 rows; errors named.
- [12] test_mtp_component_atoms:605, test_mtp_atoms:930, test_observed_law_natural_course:353: `match` added.
- [13] test_parallel_budget:64 (could not fail): `== 1`.
- [13] test_option_support, test_option_patience_witness: `X76` assertions dropped.
- [13] test_outcome_by_arm:1161: a recording learner shows eight one-arm fits.
- [13] test_optimal_rule_sensitivity:945: spy dropped.
- [13] test_planned_fits_refit:460: baseline counts and their fixtures removed.
- [13] test_planned_fits_parity:91: moved to `test_planned_fits_sites.py`; the count is now "not empty".
- [13] test_omitted_variable_refusals:447 (proposed as a removal): sentence dropped, reason and F16 kept in place, because the cover is in batch 01.
- [13] test_omitted_variable_plugin_refusals: each clause matches its own fact; key, reason, alternative, roadmap and every accessor kept.
- [13] test_outcome_adaptive_per_arm_extensions:1192, 1204, 1258, 1341: facts matched.
- [13] test_parametric_gformula_comparator:316: shims registered and the comparator's arguments captured.
- [13] test_package_metadata:14, 19: pattern and copied fields dropped.
- [14] test_plugin_stack_engine:534: moved to `test_plugin_stack_sites.py`.
- [14] test_post_fit_assessment_battery:675: exact lengths dropped, budget kept.
- [14] test_point_vector_treatment:1156, 1171, 1192: facts, reason and roadmap id.
- [14] test_plotting_x106:94: the lasting rule is in test_plotting_result_matrix, over every sweep kind, with a control.
- [14] test_point_vector_assessment:171: contrast, two finite placebo estimates, no failure.
- [15] test_projection_refutations:321, 294, 371; test_ratio_route:285, 296; test_reduced_regressions:457, 527, 556; test_reduction_alternation:370; test_refute_request_checks:182, 189; test_refusal_test_names:34; test_projection_methods_design:504; test_projection_wald:149, 171; test_reassignment:725, 1008, 1034: as proposed. Learner fits are counted on the test's own `CellMeans`.
- [15] test_repeated_crossfit:1087: the sweep at a binding bound equals a repeated refit there, and differs from the fitted value.

## Merged
- [12] test_msm:319, 484, 492: one test over three links with unequal weights.
- [15] test_repeated_crossfit:185, 190, 197: one fit, one test.
- [15] test_repeated_crossfit:988, 993: one test.

## Rejected
- [14] test_point_measured_targets:568: tried without the frame filter. On the `linearized` and `refit` routes a later step rewrites the reason, so the public label cannot show the callback's name and the check would be lost.
- [14] merge of the style checks in test_plotting_diagnostics: the two versions differ (key box, marker colours), and the shared helper is not a module of these batches.

## Left for others
1. [15] `tests/tiers.py`: add `"render_for_reader_review"` to `STATIC`.
2. [13] Pending state of the option fixtures: it lives in `tests/canonical/option_fixtures/registry.py`. Remove `status`, `reason` and `pending` and their branches in `check_entry` and `load` there, and in the same change the controls of `tests/unit/test_option_fixtures.py` (findings' lines 165, 169, 175, 203, 252, 271, 793, 796, 801, 810) and its `pending`/`ALL_PENDING` helpers. The parity, checksum, image and missing-file controls stay. Check `tests/unit/test_longitudinal_option_fixtures.py`, which has a like state.
3. [15] test_refutation_gate:1417 (callable `effect`): untouched, the coordinator's item.
4. `docs/technical-reference/longitudinal-tmle.md`, about line 747: drop the hand counts: "at every horizon for 13 compositions of `LTMLE` and 13 of `SDR`, and for 11 of those 13 compositions of `IPSI` plus six incremental ones" to "at every horizon for each composition of `LTMLE`, `SDR` and `IPSI` that the end-of-study fit admits". `docs/technical-reference/evidence.md:606`: "over 13 compositions in" to "over the compositions in".
5. `docs/technical-reference/longitudinal-tmle.md`, about line 3127: "A registry test maps every estimator keyword, result member, assessment capability, data declaration and `CausalStudy` step to a repeated-fit witness." to "A registry test maps every estimator keyword and data declaration to a repeated-fit witness."
6. `tests/unit/test_longitudinal_learned_regimen.py:776` (batch 09 or 10): the docstring names the removed `test_longitudinal_repeats.RESULT_SURFACE`. Make it "Repeated splits are refused before any learner."
7. `tests/ci-durations.json`: three stale entries, lines 2004 and 2005 (`test_overlap_draws_or_refuses_as_with_the_full_support_report[...]`) and 2055 (`test_the_scan_sees_a_known_hit`). Drop them or regenerate the table.
8. Library question: `estimands=("ey_obs",)` with `phase_two=` or with `case_control=` is refused with a generic text about "this option's curve" that names neither the natural course nor the design. The test matches today's text.

## Runs
- Every edited module of batches 11 to 15 except test_method_evidence, whole: green. Batch 11: 976 passed. Batch 12, the three new `_sites` modules and the three other users of `_longitudinal_repeats_support`: 739. Batch 13: 1,056. Batch 14: 2,712. Batch 15: 1,028.
- Two failures of my own edits in the first pass (an argument name in test_omitted_variable_plugin_refusals, the bound chosen in test_repeated_crossfit) were fixed, and both modules rerun whole: green.
- test_method_evidence: the edited or added tests and their class pass (13). The whole module (17,724 tests) was stopped after about 25% with no failure, because it needed over an hour on the shared machine. CI or the coordinator must run the rest.
- `static` tier over `tests/unit`, with the other implementers' edits present at the time: 11,775 passed.
- `ruff check` and `ruff format --check` clean.
