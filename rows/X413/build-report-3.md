# X413 build report 3

## Open questions

1. **X352 excludes a ratio of disjoint static arms.** Should the requested active widening example use overlapping policies, or does the interval rule need a separate revision? BASE, the closed X352 plan and `test_policy_ratio_interval.py:59` agree. [Reproduction](evidence/build-3/intervals.py) and [BASE](evidence/build-3/intervals-base.txt). No interval changed.
2. **Which bias should score assessment measure?** Mapping 78 assigns narrowed limits to `limits_bind`. Line 34 and plan 2.2 require measured bias. `effect_curves.py:2821` tests the setting. [The same scores with two bounds](evidence/build-3/score.py) change the reason without supplying that reading. No new rule.
3. **What replaces the dose-response df note?** Mapping 81 says design df. [The cited reader](evidence/build-3/dose.py) uses curve df below 250 on supported estimates. One has 186.16 and no design df. Clustered and replicate designs are refused. Left the note unchanged.
4. **Undefined reach is described as measured today.** [Reproduction and inventory](evidence/build-3/reach.py) and [output](evidence/build-3/reach.txt). Both summaries and the interval refusal need a wording decision. No repair in this run.
5. **Four earlier questions remain with review, including X385 below.** Both R6491 and R8641 stay. X357’s comparison and learners remain open. The adaptive trial and incremental mediation retain unavailable notes. No study registered. [Google study brief](runner-brief.md) and [replay brief](runner-brief-replay.md).
6. **X385 wording stays open** for ratios with a constant level. Review `inference/results.py:1444,2391,2590`, `inference/influence.py:3066,3187,5379`, `estimators/tmle.py:13660–13725,14019` and `longitudinal/estimator.py:3119,7238–7280`. Separate restored differences from those ratios.

## Scope and departures

Internal annotations only. Keep the display switch off. No public column, status, licence, warning, refusal, estimate or inference rule was intentionally changed. No threshold change, study registration, documentation edit, commit or push. The 0.65 comparison remains inclusive. The local replay found zero changes in the public snapshots.

The checks cover the replayed clauses and routes below. They do not prove coverage of every possible reason, option combination or variance refit. A contrast whose unpublished means have no separate refitted variance cannot be checked against such a variance. No substitute contrast divisor was introduced.

The existing shipped-floor witness in `tests/unit/test_fold_training_floor.py:157` now checks who gets the training count, using its existing weighted and unweighted fits. Existing assertions remain. The shared replay excludes the private retained measurements, as it already did annotation fields. The reason test now rejects an unknown ending even after a known opening.

## Mapping by source line

Test names omit the `test_` prefix. P denotes [pairs.py](evidence/build-3/pairs.py), which compares constructor outputs and removes a reading in memory. These pairs can differ on several settings. All listed checks passed. Gaps are explicit.

| Line | Route | Test and change detected, or gap |
| --- | --- | --- |
| 8 | Unmatched kind, family, reference, target | P projection vs learned rule, spurious experimental. No isolated pair per reason |
| 9 | Withheld statuses | P constant arm vs binary. `test_caution_sites` checks every disposition, no fit per status |
| 10 | Low cluster count and training folds | P longitudinal jackknife vs ordinary panel. `test_fold_training_floor` compares a complement of 3 vs 7 and isolates the pooled report |
| 11 | PSU concentration and design df | P replicate panel vs ordinary. `psu_concentration_with_large_design_df` changes one PSU from 10 to 400 rows |
| 12 | Adaptive learner | P clustered adaptive vs clustered, `same_rows` |
| 13 | Sparse arm, history, constant cell | P ordinary vs known score, lost arm mark. `structural_sparse_and_dense` checks deciding rows. No pair per history |
| 14 | Direct Riesz | P direct vs analytic ATE, missing count note |
| 15 | Dose window | P dose vs known score and `dose_windows_on_each_setting`, `few_rows` differs by window |
| 16 | Boundary node | P boundary vs hazard, `few_events` |
| 17 | Outcome floor | `outcome_floor_on_a_fit`, 2 vs 100 flips per half |
| 18 | Survival by time | P survival vs hazard and `continuous_limits_by_regime` switches extrapolation in the visit model |
| 19 | Continuous longitudinal followers | P continuous longitudinal vs survival, `few_rows` |
| 20 | Cap, floor and bounded visits | `continuous_limits_by_regime` moves the first cap, weight and visit shares over their lines and bounds jumps |
| 21 | Score top group | `top_counts_and_block_edges`, 60 and 80 vs 200 |
| 22 | Share of tie | Same test, tied vs unique, 0.75 disappears |
| 23 | Estimated weights | `weight_declaration_on_a_fit`, same weights declared fixed |
| 24 | Working projection | P trial vs ordinary, missing theory mark or shift note |
| 25 | Learned and optimal rules | P learned, repeated, optimal and regimen vs natural course. `stratum_mixture_keeps_the_learning_gap` catches lost marginal marks |
| 26 | Missing covariance between folds | `learned_covariance_gap`, same rule with and without pair covariance |
| 27 | Fixed beside learned | `fixed_values_beside_rules` catches leakage into a known regime for both kinds of rule |
| 28 | Bootstrap theory | `continuous_bootstrap_gap`, in sample and split, main vs rebuilt interval and band. `evalue_and_percentile_columns` checks the point bootstrap with and without splitting |
| 29 | BH | `adjustments_are_column_local`, max-T replaces BH, ordinary estimates stay clear |
| 30 | Small max-T | Same test, the 0.08 note disappears at 4,000 and never belongs on BH |
| 31 | Design width | `unread_width_only_in_sample`, splitting removes `same_rows`. P panel vs hazard |
| 32 | DR reduced regression | `in_sample_reduced_dimension`, four vs five |
| 33 | In-sample mediation | `missing_exposure_check_and_mediation_setting`, cross-fitting removes `same_rows` |
| 34 | Probability limits | `record_checks_are_distinct` and `replicate_divisor`, no clipping or changed final error. `missing_exposure_check_and_mediation_setting` compares 0.001 with 0.49 |
| 35 | Unsolved score, separation, dropped direction | P multi-arm missing DR vs DR. `score_span_has_its_own_reading` removes discarded span. None for separation alone |
| 36 | Quadrature shift | `quadrature_on_a_fit`, 2 vs 32 nodes |
| 37 | Continuous tails | P `few_clusters` vs ordinary. `tail_and_unread_arm` distributes the variance |
| 38 | Population and rule assumptions | P clustered vs ordinary. `rule_assumption_is_local` removes treatment from the learner. `rate_conditions_without_a_covered_row` checks g-computation |
| 39 | Study shortfalls | Evidence only, no fit |
| 40 | Unstudied settings | P shift classifier, false theory mark. Partial option coverage |
| 41 | Band options | `fitted_band_members`, remove a member mark. `unstudied_band_configuration` varies the multiplier and scale |
| 42 | Dose settings | `dose_windows_on_each_setting` changes splitting. triweight replaces Epanechnikov |
| 43 | External and derived | `joint_inputs`, `event_ratio_routes`, `annotations_survive_rebuild_and_narrowing`. `evalue_and_percentile_columns` moves an input mark. `continuous_restricted_inputs` checks the other arm and reversal |
| 49 | Hidden variance | `hidden_variance_rebuild`, factor 1.2 vs 1.5 and dropped components. The median pair checks both variance actions |
| 50 | AdaptiveIPTW policy difference | `adaptive_policy_deciding_rows`, 23 vs 24 |
| 51 | Side reports | `side_reports_are_independent`, planted mark and assumption in the other report |
| 52 | Collaborative options | P `ctmle_oat` and `collaborative_option_alone`, patience 2 vs whole path. No pair per fold count |
| 53 | Riesz limits | `analytic_riesz_clipped_mass` compares same static mean with and without clipping and doubles the final error |
| 54 | Sieve or final learner | `rate_conditions_without_a_covered_row` checks declared sieve and custom learner even without a row |
| 55 | Failed refit | `bootstrap_losses_by_source`, remove one failure |
| 56 | Percentile outside average | `evalue_and_percentile_columns` compares the average, risk ratio and level |
| 57 | Score configurations | `score_assessment_configuration_alone`, weights vs duplicated rows and one vs two scores |
| 58 | Edge of tied block | `top_counts_and_block_edges` removes the block |
| 59 | Score atoms | Same pair, no additional row count for atoms |
| 60 | Sweeps and simulations | Output switch deferred |
| 61 | Tilt and omitted-variable licences | `the_studied_events_answer_no_wider_fit` compares 34 vs 33.9. `a_registered_row_licenses_exactly_its_configuration` mutates each rule |
| 71 | Unreadable arm | P direct Riesz vs ordinary. `tail_and_unread_arm` replaces missing with 160 |
| 72 | Uncorrected concentrated arm | `concentrated_arm_leverage`, effective counts 1.5 vs 2.5. `uncorrected_arm_at_its_floor` changes the count on a learned fit |
| 73 | Unreadable width | `unread_width_only_in_sample`, five folds vs in sample |
| 74 | Identical policies | `policy_identity_and_missing_record`, same vs different policy and missing rebuild |
| 75 | Missing or incompatible policy record | `hidden_variance_rebuild` drops one record. `hidden_variance_compatibility_and_median` reverses the population index |
| 76 | Added vs flagged | `hidden_variance_compatibility_and_median` checks one and several decisions and the median factor |
| 77 | 50 and 200 top rows | `top_counts_and_block_edges`, 40, 60, 80 and 200. No pair per local withholding reason |
| 78 | Score regression | `score_span_has_its_own_reading`, change span residual. Other flags not independently isolated |
| 79 | Score study settings | `score_assessment_configuration_alone`. Partial option coverage |
| 80 | Structural floors | `structural_sparse_and_dense`, weighted vs equal, one vs five folds, sparse vs dense |
| 81 | Density subset and df | `dose_windows_on_each_setting` checks min of Kish and rows. See dose.py, design df unavailable |
| 82 | Survival configuration | P restriction, false theory mark. No pair per cause count |
| 83 | Case-control and derivatives | P both vs learned rule, false theory mark |
| 84 | Max-T family | `adjustments_are_column_local`. No family-size pair |
| 85 | Outcome range | P continuous vs binary, `declared_outcome_range` toggles fixed bounds on the same bounded outcome |
| 86 | One-sided learned rule | `rule_assumption_is_local`, outcome learner ignores treatment |
| 87 | Bootstrap losses | `bootstrap_losses_by_source` distinguishes 1, 2 and 3 losses independently |

## Implementation and witnesses

Library source locations are relative to `src/cleverly`. Tests named in the table are in `tests/unit/test_cautions.py:556–1356` unless another file or the paired script is identified. A paired input is a mutation of the witness. The interval control actually substitutes an unwidened reader.

- `_cautions.py:129`, `inference/_readings.py:92,216,243` retain measured counts, the shift at unit error and bias numerators, including those below the line. The fold report uses its own averaged record, weights, curve and error. Shared reading objects identify a joint estimate’s source means.
- `inference/influence.py:1554,3075,3156` applies the final error and removes stale crossings and variance-action notes. One-decision split additions and the several-decision median flag have different actions. `cluster_jackknife.py:817`, `replicate.py:947,1023,1119`, `estimators/_arm_leverage.py:1171` and `estimators/two_phase.py:1485,1526` refresh joint marks. Effective PSU mass has a separate reading from design df.
- `final_divisor_in_both_directions` uses 20 delete-group records, errors 0.01, 0.04 and back, plus zero, on point and visit readings. A stale divisor misses the crossings. Two orders check split combinations. `replicate_divisor` covers linearized and refit BRR with changed variances. The tests also check private fields stay out of equality, cache and exact replay.
- `estimators/tmle.py:6065,6116,12928,13068,14038,14152,14384` carries EP and rule assumptions, separates fold reports, restores stratum inputs and retains observations. `estimators/iptw.py:2094` reads the unscaled error. `estimators/mediation.py:1638` retains the incremental note. `interventions/learned.py:2010` combines split marks. `effect_curves.py:2966` reads score-specific findings.
- `longitudinal/estimator.py:18306` distinguishes g-computation, analytic Riesz cumulative clipping and direct Riesz. `survival/result.py:814,883,1211,1472,2212` keeps bootstrap readings separate, follows nonzero gradient inputs and preserves them on rebuilt and reversed estimates. `survival/longitudinal_result.py:1135,1172` includes both risk inputs in a contrast.
- `tests/caution_homes.py:474,726` normalizes numbers, quoted values and row identifiers before matching complete clauses. `tests/unit/test_caution_sites.py:31` rejects an appended sentence and an unknown clause ending. `tests/studies/cautions_replay.py:28` excludes retained readings from the comparison. The [audit](evidence/build-3/audit.txt) tests all replayed clauses, [pairs](evidence/build-3/pairs.txt) the selected controls.

## One interval and undefined reach

- `interval_aliases_and_widening_control` reads `ci` and `plugin_interval` on the fit, after save/load and after retarget. All 15 agree. Direct and derived static ratios give [1.769431, 2.160031] initially and [1.770405, 2.158842] after retarget, on both trees. The reverse is checked separately. The nine non-events remain attached. Thin counts use the input means and final error. They do not compute another endpoint.
- The shared-policy ratio of `ey1` to `ey_obs` gives [1.270560, 1.379558] initially. The independent skew calculation agrees in both directions at all three stages. Substituting plain log Wald with the same t reference and margin for the diagnostic interval fails the equality check every time. No active disjoint-arm case exists here.
- X412’s `check_interval()`, `interval_check_refusal(result, estimand=None)` and `interval_check_call(result, name)` are absent. No import. Check endpoints in actual refits when merged.
- `longitudinal/_omission.py:20–21` specifies the ratio alone where reach is undefined. With upper clipping at 0.95 the witness gives ratio 0.539530356275313 and infinite error and reach. `inference/influence.py:5843` uses the sentinel in the decision, including inherited and repeated decisions. `longitudinal/estimator.py:6489` omits the value in the warning. `_inference_status.py:1634,1649` nevertheless explains the withholding as a measured crossing of 0.65 in both summaries and the `.ci` refusal. The new annotation treats it as unavailable.

## Shared work and the later display switch

- X395 shares `AdaptiveIPTW._assemble`, `_average_over_folds`, `_carry_cell_status`, `_stratum_estimates`, `embedded`, `_rebuilt` and `median_estimates`.
- X396 shares `_assemble`, `_leveraged`, `with_records`, `ParameterEstimate.__post_init__`, `apply_leverage`, `median_estimates` and `smooth_contrast`. This combines both inventories, including definitions seen only in the earlier comparison.
- Step 4 must distinguish unavailable, added, flagged, dropped and restored cases, read the chosen side report, keep X408 diagnostic spreads on mixed tables and keep bootstrap and adjustment notes on their own columns. Read the existing interval property, including its reference and margin. Preserve all internal licences. Check the X412 refusal before suggesting the call. Keep the constant-level ratio text open and withhold the unvalidated overlap message pending the study.

## Replay against ed1d27b3

[Driver](evidence/build-3/replay.py), [comparison](evidence/build-3/compare.txt), [additional grid](evidence/build-3/additional.txt), [checksums](evidence/build-3/collected.txt). Each side used its own library. The driver checked the import and used the same replay code, default estimator gates, one numerical thread and a fixed hash seed. It resumed by case. The final build was compared again after the two identity repairs.

| Run | Last result |
| --- | --- |
| `python replay.py compact 653` | 253 capability cases and 400 random fits, 21 matched refusals, 0 changes |
| `python replay.py grid 253` | 232 assessments, 4,660 items, 220 plot calls, 0 changes |
| `python replay.py extra 177` | 177 random assessments, 3,540 items, 177 plot calls, 0 changes |
| `python replay.py compare` and `additional` | All three sets byte-identical. Each run caught nextafter variance, refusal, warning, licence and verdict, then all five through capture |
| `python pairs.py` and `build/audit.py` on the concatenated readings | 653 cases, 2,144 estimate records, 491 distinct texts, unmapped keys [] |

The first 12 random fits use the existing rare-group constructor, the other 388 rotate through the screen laws with independent replay keys. The full grids request refits and retargets and read validation, diagnostics and sensitivity. Counts of calls include captured errors on individual operations. They do not claim every plot or sensitivity operation was available. All 409 assessment calls returned reports.

## Verification and limits

[Selections and last lines](evidence/build-3/checks.txt), [tool results](evidence/build-3/tooling.txt) and [candidate inventory](evidence/build-3/inventory.txt). All pytest runs used fresh temporary directories and `-p no:cacheprovider`.

| Command or selection | Last result |
| --- | --- |
| `python -m pytest` on cautions, counts, thin data, sites and training floor | 88 passed |
| `CLEVERLY_TEST_TIER=static python -m pytest -n 3 --dist loadgroup tests/unit` excluding method evidence | 12,396 passed, 1 skipped, 15 known failures. Both map checks passed. `tests/docs_map.py:345–346` names both files |
| `ruff check --no-cache .` and `ruff format --check --no-cache .` excluding the canonical directory | All checks passed. 3,469 files already formatted |
| `mypy` with the configured settings, [419 inputs](evidence/build-3/type-inputs.txt) in five batches of 80 and one of 19 | Success in every batch. Two repaired files checked again, no issues |
| Route selections using `guard_tests.py` | 5,307 passed in 108 files, excluding repeated runs |
| BASE failures only, `test_seconds_keep_each_built_estimate` and `test_adjacent_longitudinal_targets_keep_levels_and_bands` | 4 and 1 passed. The build had returned copies. Both builders now finish the original estimates before publication. Both files rerun here, 170 passed. Cautions and survival bootstrap rerun, 93 passed |
| `git diff --check` on the edited library paths | No output |
| `python tools/plans_check.py` inside plans | 0 errors, 5 missing archive commit warnings |

- The static failures are 13 in `test_ci_scope_sites.py` without Bash and two in `test_red_cell_ledger.py`. The static tier ran once before the identity repairs. A score-assessment test stopped on missing `score_assessment/property-replicates.parquet`, confirmed S. It was excluded on rerun.
- A single mypy and a larger pytest run exceeded the memory target or approached it. I stopped them and split the work. Two workers reached roughly 838 and 750 MiB between observations. Some individual tests also crossed the automatic cutoff during allocation. Large time-window fixtures, traced-array and study-table checks, selected concurrency tests and registered-seed cases are outside the passing selection.
- Leave installation-dependent `test_package_metadata.py`, `test_plotting_diagnostics.py`, `test_refute_checkpoint.py`, the missing study evidence, `test_method_evidence.py` and the known hazard-walk golden case to CI. The 643 candidates include indirect matches. The full suite, all documentation examples, the remaining random grids, X412 integration and Google studies have no new verdict.
