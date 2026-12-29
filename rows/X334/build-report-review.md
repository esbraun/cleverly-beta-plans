# X334 repair after review

## Open questions

None on the rule in revision 15. The declared study and evidence refits remain unrun as requested. The missing evidence files and the Windows shell issue are listed below.

## Repairs

**F1.** For binomial outcomes with discrete modified policies, the nuisance fit now asks the same fitted learners for predictions at each treatment level, including applicable response chances and intermediate probabilities. These columns live alongside the component predictions. The keys in outcome.arms still denote policies. The point record selects the level for every row, including people whose own component cannot assign that level. The existing bounds apply to that level's mechanisms. The memory estimate includes the extra columns by level and intermediate value. Targeting still uses the original component columns.

The scratch copy of python f1_check.py exited 1 on b57e86a0e. Maximum prediction and chance discrepancies were about 0.47 and 240.1%. Added variance divided by curve variance was 86.4, 42.6, 339 and 226.2 for binary complete, binary missing, ternary complete and ternary missing. It now exits 0. All eight policy comparisons display zero discrepancy and all four ratios print as 0.0. The intervals in that order are [0.1036, 0.1341], [0.0928, 0.1276], [0.1285, 0.1515] and [0.1290, 0.1567] (reviewf1.log).

**F2.** PolicyRecord.shared intersects the active boolean masks directly when the records hold the very same rows object. Distinct arrays still use the indexed intersection. With python tm.py, 100,000 rows and three policies, 96 calls fell from 2.010 s to 0.197 s cumulative. Total time fell from 4.388 s to 2.465 s and fit time from 1.788 s to 1.662 s (tbefore and tafter, one profiled run each).

**F3.** The new longitudinal test compares the final mixed stochastic node with distinct predictions by arm. No longitudinal implementation change was needed. Running python mut.py 15 against a scratch source copy with the new test selected ended with FAILED tests/unit/test_correlated_contrast_interval.py::test_longitudinal_prediction_at_each_treatment, 1 failed, 128 deselected in 2.64s (finalmut15.log). It passes unmutated in the focused run.

## Study design and runner

- B1 uses the mean of per-fit length ratios for the 1.5 and 1.03 gates. The small_tilt ratio of means stays as specified.
- B2 checks the kept control cell's interval method. A lost fit credits control coverage and contributes zero paired advantage. It cannot help a control fail.
- B3 follows asymmetric_wald through declared_run.run, with a declared primary and 15 property cells, checkpointing, parallel workers and the shared seed functions using roots 3341026 and 3341027. Standard summaries retain failures. properties.csv reports readings and gate outcomes. primary-gates.csv and primary-details.csv preserve the scientific failures and details beyond the standard schema. Generic primary bias and SE readings are reported diagnostics. The declared gates and failure bound decide the result.
- S1 uses the common replication fit handlers for named numerical failures and the 1% bound. Withholding keeps the estimate, plug-in standard error, scale and label, records NaN limits and scores a miss. S2 charges a loss against each tail separately.
- S3 and nits 3–5 clarify pilot and unit evidence for full-weight cuts and order before bounding. The page gives the pilot experimental frequencies for policy_pair and two_stochastic (every fit), rare_tilt_down (about 25%) and low_correlation (about 23%). The runner documents the red-cell decisions. The sizing test combines binomial risks with approximations for paired and width gates, using the review's 0.001 upper risk each for small_tilt and two_ways. python sizecheck.py printed 3724 3895 193 0.9922724358307664. This is a sizing calculation with approximations, without a joint simulation.
- Laws, truths, sample sizes, seeds, thresholds and labels are unchanged. The study is listed for synthetic differential checks and as awaiting committed evidence. Registration in the committed study grid awaits the actual run and artifacts.
- python checkresume.py used fake draws and fit outputs with two workers. With callbacks set to raise on reuse, it ended with Resume matched 3 45 withheld kept as miss. This checks the checkpoint path and primary schema without generating study evidence.

## Bit comparisons and other routes

I ran the review scripts from scratch copies with local paths. For main I worked from base at 15be3f699 with absolute base/src and base first on PYTHONPATH and checked cleverly.__file__ under base/src/cleverly. For the branch I used tmle/src and tmle.

- python bit.py b0.pkl on main, python bit.py head.pkl on the original branch and python bit.py b1.pkl after repair each produced 120 estimates with no failed fits. python cmp.py printed True and 108 same before listing 12 differing tuples against main. All estimates, curve variances and saved bootstrap limits matched. Differences were confined to shared-row inference for rule including bootstrap, incremental, modified, shared longitudinal TMLE and SDR with both cross-fitting settings, and saved rule and incremental results including formed contrasts. Nine tuples changed limits, p and scale, two changed limits and p, and one also changed variance_source to hidden_variance. All 120 repaired tuple representations matched the pre-repair branch.
- python reviewcolumns.py maincolumns.pkl on main then python reviewcolumns.py repaircolumns.pkl maincolumns.pkl on the repair ended with 262 True []. This compared bytes of existing predictions, mechanisms, estimates, curves and curve variances and applicable limits without the supplement. It covered two and three levels, missing and complete outcomes, held-out by-arm learning, fold evaluation, strata and intermediate levels.
- Checked saved and loaded estimates, forming a contrast after loading, retargeting, bootstrap identity and curve standard errors, longitudinal fast and materialized routes, cached tilt and bound replays, fold records, separable and Riesz paths. Public cross-fitted modified policies with missing outcomes retain the existing X53 refusal. For that combination I checked the refusal and compared nuisance predictions with identical folds. Fold evaluation was checked through the public contrast of fold means. No new support or label change was introduced.
- Checked tutorial usage and the fast documentation runtime tests including test_documentation_runtime.py. No tutorial edit was needed. Slow notebook refits were excluded.

## Tests and what they detect

The following are counterexamples or mutations each test guards against. Mutation 15 was run explicitly.

| Test | Change that breaks the check |
| --- | --- |
| test_shared_masks | Union in place of intersection, or ignoring active weights on either path |
| test_longitudinal_prediction_at_each_treatment | Substitute step.initial for the arm prediction (15) |
| test_modified_level_predictions | Restore observed-treatment fallback, use the wrong response level, omit a held-out level, or lose the record on save or retarget |
| test_modified_level_routes | Drop an intermediate level, use component order in a stratum or fold, or omit extra memory columns |
| test_short_intervals_count_equally | Take the ratio of means at either per-fit gate |
| test_a_control_cannot_win_by_losing_fits | Credit control misses for losses or accept MOVER in the checked control |
| test_a_loss_can_break_either_tail | Omit the loss from either tail |
| test_property_readings_reach_the_verdict | Drop the control or length reading or ignore its failed gate |
| test_probability_of_clearing_the_gates | Reduce the replication budget enough to miss the sizing criterion |
| test_lost_and_withheld_have_different_bounds | Count withholding as fit failure or discard a numerical loss |
| test_primary_failure_accounting_retains_the_tail_gate | Lose the tail gate during failure accounting |
| test_shared_property_failure_bound | Accept 41 losses or reject 40 in 4,000 |

The shared test_fold_average_record.py test_point_parts fixture now injects distinct fold and level values into the columns actually read, leaving conflicting component values. Both levels cases reject a return to the old source. The original weights, variance expectations and tolerances remain. test_method_evidence.py includes the new writer among studies awaiting rows. The synthetic differential list and ten clause witnesses exercise the new properties. Removing the declaration or witnesses breaks the registration or binding checks.

## Refit inventory

Only the gate and refit fields of the 131 outstanding rows changed, with reasons taken from the study verdicts (inventory.py and decide.py). Of these, 103 need no SE or length refit because the gate uses empirical bias, displacement or spread, or a preserved coverage floor. This includes the small SDR P_A, P_B and P_D rungs. Another 26 need all fits for the relevant gate, comprising 12 stratified contraction, nine larger or exact sequential double robustness, two ordinary targeting, two weighted calibration and one repeat increment supplying a mean SE denominator. For the two learned-rule contrast rows the direct coverage floor stands, but the COVERAGE_SHRINK control must remain below its floor. Refit the control misses if reconstructible, otherwise all. No refit ran.

## Files changed

In tmle

- docs/technical-reference/inference.md
- docs/technical-reference/method-evidence/correlated-contrast-interval.md
- src/cleverly/estimators/_nuisance.py
- src/cleverly/estimators/tmle.py
- src/cleverly/inference/_hidden.py
- tests/canonical/clause-bindings.csv
- tests/canonical/correlated_contrast_interval/regenerate.py
- tests/canonical/property_differential.py
- tests/studies/correlated_contrast_interval.py
- tests/tiers.py
- tests/unit/test_correlated_contrast_interval.py
- tests/unit/test_correlated_contrast_interval_design.py
- tests/unit/test_fold_average_record.py
- tests/unit/test_method_evidence.py

In plans

- rows/X334/evidence/se-length-refits.csv
- rows/X334/build-report-review.md

## Validation log

Commands used the supplied environment. Scratch files below are in tmp. The common test command was python -m pytest -p no:cacheprovider -q --tb=short --disable-warnings --basetemp TMP with a distinct scratch directory each time. Parallel runs used -n 4 --dist loadgroup. File stems in the focused runs refer to tests/unit/test_STEM.py.

| Arguments or command | Last result |
| --- | --- |
| Parallel @x334-failing.txt (reviewfail.log) | 311 passed, 47 warnings in 149.60s |
| Parallel @x334-wide.txt, 230 files (wide.log) | 2961 failed, 24244 passed, 2632 skipped, 1 xfailed, 41854 warnings, 2464 errors in 4558.34s |
| Parallel @review-extra.txt, 89 additional files (reviewextra.log) | 18 failed, 3774 passed, 4 skipped, 10909 warnings in 1386.11s |
| Parallel point_vector_coarsened, point_vector_mutations, outcome_by_arm, correlated_contrast_interval, correlated_contrast_interval_design and method_evidence classes TestDeclaredRules and TestPropertyDifferential (reviewlast.log) | 4 failed, 197 passed, 609 warnings in 151.28s |
| fold_average_record, correlated_contrast_interval, separable_contrast_variance, riesz_hidden_variance, correlated_contrast_interval_design, hidden_variance_refits (reviewfour.log) | 144 passed, 396 warnings in 48.81s |
| PROPERTY_DIFFERENTIAL_SUBJECTS=tests.studies.correlated_contrast_interval with tests/canonical/property_differential.py -k correlated_contrast_interval (reviewdiff.log) | 75 passed, 4 deselected in 91.95s |
| correlated_contrast_interval_design after sizing update | 10 passed in 1.31s |
| CLEVERLY_TEST_TIER=static parallel tests/unit (x334staticlast.log) | 15 failed, 12064 passed, 1 skipped in 178.41s |
| ruff check . | All checks passed! |
| ruff format --check . | 4027 files already formatted |
| python -m mypy | Success, no issues found in 412 source files |
| git diff --check in tmle and scoped to the inventory in plans | No output |

Searches for policy and nuisance fits, records, guards and reviewed function lists supplemented the wide selection. The combined selection included all 18 memory files including longitudinal guard variants. No remaining failure was found in those guards. Checked both changed pages with python -m tests.prose --path and split long paragraphs. The offline copy build with python -m sphinx -W --keep-going -b html review-docs review-html stopped because myst_nb is absent (reviewsphinx.log). I could not verify rendered output.

### Repairs after the broad runs

The wide log includes ten source-mutation failures (seven outcome_by_arm, two point_vector_coarsened and one point_vector_mutations). Source inspection during edits and changed call sites affected the mutation anchors. I kept the original mechanism call sites with the extra work guarded by _record_arms. The missing uncommitted study declaration also broke TestDeclaredRules. These eleven passed on recheck. The four remaining TestPropertyDifferential failures in reviewlast.log require tests/canonical/tmle3/property-replicates.parquet or tests/canonical/learner_assessment_dose/property-replicates.parquet. The two levels cases of test_point_parts in reviewextra.log passed after the fixture correction above. These are targeted reruns, so the original broad logs still show the earlier failures.

### Known environment and evidence failures

- The static and extra runs both hit 13 test_ci_scope_sites.py failures. The ten event profile and three differential status cases start the Windows WSL bash stub from Python and get access denied.
- The static run also hit test_red_cell_ledger.py's gated study and failed probe cases for continuous-time-longitudinal. Both need tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz. The lean checkout size test skipped.
- Three test_mediation_incremental_design.py cases in the extra selection require tests/canonical/mediation_incremental/property-replicates.parquet and tests/canonical/mediation_incremental_slow_g/property-replicates.parquet.
- The wide expected failure is test_sensitivity_limit_coverage_design.py::test_replicate_zero_reproduces_the_committed_intervals. The recorded standard errors predate the leverage and calibrated propensity changes (X151-F18).
- The remaining wide failures and setup errors depend on absent evidence. Of these, 5,303 names match sepwide.log. The other 111 are missing-row checks for calibration_columns, cumulative_bound_omission, learned_rule_optimal_regret and outcome_floor_targeting. I did not run a second full wide selection on an untouched head. The counts below remove the eleven resolved failures from wide.log. The missing files prevent checking the underlying study verdicts. No full CI suite ran.

| Module under tests/unit | Failed | Errors |
| --- | ---: | ---: |
| test_adaptive_iptw_repeats_design.py | 11 | 0 |
| test_arm_indexed_cvtmle_method_study.py | 2 | 0 |
| test_asymmetric_audit.py | 4 | 0 |
| test_continuous_longitudinal_shards.py | 2 | 0 |
| test_continuous_survival_concrete.py | 8 | 0 |
| test_continuous_survival_early_interval_shards.py | 1 | 0 |
| test_dose_response_design.py | 2 | 0 |
| test_dose_response_near_floor_design.py | 1 | 0 |
| test_drtmle_foldwise_fix6_design.py | 3 | 0 |
| test_few_cluster_moments.py | 0 | 2 |
| test_few_cluster_point_estimands_design.py | 5 | 0 |
| test_g14_width.py | 1 | 0 |
| test_interval_audit.py | 212 | 12 |
| test_method_evidence.py | 2688 | 2448 |
| test_omitted_variable_bound_harness.py | 0 | 2 |
| test_ovb_limit_default_level_design.py | 3 | 0 |
| test_parametric_gformula_design.py | 1 | 0 |
| test_shared_oat_replay.py | 2 | 0 |
| test_snmm_few_folds_design.py | 3 | 0 |
| test_structural_nested_mean_design.py | 1 | 0 |
| Total | 2950 | 2464 |

### Missing paths from the wide run

All 469 paths from widemissing.txt were checked for absence. Each line below gives the parent directory under tests/canonical followed by its missing files. reviewpaths.txt groups the log matches by test module.

```text
adaptive_iptw/  property-replicates.parquet, replicates.parquet
adaptive_iptw_pairing/  property-replicates.parquet, replicates.parquet
adaptive_iptw_regime_missing_crossfit/  property-replicates.parquet, replicates.parquet
adaptive_iptw_repeats/  property-replicates.parquet, replicates.parquet, sizing-replicates.parquet
adaptive_tmle_selective/  property-replicates.parquet, replicates.parquet
adaptive_tmle_trial/  property-replicates.parquet, replicates.parquet
band_t_reference/  property-replicates.parquet, replicates.parquet
band_t_reference_held_out/  property-replicates.parquet, replicates.parquet
band_t_reference_stochastic/  property-replicates.parquet, replicates.parquet
blip_projection/  property-replicates.parquet, replicates.parquet
blip_projection_ladder/  property-replicates.parquet, replicates.parquet
boundary_node_ltmle/  pilot.csv.gz, property-replicates.parquet, replicates.parquet
calibration_columns/  property-replicates.parquet, replicates.parquet
calibration_slope_warning/  property-replicates.parquet, replicates.parquet
case_control_known_prevalence/  property-replicates.parquet, replicates.parquet
case_control_known_prevalence_small/  property-replicates.parquet, replicates.parquet
categorical_incremental/  property-replicates.parquet, replicates.parquet
clustered_arm_reference/  property-replicates.parquet, property-replicates.part-001.parquet, replicates.parquet
clustered_in_sample_tmle/  property-replicates.parquet, replicates.parquet
clustered_site_composition/  property-replicates.parquet, replicates.parquet
clustered_unequal_cvtmle/  property-replicates.parquet, replicates.parquet
composite_tmle_targets/  property-replicates.parquet, replicates.parquet
conditional_projection/  property-replicates.parquet, replicates.parquet
continuous_survival/  property-replicates.parquet, replicates.parquet
continuous_survival_bootstrap/  property-replicates.parquet, replicates.parquet
continuous_survival_bootstrap_cross_fitted/  property-replicates.parquet, replicates.parquet
continuous_survival_causes/  property-replicates.parquet, replicates.parquet
continuous_survival_concrete/  replicates.parquet
continuous_survival_early_interval/  interval-rows.csv.gz, property-replicates.parquet, replicates.parquet
continuous_survival_functionals/  necessity-replicates.csv, property-replicates.parquet, replicates.parquet
continuous_survival_variance/  property-replicates.parquet, replicates.parquet
continuous_time_longitudinal/  longitudinal-rows.csv.gz, property-replicates.parquet, replicates.parquet
ctmle3_oat/  property-replicates.parquet, replicates.parquet
ctmle_derivative/  dr-pilot-replicates.csv, property-replicates.parquet, replicates.parquet
ctmle_oat_per_arm_parametric/  property-replicates.parquet, replicates.parquet
ctmle_oat_per_arm_parametric_crossfit/  property-replicates.parquet, replicates.parquet
ctmle_oat_per_arm_parametric_extensions/  property-replicates.parquet, replicates.parquet
ctmle_selector/  property-replicates.parquet, replicates.parquet
ctmle_sequences/  property-replicates.parquet, replicates.parquet
cumulative_bound_omission/  property-replicates.parquet, replicates.parquet
cumulative_bound_rate/  property-replicates.parquet, replicates.parquet
cvtmle_fold/  property-replicates.parquet, replicates.parquet
deep_ltmle_stack/  property-replicates.parquet, replicates.parquet
deep_ltmle_stack/pilot/n2000/  part-r000000.csv.gz
default_bands/  property-replicates.parquet, replicates.parquet
dose_response/  property-replicates.parquet, replicates.parquet
dose_response_near_floor/  property-replicates.parquet, replicates.parquet
dose_response_npcausal/  property-replicates.parquet, replicates.parquet
drtmle/  property-replicates.parquet, replicates.parquet
drtmle_composite/  interval-audit.parquet, property-replicates.parquet, replicates.parquet
drtmle_foldwise/  property-replicates.parquet, replicates.parquet
drtmle_foldwise_n1500/  property-replicates.parquet, replicates.parquet
drtmle_mar/  property-replicates.parquet, replicates.parquet
drtmle_mar_multi_arm/  property-replicates.parquet, replicates.parquet
drtmle_oat_per_arm/  property-replicates.parquet, replicates.parquet
drtmle_oat_per_arm_strata_missing/  property-replicates.parquet, replicates.parquet
drtmle_one_wrong/  property-replicates.parquet, replicates.parquet
drtmle_stratified/  property-replicates.parquet, replicates.parquet
ep_assessment/  property-replicates.parquet, replicates.parquet
ep_cate/  property-replicates.parquet, replicates.parquet
ep_crr/  property-replicates.parquet, replicates.parquet
ep_outcome_types/  property-replicates.parquet, replicates.parquet
evalue_limit_coverage/  property-replicates.parquet, replicates.parquet
few_cluster_adaptive_learners/  pilot.csv.gz, property-replicates.parquet, replicates.parquet
few_cluster_arm_means/  pilot-raw-log.csv.gz, property-replicates.parquet, replicates.parquet
few_cluster_arm_means_ltmle/  pilot-raw-rows.csv.gz, property-replicates.parquet, replicates.parquet
few_cluster_crossfit_ltmle/  property-replicates.parquet, replicates.parquet
few_cluster_floor_ltmle/  pilot-raw-rows.csv.gz, property-replicates.parquet, replicates.parquet
few_cluster_floor_stacked/  pilot-raw-log.csv.gz, property-replicates.parquet, replicates.parquet
few_cluster_floor_tmle/  pilot-raw-log.csv.gz, property-replicates.parquet, replicates.parquet
few_cluster_fold_variance/  pilot.csv.gz, property-replicates.parquet, replicates.parquet
few_cluster_longitudinal_designs/  pilot-cells.csv.gz, replicates.parquet
few_cluster_longitudinal_msm/  pilot-cells.csv.gz, replicates.parquet
few_cluster_point_estimands/  pilot-cells.csv.gz, pilot-data-readings.csv.gz, replicates.parquet
fold_evaluated_strata/  property-replicates.parquet, replicates.parquet
full_refit_bootstrap/  property-replicates.parquet, replicates.parquet
hazard_msm/  pilot.csv.gz, property-replicates.parquet, replicates.parquet
in_sample_design_width/  property-replicates.parquet, replicates.parquet
in_sample_design_width_clusters/  property-replicates.parquet, replicates.parquet
in_sample_design_width_events/  property-replicates.parquet, replicates.parquet
in_sample_design_width_longitudinal/  property-failure-witnesses.parquet, property-replicates.parquet, replicates.parquet
inverse_weight_calibration/  property-replicates.parquet, replicates.parquet
inverse_weight_calibration_families/  property-replicates.parquet, replicates.parquet
inverse_weight_calibration_longitudinal/  property-replicates.parquet, replicates.parquet
isotonic_binding/  property-replicates.parquet, replicates.parquet
known_mechanism/  property-replicates.parquet, replicates.parquet
known_mechanism_drtmle/  property-replicates.parquet, replicates.parquet
known_node_mechanisms/  property-replicates.parquet, replicates.parquet
known_score_att/  property-replicates.parquet, replicates.parquet
learned_regimen_ltmle/  harness.csv.gz, property-replicates.parquet, replicates.parquet
learned_regimen_ltmle_three_node/  harness.csv.gz, property-replicates.parquet, replicates.parquet
learned_regimen_ltmle_three_node_adaptive/  harness.csv.gz, property-replicates.parquet, replicates.parquet
learned_rule_arms/  harness.csv.gz, property-replicates.parquet, replicates.parquet
learned_rule_compositions/  harness.csv.gz, property-replicates.parquet, replicates.parquet
learned_rule_contrast_comparators/  harness.csv.gz, property-replicates.parquet, replicates.parquet
learned_rule_cvtmle/  harness.csv.gz, property-replicates.parquet, replicates.parquet
learned_rule_cvtmle_boundary/  harness.csv.gz, property-replicates.parquet, replicates.parquet
learned_rule_ep/  harness.csv.gz, property-replicates.parquet, replicates.parquet
learned_rule_ep_declared/  property-replicates.parquet, replicates.parquet
learned_rule_fold_covariance/  harness.csv.gz, property-replicates.parquet, replicates.parquet
learned_rule_in_sample/  harness.csv.gz, property-replicates.parquet, replicates.parquet
learned_rule_intermediate/  harness.csv.gz, property-replicates.parquet, replicates.parquet
learned_rule_learners/  harness.csv.gz, property-replicates.parquet, replicates.parquet
learned_rule_optimal_compositions/  harness.csv.gz, property-replicates.parquet, replicates.parquet
learned_rule_optimal_regret/  harness.csv.gz, property-replicates.parquet, replicates.parquet
learned_rule_optimal_value/  harness.csv.gz, property-replicates.parquet, replicates.parquet
learned_rule_ovb_limits/  harness.csv.gz, property-replicates.parquet, replicates.parquet
learned_rule_split_mean/  harness.csv.gz, property-replicates.parquet, replicates.parquet
learned_rule_stacked/  harness.csv.gz, property-replicates.parquet, replicates.parquet
learned_rule_strata/  property-replicates.parquet, replicates.parquet, strata-harness.csv.gz
learner_assessment_dose/  property-replicates.parquet, replicates.parquet
learner_assessment_families/  property-replicates.parquet, replicates.parquet
learner_assessment_families/pilot/  pilot-replicates.csv
learner_assessment_longitudinal/  property-replicates.parquet, replicates.parquet
learner_assessment_longitudinal/family_regen/  slope-readings.parquet
learner_assessment_point/  property-replicates.parquet, replicates.parquet
learner_assessment_reassignment/  property-replicates.parquet, replicates.parquet
lmtp_clustered_ltmle/  property-replicates.parquet, replicates.parquet
lmtp_clustered_tmle/  property-replicates.parquet, replicates.parquet
lmtp_ltmle_msm/  property-replicates.parquet, replicates.parquet
lmtp_shift/  property-replicates.parquet, replicates.parquet
longitudinal_calibration/  property-replicates.parquet, replicates.parquet
ltmle_few_cluster/  property-replicates.parquet, replicates.parquet
ltmle_msm/  property-replicates.parquet, replicates.parquet
marginal_bound_limit_coverage/  property-replicates.parquet, replicates.parquet
mediation_incremental/  property-failure-witnesses.parquet, property-replicates.parquet, replicates.parquet
mediation_incremental_slow_g/  property-failure-witnesses.parquet, property-replicates.parquet, replicates.parquet
mediation_static/  property-replicates.parquet, replicates.parquet
missingness_tilt_inference/  property-replicates.parquet, replicates.parquet
mtp_density_tails/  property-replicates.parquet, replicates.parquet
mtp_pricing_censored/  parity-replicates.csv, property-replicates.parquet, replicates.parquet
mtp_tuning/  property-replicates.parquet, replicates.parquet
mtp_tuning_extensions/  property-replicates.parquet, replicates.parquet
multi_arm_ctmle3_oat/  property-replicates.parquet, replicates.parquet
multi_arm_ctmle_selector/  property-replicates.parquet, replicates.parquet
multi_arm_drtmle/  property-replicates.parquet, replicates.parquet
multi_arm_drtmle_foldwise/  property-replicates.parquet, replicates.parquet
multi_arm_tmle3/  property-replicates.parquet, replicates.parquet
npcausal_longitudinal_incremental/  parity-replicates.csv, property-replicates.parquet, replicates.parquet
omitted_variable_bound/  property-replicates.parquet, replicates.parquet
omitted_variable_bound_plugin/  nu2-replicates.csv.gz, property-replicates.parquet, replicates.parquet
option_markov_order/  property-replicates.parquet, replicates.parquet
option_outcome_by_arm/  property-replicates.parquet, replicates.parquet
option_patience/  property-replicates.parquet, replicates.parquet
option_ratio_trim/  property-replicates.parquet, replicates.parquet
option_ratio_trim_hazard/  property-replicates.parquet, replicates.parquet
option_stopping_ltmle/  property-replicates.parquet, replicates.parquet
option_stopping_point/  property-replicates.parquet, replicates.parquet
option_treatment_adjustment/  property-replicates.parquet, replicates.parquet
outcome_floor_targeting/  property-replicates.parquet, replicates.parquet
ovb_limit_default_level/  property-replicates.parquet, replicates.parquet
ovb_limit_plain/  property-replicates.parquet, replicates.parquet
parametric_gformula_study/  property-failure-witnesses.parquet, property-replicates.parquet, replicates.parquet
point_mtp_tuning/  property-replicates.parquet, replicates.parquet
point_shift_learned_density/  harness.csv.gz, property-replicates.parquet, replicates.parquet
point_survival/  property-replicates.parquet, replicates.parquet
point_survival_crossfit/  property-replicates.parquet, replicates.parquet
point_survival_curve_crossfit/  property-replicates.parquet, replicates.parquet
point_survival_hazard/  property-replicates.parquet, replicates.parquet
projection_compositions/  property-replicates.parquet, replicates.parquet
projection_evidence/  property-replicates.parquet, replicates.parquet
projection_methods/  property-replicates.parquet, replicates.parquet
projection_thin_cells/  property-replicates.parquet, property-replicates.part-001.parquet, replicates.parquet
refuter_calibration_band/  property-replicates.parquet, replicates.parquet
refuter_calibration_continuous_survival/  property-replicates.parquet, replicates.parquet
refuter_calibration_longitudinal/  property-replicates.parquet, replicates.parquet
refuter_calibration_point/  property-replicates.parquet, replicates.parquet
refuter_sampled/  property-replicates.parquet, replicates.parquet
repeated_crossfit/  property-replicates.parquet, replicates.parquet
replicate_thin_projections/  property-replicates.parquet, property-replicates.part-001.parquet, replicates.parquet
replicate_weight_ltmle/  property-replicates.parquet, replicates.parquet
replicate_weight_ltmle/pilot/  pilot-rows.csv.gz
replicate_weight_tmle/  pilot-rows.csv.gz, property-replicates.parquet, replicates.parquet
riesz_direct/  property-replicates.parquet, replicates.parquet
riesz_point/  property-replicates.parquet, replicates.parquet
riesz_regimen/  property-replicates.parquet, replicates.parquet
riesz_weak_overlap/  property-replicates.parquet, replicates.parquet
score_assessment/  property-replicates.parquet, replicates.parquet
score_assessment_compositions/  property-replicates.parquet, replicates.parquet
sequential_baselines_study/  property-replicates.parquet, replicates.parquet
small_sample_wald/  property-failure-witnesses.parquet, property-replicates.parquet, replicates.parquet
snmm_cell_floor/pilot/  kept.csv.gz
snmm_clustered_thin/  property-replicates.parquet, replicates.parquet
snmm_few_rows/  property-replicates.parquet, replicates.parquet
snmm_near_floor/  property-replicates.parquet, replicates.parquet
stratified_drtmle_foldwise/  interval-audit.parquet, property-replicates.parquet, replicates.parquet
structural_nested_mean_repeated/  property-replicates.parquet, replicates.parquet
structural_nested_mean_repeated/pilot/  readings.csv.gz
structural_nested_mean_study/  econml-markov-replicates.csv.gz, property-replicates.parquet, replicates.parquet
survival_calibration_continuous/  property-replicates.parquet, replicates.parquet
survival_calibration_local/  property-replicates.parquet, replicates.parquet
survival_ctmle/  property-replicates.parquet, replicates.parquet
survival_node_bounds/  property-replicates.parquet, replicates.parquet
targeting_curves/  property-replicates.parquet, replicates.parquet
tmle3/  property-replicates.parquet, replicates.parquet
tmle3_cvtmle/  property-replicates.parquet, replicates.parquet
tmle3_msm/  property-replicates.parquet, replicates.parquet
tmle3_stratified/  interval-audit.parquet, property-replicates.parquet, replicates.parquet
tmle3_stratified_msm/  property-replicates.parquet, replicates.parquet
tmle_cde/  property-replicates.parquet, replicates.parquet
tmle_learned_weighted/  property-replicates.parquet, replicates.parquet
tmle_mar/  property-replicates.parquet, replicates.parquet
tmle_mar_arm_indexed_cvtmle/  property-replicates.parquet, replicates.parquet
tmle_mar_attributable/  property-replicates.parquet, replicates.parquet
tmle_mar_natural_course/  property-replicates.parquet, replicates.parquet
tmle_mar_natural_course_cvtmle/  property-replicates.parquet, replicates.parquet
tmle_weighted/  property-replicates.parquet, replicates.parquet
two_phase_tmle/  harness.csv.gz, property-replicates.parquet, replicates.parquet
two_phase_tmle_small/  harness.csv.gz, property-replicates.parquet, replicates.parquet
variable_importance/  property-replicates.parquet, replicates.parquet
zepid_cvtmle/  property-replicates.parquet, replicates.parquet
```
