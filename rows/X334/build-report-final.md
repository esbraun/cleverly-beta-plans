# X334 final merge repair

## Open questions and limits

The eight failing IDs on 2a017eacf are resolved. The audit found a related assumption in point-treatment fold averages. I left that statistical choice open as item 5 requests an audit. The point calculation has both a conditional policy probability and an equal-fold weight to account for. The plan does not say how to allocate unequal fold masses between the two. No second longitudinal multiplication of a row vector into an entire level matrix remains in the record builder.

An exploratory continuous-outcome point fit had no bounded records. A binary probe using the same fixture settings stopped with `ValueError: q_bounds does not apply to a binary outcome`. I did not try another way to fit it. The point finding below comes from reading the code. I have no measured change to a point interval to report.

## Causes and corrections

- The learned-rule guard required identical support records before combining components. One split could add the no-gap warning, even though another distinguished the policies. When records differ, the guard now takes the common support of the distinguishing splits and verifies that reapplying each other split's component check reproduces its support exactly. It still rejects unrelated changes, missing or incompatible records in that comparison, and conflicting statuses. The existing all-splits identity test and any-split sharing test then apply to the averaged components.
- The new stacked fit uses 700 rows and two splits. One has a positive supplement and one copies the comparator. The combined contrast keeps the distinguishing split's support, takes skew_t and adds one quarter of the positive variance, about 2.7285e-6. Both orders pass. Two copies of the identical split keep the warning. An unrelated evidence mismatch still raises. Replacing `all` with `any` in PolicyRecord.identical made the test fail at the identity assertion, with MOVER and zero added variance. The mutation ran in memory and was restored in a finally block.
- IPSI now shows a df column beside normal references and experimental support. In that table layout the interval text drops the space after the comma and the zero before a decimal point, for example `[.027,.077]`. Both details fit 78 characters instead of 81. Endpoint values, decimal places, row names and support labels stay unchanged. This compact formatting applies to other tables with the same combination of columns and references.
- The technical reference and variance_source docstring now name hidden_variance. This source takes precedence when a bounded contrast actually adds variance. The frame includes hidden_std_err.

## The four scale expectations

I read the same three variances as _mover_arms before adding the supplement. For difference variance V and arm variances A and B, r is (A + B - V) / (2 sqrt(A B)). All four original examples are distinguishable. Section 2 selects skew_t if the arms share a row or r exceeds 0.3. A disjoint pair with r at most 0.3 keeps MOVER.

| Original test | r | Shared row | Rule |
|---|---:|---|---|
| test_the_scales_are_the_ones_named | 0.405239331199111 | yes | skew_t by both criteria |
| test_a_moved_mover_contrast_keeps_the_allowance | 0.405239331199111 | yes | skew_t by both criteria |
| test_a_shown_contrast_can_read_a_withheld_mean, influence_curve | 0.109646261422028 | yes | skew_t by shared rows |
| test_a_shown_contrast_can_read_a_withheld_mean, policy_weighted | 0.109646261422028 | yes | skew_t by shared rows |

The regret examples have (V, A, B) = (0.001705050998, 0.001520929887, 0.001342043630). The unseen-history examples both have (0.003944605191, 0.000074482028, 0.003989664402). The latter tests retain the withheld-mean and user-contrast assertions.

For MOVER the existing draw where the learned rule treats everyone now also supplies a comparison against static zero. The records share no row and r is 0.020635461282533. The original learned-versus-static-one contrast remains in the scale, containment, inversion and moved-end tests. On both scales the one-sided 90% endpoint at 0.02 with twice the SE leaves the lower half-width unchanged and adds the positive regret allowance exactly once to the upper half-width. No threshold, floor, support label, existing law, seed or gate changed.

## Fold-average audit

In longitudinal/regimen.py, _stitched_maps gives a branch a scalar when its mass is constant or one probability per person otherwise. The merge in _regimen_record reshapes that probability to a column before multiplying the n by L induced probabilities. test_categorical_fold_record checks keep probabilities (1, .25, 0, .25) over four folds with three levels. The expected mass is keep / 3 at every level plus the remainder at zero. The test passed.

I checked held nodes, continuous ratios, deterministic assignments, policy matrices, the prefix cache, retention orders, initial predictions, residuals and the separable trial views. In sequential.py the matrix multiplication uses a column and the observed-level multiplication already indexes down to a vector. policy_variance.py also uses a column. The fold_record combiner stacks already evaluated rows and split_record retains whole split records.

The related point case differs from the longitudinal shape error. In estimators/_tuned_policies.py the fit masks the ratios by component_rows and averages the component weights across folds. PolicySet.policy_ratio divides by the active mass on each row. In estimators/tmle.py, _point_records instead uses design @ policy_mixing.T for continuous maps. For example, with three equally weighted deterministic fold maps and masked design (0, h, 0), this expression gives h/3 while the row-normalized ratio gives h. For categorical maps it uses the global weights on all induced maps and loops over every globally positive component when recording predictions and observation chances. It does not read policy_rows there. The distinction only arises with restricted component rows. Ordinary randomized mixtures have fixed weights. The point estimator's policy_means separately restricts and rescales each fold's curve, which is why replacing the mixing expression alone needs a decision about the record weights.

## Reader search

I searched the checked-out src, tests and docs, including the study code and text artifacts. The counts below include declarations, comments and stored outputs. They are search hits, not numbers of distinct executable readers. Missing study files were outside the search.

| Search | Matching lines | Files |
|---|---:|---:|
| mover, case insensitive | 18,353 | 311 |
| variance source spellings and hidden_variance | 135 | 27 |
| _record, PolicyRecord, chances, factor levels, record builders and hidden imports | 233 | 48 |
| interval_scale, difference arms, arm variance and implied correlation | 515 | 113 |

- I checked component eligibility, correlation, leverage, interval construction and inversion, transported endpoints, p-values, support qualification, summary notes, sensitivity and refutation readers. The asymmetric audit and refit code accepts both scales. The stored MOVER rows and historical evidence describe the runs that produced them. I did not edit those results.
- I checked variance source precedence, policy and switched records, frame columns, sparse influence reports, longitudinal and continuous survival summary branches, plotting and registry readers. The source-specific branches for policy_weighted and predictable_variation still describe those sources alone.
- I followed policy records through point and longitudinal construction, strata, repeat and fold aggregation, two-phase propagation, tilt targeting, separable trials, hazard prediction and residual fields, memory accounting, grouping, credit and study readers. I excluded unrelated uses of the name _record, such as leverage helpers and recorder mocks.
- I reviewed scale pins and branches in the tests, including interval_reference, tutorial semantics, arm arithmetic, asymmetric defaults, learned rules, repeated leverage, sparse influence, case control, plotting, two-phase and the four merge cases. The file index at the end lists the source, test and documentation search matches. It excludes saved data tables and generated image content.


## Files changed

- docs/technical-reference/inference.md
- src/cleverly/_summary/_estimates.py
- src/cleverly/inference/influence.py
- src/cleverly/interventions/learned.py
- tests/unit/test_correlated_contrast_interval.py
- tests/unit/test_optimal_rule_regret.py
- tests/unit/test_unseen_history_status.py
- rows/X334/build-report-final.md

## Commands and last lines

P and R denote the supplied Python and Ruff. Every pytest command used -p no:cacheprovider, a separate scratch --basetemp and one BLAS thread. The ten files were test_inference_status_registry.py, test_learned_rule_bound_limits.py, test_optimal_rule_regret.py, test_summary_contract.py, test_unseen_history_status.py, test_learned_rule_split_mean.py, test_fitted_policy.py, test_longitudinal_summary.py, test_correlated_contrast_interval.py, test_separable_contrast_variance.py under tests/unit.

```text
P -m pytest -q -n 4 --dist loadgroup @x334-eight.txt --tb=short
8 failed in 18.13s
P -m pytest -q -n 4 --dist loadgroup @x334-eight.txt test_correlated_contrast_interval.py::test_only_one_split_distinguishes_the_policies --tb=short
10 passed in 18.37s
P finalmut.py
1 failed in 3.15s
restored True
P -m pytest -q -n 8 --dist loadgroup <ten files above> --tb=short
4551 passed, 25 warnings in 183.28s (0:03:03)
P -m tests.prose --path docs/technical-reference/inference.md
Split one only where it carries more than one idea.
CLEVERLY_TEST_TIER=static P -m pytest -q -n 8 --dist loadgroup tests/unit --tb=short
15 failed, 11893 passed, 1 skipped in 157.87s (0:02:37)
R check .
All checks passed!
R format --check .
1 file would be reformatted, 3986 files already formatted
R format src/cleverly/_summary/_estimates.py
1 file reformatted
R check .
All checks passed!
R format --check .
3987 files already formatted
P -m mypy --cache-dir <scratch>
Success: no issues found in 410 source files
git diff --check
No output, exit 0
```

The eight IDs now select nine cases because the moved-end assertion runs on both scales. The tenth is the new split test. The prose report flagged no changed passage.

The static tier had 13 failures in test_ci_scope_sites.py where Bash returned E_ACCESSDENIED and two in test_red_cell_ledger.py where tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz was absent. I did not retry those operations. Ruff's only formatting change after the tests wrapped the compact interval condition across lines.

Git reported “Permission denied” on the user-level git/ignore file. I left it alone. The scratch files remain. I did not run the wide suite, any study or a refit, and did not commit or push.

### Files returned by the search

- `docs/development` contains `method-benchmarking.md`, `release-notes-0.2.5.md`, `release-notes-0.2.7.md`

- `docs` contains `references.md`, `roadmap-delivered.md`, `roadmap.md`

- `docs/technical-reference` contains `adaptive-tmle.md`, `collaborative-tmle.md`, `continuous-time-survival.md`, `cv-tmle.md`, `inference.md`, `longitudinal-tmle.md`, `point-treatment-tmle.md`, `validation-methods.md`

- `docs/technical-reference/method-evidence` contains `asymmetric-wald-intervals.md`, `boundary-node-ltmle.md`, `categorical-incremental.md`, `correlated-contrast-interval.md`, `cross-fitted-categorical-longitudinal-tmle.md`, `cross-fitted-competing-risk-longitudinal-tmle.md`, `cross-fitted-end-of-study-longitudinal-tmle.md`, `cross-fitted-point-treatment-survival.md`, `cross-fitted-survival-curve-longitudinal-tmle.md`, `cross-fitted-weighted-end-of-study-longitudinal-tmle.md`, `ctmle-derivative.md`, `deterministic-point-treatment-regimes.md`, `eliminated-competing-events.md`, `hazard-multinode.md`, `hazard-time-varying.md`, `incremental-propensity-interventions.md`, `isotonic-binding.md`, `known-node-mechanisms-ltmle.md`, `learned-regimen-ltmle.md`, `learned-rule-compositions.md`, `learned-rule-contrast.md`, `learned-rule-cvtmle-boundary.md`, `learned-rule-cvtmle.md`, `learned-rule-ep.md`, `learned-rule-in-sample.md`, `learned-rule-intermediate.md`, `learned-rule-learners.md`, `learned-rule-optimal-value.md`, `learned-rule-split-mean.md`, `learned-rule-strata.md`, `long-horizon-categorical-longitudinal-tmle.md`, `long-horizon-longitudinal-tmle.md`, `long-horizon-sequentially-doubly-robust-estimation.md`, `longitudinal-incremental-interventions-dropout.md`, `longitudinal-incremental-interventions.md`, `mtp-density-tails.md`, `mtp-pricing-censored.md`, `mtp-pricing.md`, `option-markov-order.md`, `option-ratio-trim.md`, `option-stopping-ltmle.md`, `option-stopping-point.md`, `ordinary-categorical-longitudinal-tmle.md`, `ordinary-competing-risk-longitudinal-tmle.md`, `ordinary-end-of-study-longitudinal-tmle.md`, `ordinary-missing-outcome-natural-course-tmle.md`, `ordinary-survival-curve-longitudinal-tmle.md`, `ovb-limit-coverage.md`, `point-survival-curve-crossfit.md`, `point-survival-curve.md`, `point-survival-hazard.md`, `point-treatment-msm-projection.md`, `point-treatment-survival-policies.md`, `point-treatment-survival.md`, `repeated-cross-fitted-longitudinal.md`, `repeated-outcome-ipsi.md`, `repeated-outcome-longitudinal-tmle.md`, `repeated-outcome-sdr.md`, `separable-effects.md`, `sequential-baselines.md`, `small-sample-wald-intervals.md`, `stacked-missing-outcome-natural-course-cvtmle.md`, `stochastic-categorical-longitudinal-tmle.md`, `stochastic-point-treatment-regimes.md`, `stratified-msm-identity.md`, `structural-nested-mean.md`, `survival-dr-tmle.md`, `survival-node-bounds.md`, `validation-grid.md`

- `docs/user-guide` contains `inference.md`

- `src/cleverly` contains `_exposure_ranking_assessment.py`, `_reruns_pending.py`, `_support.py`

- `src/cleverly/_summary` contains `_continuous_survival.py`, `_estimates.py`, `vocabulary.py`

- `src/cleverly/_support_families` contains `_exempt.py`

- `src/cleverly/estimators` contains `base.py`, `composite.py`, `iptw.py`, `tmle.py`, `two_phase.py`

- `src/cleverly/inference` contains `__init__.py`, `_hidden.py`, `_projection_leverage.py`, `_summaries.py`, `delta.py`, `influence.py`, `policy.py`, `results.py`, `sparse.py`, `switched.py`

- `src/cleverly/interventions` contains `learned.py`

- `src/cleverly/longitudinal` contains `_blip_features.py`, `_memory_guard.py`, `_summary.py`, `baselines.py`, `collaborative.py`, `estimator.py`, `learned.py`, `separable.py`, `sequential.py`, `structural.py`

- `src/cleverly/plotting` contains `_diagnostics.py`

- `src/cleverly/sensitivity` contains `_limits.py`, `_tilt_targeting.py`, `marginal.py`, `omitted_variable.py`

- `src/cleverly/validation` contains `_weight_survival.py`, `refute.py`

- `tests/canonical/asymmetric_wald` contains `regenerate.py`

- `tests/canonical/mtp_density_tails` contains `regenerate.py`

- `tests/canonical` contains `provenance-revisions.md`, `recorded-before.md`

- `tests/diagnostics/fix5_heavy_ratios` contains `run.py`

- `tests/diagnostics/x326_moved_mean_limits` contains `run.py`

- `tests/studies` contains `_learned_rule_ovb_limits_law.py`, `asymmetric_wald.py`, `asymmetric_wald_properties.py`, `continuous_survival_causes.py`, `continuous_survival_early_interval.py`, `continuous_survival_functionals.py`, `continuous_survival_variance.py`, `continuous_time_longitudinal.py`, `correlated_contrast_interval.py`, `deep_ltmle_stack_pilot.py`, `drtmle_foldwise_properties.py`, `drtmle_foldwise_sizing.py`, `few_cluster_point_estimands.py`, `learned_rule_arms.py`, `learned_rule_ep_declared.py`, `mtp_density_tails_properties.py`, `omitted_variable_bound_plugin.py`, `ovb_limit_coverage.py`, `small_sample_wald.py`, `snmm_cell_floor.py`, `snmm_cell_floor_run.py`, `snmm_few_folds.py`, `snmm_few_folds_run.py`

- `tests/studies/evidence` contains `asymmetric_audit.py`, `asymmetric_refit.py`, `descriptions.py`, `interval_audit.py`, `properties.py`, `red_cells.py`, `schema.py`, `simultaneous.py`, `support_dispositions.py`

- `tests/unit` contains `_inference_status_support.py`, `_settings_ownership_support.py`, `test_arm_leverage.py`, `test_asymmetric_audit.py`, `test_asymmetric_default.py`, `test_asymmetric_intervals.py`, `test_asymmetric_wald_design.py`, `test_atmle_equivalence_hook.py`, `test_band_cell_mapping.py`, `test_boundary_node_variance.py`, `test_case_control.py`, `test_cluster_jackknife.py`, `test_clustered_leverage.py`, `test_continuous_longitudinal_shards.py`, `test_continuous_longitudinal_underflow.py`, `test_continuous_survival_early_interval.py`, `test_continuous_survival_early_interval_shards.py`, `test_continuous_survival_functionals.py`, `test_continuous_survival_underflow.py`, `test_continuous_survival_variance.py`, `test_contrast_conveniences.py`, `test_correlated_contrast_interval.py`, `test_cox_clone.py`, `test_ctmle_oat_per_arm_parametric_extensions_study_design.py`, `test_datasets_discharge_practices.py`, `test_dose_response_intervals.py`, `test_dose_response_near_floor_design.py`, `test_evidence_framework.py`, `test_few_cluster_point_estimands_design.py`, `test_fitted_policy.py`, `test_heavy_ratio_reading.py`, `test_inference_status_registry.py`, `test_interval_audit.py`, `test_interval_reference.py`, `test_isotonic_binding_witness.py`, `test_learned_retention.py`, `test_learned_rule_arms_harness.py`, `test_learned_rule_ep_declared_design.py`, `test_learned_rule_fold_covariance.py`, `test_learned_rule_fold_covariance_readers.py`, `test_learned_rule_fold_covariance_sites.py`, `test_learned_rule_ovb_limits_design.py`, `test_longitudinal_memory_guard.py`, `test_longitudinal_mixed_node_sites.py`, `test_longitudinal_negative_controls.py`, `test_longitudinal_record_memory.py`, `test_ltmle_crossfit_method_study.py`, `test_marginal_sensitivity.py`, `test_method_engine_options.py`, `test_method_evidence.py`, `test_missingness_tilt_targeted.py`, `test_moved_mean_limits.py`, `test_mtp_density_tails_study_design.py`, `test_omitted_variable_bound_harness.py`, `test_omitted_variable_fold_limits.py`, `test_omitted_variable_plugin_limits.py`, `test_omitted_variable_repeats.py`, `test_omitted_variable_standard_error.py`, `test_optimal_rule_regret.py`, `test_outcome_adaptive_per_arm.py`, `test_outcome_adaptive_per_arm_extensions.py`, `test_outcome_tail.py`, `test_ovb_limit_default_level_design.py`, `test_plotting_core.py`, `test_plotting_diagnostics.py`, `test_plotting_result_matrix.py`, `test_plotting_zipper.py`, `test_point_contrast_arithmetic.py`, `test_point_contrast_support.py`, `test_policy_variance.py`, `test_repeated_leverage.py`, `test_replicate_weights.py`, `test_replicate_weights_longitudinal.py`, `test_rule_widened_interval.py`, `test_sensitivity_limit_coverage_design.py`, `test_separable_contrast_variance.py`, `test_sequential_baselines.py`, `test_shared_oat_replay.py`, `test_simulated_confounding_off_axis.py`, `test_simultaneous_cells.py`, `test_skew_interval.py`, `test_small_sample_reference.py`, `test_small_sample_scale.py`, `test_small_sample_wald_design.py`, `test_snmm_cell_floor_design.py`, `test_snmm_few_folds_design.py`, `test_sparse_influence.py`, `test_support_label.py`, `test_survival_guard_support.py`, `test_two_phase.py`, `test_unseen_history_status.py`, `test_x26_crossfit_bias_reading.py`

- `tests/unit/summary_fixtures` contains `_point_readers.py`

- `tests/unit/tutorial_semantics` contains `longitudinal_survival.py`, `population_impact.py`
