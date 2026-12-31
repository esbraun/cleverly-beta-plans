# X392 registration close report

## Open question

**Do the 48 red positives reflect a defect?** Under `plan.md:332–339` all 48 require suspected-defect review. Only six SE-ratio intervals contain one, and the highest coverage upper bound is 0.915662. None qualifies for the calibration exception. A confirmed defect blocks registration pending repair and fresh declaration. The existing below-entry owner, `X54-estimand-floor`, stays in place.

## Findings

- **M1** · `tests/diagnostics/x392_withheld_intervals/run.py:93–168` counts failures and uses each pair’s shared fits. `test_few_cluster_point_estimands_record.py:484` tests unequal losses. The defect question remains open.
- **M2** · `run.py:156–181` finds identical points, SEs and statuses for 25,594 estimated-probability pairs across X392. Both endpoints match exactly on all 23,726 intervals shown by both.
- **M3** · `few-cluster-point-estimands.md:469` gives the effective-count and deciding-cluster caps. Ten equal masses give eight degrees of freedom before further caps, five with five-fold evaluation.
- **M4** · `few_cluster_point_estimands.py:2061` generates the entry and verdict sentences. `test_method_evidence.py:5568` checks the block exactly. `mutate.txt:2–4` shows .905→.906, passes→fails and stacked→fold-evaluated all rejected.
- **m2** · `few-cluster-point-estimands.md:475` requires the bootstrap 99% upper bound below 0.80. Across the study 155 failing controls have point ratios below 0.80 but upper bounds at least 0.80.
- **New minor** · `few_cluster_point_estimands.py:1945` compares the source copies and pins the verified replacement record. `mutate.txt:5–7` rejects a conflicting revision and a bad module hash in one or both copies.

## Checks on every red

- **Skew** · Shown-error skewness ranges from −0.101 to 1.107 in the committed moments and −0.117 to 1.853 in the fresh fits. The moments do not record all-draw skewness.
- **Solver** · Of 91 failed study fits touching reds, 54 report singular information, 36 separation and one a nonpositive Jacobian. Fresh failures agree by key and class. Solver histories are unavailable.
- **Clustering** · Paired mean IID-to-cluster SE ratios range from 0.449 to 1.050, below one in 29 of 48 cells. The supplied fits lack cluster contributions for an independent variance check.
- **Harness** · Recounting hits from endpoints and recorded truths reproduces all 128 diagnostic rows in each version. The red moments reconcile 328,769 hits, 46,311 withholdings and 172 missing estimates across 384,000 requests.
- **Centering and guards** · All 48 pass bias. Maximum absolute fresh standardized bias is 0.180. All 2,949 newly withheld intervals since the earlier record share one status, including 2,141 in reds. Individual safeguards cannot be distinguished.

## Counts and scope

`study-reading.md:29–36` separates **25,597 rows** per version from **25,594 estimates**. Three stacked fits on `unequal_share` return `DataError` in every version, draws 208 and 385 at six clusters and 340 at seven. No pair can recover the six coefficients. Counting them as misses gives fresh red coverage of 0.955052, 0.8590625 and 0.857604 over 19,200 requests, in record, before and after order. Known probabilities lose 84 intervals, regain 65 and lose 94 hits across X392.

Entries remain **9 in sample and 10 stacked**. No registered draw or fit was repeated. No result row, verdict, gate, threshold, seed or library code changed. The final digest already matched `run.log:37` and `recorded-before.md:64`, so neither needed rewriting.

## Commands and last lines

Scripts and outputs are in `rows/X392/evidence/registration-close/`, including `reds.csv`. The library checkout was lean. The full suite was not run.

- `python -m tests.diagnostics.x392_withheld_intervals.run read --output <diagnosis>` completed. `python diagnose.py <diagnosis>` — `wrote 48 red comparisons`.
- `python mutate.py` — `both module copies rejected ['the replacement source differs']`.
- `pytest -q --tb=short tests/unit/test_few_cluster_point_estimands_record.py tests/unit/test_method_evidence.py -k '(few-cluster-point-estimands or few_cluster_point_estimands_record or partial_rerun_tables) and not test_each_study_draws_from_the_seed_it_publishes'` — 73 passed, 25 skipped, 18,414 deselected. The excluded test draws a registered sample.
- `CLEVERLY_TEST_TIER=static pytest -q --tb=line tests/unit` — 15 failed, 12,311 passed, 1 skipped. Replaying those cases on the untouched checkout gave 15 failed, 13 Bash access denials and two missing longitudinal data files.
- `ruff check .` — All checks passed! `ruff format --check .` — 4116 files already formatted. `mypy` — Success: no issues found in 415 source files.
- `python offline.py <output>` — `No module named 'myst_nb'`. The offline docs build could not run.
- `python sources.py <replacement-source>` verified 25 module hashes and ten artifacts — `log and ledger match fa51040a27ac5caa59cf2170440942e89c4250328a4bd2c83d1be4bc4dcaf967`.
- `python tools/plans_check.py` — `plans-check: 0 error(s), 5 warning(s)`. Five archive commits were unavailable.
