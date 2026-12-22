# X218 follow-up for the ATMLE parallel selection memory estimate
Rev 2, 2026-12-22

## 0. Sources and evidence

Library base `dfc67c7f42a`. All line references below use that tree. The parent supplied the Linux CI failure from [run 51063236661, job 157666799935](https://github.com/esbraun/cleverly-tmle/actions/runs/51063236661/job/157666799935). At 60,000 rows the two-worker CV fit measured 886,095,872 bytes against 866,300,640 predicted, a shortfall of 19,795,232 bytes. The original probe already starts fresh workers. The separate fresh-worker base test fixed in the base commit cannot resolve this failure.

- `tests/unit/test_atmle_parallel.py:242–337,496–519` measures the larger of two phase bounds. The first charges parent growth through selection plus worker peaks including startup. The second charges whole-fit parent growth plus idle worker RSS at selection end. The aggregate failure does not identify the winning phase. Commit `4114296211c` documents why combining peaks from different phases overstates concurrent memory.
- `src/cleverly/estimators/atmle.py:2156–2188,3003–3024,3089–3221,3638–3750,4309–4364` defines the actual arrays and their lifetimes. The parent holds the task list and returned predictions beside separately stacked arrays when the selections start. The selection payload uses new arrays made with advanced indexing and stacking.
- `atmle.py:3834–3941,3976–3978,4015–4100` counts selection work, payloads, dispatched copies and process memory. It omits those retained parent arrays. `atmle_result.py:1066–1112` uses the same route estimate in the public cost plan.
- The testing strategy and method-benchmarking guide at “When a study reruns” govern verification. No open ATMLE owner surfaced in GitHub searches for ATMLE, test_atmle_parallel or Red main. No newer correction was visible in the checked origin/main history.

## 1. Scope

Account for the nuisance map arrays retained in the parent during either parallel selection route. Keep the 320 MiB process term, the 1.5 factor, the serial refusal and the later selected-width working-unit check intact. No new refusal. Nuisance learner training memory, arbitrary imported libraries, allocator retention and a general whole-fit bound remain outside the prediction.

## 2. Statistical scope

Only route affordability changes. No new estimator, interval, estimand, identification step, influence curve or remainder. The linear-remainder check is inapplicable. The existing integer-thread equivalence and unrestricted-thread near-tie qualification still apply.

## 3. Implementation

Use the real split, with n = split.n and V = split.n_folds. Each outer task holds train and held indices covering n rows together. For pooled V = 1, train is every row and held is also every row in a separate array, so count 2n indices once. CV requires V at least three (`atmle.py:3269–3294,3638–3652`). Every pair task also partitions n rows. All outer held sets total n rows. Each row belongs to V − 1 pair held sets even when folds are unequal.

| Form | Parent task indices in units of n | Map result rows in units of n | Separate stacked rows in units of n |
| --- | ---: | ---: | ---: |
| CV | V(V+1)/2 | V | 1 |
| Pooled V > 1 | V | 1 | 1 |
| Pooled V = 1 | 2 | 1 | 1 |

Each result row holds six float64 nuisance values plus four raw values including the two source columns. With an observed mask it also holds q, g_delta and raw g_delta, giving 13 instead of 10. The separate cross_fitted and raw outputs have the same column count. Count the underlying arrays once. The pairs and out_of_fold lists reference results already counted.

Implement a private helper returning n times the index count times the index item size plus n times the sum of map and stacked row counts times the column count times eight. Use the actual index dtypes of flatnonzero and every (int64 on CI). At V = 5 complete, the extra 75 eight-byte values per row cost 36,000,000 bytes. This gives 902,300,640 bytes on the failing fixture. The calculation follows array sizes. It does not prove which allocation set the Linux high-water mark.

Add a required retained-byte field to SelectionBudget separate from peak_bytes. Make missingness an explicit keyword on selection_budget. Pass checked.seen is not None in _fit_kept and prefix.checked.seen is not None in the planner. Carry it through check_selection_budget for the cheaper alternative at line 4166. Update all call sites including tests. Reserve explicit zero retained bytes for isolated synthetic selections or solves without a preceding map. Include the retained bytes once in _route_peak for selections and once outside the max for fold paths. The serial route still returns the selection's own peak. The existing budget comparison and time ranking consume the corrected parallel estimates.

## 4. Controls

1. Reproduce before fixing. On a small uneven split, wrap the real nuisance map in the parent. Sum train and held nbytes and the non-None Nuisances and Raw array nbytes from actual outputs. Count the outer results once more for the separate stacks. Compare this independent total with the extra parallel charge over a standalone solve. Cover CV and pooled, complete and missing, and pooled V = 1. Vary worker count to catch charging once per worker. A missing pair, omitted raw source column, or omitted second index vector must fail.
2. On a narrow CV problem with only two requested workers, reconstruct the old route cost from the actual payload dimensions, selection peak and process base. Add the independently measured parent bytes. At 1.5 times that sum two workers must fit. One byte below, the route must go serial. The old estimate accepts both. Check that the serial estimate remains unchanged and that the planner agrees with fitting for a parallel case.
3. Preserve the 400,000 training-row route ladder at lines 386–406. Its five equal CV selections imply 500,000 total rows. Include 300,000,000 retained bytes for complete outcomes. Four fold workers then cost 2,136,257,280 bytes before the factor and still fit 3 GiB. The same case with missing outcomes adds 372,000,000 instead and fits only three fold workers at 3 GiB. Keep the 16, 4, 3 and 1 GiB limits and existing assertions.
4. Preserve all Linux startup, growth, worker identity, phase and upper-bound assertions. Include phase totals in failure diagnostics if useful. Run the existing 3,000-row, 60,000-row and isolated fold-path RSS controls on Linux. A Windows skip supplies no RSS evidence. Recheck the fixed-thread bitwise controls, targeted parallel and streamed plan/guard tests, lint, type checks, docs impact and docs build. Use full-ci for the interpreter matrix.

## 5. Studies

No studies or calibration reruns, zero study CPU hours. The defect concerns resource prediction and does not invalidate a statistical verdict. No change to seeds, fitted arithmetic or study declarations. No recorded-before entry unless a specific study path is found whose numbers can move.

## 6. Plots and assessment

No output type, target, support key, plot input, refutation, validation or sensitivity operation changes. No sweep or matrix entry changes.

## 7. Documentation

In `docs/technical-reference/adaptive-tmle.md:213–226` distinguish retained map arrays from excluded learner fitting memory. Update SelectionBudget, selection_budget, _route_peak and the planner note in atmle_result.py. Document shared test edits and unchanged thresholds in the PR. No roadmap edit for this CI repair.

## 8. Order

On the X218 library branch `audit/x218`, demonstrate failure with independent controls, implement accounting and documentation, verify targeted checks and review the implementation. Open the X218 library PR when ready to merge and require green Linux jobs before merging.

## 9. Decisions

No open design choice. Prefer explicit accounting to raising a worker constant. If a phase remains above prediction, inspect the two phase totals and retained arrays before changing any further term.
