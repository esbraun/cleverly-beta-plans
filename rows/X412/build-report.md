# X412 build report

## Repair after the review

**Open questions.** None. The screen stays at `8d5cf77d`. Its results, the separate coverage run and the technical page’s results table and interpretation remain with the row owner.

**Patch detail.** Applied `tests.patch` unchanged. Its loop treats score improvements up to `1e-12` as ties. The plan specifies exact ties. Only the test uses this tolerance. The patch also checks the original bootstrap count stays at 20, consistent with the plan’s unchanged-fit requirement.

1. `tests/unit/test_interval_check.py:267,504,528,537,554` Confirmed seven errors survived. The patch catches reversed misses, equal group weights, events always counted as rarer, upward-only scoring, larger tied sets, pooled declared chances and retained bootstrap.
2. `src/cleverly/validation/interval_check.py:704` CostWarning now points to the caller for both entry points. At `tests/unit/test_interval_check.py:313`, fixed depths 2 and 3 failed the method and function respectively.
3. `src/cleverly/validation/interval_check.py:503,541,544,567` Refusals now describe the kind of analysis in plain words. The old `ey_obs` refusal failed `tests/unit/test_interval_check.py:412`.
4. `src/cleverly/_summary/vocabulary.py:782` Verified the rendered omission starts with “Left out: lowest (no change in risk)”.
5. `tests/studies/interval_screen.py:176,206,220,244`, `rows/X412/runner-brief.md:39` Added `coverage` with independent seed `765348921`. It writes `law,fits,shown,covered` for all 22 B/C laws, 2,000 fits each except 200 for `dr`, without replacement. A repeats two laws and adds only the fixed grid.
6. `docs/user-guide/inference.md:155` Restored both reasons for a coverage study, an `experimental` label and a sample size or outcome unlike those studied.
7. `docs/user-guide/methods-learners.md:607` Recommended a coverage study for other outcomes or several visits.

**Screen proof.** Verified each tree’s import with the same Python 3.13.7 environment. At data seed 72481, fit seed 721 and check seed 71241, five draws per scenario gave byte-identical records and rates for `empty`, `ten`, `three`, `att`, `rr` and `dr`. Removing only the new coverage definitions, choice and branch gave identical syntax trees for the screen, including laws, seeds and criteria. The law, reference and reading modules matched byte for byte. No reserved key was drawn. [Hashes, timings and failing tests](evidence/build/repair.txt).

**Commands and last lines.** Pytest used `-q -n 2 --dist loadgroup` and fresh temporary directories.

| Command | Result |
| --- | --- |
| `mut.py` via a scratch adapter, sweep excluded | 17 passed per missed mutation before the patch. All 11 mutations detected afterward. |
| `interval_screen coverage` timed smoke, temporary seed 7248231 | 107 fits, projected 0.62 CPU-hours. Independent truth and synthetic count checks passed 22/22. |
| `pytest` on interval check, screen, documentation API, docs map and test tiers | 702 passed, 168 warnings in 96.19s |
| `pytest tests/unit/test_summary_contract.py -k interval` | 37 passed in 10.96s |
| `CLEVERLY_TEST_TIER=static pytest tests/unit` | 15 failed, 12326 passed, 1 skipped in 185.18s. All known, 13 Bash failures and two ledger tests missing the same study file. |
| `ruff check .`, `ruff format --check .`, scoped `git diff --check` | All checks passed! 4122 files already formatted. No whitespace errors. |
| `mypy --follow-imports=skip` | Success on both edited modules. Both trees gave the same one error at `_point_generated.py:1086` over ten files. |
| `python -m tests.prose --path` on both pages, `reader.py waivers.txt` | No findings on edited lines. Docs impact PASS. |
| `python -m sphinx -W --keep-going -b html` offline | Could not import extension myst_nb. |
| `python tools/plans_check.py` | plans-check: 0 error(s), 5 warning(s) about archived commits absent locally. |

**Limits.** Full mypy was stopped at about 932 MiB after the monitor tracked the launcher instead of its child. The offline docs build needs missing extensions. The full suite, including `test_method_evidence.py`, and installed-package checks in `test_package_metadata.py`, `test_plotting_diagnostics.py` and `test_refute_checkpoint.py` remain for CI. No commit or push.

## Original build before review

Built against `145084bbcbb9960febbd10caf3a717d89adf3e9f`. Reviewed steps 1 and 2 at `797dfede03` against plan rev 4, including plans main `0ba894b5`. The implementation already kept zero-based positions out of the display and used 95% group limits and simulation ranges at every fit level. No library source needed another edit. The new work changes the tests, screen, docs and handoff. No commit or push.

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

`tests/unit/test_assessment_cache_sites.py:47` accounts for the child seeds. `tests/unit/summary_fixtures/interval.py:19` checks printed numbers and `tests/unit/test_summary_contract.py:262` allows the two wide tables. `tests/docs_map.py:671` routes the method to five pages and names both test modules. `tests/tiers.py:60` puts the screen reading in static. Library behavior remains in every. The longest changed case took 16.43 seconds against the 1,500-second cap in `tests/ci-budget.json`. No increase was needed.

| Documentation under `docs/` | Change |
| --- | --- |
| `user-guide/inference.md:127,153` | Read the fitted and changed risks, both denominators and the limits of a low or high row. Use a custom simulation for other designs. |
| `user-guide/assessment.md:11`, `refutation.md:12`, `methods-learners.md:606`, `run-time-and-memory.md:11` | Point to the explicit call, distinguish a declared outcome and budget up to 2,000 refits. |
| `technical-reference/validation-methods.md:6315`, `scope-and-refusals.md:1361` | Population, group rule, moves, blind spots, evidence design and refusal conditions. |
| `api/results-assessment.md:7,16`, `api/sensitivity-validation.md:20,121`, `api/object-index.rst:31,340` | Publish the three records and three functions in both API listings. |
| `references.md:1996`, `roadmap.md:1719` | Petersen et al. section 4.1 and X82 part N. |

## Tests and mutations

All 270 library cases and five screen reading tests succeeded. All 38 deliberate changes failed their checks. Each ran in memory with restoration in a `finally` block. Lines below refer to `tests/unit/test_interval_check.py`.

| Plan test and line | Witness and deliberate change |
| --- | --- |
| 1 at 47, 161 | Two- and three-arm enumeration. Equal ATT weights, swapped arms and omitting the move from truth each failed. |
| 2 at 109 | Forced covariate cells and arm-specific outcome shares caught clipping before drawing. |
| 3 at 128 | A fair design and row-specific chances caught losing or reversing the declaration. |
| 4 at 141 | Repeated tree predictions caught skipping cell averages. |
| 5 at 161, 253 | Limits, zero chances, unchanged outsiders, missing sides, undefined ratios and ATT/ATC mass caught plain averaging and accepting zero mass. |
| 6 at 187 | Ties, empty and cancelling cells caught dropping the divisor, doubling thresholds and moving only one arm. |
| 7 at 242 | Independent binomial sums caught reusing fitted truth. The three rows covered 94, 85 and 84 of 96. Exact rates were 0.934416, 0.915675 and 0.849877. Differences were +1.77, -1.07 and +0.69 simulation errors. |
| 8 at 266, 312 | Stub counts, both denominators, zero, all, none, 90% fit and fatal TypeError. Real draws with zero, one and two recipients failed, withheld and showed an interval respectively. Reclassifying failures in either test and narrowing limits failed. |
| 9 at 331 | Compared estimates, standard errors, intervals, status, support, random state and saved bytes, plus seeded results with one and two jobs and after loading. Changing the stored seed failed. |
| 10 at 361, 413 | Refusals before refitting, all 253 sweep kinds and saved-result round trips. Ignoring equal weights and skipping configuration preflight failed. |
| 11 at 459 and summary fixtures | Adding a verdict, misprinting truth and hiding the all-draw column failed. |
| 12 at 430 | Fold evaluation and three repeats use first-split predictions. Each refit keeps five folds, the repeat count and evaluation. Two draws redraw membership. Reading the last split, changing any setting or reusing one refit seed failed. |

Test 8 also caught a finite range with none shown. A clock stub triggered the 15-minute warning naming `n_jobs=` and `n_draws=`.

In `tests/unit/test_interval_screen.py:8,19,27,32,44`, synthetic counts catch inclusive 90% comparisons, shifted extension or acceptance boundaries, a wrong shown denominator, testing an empty denominator, loose truth tolerance, a doubled test size and reordered scenarios. The grid test straddles 0.0005 with 2,110 and 2,111 hits out of 4,000 at probability one half.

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

## Screen design and error rates

`tests/studies/interval_laws.py:12,40,79` fixes the laws and estimators. `interval_screen.py:15,25` separates root 41263017 from smoke root 41263018. Part, law index, slot and replacement number identify each stream. Children separate data, initial fit, command and reference. The fixed grid reproduces the challenge fixture. Smoke uses its own data stream even there.

**A.** Grid, declared empty-group law and ten-fold ATE. `interval_reference.py:14,36,69,88` takes the fit alone, verifies equal predictions within cells, scores all thresholds by direct subsets, moves risks and computes finite means or differences. It draws and refits independently on the latter two laws. Grid uses binomial sums over recipient and success counts with negligible omitted tails.

`interval_reading.py:11,31,45` compares positions, ordered scenarios and truths within 1e-10. At 4,000 draws per row, two-sided Fisher tests at 0.0005 compare failures, withheld, shown and covered among all draws, then coverage among shown when both denominators are positive. Grid requires 0 failed, 0 withheld and 4,000 shown, with a two-sided exact binomial coverage test. Controls must detect unchanged truth, selecting everyone and losing half the shown intervals. Stop and explain any discrepancy before B or C.

At most 65 tests give a family error bound of 0.0325 apart from negligible grid tails. The plan's power against 92% or 98% in place of 95% is about 0.97 and over 0.99 at 4,000 shown per side, 0.63 and 0.96 at 2,000.

**B and C.** `interval_reading.py:61,66` uses 400 draws per row. Replace and count original fits without intervals. An omitted row contributes nothing. Zero shown never counts as low coverage.

- B requires a row below 90% among shown in at least 48 of 60 data sets per law. At 42 through 47 add 60 and require 96 of 120. The seven laws cover the 8% empty group, both 4% risks, 2.1%, 0.4%, 1% and cancelling errors. Report separately both outside-group laws, the weaker 5% law and opposite groups.
- C allows at most six alarms in 60 per ordinary law. An alarm is a low row or fewer than 90% shown in any row. Check a mean at 200, a mean, ATE, ATT and risk ratio at 1,000, ten-fold ATE and the three-arm difference. Report DR-TMLE, both poor-overlap targets and the sound sparse law separately.
- Exact binomial sums give B acceptance probabilities 0.00000159, 0.266, 0.687 and 0.99983 at detection rates 50%, 75%, 80% and 90%. C gives 0.998, 0.970, 0.606 and 0.031 at alarm rates 3%, 5%, 10% and 20%. All seven independent C laws meet the limit with probability 0.985 at 3% each and 0.810 at 5% each.
- A fault in A requires repair and fresh A seeds. A criterion miss in B or C allows one group-rule repair and a full fresh screen. A second miss ends the row. Criteria stay fixed.

**Time and delivery.** All 25 smoke cases completed at two draws per scenario. Scaling CPU time to five rows except grid gives 20.93 CPU-hours initially and up to 5.22 more for B extensions. This repeats setup costs and is a rough projection. `rows/X412/runner-brief.md` reserves 45 plus up to 14 CPU-hours, with four cores, 14 GB and an eight-hour limit per shard. Run A first, then B tiny and one and C small and ten, then the rest. `interval_screen.py:104,115,146,175` handles checkpoints, readings and the eventual one-line-per-data-set-and-scenario CSV.

## Commands and last lines

Evidence is in `rows/X412/evidence/build/`. Each tree used its own source and root first on the import path, verified the library location, disabled bytecode and used one numerical thread. Pytest ran serially with fresh temporary directories after `--collect-only -q`. The earlier related list covered study construction, protocol, serialization, frames, summaries, mediation, longitudinal fits and dose response.

| Command | BASE | Build |
| --- | --- | --- |
| `python checks.py related --durations=3` from steps 1 and 2 | 4,590 passed, 211 warnings in 348.27s | 4,614 passed, 211 warnings in 421.44s |
| `python rev4_checks.py changed TEMP` | 396 API cases passed, 96 warnings in 47.14s | 671 passed, 257 warnings in 170.72s |
| `python rev4_checks.py static TEMP` | 15 failed, 12,303 passed, 1 skipped in 333.01s | 15 failed, 12,326 passed, 1 skipped in 340.43s |
| `ruff check .` | All checks passed! | All checks passed! |
| `ruff format --check .` | 4,113 files already formatted | 4,122 files already formatted |
| `mypy --follow-imports=skip` | 34 errors in 10 files, 19 checked | 34 errors in 10 files, 21 checked |

Static collected 40 modules on BASE and 41 on the build. The same 13 Bash failures in `test_ci_scope_sites.py` and two absent-row failures in `test_red_cell_ledger.py` occurred on both. The earlier docs-map failure is gone. The mypy comparison covered changed library files plus `_refusal.py`, `_summary/__init__.py`, `validation/_point_generated.py`, `validation/_seeds.py` and `utils/{parallel,frames,random}.py`. Diagnostic multisets matched after removing line numbers.

| Command | Last line or result |
| --- | --- |
| `pytest -q` on counts and first split | 3 passed, 267 deselected, 3 warnings in 5.87s |
| `python mutations.py` | 23 detected in 15.35 s |
| `python rev4_mutations.py` | All mutations detected and restored |
| `python examples.py` from steps 1 and 2 | 0.00 seconds |
| `python -W ignore -m tests.studies.interval_screen smoke` | C sound 5 0.297 0.3 |
| `python budget.py` | C 0.2 0.030837283839009237 2.6517515266557045e-11 |
| `python reader.py` | Prose reviewed on all 12 sources. Remaining flagged passages predate the edits. |
| `python reader.py waivers.txt` | PASS with 21 draft waivers for unchanged behavior, CI rules and result storage. Git diffs restricted to the affected paths. |
| `pytest -q` on documentation links, prose, examples and docs map after editing | 8,751 passed in 44.42s |
| `python -m sphinx -W --keep-going -b html` with external inventories disabled | Could not import extension myst_nb |
| `git diff --check` on affected paths | No output |
| `python tools/plans_check.py` in plans | plans-check: 0 error(s), 5 warning(s) |

The five warnings concern archived commits absent from local history.
