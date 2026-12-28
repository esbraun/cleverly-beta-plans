# X334 memory repair on 575534839

## Open questions and limits

The separable-policy question about swapped roles remains with the plan author. I changed no role assignment, gap, or statistical rule. The one storage change in that module detaches a single column from a temporary incidence array. The two supplied base failures and missing study data are listed separately below. All six regressions passed, and the final combined check passed 662 tests.

## What changed

The original records rebuilt node designs and outcomes across causes and horizons. They also materialized constant arm matrices, sequential residuals and duplicate order matrices. They raised the node-wise reference peak enough to hide a mutation that builds a pooled stack twice.

The new cache lives for one reporting pass. Each target has one outcome and each visit one population node. Designs are shared by plan and visit across causes and horizons. The record takes views of fitted ratios, policy densities, initial predictions and retention where possible. A constant assignment broadcasts one row. Sequential residuals are read one visit at a time from the fitted steps. The walk no longer holds a full copy of the initial hazards.

Hazard fits recover the exact clipped initial predictions in row blocks from the original fitted hazards when reporting a plan. The walk releases the targeted state after writing the final score columns by row block. Only the final columns survive in the report, shared by held plans and read by the fits through views. A path walk fills each plan's columns directly, without stacking the per-plan matrices again. Held initial predictions are shared across the walk. Drift uses one initial risk column per plan and horizon. The separable incidence temporary previously kept both roles at every visit alive through a single column.

## Array accounting

Let n denote units, T the largest reported horizon, H the number of horizons, S their sum, J causes and R plans. L_k counts levels at visit k, with one slot at a held identity or continuous or mixed visit. The new FitCounts.record_bytes is added to the calibrated draw in predict before applying the existing memory formula. The existing constants, fitted ranges, thresholds and margin are unchanged. The guard uses array dimensions available before learning. Equality of two fitted columns can reduce actual storage further.

| Array | Bytes charged before fitting |
|---|---:|
| Shared row index, outcomes and active masks | n (8 + 8 H J + T) |
| Discrete codes | 8 n per discrete decision |
| Bounded mechanism | 8 n L_k per visit |
| Raw mechanism | 8 n L_k where both a discrete mechanism and retention can enter. Otherwise a view |
| Order | With retention, up to 16 n L_k per plan at a discrete decision or 8 n at a one-slot visit. Without retention the node supplies both orders |
| Chances | 8 L_k per constant plan, 8 n L_k for a varying, potentially masked or induced assignment. Existing stochastic matrices and continuous ratios are views. At a one-slot visit the scalar code is 8 bytes, with another 8 for the held identity |
| Sequential predictions and residuals | 0 additional retained array bytes |
| Hazard bracket and prediction | 8 n J times the sum over horizons t of (t + sum of L_k through t), once per shared walk or once per plan on paths. Modified and independently trimmed walks count separately |
| Drift and separable | 8 n J R (S + H) for the brackets and a single prediction per target |

This counts NumPy buffers. Python objects, learner storage and scratch are reflected in the measured peaks. The record term is zero for unbounded outcomes and working-model terms. Dropping the original terms still puts the prediction below the measured peak on the two mutation witnesses. An additional test checks the exact byte increment, sharing, and the draw with that increment removed.

## Measurements

I warmed each guarded fixture, used its own tracemalloc harness at 2,000 units and measured the 3,000-unit eight-visit wide panel separately. Counts are bytes. The two mutation columns remove the term sets declared in the original tests. The two-cause test has no dropped-term control.

| Fit | Peak before | Peak after | Prediction before | Prediction after | New term before margin | Dropped before | Dropped after |
|---|---:|---:|---:|---:|---:|---:|---:|
| One node, two causes | 20,699,873 | 10,802,606 | 19,817,836 | 24,397,230 | 3,392,144 | 5,482,781 | 10,062,176 |
| End of study | 9,683,787 | 6,196,741 | 9,044,482 | 9,628,373 | 432,512 | 4,657,728 | 5,241,619 |
| Two-cause survival | 9,712,249 | 5,001,796 | 9,695,763 | 10,419,406 | 536,032 | n/a | n/a |

The pooled comparison divides the difference of the pooled and node-wise peaks by 8,448,000 bytes per stack. The unchanged mutation floors are 0.5 and 1.0. The unmodified fits must stay below those values.

| Fit | Mutation | Node before | Pooled before | Excess before | Node after | Pooled after | Excess after |
|---|---|---:|---:|---:|---:|---:|---:|
| iterated_mean | False | 22,773,625 | 23,565,921 | 0.093785 | 12,272,321 | 15,871,099 | 0.425992 |
| iterated_mean | True | 22,727,820 | 23,549,005 | 0.097205 | 12,224,007 | 23,164,010 | 1.294981 |
| hazard | False | 18,758,289 | 19,623,127 | 0.102372 | 11,292,781 | 18,319,628 | 0.831776 |
| hazard | True | 18,743,715 | 25,993,152 | 0.858125 | 11,285,692 | 25,994,332 | 1.741080 |

For retained size I traversed the resulting dataclasses, containers and NumPy base arrays, counting each backing allocation once and charging the fit's own arrays before any record. The columns include the whole reachable array payload and the subset attributable only to the records. The measurement excludes Python object overhead and opaque learner internals.

| Fit | All before | All after | Record before | Record after |
|---|---:|---:|---:|---:|
| One node, two causes | 19,794,816 | 6,978,960 | 16,016,000 | 3,200,144 |
| End of study | 8,327,176 | 5,479,688 | 3,248,000 | 400,512 |
| Two-cause survival | 8,896,720 | 4,208,800 | 5,096,000 | 408,080 |
| Wide iterated mean | 21,103,304 | 10,651,448 | 10,764,000 | 312,144 |
| Wide hazard | 17,245,408 | 7,465,552 | 12,012,000 | 2,232,144 |

## Reviewed level reads

- A mixed node reads the observed slot. The test supplies an unreadable mixed level entry and a different risk in the shifted slot.
- At a held decision the first prediction has a column per arm. Later predictions use that row's observed arm. The witness switches arms between rows.
- On a categorical path, each visit uses its own level count and conditions on the earlier observed prefix. The witness goes from two levels to three with different risks under each prefix.

Only the reviewed-function list in test_longitudinal_mixed_node_sites.py changed among existing tests. The new tests are in test_longitudinal_record_memory.py.

## Numerical comparison

Before editing I captured 1,721 estimate snapshots in the X334 module. I compared the record contents recursively, including all splits, data types, shapes and SHA-256 hashes of the logical bytes of every array. I compared added variances and available interval endpoints using float.hex. The snapshots include intermediate estimates constructed during the tests. Of these 1,085 have records and 1,670 supply intervals. No difference was found. The six additional snapshots of a drift fit at visits two and three also agreed on estimates, SEs, intervals, supplements and records.

A later attempt to add point estimates and SEs to the module baseline by running pytest against the archived source was refused because the imported package and the tests were from different trees. I did not override that check. The original pre-edit snapshots supply the comparison requested for the module. The standalone drift fit in that command was independent of pytest.

## Commands and results

P and R denote the supplied Python and Ruff executables. Every pytest run used -p no:cacheprovider, a separate scratch basetemp, one BLAS thread and at most eight workers. The full list in memoryall.txt was generated from test filenames containing longitudinal, ltmle, hazard, survival or memory under tests. I kept all scratch files, including the captured start tree, scripts and logs.

The 221-file command ran once. The follow-up targeted checks covered final sharing and memory accounting. I finalized the drift and separate-walk counts, detached the separable column and shared the broadcast identity after starting that broad run. The static tier started before the last held-identity change. Commands below omit the repeated cache and scratch flags. The final combined run used the same 8-worker settings as the broad run.

~~~text
P measure.py
hazard True 18743715 25993152 0.8581246448863636
P snapshot.py original
68 passed, 21 warnings in 12.93s
snapshots 1721
P snapshot.py stage1
68 passed, 21 warnings in 13.01s
snapshots 1721
P snapshot.py stage2
68 passed, 21 warnings in 13.11s
snapshots 1721
git archive --format=zip 575534839 src
Extracted for retained buffer measurements. No checkout changed.
P held.py <start source>
all 17245408 records 12012000
P -m pytest -q -n 6 --dist loadgroup tests/unit/test_longitudinal_memory_guard.py tests/unit/test_survival_memory.py --tb=short
261 passed in 50.23s
P -m pytest -q tests/unit/test_longitudinal_record_memory.py --tb=short
1 failed, 2 passed in 1.09s
4 passed, 1 warning in 1.31s
P -m pytest -q -n 6 --dist loadgroup @x334-six.txt --tb=short
6 passed in 14.79s
P -m pytest -q -n 8 --dist loadgroup @x334-failing.txt --tb=short
311 passed, 47 warnings in 129.23s (0:02:09)
P -m pytest -q -n 8 --dist loadgroup tests/unit/test_correlated_contrast_interval.py --tb=short
68 passed, 21 warnings in 17.85s
P -m pytest -q -n 8 --dist loadgroup @memoryall.txt --tb=short
138 failed, 7902 passed, 31 skipped, 2194 warnings, 14 errors in 1982.85s (0:33:02)
P classify.py allmem.log
152 141
E   Mismatched elements: 1 / 1 (100%)
P compare.py head575 <start source>
Pytest refused the mismatched source root. Standalone drift snapshots 6.
P compare.py latest src
68 passed, 21 warnings in 23.83s
snapshots 1727
CLEVERLY_TEST_TIER=static P -m pytest -q -n 8 --dist loadgroup tests/unit --tb=short
15 failed, 11818 passed, 1 skipped in 164.31s (0:02:44)
P measurefinal.py
hazard True 11285692 25994332 1.7410795454545454
P held.py src
all 7465552 records 2232144
P compare.py finished src
68 passed, 21 warnings in 23.16s
snapshots 1727
1721 module comparisons, 0 differences. 6 drift comparisons, 0 differences.
P -m pytest -q -n 8 --dist loadgroup @x334-six.txt @x334-failing.txt tests/unit/test_{correlated_contrast_interval,longitudinal_record_memory,longitudinal_memory_guard,longitudinal_memory_guard_drift,survival_memory}.py --tb=short
662 passed, 69 warnings in 196.12s (0:03:16)
R check .
All checks passed!
R format --check .
3959 files already formatted
P -m mypy --cache-dir <scratch cache>
Success: no issues found in 407 source files
git diff --check
No whitespace errors.
~~~

## Failures and unavailable checks

### Broad run

The supplied classifier initially matched 141 of the 152 failures and errors to missing artifacts. Reviewing each first error and the corresponding test separated them as follows.

- 134 FileNotFoundError cases and six explicit lean checkout errors.
- Nine further missing-data cases. Four hazard MSM tests read an absent pilot as an empty frame, so three missed the label column and one used the pre-pilot count of 4,000 against the declared 5,200. Two few-cluster studies had pilot sizing without the gate files. The remaining three lacked the option-stopping property replicates, continuous survival interval rows or replicate-weight pilot rows.
- Two failures identified by the supplied base run, listed below.
- One environmental refusal. test_survival_ctmle_planned_work.py::test_planned_work_of_the_widest_design_runs_no_search needed 5,001,878,866 bytes under the separate SurvivalCTMLE selection guard. Only 1,775,382,528 bytes were available. I did not retry or change the budget.

### Failures also present on the base

- test_hazard_walk_blocks.py::test_the_one_block_fits_are_the_golden_fits
- test_survival_ctmle_search_speed.py::test_every_trial_of_a_search_equals_the_position_it_stands_for[weights]

### Other checks

Thirteen CI scope assertions show that bash returned E_ACCESSDENIED. Two red-cell ledger tests need continuous_time_longitudinal/longitudinal-rows.csv.gz, which the lean checkout omits. No access or budget override was attempted.

Git warned that it could not access the user-level ignore file, Permission denied. I left the configuration alone. An exploratory standalone mixed dose fit was refused because of undeclared atoms in A. The level review uses direct numerical witnesses with an unreadable mixed level entry. The first path witness compared 0.9000000000000001 to a literal 0.9. It now computes the expected weighted quotient explicitly. No existing test tolerance changed.

## Files changed

- src/cleverly/inference/_hidden.py
- src/cleverly/longitudinal/_memory_guard.py
- src/cleverly/longitudinal/drift.py
- src/cleverly/longitudinal/estimator.py
- src/cleverly/longitudinal/hazard.py
- src/cleverly/longitudinal/separable.py
- tests/unit/test_longitudinal_mixed_node_sites.py
- tests/unit/test_longitudinal_record_memory.py
- rows/X334/build-report-memory.md

No study, external refit, commit or push was performed.
