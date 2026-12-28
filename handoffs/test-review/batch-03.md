# Batch 03: categorical_incremental_exact to continuous_msm_weighted_fluctuation
Read: 64 modules, 1449 test functions; opened code of 28.

Paths are under `tests/unit/` unless stated.

## Remove
| test (path:line::name) | why | covered by | confidence |
| --- | --- | --- | --- |
| test_continuous_longitudinal_coarsen.py:291::test_the_memory_refusal_names_its_budget_and_the_default_ceiling | The body is a line-for-line copy of a test with the same name. It has nothing to do with coarsening. | test_continuous_longitudinal_memory.py:452::test_the_memory_refusal_names_its_budget_and_the_default_ceiling (same calls, same assertions) | high |
| test_causal_data.py:1038::test_a_counterfactual_arm_is_still_validated | Same frame, same call `counterfactual_design(2.0)`, same refusal. | test_causal_data.py:729::test_counterfactual_design_rejects_an_arm_outside_the_support | high |
| test_causal_data.py:1034::test_a_binary_design_is_still_the_code_itself | Checks one column of the block that `treatment_design` stacks. | test_causal_data.py:699::test_a_binary_design_is_byte_identical_to_the_single_column_form (whole design, to the byte) | high |
| test_causal_data.py:1043::test_a_multi_arm_design_is_still_indicators | Checks only the width 2 of the three-arm block. | test_causal_data.py:712::test_a_three_arm_design_uses_drop_first_indicators (width and every indicator pattern) | high |
| test_cluster_jackknife.py:750::test_the_module_lists_every_public_name | Export check: `__all__` is a subset of `dir()`. The rules exclude it, and the module's tests use the functions. | The rest of the module, for example :141 and :532; ruff reports an undefined name in `__all__` | high |
| test_cluster_jackknife.py:729::test_ltmle_keeps_the_option | Asks a private lookup about LTMLE names, but only `TMLE` calls that lookup (`estimators/tmle.py:2405`), so it cannot show what an LTMLE fit does. | test_cluster_jackknife.py:500::test_ltmle_refuses_nine_clusters_and_runs_ten and :241 (real LTMLE jackknife fits) | high |
| test_cluster_limits.py:62::test_no_row_declares_the_old_qualifier | Checks that a removed name (`large_clusters`) stays removed. Nothing in `src/` uses it. | None needed. The live options are checked at :43, :47 and :56 | high |
| test_causal_study.py:1616::test_the_attributable_set_is_par_and_paf | A constant equals its own literal. | test_causal_study.py:878::test_missing_population_interventions_identify_the_mar_stack (the behaviour the set selects) | high |
| test_continuous_longitudinal.py:908::test_in_sample_fits_take_the_default_libraries | Reads a private predicate and the first words of a message. The constructor itself raises when the predicate is false. | test_continuous_longitudinal.py:205::test_result_reads_every_regime (its fixture is an in-sample fit with the same `COX` libraries); the refusal side is at :572 | high |
| test_categorical_ipsi_laws.py:77::test_the_raw_arm_order_is_not_the_sorted_order | One assertion on the same law module, repeated. | test_categorical_ipsi_exact.py:135::test_the_tilt_is_resolved_by_label_not_by_position (same assertion, then the fit that needs it) | high |
| test_cluster_ratio_variance.py:331::test_a_fold_evaluated_fit_refuses_and_redirects | Same refusal of `cv_evaluation=True` at unequal cluster sizes, with a weaker check. The mechanism learner does not enter the refusal. | test_cluster_status.py:256::test_cv_evaluation_refuses_and_redirects_to_the_stacked_report (same reason code, plus the sizes and the remedy) | high |
| test_cde_diagnostics.py:428::test_it_reports_the_level | Tests `direct_effect.describe`, which no code in `src/` calls. Remove the function (and its `__all__` entry) with the test. | test_cde_diagnostics.py:432::test_the_fit_summary_carries_it (the sentence a user sees) | high |
| test_cde_identification_contract.py:121::test_the_study_reaches_the_prefixes_through_the_module_that_owns_them | Greps `study.py` for literals. | test_cde_identification_contract.py:102 (each prefix matches its owner's sentence); test_causal_study.py:719 and :1885 check the printed substitutions | medium |
| test_continuous_longitudinal_design.py:867::test_the_budget_table_is_filled | Looks for a leftover `SMOKE_` placeholder and the text `--jobs` in prose. The declared run is done and committed. It reads no number. | None needed; the sizes and floors are recomputed at :21, :825 and :884 | medium |
| test_cluster_interval_floors.py:452::test_cluster_labels_are_the_requested_count | Tests the test helpers, not the library. | test_cluster_interval_floors.py:187 (`reference_df` at each floor fails if a helper returns another count) | medium |
| test_collaborative_learner_messages.py:194::test_refute_annotates_every_accepted_point_declaration | Greps the text of a type annotation. | test_generated_point_families.py uses both declarations; a type checker owns the annotation | medium |

After the three removals at test_causal_data.py:1034 to 1043, the class `TestTheDiscretePathDidNotMove`
holds only :1028 (the default `treatment_kind`). Move that one beside :64.

## Redesign
| test | problem | replacement | confidence |
| --- | --- | --- | --- |
| test_cde_diagnostics.py:382::test_its_label_names_a_bound_for_every_factor (and its twin in batch 17, test_sensitivity_multi_arm.py:781::test_its_label_names_the_bound_each_factor_met) | `PositivityReport._bound_label` has no caller in `src/`. The summary builds this text in `_positivity_summary.py`, so the test passes even if the printed limits are wrong. | Assert on `report.summary(detail="full")` that the `P(A=a,Delta=1,Z=z\|W)` row prints the propensity limits and two nuisance limits, as test_drtmle_missing.py does near line 1053. Then delete `_bound_label` and its mention in the class docstring. | high |
| test_causal_study.py:344::test_the_reserved_intercept_column_survives_the_constant_sweep | The first half scans every source file for a literal. The second half already fails if the two ends disagree, because the column is then dropped. | Delete the scan and keep the study, the fit and the empty adjustment set. | high |
| test_conditional_contrast.py:1097::test_x97_settings_the_assessment_cannot_honour and :1028::test_x97_several_compare_columns | Both pin whole refusal paragraphs, so any rewording fails up to 13 cases. | Keep the reason code, the roadmap id and `NeverFit.calls == 0`. Replace the paragraphs with a check that the alternative names the setting to change (`repeats=1`, `n_bootstrap=0`, and so on; "one column as compare=" at :1028). | high |
| test_categorical_ipsi_declaration.py:103, :114 and :132 (r1, r2, one declaration per node) | Whole refusal sentences are pinned. The fact that matters is which node, key and levels are named. | Keep the reason code. Assert that the message holds the node, the bad key, the level list and, for r1, the example `Incremental({'high': 2.0})`. | medium |
| test_composite_missing_data.py:1279::test_no_construction_is_chosen_by_the_outcome_flag | Compares source lines of three private methods, so a rename or a line wrap fails it. | On the observational `delta=` fit of :1230, assert the public record: `extra["drtmle"].missing_data == "composite"` and that its reduction is not `"missing_outcome"`. The randomized side is at :1257. | medium |
| tests/e2e/test_causal_workflow.py:24::test_the_new_binary_ate_path_is_bit_for_bit_the_existing_fit | One line, `not hasattr(result, "single")`, checks that a name is absent. | Drop that line and keep the rest, which is a strong end-to-end test. | medium |

## Verdict
The batch is healthy. Most of it is exact-law comparisons, mutation controls, refusals before any learner,
and registered-study declarations, and none of those should change. The weak tests are few: repeated
checks in `test_causal_data.py`, a copied memory test, some source greps, and two tests of methods that
the library no longer calls. No gap met the bar.
