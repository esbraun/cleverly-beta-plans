# X412 build report

## Open questions and checks still outstanding

No question about the owner's rule arose.

**One new static failure remains.** `tests/unit/test_docs_map.py:115` checks the map against `git ls-files`. Git was read-only, so the index lacks `src/cleverly/_interval.py` and `src/cleverly/validation/interval_check.py`. I kept both exact entries and the test intact. With those two files added to the reader's input in memory, it found zero dead globs and zero unmapped paths. The other 15 failures match BASE by test name.

**Full mypy remains unchecked.** I stopped the build run after 70.88 seconds when its working set exceeded the requested memory target, reaching about 975 MB. I used the smaller comparison below on both trees. It found no additional diagnostics. It cannot establish that the full type check is clean.

## What changed

Built items 1, 2, 5 and 6 of rev 3 at `b31af92c` against `145084bbcbb9960febbd10caf3a717d89adf3e9f`. No screen code, screen draws, docs, X419 changes, commits or pushes.

Library paths below start at `src/cleverly/`.

| File and line | Change |
| --- | --- |
| `study.py:480,6566,9722` | Added the method to the result protocol and shared one parameter-key builder between study and direct fits. |
| `validation/interval_check.py:30,50,81,90` | Resolve the target, average first-split predictions within covariate cells, compute truth with population weights and draw independent samples. Keep declared chances with the source rows and use estimated chances before truncation. |
| `validation/interval_check.py:103,147,191` | Keep unprinted source positions, score every tied prefix, move compared arms in opposite directions and explain omitted scenarios. |
| `validation/interval_check.py:222,302,459,478,587,609` | Added the records, frame, text and HTML output, call formatter, refusal helper and simulation. Each scenario shares the draw and refit seeds. A private estimator disables bootstrap and bands. Only recordable failures are counted. |
| `_interval.py:11` | One method for all ten saved result classes. |
| `estimators/base.py:718`, `estimators/atmle_result.py:278`, `estimators/dose_response.py:475`, `estimators/mediation.py:424`, `effect_curves.py:1043` | Inherit the method on point, adaptive, dose, mediation and curve results. |
| `longitudinal/estimator.py:2527`, `longitudinal/structural.py:4741`, `longitudinal/blip.py:2536`, `survival/result.py:1674`, `survival/longitudinal_result.py:402` | Other saved results can explain why the check is unavailable. |
| `_summary/vocabulary.py:466,771,6360` | Added labels and notes for assumptions, simulation uncertainty and omissions. |

The helper also runs the existing configuration preflight. The sweep found a fit modified after construction to use treatment-stratified folds. Without that preflight the refusal came during the first refit. An omitted seed follows the existing assessment convention of using the fit's seed when available.

`tests/docs_map.py:677` maps both modules. `tests/unit/test_assessment_cache_sites.py:47` accounts for the two child seed sites. `tests/unit/summary_fixtures/interval.py:19` checks printed numbers, including a row with nothing shown. `tests/unit/test_summary_contract.py:262` records the two tables whose columns require extra width. The new test module gets `every` by the existing rule in `tests/tiers.py`. It imports no study directly. The slowest new case took 12.53 seconds against the 1,500-second unit cap. Neither tier nor budget file needed an edit.

## Tests and mutations

All 270 cases in `tests/unit/test_interval_check.py` passed. Each mutation ran in memory with the original module restored in a `finally` block. All 23 triggered failures. The evidence records the exception and test line for each.

| Plan test and line | Witness and deliberate change |
| --- | --- |
| 1 at 47, 161 | Two- and three-arm enumeration. Equal ATT weights, swapped arms and omitting the move from truth each failed. |
| 2 at 109 | Forced covariate cells and arm-specific outcome shares caught clipping before drawing. |
| 3 at 128 | A fair design and row-specific chances caught losing or reversing the declaration. |
| 4 at 141 | Repeated tree predictions caught skipping cell averages. |
| 5 at 161, 253 | Limits, zero chances, unchanged outsiders, missing sides, undefined ratios and ATT/ATC mass caught plain averaging and accepting zero mass. |
| 6 at 187 | Ties, empty and cancelling cells caught dropping the divisor, doubling thresholds and moving only one arm. |
| 7 at 242 | Independent binomial sums caught reusing fitted truth. The three rows covered 94, 85 and 84 of 96. Exact rates were 0.934416, 0.915675 and 0.849877. Differences were +1.77, -1.07 and +0.69 simulation errors. |
| 8 at 266, 310 | Stub counts, both denominators, zero, all, none, 90% fit and fatal TypeError. Real draws with zero, one and two recipients failed, withheld and showed an interval respectively. Reclassifying failures in either test and narrowing limits failed. |
| 9 at 329 | Compared estimates, standard errors, intervals, status, support, random state and saved bytes, plus seeded results with one and two jobs and after loading. Changing the stored seed failed. |
| 10 at 359, 411 | Refusals before refitting, all 253 sweep kinds and saved-result round trips. Ignoring equal weights and skipping configuration preflight failed. |
| 11 at 440 and summary fixtures | Adding a verdict, misprinting truth and hiding the all-draw column failed. |
| Extra at 428 | Fold evaluation and repeated splits ran. Reading the last split failed. |

A clock stub also triggered the 15-minute warning naming `n_jobs=` and `n_draws=`.

## User calls

These are short examples with 360 rows, 20 draws per scenario and seed 90217. They illustrate the output. The default is 400 draws. The tables below omit repeated rules and show the common notes once. The complete output is in `rows/X412/evidence/build/examples.txt`.

### In-sample ATE, 2.32 seconds

Your interval: 0.174 (0.063 to 0.282) Draws per row: 20

```text
Treatment     People   Expected   Received     Events
A = 1            149      42.95         35         11
A = 0             53      19.70         22         10
Risk scenario    Risk, A = 1   Risk, A = 0   True value   Interval covers (range)      Shown     Failed   Withheld
lowest                  0.17          0.68        0.021      95.0% (75.1 to 99.9)         20          0          0
halfway lower           0.29          0.50        0.098      95.0% (75.1 to 99.9)         20          0          0
as fitted               0.41          0.32        0.176      95.0% (75.1 to 99.9)         20          0          0
halfway higher          0.45          0.28        0.197      85.0% (62.1 to 96.8)         20          0          0
highest                 0.49          0.24        0.218      90.0% (68.3 to 98.8)         20          0          0
```

### Five-fold arm mean, 4.38 seconds

Your interval: 0.436 (0.360 to 0.514) Draws per row: 20

```text
Treatment     People   Expected   Received     Events
A = 1            165      49.20         42         13
Risk scenario    Risk, A = 1   True value   Interval covers (range)      Shown     Failed   Withheld
lowest                  0.17        0.336      90.0% (68.3 to 98.8)         20          0          0
halfway lower           0.29        0.391      90.0% (68.3 to 98.8)         20          0          0
as fitted               0.41        0.446      90.0% (68.3 to 98.8)         20          0          0
halfway higher          0.44        0.458    100.0% (83.2 to 100.0)         20          0          0
highest                 0.47        0.470      95.0% (75.1 to 99.9)         20          0          0
```

### Randomized risk ratio, 1.22 seconds

Your interval: 1.479 (1.149 to 1.905) Draws per row: 20

```text
Treatment     People   Expected   Received     Events
A = 1            360     180.00        169         86
A = 0            360     180.00        191         66
Risk scenario    Risk, A = 1   Risk, A = 0   True value   Interval covers (range)      Shown     Failed   Withheld
lowest                  0.43          0.42        1.032      90.0% (68.3 to 98.8)         20          0          0
halfway lower           0.47          0.38        1.224    100.0% (83.2 to 100.0)         20          0          0
as fitted               0.51          0.35        1.454      95.0% (75.1 to 99.9)         20          0          0
halfway higher          0.55          0.31        1.744      95.0% (75.1 to 99.9)         20          0          0
highest                 0.59          0.28        2.107      95.0% (75.1 to 99.9)         20          0          0
```

The check moves the risk of the people least likely to get each treatment toward limits computed from those who did.

The interval is meant to cover 95% for the first and third fits and 90% for the second. Each row says how often the interval would hold the truth if these people had the average risk shown. The range gives the 95% limits for simulation error among intervals shown. A low row does not say that your interval is wrong, and high rows do not say that it is right.

The check assumes that your models describe everyone else, that rows are independent and that no confounder is missing. If your outcome model leaves out a difference between these people and the others, the check can miss it.

### Refused calls

Each took 0.00 seconds at the displayed precision and returned `implementation_gap`, X82.

| Fit | Printed condition |
| --- | --- |
| Cost | The check moves the risk of a few people to a limit computed from their data. For a cost or a score there is no such limit. |
| Clusters | The check draws independent rows. Rows in a cluster depend on each other, and the fit has no model of that dependence. |
| Equal weights | The check has no model of how the weights or the sample arise. |

All three end with "X82 in docs/roadmap.md tracks this. Write a simulation of data like yours and run CoverageStudy (user guide, Inference, 'Run a coverage study of your own setup')."

## Commands and last lines

The scripts and their small text outputs are in `rows/X412/evidence/build/`. I verified the imported library for each tree, used one numerical thread and ran pytest serially with a fresh temporary directory per invocation. The first BASE static run had a malformed temporary path. I corrected it and repeated the run. The table uses the corrected run.

`python checks.py GROUP --collect-only` preceded each list. The script calls `pytest -q --disable-warnings --tb=line` on explicit files. The static runs set `CLEVERLY_TEST_TIER=static`. The related list covers study construction and protocol, serialization, result frames, summary contract and coverage, mediation, longitudinal summaries, continuous longitudinal fits and dose response.

| Command | BASE | Build |
| --- | --- | --- |
| `python checks.py feature --durations=5` | New module | 270 passed, 161 warnings in 115.86s |
| `python checks.py related --durations=3` | 4,590 passed, 211 warnings in 348.27s | 4,614 passed, 211 warnings in 421.44s |
| `python checks.py static --durations=3` | 15 failed, 12,303 passed, 1 skipped in 249.92s | 16 failed, 12,310 passed, 1 skipped in 331.41s |
| `ruff check` | All checks passed! 5.37s | All checks passed! 0.29s |
| `ruff format --check` | 1,917 files already formatted, 2.96s | 1,921 files already formatted, 0.25s |
| `mypy --follow-imports=skip` | Found 34 errors in 10 files (checked 19 source files), 7.98s | Found 34 errors in 10 files (checked 21 source files), 16.46s |

Ruff used `src scripts tests/unit tests/docs_map.py tests/tiers.py`. The smaller mypy runs covered the changed source files present in each tree plus `_refusal.py`, `_summary/__init__.py`, `validation/_point_generated.py`, `validation/_seeds.py` and `utils/{parallel,frames,random}.py`. The diagnostic multisets matched after removing line numbers.

The shared static failures were 13 Bash cases in `test_ci_scope_sites.py` and two missing-row cases in `test_red_cell_ledger.py`. The lean checkout prevents checking absent study rows. I left the full suite and `test_method_evidence.py` to CI.

| Other command | Last line |
| --- | --- |
| `python mutations.py` | 23 detected in 14.25 s |
| `python details.py` | This interval check may take 15 minutes. Consider increasing n_jobs= or reducing n_draws=. |
| `python examples.py` | 0.00 seconds |
| `python map_check.py` | Tier every |
| `git diff --check -- src tests/docs_map.py tests/unit` | No output |
| `python tools/plans_check.py` in plans | plans-check: 0 error(s), 5 warning(s) |

The five warnings concern archived commits missing from the local history. No conclusion about the deferred screen follows from these checks.
