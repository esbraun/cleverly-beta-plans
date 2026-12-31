VERDICT: not clear — 0 blockers, 2 majors, 4 minors

# X352 registration reading

The 44 gated readings and every displayed table value reproduce. The strongest unsupported claim is **“No verdict changes” for missingness tilt**. The refit checked a different statistic. I found no evidence that a registered verdict actually failed there.

## Findings

1. **Major — the tilt refit does not establish the published verdict.** `docs/technical-reference/method-evidence/missingness-tilt.md:9` and `tests/canonical/recorded-before.md:161`. In plans, `rows/X352/evidence-review/build/registered.py:54–57` takes the root mean square of shown SEs divided by the estimate SD and tests a point ratio against 0.85–1.15, despite printing 0.8–1.2. It returns before testing bias. The declared rule in `tests/studies/evidence/performance.py:161–179,199–217,252–255` requires bias equivalence, coverage and the **99% bootstrap interval for mean SE divided by empirical SD** wholly inside 0.8–1.2. Only the SE calculation excludes the withheld bound. The three reported ratios 1.0245, 1.0163 and 1.0123 cannot establish that. Score the saved refit rows with `independent_performance_tests` and retain the three comparisons. Until then, say only that all three coverage floors still pass.

2. **Major — the registration test accepts a false committed verdict.** `tests/unit/test_policy_ratio_interval_design.py:165–179`. Flipping the first `passed` to False passed the test. Line 175 checks only the recomputation. Changing 4,000 experimental labels to 3,999, erasing subgroup coverage and deleting the entire coverage column also passed. The file under test chooses the numeric columns. Require the expected schema, compare nullable verdicts including the six blanks, and compare both label mappings as well as all expected numeric fields. Keep the independent all-pass assertion.

3. **Minor — the run time is unsupported.** `tests/canonical/policy_ratio_interval/run.json:9`. The 108 retained entries in `rows/X352/evidence-review/study/timing.txt:1–108` sum to 21,984.0052 CPU seconds, or 6.1067 hours. Summed wall times are 6.1215 hours. The timer order is explicit in `tests/studies/policy_ratio_interval.py:902–910`. Record 6.107 retained CPU-hours or document the additional time behind 8.1 separately. The restart account supplies no timing for discarded work.

4. **Minor — the sparse-event claim goes beyond the measured groups.** `docs/technical-reference/policy-ratio-interval.md:88–92,112–114`. “Covers more than 95%” is an empirical pattern in selected laws. The gate is 92%, and there is no defined few-event subgroup gate. Even the 95.2% overall total in `incremental_plain` includes 306/387 (79.1%) among experimental fits. That split is descriptive. Give a named example such as `hidden_side` (3,979/4,000) and put “among 3,168 shown bounds” on the `tilt_few` row itself. Only that row uses this exception.

5. **Minor — the refits do not show universal widening.** `docs/technical-reference/method-evidence/outcome-adaptive-per-arm-c-tmle-parametric-extensions.md:9`, `missing-outcome-attributable-effects-tmle.md:12` and `tests/canonical/recorded-before.md:141,157`. Containment preserves coverage on identical fits, but the weighted PAF went from 16,729 to 16,728 covers in 17,600 and the weighted missing-outcome band from 2,281 to 2,278 in 2,400 (`rows/X352/evidence-review/refits/ext-cells.csv:32`, `mar-cells.csv:15`). Other changes can move a refit too. Say that the interval change leaves the target estimates alone and that the recomputed verdicts agree. Avoid implying every refitted interval contains its predecessor.

6. **Minor — the archived record lacks a fidelity check.** `tests/canonical/policy_ratio_interval/run.json:3,11–13`, `tests/unit/test_policy_ratio_interval_design.py:167–179`. An altered estimate, swapped draw indices, an all-zero run commit and a page edit from 98.0% to 11.0% passed. With round-trip CSV parsing, 156,387 estimates and 131,996 truths differ from Parquet at floating-point precision. The maximum absolute difference across all fields was 3.56e-15 or less. No discrete score changed. Preserve round-trip floats when assembling the archive, pin the run identity and row digest independently, and check the rendered table against the recomputation.

## What held

- I reviewed `3d3b8861` alone against its parent and read `70762fcd` separately. The run commit `9b71f4c2e2977375accf521b364e2e604fada687` matches the brief. From there to registration there is no library or study-runner change. The intervening changes are the regression test and `5047b1ab`’s separate incremental-mediation rerun docstring.
- Section 5 originally listed 25 laws with five-fold rare mediation. I used the pre-run amendment in `rows/X352/independent-review.md:45–54`, `build-report.md:135` and `runner-brief.md:3–7`. Ten folds and the two appended plain laws agree with the declaration. The seed sequence uses 935201, cell position, then index, with separate sample and fold children. All 50 population truths agree on the recorded scales.
- The two sets of 54 shards contain exactly four disjoint 1,000-key ranges per law. All 108,000 samples and 200,000 read rows are present, sorted, unique and non-smoke. Both timing sources reconcile to the combined log. The two verdict CSVs are byte-identical. The 153 lost samples count as misses, including 97 natural, 37 separable, 16 empty-side and one each in rare static, rare incremental and plain incremental mediation.
- Independent exact two-sided 99% binomial limits, paired differences and mean within-fit length ratios reproduce **171 checks**. All 44 gated rows pass. Six tilted PAF rows are descriptive. The smallest coverage lower limit is 0.939908 (`large`), the largest tail lower limit 0.026382 (`part_first`, above). Both ceilings pass. Length ratios are 1.002974, 1.024488 and 1.433804 for `large`, `two_ways` and `hidden_side`. All 26 floor controls fall below 0.92 and all eight paired margins clear. Label counts, coverage by label, flags, unflagged coverage and the earlier-interval column agree.
- **`tilt_few` covered 3,083/3,168 shown bounds (97.32%)**. Its 832 withheld bounds are 20.8%. Counting them as misses gives 3,083/4,000 (77.075%). The distinct never-withhold control covers 3,615/4,000 with lower limit 0.891127.
- The five ledger hashes match. The stratified, missing-outcome, extension and static-mediation property tables agree on all verdict columns across 83, 32, 73 and 277 rows respectively. The counts of 2,400 stratified draws and 13,600 missing-outcome draws (4,000 plus four groups of 2,400) agree. Band rows store a maximum standardized statistic as their estimate (`tests/studies/evidence/simultaneous.py:3–15`), so large logged movements do not establish changed treatment effects. Tilt has 8,034, 8,032 and 8,016 covers in 8,400 each at gamma −1, 1 and 2, with one of 25,200 withheld at 2 and counted as a miss. The lower limits are 0.9504, 0.9501 and 0.9481.
- The registration test rejected a changed eligible count, coverage rounded from 0.97975 to 0.980, altered checks, swapped cell names, a changed coverage bit and a duplicate index. The ledger test rejected a changed manifest hash. The new test at `tests/unit/test_policy_ratio_interval.py:925–937` passed on the repair and failed at line 936 on the old function because the underlying record still read supported.

## Commands and limits

Scripts and outputs are in `rows/X352/evidence/registration-reading/`. I used the supplied interpreter, verified `cleverly` resolved to the checkout, and used one numerical thread. Pytest ran serially with separate temporary directories, `-p no:cacheprovider --tb=line`.

| Command | Last line or result |
| --- | --- |
| `git show 3d3b8861`, `git show 70762fcd -- tests/unit`, `git diff --stat 9b71f4c2 3d3b8861 -- src tests/studies tests/unit docs` | 10 files changed, 120 insertions, 7 deletions in the scoped diff |
| `python -W ignore audit.py` | passed 44 checks 171 |
| `python -W ignore refits.py` | all five hashes and four property verdict sets match |
| `git show 9b71f4c2^:src/cleverly/inference/results.py` saved as scratch input `tmp/old-results.py`, then `python mutations.py` | old line failed `assert record.label == "experimental"` |
| `python -m pytest -q tests/unit/test_policy_ratio_interval_design.py tests/unit/test_policy_ratio_interval.py` | 90 passed, 27 warnings |
| `python -m pytest -q tests/unit/test_method_evidence.py -k "policy_ratio_interval or policy-ratio-interval"` | 18,486 deselected, no matching registered cases |
| `CLEVERLY_TEST_TIER=static python -m pytest -q` | 15 failed, 12,326 passed, 1 skipped |
| `python tools/plans_check.py` in plans | 0 errors, 5 warnings about unavailable archive commits |

The static failures were the 13 known Bash startup failures in `test_ci_scope_sites.py` and two `test_red_cell_ledger.py` cases missing the sparse `continuous_time_longitudinal/longitudinal-rows.csv.gz` file. Neither is a finding. Installed-package checks in `test_package_metadata.py`, `test_plotting_diagnostics.py` and `test_refute_checkpoint.py` remain for CI.

No study fit or reserved draw was repeated. The retained rows cannot authenticate the running machines, discarded attempts or actual seed execution, or reconstruct every interval endpoint. The other studies’ replicate tables and spliced refits were unavailable, so I compared saved summaries and logs. The separate `mediation_incremental` rerun is outside this registration.
