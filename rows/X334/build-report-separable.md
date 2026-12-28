# X334 separable effects, revision 12

## Open questions and limits

No open statistical question. Revision 12 resolves the swapped-role case. The 400-person example has no baseline covariates. I checked it at the record and contrast calculation, using the empirical hazards and events directly. The public estimator requires a baseline covariate. An exploratory call missing the baseline argument raised TypeError and an empty list was refused with “A longitudinal fit needs at least one baseline covariate, because the package fits no intercept-only nuisance design.” I left that refusal in place. G49 is a separate, full fit that checks the signed curve. Its supplement is zero.

## Implementation and departures

Both records in a contrast with a split pair use factor trials. A static comparator supplies the same level twice. Static versus static still uses the existing calculation. For each cause and level, subtract the signed numerators of the targeted covariates before grouping by sign. A different level contributes zero. The mass is the observation weight times the absolute gap. Its two orders divide by bounded or raw g G times survival to the visit at that level, including escape from D for Y. Only observed at-risk followers count, and Y also requires no D that visit. Use the initial factor hazard for the prediction cuts. There is no set 2. Residuals accumulate within person before applying credit. Sum variances within cause and standard errors across causes.

No statistical departure. I implemented the record's N and initial hazards as on-demand calculations from shared arrays. This preserves the fitted initial clipping and held cells without storing another hazard cube or a numerator matrix per target. No threshold, support label, existing test or study changed.

## T11 checks

| Y by visit 2, D0 Y1 against | Difference | Curve variance | Added variance | Absolute D mass per person |
|---|---:|---:|---:|---:|
| D1 Y0 | -0.176 | 0.000773530 | 0.0000779564959 | 0.2707631578947368 |
| Static 0 | -0.165 | 0.000688875 | 0.0000779564959 | 0.2643333333333334 |

Both directions agree with the independent reference and the hand calculation `(.9 (1 - .025^(1/190)) / z)^2`. The deciding cut counts 190 first-visit Y trials at level 1. Death still contributes against static 0. The first-visit D contrast with the same D level has no gap. The G49 signed score plus the centered risk difference recovers the contrast curve to an absolute tolerance of 1e-14. A separate weighted, censored fixture checks both causes against both comparators and an extra tie under the bound against five reference totals.

All 42 in-memory changes failed a test and were restored. The new controls were as follows.

| Mutation | Failing test |
|---|---|
| Compare level chances, giving zero for swapped roles | test_swapped_and_static |
| Discard a cause read at the same level | test_swapped_and_static |
| Include deaths among eligible Y trials | test_swapped_and_static |
| Divide by total trial weight | test_swapped_and_static |
| Use bounded g G in the raw order | test_weighted_censored_trials_and_raw_order |

The last mutation survived the first fixture because the orders selected the same cut. I added the tied case above and reran the controls. The prior 37 checks also failed as intended, including credit, outcome-only residuals, adding nodes as variances, both mechanism orders, group signs and membership, predictions, both scan directions, follower sets, shared prefixes, stopped paths, retention, repeated splits and MOVER. The individual failures are in sepmut2.log.

## Exact comparison with 69614169a

I recorded the X334 module and the drift fit before editing and again afterward. There were 1,721 module snapshots and six drift snapshots each time. Names, hexadecimal estimates, added variances, standard errors and all existing record fields matched in all 1,727 comparisons. Array checks include shape, dtype and SHA-256 of the bytes, recursively through splits. New factor metadata has no baseline counterpart.

Every interval outside separable effects was identical. Seven captures of one separable contrast changed, all `ate_regimen[sep10 vs a0, death @ t=1]`. The interval went from [0, 0] to ±0.002326820718612107. Its first death numerator agrees exactly, so T9 selects MOVER. This target already carries the experimental label in test_measured_targets.py.

## Storage and prediction in bytes

For n people, T visits and L levels the added shared allowance is `n T (3 + 32 L) + 8 n + 4 T L`. Risk and two event flags take three bytes per person and visit. Two targeted factors and the bounded and raw mechanisms take four doubles per person, visit and level. Equal mechanisms share storage. Four held masks take four bytes per visit and level. A single assignment column takes eight bytes per person and broadcasts over visits for all plans. Each extra plan adds zero trial-array bytes. The original fitted hazards supply initial predictions. The walk releases cached target scores as it reports each target. No margin was added.

| Separable probe, 2,000 people | Before | After |
|---|---:|---:|
| Traced peak | 41,830,371 | 41,835,871 |
| Prediction | 66,611,803 | 68,080,689 |
| Prediction with test terms removed | 18,776,293 | 20,245,180 |
| Record component | 6,816,144 | 7,904,208 |

The record component grew by 1,088,064 bytes. The existing prediction formula scales this term. The reduced prediction still misses the measured peak.

## Files

- src/cleverly/inference/_hidden.py
- src/cleverly/longitudinal/{_memory_guard,estimator,separable,sequential}.py
- docs/technical-reference/inference.md
- tests/unit/test_separable_contrast_variance.py
- rows/X334/evidence/check_separable_mutations.py
- rows/X334/build-report-separable.md

## Commands and last lines

P and R are the supplied Python and Ruff executables. Each pytest command used one BLAS thread, -p no:cacheprovider and its own scratch --basetemp. The 104 paths in sepsuite.txt are the test files with separable, survival, hazard or memory in the filename. Logs and scratch scripts remain in the scratch directory.

```text
P evidence/separable.py check
factor Y, sign +1: mass 1.733333, trials 370, events 0
P compare.py beforesep src
68 passed, 21 warnings in 22.98s
snapshots 1727
P compare.py aftersep src
68 passed, 21 warnings in 23.26s
snapshots 1727
P partscheck2.py
(0, 0) D 2.5902104750791913e-05 2.5902104750791852e-05 2.1002153963202087e-06
P evidence/check_separable_mutations.py
raw mechanism test_weighted_censored_trials_and_raw_order FAIL
P -m pytest -q -n 8 --dist loadgroup tests/unit/test_correlated_contrast_interval.py tests/unit/test_separable_contrast_variance.py --tb=short
72 passed, 21 warnings in 24.73s
P -m pytest -q -n 8 --dist loadgroup @x334-failing.txt --tb=short
311 passed, 47 warnings in 163.88s (0:02:43)
P -m pytest -q -n 6 --dist loadgroup @x334-six.txt --tb=short
6 passed in 36.90s
P -m pytest -q -n 8 --dist loadgroup @sepsuite.txt --tb=short
67 failed, 3658 passed, 19 skipped, 775 warnings, 4 errors in 1154.81s (0:19:14)
CLEVERLY_TEST_TIER=static P -m pytest -q -n 8 --dist loadgroup tests/unit --tb=short
15 failed, 11820 passed, 1 skipped in 150.13s (0:02:30)
R check .
All checks passed!
R format --check .
3960 files already formatted
P -m mypy --cache-dir <scratch>
Success: no issues found in 407 source files
git diff --check
No output, exit 0
```

## Failures and unavailable checks

Of the 71 failures and errors across 104 files, 55 were FileNotFoundError and four were explicit lean-checkout errors. Five more depend on absent data. The hazard MSM pilot was empty, leading to three missing label columns and the pre-pilot size of 4,000 against the registered 5,200. The early-interval study had no committed rows. I classified the first exception in each traceback because classify.py also scans later warnings.

Two supplied base failures recurred separately.

- test_hazard_walk_blocks.py, test_the_one_block_fits_are_the_golden_fits
- test_survival_ctmle_search_speed.py, test_every_trial_of_a_search_equals_the_position_it_stands_for[weights]

Five other tests hit memory guard refusals. Available budgets were 66,977,792 and 46,092,288 bytes in test_riesz_memory_guard.py, 8,830,976 and 3,608,576 in test_refuter_calibration_continuous_survival_design.py and 64,090,112 in test_point_survival_law.py. I did not retry the refused fits or override any guard.

Static had 13 test_ci_scope_sites.py failures with Bash returning E_ACCESSDENIED and two test_red_cell_ledger.py failures missing continuous_time_longitudinal/longitudinal-rows.csv.gz. I did not attempt to bypass the Bash refusal.

Git warned that the user-level git/ignore file was inaccessible, “Permission denied”. I left that file alone.

## Final 230-file run

```text
P -m pytest -q -n 8 --dist loadgroup @x334-wide.txt
2887 failed, 24065 passed, 2586 skipped, 1 xfailed, 44180 warnings, 2416 errors in 2913.77s (0:48:33)
P classify.py sepwide.log
5303 2487
Last line    E           ValueError: No objects to concatenate
```

I ran the list once at the end. Of the 5,303 failures and errors, 5,300 depend on unavailable artifacts. The classifier found 2,487 direct missing-file or lean-checkout errors. I checked the remaining exceptions against the tests and the prior failure inventory.

| Count | Missing evidence |
|---:|---|
| 2,487 | Files absent or explicitly excluded by the lean checkout |
| 1,958 | replicates key |
| 824 | property_replicates key |
| 17 | Parquet files compared with manifests |
| 13 | Incomplete property failure file sets |
| 1 | adaptive_iptw_repeats sizing replicates |

The other three cases match the supplied base failures. I did not rerun the base.

- test_each_recomputed_screen_row_matches_the_committed_rows[canonical-ltmle]
- test_snmm_few_folds_design.py, test_a_committed_repeated_arm_reads_again
- test_snmm_few_folds_design.py, test_the_committed_decision_reads_again

No unexplained failure remained. Missing data and refusals limit what these checks establish. No study or external refit was launched. No commit or push was made.
