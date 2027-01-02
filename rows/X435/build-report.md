# X435

## Open questions
None.

## Selection rule fixed before drawing
Use the single integer 2**96 + 435. The high bit separates this fixture from 32-bit and packed study seeds. The low bits identify the row. No search or fallback based on test outcomes. If the real searches cross −0.9 or the required fit cases disappear, report that failure.

## Scope and departures
- X435 is the S4 fixture repair in scope.md. No review file or numbered plan accompanied it. No change to the proposed repair.
- BASE fc3b85b919e2ca13c76755bb6c8c03585ebaebd9 and plans 4579045c60d19be1f5c9e935a9514735ba73fa81. No intervening merge since the scope at these pins. The two anchors are 647 and 752. The latter is 23 lines earlier than the rough location. No count or rule changed.
- Path history puts five functions and the cached helper in 1c7874c71, the width test in bcfd41410 (X286). X334 and X352 touched the file elsewhere. X399 and X426 are outside this edit.
- The red check on BASE inspected both calls without drawing. The optional old-key comparison was unnecessary. All six detected their faults with the fixed key.
- No new estimator, option, secondary fit, study, document, release note or CI group. The existing every tier and 1,500-second unit budget apply. No shared assertion, label, threshold, law, tolerance or registered cell changed.

## Edit and key evidence
- tests/unit/test_missingness_tilt_targeted.py:641 defines TILT_TEST_SEED. Lines 649 and 754 use draw_from_seed with IN_SAMPLE and 1000. All six use the cached helper, including the narrow control of the wide test.
- tests/studies/missingness_tilt_inference.py:119–124,349–354 and evidence/seeds.py:25–47 give 8,400 replicates, root 2026111001 and a 32-bit word spawned from the scenario owner index and replicate. No named-stream override. The property draw at missingness_tilt_properties.py:176–178 uses stream_seed with root 2026111002. The law passes the whole integer to default_rng at missingness_tilt_law.py:116.
- The chosen integer is 79228162514264337593543950771. It exceeds both 64-bit outputs and the packed named sample keys for registered counts. Matching the packed high part would require i + 1 = 2**64. keys.py found no matching decimal or hex key across 879 study sources and 261 lean manifests, with 638 distinct integer seed or root values. No study samples were drawn.

## Fault checks
Each row gives the function suffix after test_, its case, the fault reintroduced in memory and the failing assertion line. Each failed and then passed after restoration.

| Function | Case and fault | Red line |
|---|---|---|
| an_interval_tipping_value_reads_the_whole_span_it_claims | +1.5 in the wide search, inspect only the positive endpoint | 692 |
| a_zero_tipping_value_reads_no_tilted_limit | Treat zero as a search reading the full span | 709 |
| the_report_names_every_cause_of_a_descriptive_tipping_value | Experimental 80% at 0.5, omit the level cause | 741 |
| a_wide_outcome_model_qualifies_every_tipping_value | Ignore the degree-six fit's width beside the narrow control | 767 |
| an_uncovered_fit_keeps_the_general_qualification | Suppress the general qualification when no limit crosses | 786 |
| the_combined_report_reads_the_search_it_ran | Same historical no-crossing omission on the actual wide search | 804 |

The mutations isolate behaviors from the two history commits. The last two restore the former report-is-present guard. The first restoration reused a cached mutated report. Clearing the fixture cache between runs fixed the harness. Independent searches returned None for −0.9 on both [−1, 2] and [−8, 8]. Only the latter reported the outside-range cause.

## Other PR unit tests to review
The same tilt study appears at these lines under tests/unit. Files include helper modules used by PR tests. Replicate zero is explicit except for the loop on line 376, which reads 0 through 1999.

- _verdict_record_support.py:101, dispatched at 133
- summary_fixtures/sensitivity.py:227
- test_crowded_fits_registry.py:282
- test_fit_record.py:403
- test_missingness_tilt_interval_registry.py:65,73,83,324,376,410,438
- test_sensitivity_summaries.py:363,470
- test_verdict_limits.py:280
- test_verdict_setting_homes.py:150

The following inventory is broader. A call site can be a deliberate replay, use an unregistered index, or run with a substitute runner. It is a review list, not a finding on every line. The synthetic X59 runner is excluded below. No other file was repaired.

Other draw_scenario sites, relative to tests/unit, grouped by file

- `summary_fixtures/sensitivity.py:241`, `test_arm_indexed_cvtmle_method_study.py:129,188,204,258,280`, `test_blip_projection_run.py:266,267`
- `test_bootstrap_intervals.py:474`, `test_categorical_ltmle_method_study.py:46,88`, `test_cde_method_study.py:40,41`
- `test_clustered_crossfit_ltmle_design.py:140`, `test_clustered_unequal_study.py:127,134,135`, `test_continuous_survival_early_interval_design.py:396`
- `test_continuous_survival_functionals_design.py:236`, `test_ctmle_derivative_study_design.py:313`, `test_ctmle_logistic_plugin.py:272`
- `test_ctmle_oat_per_arm_parametric_crossfit_study_design.py:399`, `test_ctmle_oat_per_arm_parametric_extensions_study_design.py:126,134,978`, `test_ctmle_oat_per_arm_parametric_study_design.py:280`
- `test_ctmle_sequence_replay.py:136`, `test_cumulative_bound_omission_design.py:614`, `test_dose_response_npcausal_design.py:182,454`
- `test_drtmle_evidence.py:39,40,95,206`, `test_drtmle_foldwise_fix6_design.py:391,423,424,550,551`, `test_drtmle_foldwise_study_design.py:58,75,76`
- `test_drtmle_missing.py:852`, `test_few_cluster_arm_means_design.py:730`, `test_few_cluster_longitudinal_committed_record.py:397,415`
- `test_five_fold_cvtmle_design.py:132,145`, `test_fractional_glm.py:129`, `test_incremental_binary_surface.py:69,76`
- `test_ipsi_binary_surface.py:70,77`, `test_learned_rule_intermediate_harness.py:268,269`, `test_longitudinal_incremental_reference.py:23`
- `test_ltmle_bootstrap.py:213,288`, `test_ltmle_competing_method_study.py:270,375`, `test_ltmle_crossfit_method_study.py:74`
- `test_ltmle_method_study.py:117`, `test_ltmle_repeated_method_study.py:1092`, `test_mar_natural_course_method_study.py:65`
- `test_marginal_bound_coverage_design.py:91`, `test_marginal_bound_limit_registry.py:116`, `test_mediation_static_reference.py:101,116,141,163,199,249`
- `test_method_evidence.py:4946,4961`, `test_msm_cumulative_bound_design.py:1051`, `test_mtp_pricing_censored_reference.py:63`
- `test_mtp_pricing_design.py:610`, `test_natural_course_cvtmle_method_study.py:11`, `test_omitted_variable_bound_harness.py:96`
- `test_omitted_variable_plugin_design.py:370,375`, `test_outcome_floor_targeting_design.py:798`, `test_ovb_limit_plain_design.py:283`
- `test_point_survival_crossfit_method_study.py:91`, `test_point_survival_policies_method_study.py:89,104`, `test_policy_variance.py:867`
- `test_rm19_one_sided_increment_diagnostic.py:115`, `test_sdr_repeated_method_study.py:408,424,436,465,475,935,980`, `test_sdr_repeated_pairing_gates.py:136`
- `test_sensitivity_limit_causes.py:157,172,179,691`, `test_sensitivity_limit_coverage_design.py:177`, `test_sensitivity_limit_coverage_registry.py:177`
- `test_separable_effects_law.py:767`, `test_shared_oat_replay.py:49`, `test_structural_nested_mean_comparator.py:99`
- `test_structural_nested_mean_repeated_design.py:152,153,535`, `test_study_drivers.py:134`, `test_study_seed_roots.py:766`
- `test_survival_ctmle_study_design.py:287`, `test_thin_node_supplement_design.py:391`, `test_weighted_tmle_method_study.py:256,276`

Other indexed draw and sample calls or explicit stream references, including design checks. Some specify a smoke, pilot or unit stream. The paired property calls in test_study_seed_roots.py:759 also use replicates 0 and 1.

- `test_continuous_survival_concrete.py:196`, `test_continuous_survival_design.py:122`, `test_ctmle_oat_per_arm_parametric_crossfit_study_design.py:400`
- `test_ctmle_oat_per_arm_parametric_extensions_study_design.py:127`, `test_ctmle_oat_per_arm_parametric_study_design.py:281`, `test_cumulative_bound_omission_design.py:230,597,598,600`
- `test_cumulative_bound_rate_design.py:102,103,187`, `test_deep_ltmle_crossfit_design.py:538`, `test_design_width_studies.py:181,215,268`
- `test_dose_response_npcausal_design.py:300,319,335,455`, `test_ep_hte3_design.py:155`, `test_few_cluster_arm_means_design.py:702,809`
- `test_few_cluster_confirm.py:60,62,69,172,303`, `test_few_cluster_floor_design.py:326`, `test_few_cluster_floor_stacked_design.py:314`
- `test_few_cluster_longitudinal_designs.py:185,414,459`, `test_few_cluster_point_estimands_design.py:340,356`, `test_fit_record.py:498`
- `test_inverse_weight_calibration_families_declared_design.py:121,134`, `test_inverse_weight_calibration_longitudinal_design.py:191`, `test_model_columns.py:507`
- `test_msm_cumulative_bound_design.py:507,529`, `test_mtp_density_tails_study_design.py:471`, `test_mtp_pricing_censored_reference.py:167`
- `test_outcome_floor_targeting_design.py:42,425,449`, `test_outcome_floor_witnesses.py:453`, `test_projection_methods_design.py:1146`
- `test_replicate_weight_design.py:252,475`, `test_replicate_weight_ltmle_design.py:118,129,179,195`, `test_riesz_point_design.py:342`
- `test_riesz_regimen_design.py:677`, `test_riesz_weak_overlap_design.py:277`, `test_snmm_near_floor_design.py:198,261,275`
- `test_structural_nested_mean_design.py:720`, `test_structural_nested_mean_repeated_design.py:132,133,147`, `test_survival_calibration_continuous_design.py:435,449`
- `test_survival_calibration_continuous_registry.py:284`, `test_survival_calibration_local_registry.py:275`, `test_two_phase_txshift_reference.py:110`
- `test_variable_importance_design.py:503`, `test_x59_long_horizon_reference.py:326`

The AST scan found 3,892 study imports and 2,714 calls including seed helpers. In evidence/build, imports.txt and calls.txt give the full locations, scenarios.txt and direct.txt give the two shortlists, and candidates.txt includes indirect drivers and property generation. Alias resolution is static. Dynamic dispatch and the actual key behind every indirect driver remain unverified. The inventory exceeds 150 files. I limited execution to the affected module, nearby tests listed in near.txt, and the static tier with the exclusion below.

## Comparisons and checks
- compare.py found 414 source files and 1,138 study files byte-identical to BASE. Reversing just the constant, comment and two calls restored the entire test file byte for byte. The scope specifies no unchanged numeric route. No output-level comparison of labels, statuses or warnings against the old sample was made. The tests check the same labels and qualifications.
- No study, registered key, retarget implementation or saved format was changed. No registered draw was requested by the repair. No separate bootstrap, saved-result or replay path was added. The new key is only an input to the two unit-test draws.
- The static tier excluded four parameterizations of test_paired_studies_share_their_samples because they draw registered samples. One lean-checkout size test skipped. Both failures were in test_red_cell_ledger.py for continuous-time-longitudinal. The hook and failed-probe checks could not read longitudinal-rows.csv.gz on either tree. No library regression found.
- The other imports of this module use unchanged helpers. The selection includes point and baseline memory guards, targeting-curve memory, the cached tilt check and four safe registry checks. Other registry fits use registered draws. No reviewed-function list named the changed helper. No full evidence suite, docs installation or study run.

## Commands and last lines
Run the Python evidence scripts from the library root except compare.py, which uses the parent of the two trees. checks.sh records the test selection. Output files omit machine paths.

| Command | Last line or result |
|---|---|
| git log -G on the fixture and test names, limited to the changed file | b4f18911e A2 implementation review, following bcfd41410 and 1c7874c71 |
| python keys.py | evidence/seeds.py:47 packs the index above the low 32 bits. Maximum scalar manifest count 14,800 |
| python isolation.py | BASE AssertionError, then six users and two isolated calls |
| python mutate.py | GREEN after each of six RED results |
| python case.py | No crossing on the wide search, outside −1 to 2 |
| python compare.py | BASE test restored byte for byte by reversing only seed and two calls |
| python scan.py | direct 41 |
| python -m pytest -q tests/unit/test_missingness_tilt_targeted.py | 70 passed, 1 warning in 7.05s |
| python -m tests.docs_impact --worktree | PASS |
| ruff check . | All checks passed! |
| ruff format --check . | 4147 files already formatted |
| mypy | Success, no issues found in 418 source files |
| CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit -k 'not test_paired_studies_share_their_samples' | 2 failed, 12412 passed, 1 skipped, 4 deselected in 206.97s |
| BASE python -m pytest -q on the two failing node IDs in basefails-output.txt | 2 failed in 19.50s |
| python -m pytest -q on near.txt | 648 passed, 70 warnings in 120.30s |
| git diff --check on the edited file | clean |
