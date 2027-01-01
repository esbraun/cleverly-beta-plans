# X413 repair

## Open questions

No change requested to the ten decisions. One coverage gap for the join is recorded below. The compact replay excludes private annotations, as required by plan §3.5.

## Findings and witnesses

Paths below start at `src/cleverly/` unless stated otherwise. Evidence is in `evidence/repair/`. Paired outputs have suffixes `-red.txt` (BASE) and `-green.txt` (repair). `check.py` supplies the logistic learner and count imports used by the review without loading the study sampler. `mutate.py` applied one edit at a time and restored the file in a finally block. All 15 edits failed their selected test (`mutations.txt`). The two runs around them passed 44 tests each (`tests7.txt`).

1. **Variance calibration.** `estimators/tmle.py:10392,10693,12614,14353` builds the count record without passing the variance mechanism. The hidden-variance record is untouched. `check.py route.py` moved the TMLE half count from 880.3 to 1275.1 and the final shift from 0.465 to 1.474. The review script's 1.478 uses the curve before the last variance adjustment. `test_fitted_counts_follow_targeting` failed for each substitution of calibrated and limited chances.
2. **Last variance.** `_cautions.py:129`, `inference/_readings.py:119,251,280` store share times error and bias in outcome units. Each replacement divides the original quantities by the new SE. The report replaces affected marks from finished named means, including disappeared crossings. See `inference/influence.py:1343,1464,3077`, `replicate.py:1009,1105`, `cluster_jackknife.py:815`, `estimators/_arm_leverage.py:1171,1206`, `two_phase.py:1487,1531`, `iptw.py:2076` and `longitudinal/estimator.py:18331,18397`.
   - `variance.py` varies variance on one and three arms, one and two visits, continuous outcomes and clusters with and without labels. BASE missed the small-SE crossings on continuous, two visits and missing labels. All cross after repair. Weighted ATE retained arm 1 at 0.65564 when its mean had no mark. Now the sets match. `test_weighted_contrast_final_marks` failed without the union.
   - `jack.py` exposed another bypass during test work. BASE stayed silent and the intermediate build kept 1.534 at both replacement SEs. The repaired reading crosses at the small SE and clears at the large SE. `test_variance_replacement_without_labels` failed with the old divisor and with the jackknife update removed.
3. **AdaptiveIPTW.** `estimators/iptw.py:1652,2097` reads fitted factors before limits for g and the mechanism of the chosen form for c. No unused last tilt remains. `route` moved the default shift from 0.108 to 1.408. The adaptive route test failed with final chances substituted for g.
4. **Retention.** `longitudinal/estimator.py:18291,18364` takes prefix ratios under the requested treatment, using plan prefixes for a hazard fit. Random choices need retention by level or an unchecked note. `design.py` runs `retention.py .1 .05 .3 .2`. The shift rose from 0.406 to 1.649. `test_retention_under_requested_arm` failed with received-arm retention.
5. **Staying.** `inference/_readings.py:161` sums eligible chances once per live row with its pre-visit weight. In `design.py` the review's `pol.py` gave 0.499 and 0.249, then 1 and 1. `test_natural_policy_stays` failed with separate level cells.
6. **Cluster order.** `inference/_readings.py:106` averages g by h within each cluster and level. `design.py` gave 1.541 and 1.846, then 1.646 twice. `test_cluster_order_and_weighted_chances` failed with first-row g.
7. **Declaration.** `tests/studies/caution_counts.py:42,318,473,580` and `runner-brief.md` retain 25 one-visit laws including F16, nine several-visit and three clustered. R6491 supplies both means and the difference. X357 keeps level zero for everyone, cell fits and bounds 0.0001 and 1. The pending-review stop is gone. `controls.py` used invented tables. BASE accepted eight of nine missing failures. Now each omission invalidates the report, including the clustered never mean. `test_each_control_must_discriminate` failed when one failure cleared the kind.
8. **Distance.** `_cautions.py:139` compares the smaller absolute magnitude to the larger. `score.py` kept 0.02 before and 0.5 after. `test_score_distance` failed with inverted ordering.
9. **Cost.** `estimators/tmle.py:11424` suppresses annotation during both calibration rebuilds. `inference/_readings.py:28,38` copies annotation fields without repeating interval computation. `score.py` dropped from six arm counts to two. `test_one_score_and_one_count_per_arm` failed when the refit guard was removed.
   - Isolated `check.py small.py` on 10,000 rows, medians of 15 fits in ms with/without counts. BASE 495.8/473.6 (+4.69%), guard alone 517.6/497.9 (+3.96%), final 491.3/485.1 (+1.28%, below 2%). See `time-*`, the intermediate paired check `timing.py` and `profile_fit.py`. Timing is machine-dependent.
10. **Score rows.** `estimators/tmle.py:1667` and `longitudinal/estimator.py:7809` keep the worst failed equation across the fit. Separation and unrelated diagnostics remain distinct. `score.py` gave two marks per estimate then one. The same test failed after restoring every failed row.

## Chance audit

`audit.py` compares count inputs with fitted arrays and toggles calibration. `conditional.py` uses the targeted predictions and actual residual column. This matters for ATC arm 1, where the initial predictions in `att.py` give 1.162 and the targeted calculation and library both give 1.278. The first five rows use the same 6,000 people. Each route's own targeting weights and final SE enter the independent prefix calculation in `tests/unit/test_cautions.py:571`.

| Route | Fitted and targeting chances | Result |
|---|---|---|
| TMLE | Fitted then bounded, calibration on or off | Both marks on mean and difference, half 1275.1 with calibration |
| AdaptiveIPTW | Fitted then final tilt | Half 1458.1, shift 1.408 |
| AdaptiveIPTW one step | Fitted then initial bound | 1275.1, 1.852 |
| DR-TMLE | Fitted then targeting bounds | 1275.1, 1.593 |
| LTMLE one visit | Raw and bounded cumulative | 1275.1, 1.853 |
| ATT | Both arms, conditioning share from fitted g | Identical inputs with calibration on/off |
| ATC | Both arms as for ATT | Identical inputs on/off |
| Three arms | Each fitted column and bounded column | Zero discrepancy on/off |
| Regimes, with and without missing outcomes | Policy mass times prior, response under each arm | Zero discrepancy on/off, no variance calibration |
| Missing outcomes | Fitted product and limited factors | Zero discrepancy on/off |
| Point incremental, with and without missing outcomes | No numerical g bound allowed, no variance calibration | Binary raw gap zero with or without missingness, both settings (other_routes.py). Continuous examples reach no record on either setting. Coverage for part 3 |
| Several visits, including survival | Prefixes under the plan and by-level policy retention | No calibrated propensity substitution |
| Continuous-time survival | Event share and spread, longitudinal followers and cap shares | No point calibration or follower record on this route |
| Adaptive trial | Fitted trial-row treatment and observation chances, bounded factors | Two sets of 165 cells. Pooled shift and limits unchecked |
| Incremental mediation | Fitted exposure g, final exposure tilt and shifted probabilities | Two cells per person per block. Mediator ratio excluded |

`blocks.py` originally saw neither shift. `estimators/atmle_result.py:1235` uses the difference SE. Only received-treatment outcome predictions are retained, so the trial limit calculation uses the full error bound. `estimators/mediation.py:1490` uses the block SE. The incremental loop applies its h and r floors to other models and has no separate g floor. `test_trial_counts_read_difference` failed with the shift suppressed and `test_exposure_cells_per_incremental_block` failed with unshifted h. No ratio text was changed.

## Replay, commands and limits

- `bash local.sh` used `--compact --random 12` across the 253 capability constructors and the local prefix. Calibrated fits include the binary case verified in `audit.txt`. Against be5b4277 and ed1d27b3 the last lines are both `cases 265 refusals 21 changed 0`. All three snapshot files are byte identical. The comparator caught variance, refusal, warning, licence and verdict changes directly and through capture. The snapshots include result numbers, support, warnings, refusals, summaries, representations and exports. They exclude private annotations, full plots and assessments. No full replay or study run.
- `ruff check` passed, `ruff format --check` found 3,469 files formatted, `mypy` found no issues in 419 source files. The commands in `checks.sh` exclude the canonical directory from Ruff. Imports resolved to each checkout's own source. The project was not installed.
- `CLEVERLY_TEST_TIER=static pytest -q -n 2 --dist loadgroup tests/unit` ran once. 12,410 passed, one lean-size skip and two red-cell ledger failures for the absent `continuous_time_longitudinal/longitudinal-rows.csv.gz`. See `static.txt`. No row files fetched.
- The route run covered 96 files (`routes.txt`). It excludes tests invoking registered draws (`exclude.txt`) and the reference file `test_two_phase_txshift_reference.py` that reconstructs registered samples. The first run was stopped after 2,562 passes. Four idle resource trackers started by the parallel backend exceeded the process cap. The restart disabled Joblib multiprocessing, with two workers and one controller. Process-backend behavior is unverified.
- `pytest -q --tb=short -n 2 --dist loadgroup` on the listed routes gave 4,520 passes and one failure (`route-suite.txt`). The existing held-policy mutation passed on BASE (`held-base.txt`). Its held visit has no treatment columns. `longitudinal/estimator.py:18310` now uses prefix ratios on held visits even when the mutation repeats the policy. The original test and four related files passed, 145 tests (`held-green.txt`). Only these five files were rerun after this guard, plus both compact comparisons and code checks.
- `bash verify.sh` applied the seven binary diffs to a separate index at BASE, producing the exact HEAD tree `287645aa42e52a122e45f33c106c00d531b57deb`. `final-check.sh` checked the worktree and compared the cumulative patch. Step 7 includes the jackknife and held-visit repairs exposed by testing, and lint corrections. The final step 7 diff supersedes the first copy. No push.
## Functions for the join with part 3

All changed definitions, including nested functions, are listed below. `inventory.py` gives the lines in `functions.txt`. No functions moved. Except for the X357 docstring and the cache exclusion, the changed library functions below alter annotation or declaration behavior. The inference and support contracts remain unchanged.

- `_cautions` adds the private Reading record and worst_score. _distance orders either direction.
- `estimators/tmle` changes score_verdict_support, TMLE._retarget_detailed, TMLE._calibration_shifts, TMLE._estimates_for, TMLE._stratum_estimates and its embedded function, _point_findings. The unchanged _point_records serves both variance and count records via separate calls.
- `estimators/iptw` changes AdaptiveIPTW._solve_key and _assemble including with_records. _Solved loses its unused raw_tilt field.
- `estimators/_arm_leverage` changes with_arm_leverage and with_draw_leverage. `two_phase` changes _rebuilt and _mapped. Both finish mean marks before carrying them to reported contrasts.
- `estimators/atmle_result` changes fit_trial_effect. `mediation` changes MediationTMLE._incremental_estimates and _result.
- `inference/_readings` adds with_readings, _marked, finish including measured, and _divide. Changes annotate, _cluster_cells, read_record and remeasure. The unchanged apply_leverage now receives a rescaled annotation from remeasure.
- `inference/influence` changes restamp_cluster_reference, stamp_inference, ParameterEstimate._annotate_interval and _cache_token. ParameterEstimate gains _readings and _reading_sources, private and excluded from identity. `cluster_jackknife` changes jackknife_estimates. `replicate` changes replicate_estimates and refit_estimates.
- `longitudinal/estimator` changes _with_score_verdict, _level_findings and _with_level_findings. Adds _retention_record.
- `tests/studies/caution_counts` changes policy (docstring only), report and main. The list used by run excludes R8641. The study design otherwise stands.
- `tests/unit/test_cautions` adds _rare_group, _plan_counts with upto, _arm_marks, test_fitted_counts_follow_targeting with capture and record, test_retention_under_requested_arm with Cells.features, fit and predict_proba, test_natural_policy_stays with record, test_cluster_order_and_weighted_chances with read, test_weighted_contrast_final_marks, test_variance_replacement_without_labels, test_score_distance and test_one_score_and_one_count_per_arm.
- Other test additions are test_each_control_must_discriminate in test_caution_counts, test_trial_counts_read_difference with capture and bias in test_atmle_workflow, and test_exposure_cells_per_incremental_block with capture in test_mediation_incremental.
