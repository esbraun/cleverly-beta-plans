# Batch 15: test_projection_evidence_design to test_repeated_outcome_ipsi_mutations
Read: 83 modules, 1692 test functions; opened code of about 100.

Paths are under `tests/unit/`. One read-only probe script printed the refusals that the loose tests below catch. No test was run.

**Fix first:** `test_refutation_gate.py:1417` and `test_projection_refutations.py:321` pass for the wrong reason (first two Redesign rows).

## Remove
| test (path:line::name) | why | covered by | confidence |
| --- | --- | --- | --- |
| test_regimen_rule_declarations.py:203::test_the_declaration_is_the_last_field | Lists every `DynamicRegimen` field by hand, so any new field fails it. | Same class, `test_the_third_positional_argument_is_the_declaration`: a real positional call reads the declaration third. | high |
| test_regimen_rule_declarations.py:897::test_every_site_calls_the_one_refusal | Asserts that modules share one function object. A moved import breaks it and no user is affected. | Same file, `test_every_entry_refuses_before_any_learner_or_rule_call` and `test_a_modified_regimen_refuses_before_it_runs`: they run the entries and evaluators and check the refusal text. | high |
| test_refute_learned_rule.py:71::test_no_refit_test_meets_a_learned_rule_stop | Same call and assertion, on three of four test names. | test_refutation_gate.py::test_the_other_refit_tests_meet_no_learned_rule_stop names those three and `placebo`. | high |
| test_refutation_gate.py:923::test_the_generated_outcome_tests_are_not_default | Two membership checks on a constant. | Same class, `test_the_default_set_has_no_check_above_twenty_refits` asserts the whole default set exactly. | high |
| test_registry.py:642::test_every_module_a_row_names_exists | Looks for the same path pattern in three columns of one page. | Same class, `test_every_module_named_anywhere_in_the_document_exists` applies that pattern to the whole page. | high |
| test_registry.py:307::test_every_registered_target_names_a_registered_fluctuation | Repeats a membership check. | Same file, `test_declares_a_known_group_and_scale`: its `VALID_GROUPS` is `set(SUBMODEL_BUILDERS)`. `test_registering_a_target_with_an_unknown_group_is_refused` checks the guard that every built-in passes. | high |
| test_refusals.py:125::test_the_ledger_is_not_empty and :150::test_every_kind_is_a_refusal_reason | A count of a hand-written list, and set membership of its codes. | Same file, `test_every_row_raises_the_reason_the_source_states`: it looks each row up in `_REFUSED` and compares its kind with the raised `RefusalReason`. | high |
| test_refusal_codes.py:1010::test_the_scan_sees_a_known_hit | Pins one source path, so moving that file fails it. | Same class, `test_every_allow_list_entry_matches_a_hit_and_states_a_reason` needs real hits in `src`, and `test_the_scan_fails_a_bare_builtin_refusal` checks detection. | high |
| test_repeated_outcome_container.py:434::test_repeated_is_exported_from_the_root_package | An export check, which the rules name. | test_restricted_mean_estimand.py:1098 builds `cleverly.Repeated(...)`. | high |
| test_refusal_codes.py:844::test_no_alternative_is_a_sentence | Checks that a constant ends with a full stop. | None needed. | medium |
| test_refusals.py:204::test_a_real_refusal_says_what_the_derivation_would_need | A 60-character floor on one message (`intermediate`). | Same file, `test_every_row_raises_the_reason_the_source_states` checks the message and its code. | medium |
| test_projection_wald.py:53::test_wald_scans_once_per_call | Replaces a property to count its reads. | The refusal is in test_projection_compositions.py::test_rp7_a_draw_that_withholds_withholds_the_report. The statistic is in `test_wald_selected_covariance`. | medium |
| test_repeated_outcome.py:237::test_w1_runs_over_thirteen_compositions_of_each_kind | A hand count that evidence.md and longitudinal-tmle.md repeat. | `test_w1_each_horizon_is_the_truncated_end_of_study_fit` runs every composition, and `test_w1_a_refused_composition_refuses_like_the_end_of_study_fit` recomputes `REFUSED`. Drop the number from the pages too. | medium |

## Redesign
| test | problem | replacement | confidence |
| --- | --- | --- | --- |
| test_refutation_gate.py:1417::test_the_registered_processes_carry_a_scalar_effect | Accepts any `ValueError` or `TypeError`. What it catches is numpy's "ufunc 'isfinite' not supported": no check refuses a callable effect. | Refuse a non-scalar `effect` by name in `GaussianAdjustmentOutcome`, then match that message. | high |
| test_projection_refutations.py:321::test_a_gaussian_outcome_on_the_log_ratio_refuses | The refusal is about the binomial outcome family, not the log ratio. The difference scale gets the same text. The class name alone satisfies `"Gaussian" in ...`. | Run both scales, and match "cannot replace an original outcome family='binomial'". Rename the test. | high |
| test_repeated_crossfit.py:1087::test_a_swept_bound_moves_all_the_draws | Asserts only that two rows came back, so a sweep that moves nothing passes. | Choose a bound that binds. Compare its `psi` with a repeated refit at that bound, and assert that it differs from the fitted value. | high |
| test_render_for_reader_review.py (whole module) | It tests a documentation script and no library code, but is in no tier list, so it runs on every interpreter. | Add `render_for_reader_review` to `STATIC` in `tests/tiers.py`. Keep the tests. | high |
| test_ratio_route.py:285 and :296 | `raises(Exception, ...)`, and a `MethodConfigurationError` with no message. | Name `CapabilityError` for the first. Match "ratio=" in the second; all four methods print it. | high |
| test_reduced_regressions.py:457::test_an_unknown_reduction_is_refused_too | Accepts `NotImplementedError` or any `ValueError`. | `ValueError` with "reduction must be one of", which it raises today. | high |
| test_refute_request_checks.py:182 and :189 | The first has no message. The second calls a private rule on an empty object and asserts "not None". | Match "kernel-smoothed dose-response curve" in the first. In the second, call `refute` on a real fit with its estimator set to `None`, and match "needs the fitted estimator". | medium |
| test_refusal_test_names.py:34::test_the_refuter_table_has_a_row_for_every_known_test | Its last two lines ban count words in a paragraph. | Drop those lines and `_COUNT`. Keep the table check. | high |
| test_projection_methods_design.py:504::test_the_d_star_reading_is_published_not_gated | Its last line looks for a phrase in the study's docstring. | Drop that line only. Keep every numeric check and declaration. | high |
| test_reduced_regressions.py:527 and :556, test_reduction_alternation.py:370 | They count calls of the private `_reduced_column`. | Count `fit` calls on the learners passed in, with the same expected numbers. | medium |
| test_projection_wald.py:149 and :171 | They also assert how often `covariance` is called and with which arguments. | Keep the statistic, terms and refusals. Drop the call assertions. | medium |
| test_reassignment.py:725, :1008 and :1034; test_projection_refutations.py:294 and :371 | They compare whole sentences, so a rewording fails them. | Assert the reason, the roadmap id, the status, and the few words that name the structure or the next call. | medium |

## Merge
- test_repeated_crossfit.py:185, :190 and :197 each refit the same `repeats=1` model to compare estimates, curves and folds. Use one fit and one test. High confidence.
- test_repeated_crossfit.py:988 and :993 read one summary note and repeat two of three assertions. Use one test with both phrases. High confidence.

## Verdict
The batch is healthy. Most of it is exact remainder identities, mutation controls, committed-record checks and refusals, and none of those should change. The weak spots are loose `raises` blocks, a few checks on names or lists, and private call counts. The `tracemalloc` checks in `test_rank_exposures_retention.py` and `test_refuter_draw_replay.py` measure Python allocations, not process memory, and have controls, so they were left alone.
