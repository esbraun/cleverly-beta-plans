# X404 build report

## Open questions

None on the interval rule or support. No study or runner brief is needed. Full HTML verification remains open because the locked dev environment lacks `myst_nb`.

## Scope and decisions

- Library c56e63164e723073ad8be8183e68a062a6886504, plans 69a500d3fc0cf7d4c858c25f09609418999af57a. Only PR 1401 touched the same logic after ab7b9df6. The pooled refusal and single addition at moved endpoints remain in place. No unexplained anchor or count change.
- Followed independent review 2. A temporary unit contrast supplies one default variance at construction. A copy uses its current variance divided by spacing squared when the stored number disagrees beyond relative 1e-12. The correlation cutoff is unchanged. No second endpoint or stored second estimate.
- Passed the signed coefficient privately so even nearly identical arms have an unambiguous order. Applied subtraction directly to the stacked curves and kept the analytic physical gradient. Left the optional stored bootstrap matrix sum intact. Both stored and derived draws passed the unit comparisons.
- No existing assertion or support rule changed. No new module, tier, CI allowance or documentation mapping was needed. The two existing test modules keep their tiers and the 1,500-second group budget.

## Changes

| File and line | Change |
| --- | --- |
| src/cleverly/inference/results.py:1306,1601,2884,2901,2963 | Exact finite opposite coefficients with zero constant, subtraction before scaling, sign order and one unit variance |
| src/cleverly/inference/influence.py:2897,3036,3058,3265,3292 | Private fields, scaled bounds, hidden variance and method choice |
| src/cleverly/inference/influence.py:3405,3478,3529,5140 | Correlation, limits, inversion widths and component checks in the correct units |
| src/cleverly/inference/influence.py:2539,2745,3280,5089,5271 and src/cleverly/longitudinal/estimator.py:3466,3759 | Component identities, endpoints and both signs |
| docs/technical-reference/longitudinal-tmle.md:3137,3205 and docs/technical-reference/inference.md:145 | One spacing, unit conversion and component readers |
| docs/user-guide/survival.md:224 and docs/development/releases.md:9 | Percentage points and next release |

## Regression witnesses

Tests in tests/unit/test_restricted_mean_estimand.py and tests/unit/test_interval_reference.py. The first ten cases failed on unchanged source. All twelve passed after implementation. Numeric comparisons use relative 2e-11 and absolute 2e-13. Rules, statuses and labels are compared exactly on the fitted pairs.

| Test and line | Result |
| --- | --- |
| exact_randomized_halves 1581 | Risk difference .25, correct signed curve and limits through 1e-17 to 1e17. Removing division by spacing squared broke both limits and the scaled-null p-value |
| at_correlation_cutoff 1593 | .29, .30 and .31 kept the unit decision including spacing 5 |
| copy_reads_the_new_variance 1602 | Half variance switched to skew t. Multiplying by 1.2 kept MOVER and changed its limits |
| stored_computed_and_replayed 1613 | One and three draws, stored, on demand, reverse signs, disk round trip and both replay bounds passed |
| equal_first_decisions_cancel_exactly 1646 | Exactly zero curve and SE |
| cause_specific_loss_and_two_unequal_spacings 1661 | Both causes, gaps 1 and 3 and their sevenfold conversion passed |
| moved_endpoint 451 | 90% limits passed with and without replacement arms |
| shared_rows_add_hidden_variance_once 474 | Addition .00065838 in risk units once. Removing the factor of 49 gave .00001344 and failed |

Both source mutations were restored and compared to the clean build before retesting. See evidence/build/mutate.sh and mutations.txt.

## Comparisons

- Independent imports resolved to each worktree's source. Compared 72 records from unit and uneven grids, levels, multi-term sums, zero and near-opposite weights, callbacks, log ratio, exact time, dose curves, MSM and Gaussian costs. Numeric bytes for point, variance, SE, limits, additions, curve and null p-value, plus rule, status, support and three warnings matched. Both outputs hashed to `f6ae21f2cfed5cd8c21f7f70c492f803f2ab801af7dcd8b30bc5f00fc26958f6`.
- The percentage callback gave [−16.79, 13.00]. Multiplying the risk difference limits by 100 gave [−18.44, 12.58].
- Fourteen option runs passed including 60 missing outcomes under censoring, zero weights, 20 clusters, one and five folds, three repeats, stratified BRR, full refits, percentile and BCa draws, saved results, hazard retargeting, fitted bounds and (.3,.7). Bootstrap fixtures use four draws to check arithmetic only.
- Bootstrap with repeats, bootstrap with replicate weights and hazard replay with later covariates refused identically on BASE in both units. Baseline-only hazard replay passed.
- Registered movement is zero. Read 253 registrations and 430,648 rows. Three point-survival and five full-refit properties use restriction 5. The other hits are exact-time functionals. No registered draws, study, calibration or recorded-before change.

## Commands and limits

The scripts and compact outputs are in `evidence/build/`. The comparison used the same locked environment with the corresponding source and test roots for each tree. The checks ran without distributed pytest workers.

| Command | Last line or result |
| --- | --- |
| `git clone --filter=blob:none --no-checkout` for both repositories, sparse checkout and detached worktree | Both library heads c56e63164, plans 69a500d3f |
| `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` | + wcwidth==0.9.4 |
| `python studies.py` | grid candidates at 5, moved 0 |
| `python -m pytest -q --tb=short` on both extended modules with `-k test_spacing` | 10 failed on unchanged source, 12 passed with the final fixtures |
| `bash mutate.sh` | Restored both mutations |
| `python unchanged.py` on both trees and `cmp` | Identical, exit 0 |
| `python options.py` and `python refusals.py` | retarget-bootstrap OK, refusal outputs identical |
| `python -m tests.docs_impact --base HEAD --worktree --body-file body.md` | PASS with four explicit waivers for unchanged usage and input pages |
| `bash docs.sh` and `python validate.py` | Prose reviewed, five public docstrings clean |
| `python offline_docs.py` | Missing myst_nb. No extra install or external inventory requests |
| `ruff check --exclude tests/canonical .` | All checks passed! |
| `ruff format --check --exclude tests/canonical .` | 3470 files already formatted |
| `mypy` | Success, no issues found in 418 source files |
| `CLEVERLY_TEST_TIER=static python -m pytest -q --tb=short tests/unit` | 2 failed, 12410 passed, 1 skipped in 429.83s |
| BASE `python -m pytest -q --tb=short` on those two nodes | 2 failed in 54.60s, same missing continuous_time_longitudinal/longitudinal-rows.csv.gz |
| `bash checks.sh`, core | 325 passed, 42 warnings in 287.18s |
| Memory guards | 359 passed, 1 skipped, 1 deselected in 329.78s. The joint module needs PyTorch |
| Related routes | 802 passed, 140 warnings in 240.17s |
| `python cutoff.py` | 282 comparisons passed, 47 spacings at each of three correlations in both input orders |
| `git diff --check` on the changed directories | Clean |

The static and BASE ledger summaries are from the original run on this identical patch. The targeted tests, mutations, Ruff and mypy were rerun after restoration. The static tier includes the reviewed call-site lists. The broad search found 481 other modules. The 150-file cutoff narrowed the run to 25 selected modules and the derived RMST bootstrap test, plus static. The real two-worker executor case was excluded to respect the process limit. `selection.txt` and `remaining.txt` name the candidates and exclusions, including the rest of the bootstrap file. The registered bootstrap and policy-variance draws were excluded. The full suite, omitted study data and other Python versions were not checked. The library was never installed. All changes remain local.
