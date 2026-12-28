# Batch 13: test_omitted_variable_part_g to test_plotting_confounding
Read: 65 modules, 1603 test functions; opened code of about 75.

Paths are under `tests/unit/`. No test was run; every claim comes from reading the code.

**Fix first:** `test_parallel_budget.py:64` cannot fail (first Redesign row).

## Remove
| test (path:line::name) | why | covered by | confidence |
| --- | --- | --- | --- |
| test_plasmode_refutation.py:143::TestPlasmodeScope::test_a_weighted_fit_is_refused | An exact copy, with the same body and fixture. | Same file, line 102, `TestPlasmodeRefutation::test_a_weighted_fit_is_refused`. | high |
| test_plots_guide.py:33::test_the_plots_guide_borrows_the_module_docstrings_functions | A third comparison of lists that two other tests already tie together. | Line 27 of the same file ties the guide to `plotting.__all__`. test_plotting_result_matrix.py::test_every_public_plot_is_in_the_matrix and ::test_the_module_table_lists_every_plot tie `__all__` and the docstring to one table. | high |
| test_omitted_variable_standard_error.py:271::test_the_helper_runs_once_for_each_conditional_parameter_and_never_otherwise | Counts calls of the private `_conditioning_share_influence`. Inlining the helper breaks it with no change in any result. | Same file: the two `test_the_curve_is_the_gateaux_derivative` tests compare the exact curve for conditional and unconditional parameters. Controls `test_m1_...` and `test_m6_...` show that a lost term and an extra term both fail. | high |
| test_outcome_adaptive_per_arm.py:934::test_the_sklearn_learner_fits_take_the_generated_design_status | The same three assertions on the same binary and three-arm configurations with sklearn learners. | test_outcome_adaptive_status.py::TestEveryPerArmFitWithholdsItsInterval::test_the_predicate_refuses_the_sklearn_learners, cases `binary` and `multi_arm`. | high |
| test_outcome_by_arm.py:1129::test_the_config_records_the_setting | Reads one config field back. | Same class, `test_a_saved_result_keeps_the_setting_and_the_predictions`: reads the field after a save and load. | high |
| test_outcome_by_arm.py:1125::test_every_engine_takes_the_keyword | Reads a constructor argument back. | Same file: `test_the_primary_fit_is_per_arm_too` (DRTMLE) and `test_the_honest_base_is_the_hand_fitted_arm_models` (CTMLE) fit with the option and compare with hand-fitted models. | high |
| test_patience.py:546::test_every_selector_strategy_accepts_a_patience | Reads a constructor argument back. | Same file, `test_a_patience_beyond_the_path_equals_the_whole_path_fit`: fits every entry of the same `STRATEGIES` with a patience and reads `selection.patience`. | high |
| test_parallel_budget.py:103::test_the_studies_keep_their_measured_setting | Asserts that the constant `STUDY_JOBS` is 2. It is a scheduling setting, not a declared study constant, and its measurement is recorded beside it. | Nothing needed. test_parallel_invariance.py shows that `n_jobs` cannot change an answer. | high |
| test_omitted_variable_refusals.py:436::test_the_declared_order_is_the_one_the_rules_assume | Restates the whole private rule tuple, so a new or renamed rule fails it. Only two orderings matter. | Same file: `test_a_later_rule_placed_before_longitudinal_would_have_raised` (longitudinal comes first) and `test_a_real_incremental_fit_hears_its_own_reason` (axis before parameters). | medium |
| test_omitted_variable_refusals.py:447::test_the_longitudinal_reason_is_the_literal_the_facade_published | Pins a full sentence through a stub class. | test_assessment_contract.py::test_longitudinal_sensitivity_is_a_capability_aware_facade: the public call on a real fit, matching the reason and F16. Move the `IMPLEMENTATION_GAP` assertion there. | medium |
| test_omitted_variable_refusals.py:926::test_a_fitted_mechanism_refuses_too | A SuperLearner mechanism refuses each limit accessor. | test_omitted_variable_plugin_refusals.py::test_the_default_learner_is_a_super_learner: same key, and its `assert_refusal` loops over every accessor. | medium |

## Redesign
| test | problem | replacement | confidence |
| --- | --- | --- | --- |
| test_parallel_budget.py:64::test_it_does_not_simply_report_the_host | It sets a limit of one core, then asserts `available_cores() <= host`. An implementation that returns `os.cpu_count()` passes, which is the defect the test names. | Assert `available_cores() == 1` under `LOKY_MAX_CPU_COUNT=1`. | high |
| test_option_support.py: seven tests that assert `OPTION_STUDIES_ROADMAP not in evidence(...)` (lines 79 to 238), and test_option_patience_witness.py:184 and :193 | They check that the retired id `X76` stays out of the evidence. | Drop the constant and those assertions. Keep the row, label and reason checks. | high |
| test_outcome_by_arm.py:1161::test_a_bootstrap_replicate_refits_the_nuisances_per_arm | Counts calls of the private `_fit_outcome_by_arm`. | Pass an outcome learner that records its fits. Assert eight fits for three replicates plus the original, each on one arm's rows with two covariate columns. | high |
| test_optimal_rule_sensitivity.py:945::test_the_facade_routes_nu_regressor | Also spies on the private `uniform_gains` and requires one call. | Drop the spy. The recording regressor's `fitted` list already proves that the public keyword arrives. | high |
| test_planned_fits_refit.py:460::test_the_fit_calls_its_preflight_as_often_as_before_the_preview | Pins counts of private preflight calls measured on an old `origin/main` (such as 3 for a CDE). A neutral refactor fails it. | Remove the baseline. Lines 496 and 544 keep the fit and the preview on one preflight. | medium |
| test_planned_fits_parity.py:91::test_every_use_of_the_refusal_helper_replays_through_the_preview | A scan of the test sources, with a hand-kept count (`>= 55`), in a module that fits models on every interpreter. | Keep the import rule. Move it to a static `_sites` module and replace the count with "not empty". | medium |
| test_omitted_variable_plugin_refusals.py, the learner, fold and record clauses that use `full_text` or `full_pattern` (lines 297 to 740) | Each pins the complete sentence, although each refusal has a stable `key`. | In `assert_refusal`, keep the key, reason, alternative, roadmap and every accessor, mapping and summary check. Match only the clause's own fact (learner, step, fold or arm). | medium |
| test_outcome_adaptive_per_arm_extensions.py:1192, :1204, :1258 and :1341 | They pin whole paragraphs of refusal text. | Match the stratum, arm and design named, the open item, and the remedy. Keep every `NeverFit.calls == 0`. | medium |
| test_parametric_gformula_comparator.py:316::test_the_runner_registers_the_shims_a_wheel_without_them_needs | Searches the runner's source for quoted strings. | Call `_register_shims` with a patched `sys.modules` and check both modules. Run `run_fixture` with a stub comparator and check that it receives `sim_trunc=False` and `nsamples=0`. | medium |
| test_package_metadata.py:14 and :19 | Line 14 repeats the `0.2.N` pattern that `validate_tag` owns and line 34 checks. Line 19 is a second copy of `pyproject.toml` fields. | Keep the installed version against `__version__`. Drop the pattern and the copied fields. | medium |

## Merge
- **Pending state of the option fixtures** (test_option_fixtures.py, medium). All four R runs are committed, and `test_every_registered_fixture_is_present` requires that. About ten tests still exercise a "pending" state that no entry uses: lines 165, 169, 175, 203, 252, 271, 793, 796, 801 and 810. Remove the state from `registry.py` and these controls in one change. Keep the parity tests, the checksum, image-id and missing-file controls, and the check that each evidence page names every fixture.

## Verdict
The batch is healthy. Most of it is exact-law witnesses with mutation controls, study declarations recomputed from pilots, and refusals through public calls; I propose nothing against those. The weak spots are small: one check that cannot fail, a few exact repeats, retired ids, and private call counts. The largest maintenance cost is full refusal sentences pinned where a stable key exists.
