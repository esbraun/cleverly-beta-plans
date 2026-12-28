# Batch 08: test_inference to test_learned_regimen_three_node_adaptive_design
Read: 76 modules, 1591 test functions; opened code of about 130.

All paths are under `tests/unit/`. No test was run.

## Remove
| test (path:line::name) | why | covered by | confidence |
|---|---|---|---|
| `test_the_module_list_holds_every_study_specific_import`, 5 copies: `test_inverse_weight_calibration_design.py:473`, `test_inverse_weight_calibration_families_declared_design.py:222`, `test_inverse_weight_calibration_longitudinal_design.py:314`, `test_learned_regimen_ltmle_design.py:194`, `test_learned_regimen_three_node_adaptive_design.py:164` | A pre-run check. All five studies are now committed, so two tests over every registered study repeat it. | `test_study_provenance.py::test_the_manifest_names_every_study_specific_module` (required imports are in the manifest) with `test_method_evidence.py::test_the_subject_side_is_identified_rather_than_described` (manifest modules equal `study.modules`). Ten modules outside this batch hold a copy; check that each study is committed. | high |
| `test_ipsi_repeated_method_study.py:310::test_the_property_sizes_cover_the_three_control_families` | It makes the same call and the same three comparisons. | Same file `:287::test_each_declared_size_is_the_rule_applied_to_the_pilot_tables`, through `declared_sizes()`. | high |
| `test_ipsi_repeated_method_study.py:786::test_an_older_plan_is_stamped_once_and_only_without_an_n_override` | It tests a migration of uncommitted pilot folders from the first driver. The pilots are recorded, and `CLAUDE.md` rules out re-stamps. | Nothing needs to cover it. Remove `pilot.stamp`, its CLI mode and its README section too. | high |
| `test_known_mechanism_study_design.py:197::test_the_runners_and_their_regenerators_exist` | It checks that files exist. | `test_method_evidence.py::test_the_manifest_hashes_every_published_result` hashes each `run_study.R`; all three manifests list theirs. | high |
| `test_inference_status_registry.py:421::test_no_count_is_written_by_hand_in_the_module` | A source grep. Any new `10` or `40` in the module fails it. | Same file `:336::test_the_reason_states_the_floor_and_the_threshold_it_applies` formats the expected text from the constants, so drift fails there. | high |
| `test_inference_status_registry.py:116::test_the_documented_names_are_the_leaf_objects` | It checks a re-export, which the rules exclude. | Nothing needs to cover it. | high |
| `test_inference_status_registry.py:205::test_the_page_lists_every_member_once` | Two other tests imply it. | Same file `:209` (page equals `influence_curve` plus the records, in order) and `:109` (records equal the type's members). | high |
| `test_inference_status_registry.py:173::test_a_withheld_record_states_no_shown_reason` | The constructor raises on this state, so no record can hold it. | Same file `:177::test_a_record_that_disagrees_with_its_interval_is_refused` and `:231::test_the_shown_statuses_are_the_ones_the_owner_chose`. | high |
| `test_inference.py:522::test_cluster_sums_add_up` and `:529::test_cluster_sums_handle_a_matrix` | One checks a total and one checks a shape. | Same file `:535::test_cluster_sums_match_an_unbuffered_scatter_add` compares every value and the shape, for a vector and for 1 and 4 columns. | high |
| `test_inference.py:995::test_clustering_widens_the_bands` | It asserts only that the critical value is finite. | Same file `:1061::test_the_codes_give_the_cluster_band` (exact value) and `:1078::test_witness_row_draws_fall_to_the_pointwise_floor` (cluster draws exceed row draws by 0.15). | high |
| `test_intervention_kind_refusals.py:322::test_no_message_calls_an_intervention_something_else` | It checks that two retired phrases stay absent. | Same file `:275::test_identify_refuses_the_item_by_its_typed_estimand` checks the type, the field and the remedy for the same rows. | high |
| `test_ipsi_fit.py:97::test_positivity_still_reports_because_the_mechanism_still_matters` | It asserts only `support() is not None`. | Same file `:172::test_the_single_support_operation_dispatches_to_the_incremental_report`, same fit and same call. | high |
| `test_ipsi_fit.py:130::test_the_default_bound_is_not_refused` | It only constructs the estimator. | The module fixture `fit` does the same without `g_bounds`, and then fits. | high |
| `test_ipsi_fit.py:50::test_the_axis_is_recorded_on_the_config` | It repeats one assertion. | Same file `:275::test_every_array_and_the_axis_come_back` asserts the axis on the saved and loaded fit. | medium |
| `test_ipsi_fit.py:219::test_the_missingness_mechanism_is_fitted` | It asserts only `is not None`. | Same file `:247::test_the_mechanism_sweep_is_allowed_but_the_propensity_sweep_is_not` sweeps that mechanism. | medium |
| `test_influence_gateaux_longitudinal_policy.py:767::test_fingerprint_helper_is_the_values_digest_without_a_policy` | It restates the first branch of the private `_plan_fingerprint`. | Same file `:484` (a one-hot policy and its rule share a digest) and `test_longitudinal_policy_plumbing.py` line 356 (different plans have different digests). | medium |

## Redesign
| test | problem | replacement | confidence |
|---|---|---|---|
| `test_lean_checkout.py:138::test_the_differential_lists_its_subjects_without_the_refusing_predicate` | It asserts that a module lacks one name. | Report one registered study's `property-replicates.parquet` as left out (patch `manifest.omitted`), import `property_differential` afresh, and assert that the import succeeds and `SUBJECTS` lists that study. | high |
| `test_ipsi_e2e.py:207`, `:228`, `:307`, `:324`, `:372` (R3, R4, R6, R7) | Each compares a full paragraph, so any wording edit fails it. | Keep the refusal, its type and `refusal.reason`. Assert the node (R3, R4), the estimate's name and value (R6), and the remedy each one names. | high |
| `test_inference.py:1333::test_simultaneous_bands_refuse_a_second_moment_estimate` | The same problem. | Keep the reason, both refused names, `covariance_rule='second_moment'` and the mixed case. | high |
| `test_inference.py:1510::test_the_diagnostic_names_are_one_table` | A second copy of a 24-entry private table. | Keep the published column names as literals where a user reads them. `:1490` holds three, and `test_few_cluster_reference.py` line 850 holds the bootstrap three. Add literals for the omitted-variable and fold-report columns to their own frame tests, then drop the table. | medium |

## Merge
- `test_inference.py:1689` and `:1695` (selector strategies). The first says "do not overlap" but checks only the union. Make one test: the union equals the type's members, and `CTMLE_SELECTOR_STRATEGIES` is disjoint from `{"oat", "derivative"}`. High.
- `test_inference_status_registry.py:403::test_the_floor_table_names_the_estimate_tables` into `:336`. The family loop and the "floors by fit" assertion repeat. Move only the "without an entry" threshold assertion. High.
- `test_ipsi_repeated_method_study.py:287` and `:321`. Both apply the same rules to the same tables. `declared_sizes()` exists only for the test. Keep `:321`, move the `n` and `STUDY.replicates` assertions of `:287` into it, and drop `declared_sizes()`. `:321` then covers the removed `:310`. Medium.

## Noted, not proposed
These are protected, so the owner decides.
- `test_ipsi_binary_surface.py` compares refits with committed rows by `==` off CI and at `1e-12` on CI. The `==` branch can fail on a developer's machine. Its three operation-order tests fail on a neutral refactor.
- `test_learned_regimen_ltmle_design.py:439` and `:666`, and `test_learned_regimen_three_node_adaptive_design.py:307`, recompute rejected options (a refused seed, an unused budget fallback). They protect no published number.

## Verdict
The batch is healthy. The Gateaux, IPSI, known-mechanism and known-score modules compare fits with exact laws and carry real mutation controls, and I found no gap that met the bar. The weak tests are in the status registry, repeated study plumbing and full-text refusals.
