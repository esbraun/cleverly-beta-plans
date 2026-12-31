# X393 build report

## Open questions

None. **All 30 new tests passed. All 74 comparison records matched BASE bit for bit after removing only the new warning.** All 17 failures in the completed static and targeted runs reproduced on BASE. The full documentation build remains unverified.

BASE was `828d34e378617422fb54aac05e9e1abad44c9dc0` in both worktrees. The change is uncommitted. Nothing was pushed.

## Implementation and departures

One parent `DataWarning` counts matching returned refits and identifies the first in task order. It follows the existing failure warning. Each worker returns its original triple plus a private string or `None`. Only the triples reach the variance routines. X369’s `plans`, held policies and split checks remain intact. No statistical rule, threshold, seed, label, saved field or existing test changed.

- As requested in review, the message gives the count, first witness, risk of small standard errors and comparison without `node_bounds`. Hazard details include the regimens and horizons in `h.targets` and **all** applicable bounds in stored order. I used no cutoff for “few”, so a long walk can produce a longer message. The list does not attribute failure to a particular arm, node or cause.
- I used the plan’s explicit regression learners to reproduce its fixtures. The first of five policy folds uses arm zero and the others arm one. The two-visit hazard, shared one-step and backward checks use copied records. The comparison also ran a real capped one-step fit.
- I located the stale documentation by text after X369. The measured table and selection caveat remain. The docs explain harmless cap alerts, missed clipping despite convergence, and why silence cannot establish a correct standard error.
- The current registry adds `canonical_thin_node_supplement.py` relative to the plan. It accounts for the additional study, one summary row and 86 property rows.
- I applied the requested file and time limits, used serial pytest and compared only failures on BASE. I scoped the docs checker’s Git diffs to the changed areas and used the installed Sphinx directly with remote inventories disabled. The normal nox session installs dependencies, which was unavailable offline.

## Files changed

The library changes are in `tmle`.

- `src/cleverly/longitudinal/estimator.py`
- `tests/unit/test_longitudinal_bound_refit_warning.py` (new)
- `docs/technical-reference/inference.md`
- `docs/technical-reference/longitudinal-tmle.md`
- `docs/technical-reference/replicate-weights.md`

In `plans`, this report is `rows/X393/build-report.md`. The scripts, selections, waivers, digests and logs are under `rows/X393/evidence/build/`. Scratch files remain in place.

## Section 4 tests and mutations

Before implementation, all six T1–T3 cases failed at the missing record on BASE. The same six passed after implementation. The complete module passed in the final targeted run. `mutate.py` applied 15 mutations individually in memory and restored each original function. **Always returning `None` failed all 20 positive cases and left 10 controls passing.** The other 14 mutations also caused failures.

| Test | Observations on the build | Additional mutations detected |
| --- | --- | --- |
| T1 | Seed 90000 gave two matches, first code 1. Two events in 48 became one in 42. The eight deletion vectors reproduced the covariance for both means and their difference. Reflection, outcome units, capped solves and quiet controls passed. | Reporting internal units failed the rescaled case. Requiring exclusion missed the capped solve. |
| T2 | Seed 412 gave codes 5 and 7 with empty exclusions for one and two arms. The later-only failure named horizon 2 and both bounds. Other-cause, fractional grid time, shared and backward records passed. | Requiring exclusion, naming only one arm, listing only the first bound, reading only the first backward node, and using a later bound for an earlier fit each failed. |
| T3 | Seed 400 pooled deletion 6. One alert named horizon 2, node 1. Both intervals, stored risks, restricted mean and derived difference survived. The unpooled control passed. | Scanning only the first fit lost the witness. |
| T4 | Seed 39310 gave three of 20 deletions, codes 3, 5 and 17. Each first fold converged and each joined reason stayed empty. Mixed plans, frozen splits, refusals, zero mass, constant and separated outcomes, lost arm, raised refits and `KeepingError` passed. | Requiring a joined reason missed the later failures. Suppressing alerts when all tasks matched failed the constant and separated cases. |
| T5 | Seed 408 was quiet with the extra column absent or at zero scale. Scale one identified `extra` under both centres. Direct variance sums, t bands, a lost follower and warning order passed. | Including zero scales failed both centres. Suppressing alerts beside failed columns lost the successful match. |
| T6 | Direct and study fits agreed on first witness across serial and threaded execution. Filters, suppression, summary, save/load, saved refit, contrast, ratio, replay, refutation and negative routes passed. | Choosing the last match failed both ordering cases. Disabling recording failed saved-result and refutation checks. |

## Bit comparison and study screen

`compare.py` compared 172 estimate entries across 74 records, including repeated reads and refits. It encoded floats as binary doubles and numerical arrays by dtype, shape and bytes. It checked estimates, standard errors and intervals where supplied, statuses, support, convergence, covariance and failure records, bands, derived outputs and 17 earlier warning records. The build had 51 new warning records across these checks, including saved copies. The two digest files are byte-identical. Their SHA-256 is `17bf4ad5f1ffe85d717cb62654320ffa09ded75d5af13b8dfcb76bff2c688a2e`.

The checks included clusters, zero and unequal weights, missing outcomes under censoring, survey strata, saved results and refits, influence-curve replay and an eligible fast bootstrap. Longitudinal data have no baseline-stratum argument. The fast path excludes node bounds, clusters and observation weights. Jackknife fits already refuse truncation replay. I exercised the supported paths without relaxing those conditions.

Both trees screened **251 studies, 4,258 summary rows and 421,070 property rows**. No source set combined the options. Draw zero matched on all 68 adjacent draw sets. No returned variance refit resolved a bound.

| Study under `tests/canonical/` | Draw sets | Returned refits |
| --- | ---: | ---: |
| `few_cluster_floor_tmle` | 38 | 546 |
| `few_cluster_floor_ltmle` | 26 | 468 |
| `replicate_weight_ltmle` | 2 | 94 |
| `survival_node_bounds` | 2 | 0 |

No study moved, needed a rerun or required a Recorded before entry. The screen makes no coverage claim.

## Commands and outcomes

`run.ps1` used `env/Scripts/python.exe`, set the selected tree’s absolute `src` and root first on `PYTHONPATH`, checked `cleverly.__file__`, disabled bytecode and used separate pytest temporary paths. Commands below omit that wrapper. The logs retain the detailed outputs.

| Command or script | Last result |
| --- | --- |
| `pytest -q tests/unit/test_longitudinal_bound_refit_warning.py` at T1–T3 | `6 failed`, then `6 passed` |
| Expanded module, then focused fixture rerun | `3 failed, 27 passed`, then `5 passed, 25 deselected`. I corrected the study’s in-sample setting, grouped supplied folds and relative warning order. |
| `mutate.py m1` | Final mutation restored, `2 failed, 28 deselected` as expected |
| `compare.py` on BASE and build | `74 reference`, `74 bit-identical` |
| `screen.py` on BASE and build | Both ended with `68 draws 1108 refits, no resolved bounds` |
| `CLEVERLY_TEST_TIER=static pytest -q tests/unit --ignore=tests/unit/test_method_evidence.py` | `15 failed, 12245 passed, 1 skipped` |
| `failures.ps1 static` | `build 15 base 15` |
| `ruff check .` and `ruff format --check .` | `All checks passed!` and `4089 files already formatted` |
| `mypy` | `Success: no issues found in 414 source files` |
| `selection.py` | 466 search hits, 91 selected, `34 after time cutoff` |
| `pytest @selected.txt` | An inherited static filter deselected 16,585 tests. I cleared it and stopped the restarted run at one hour, at 24% with no failure marker. |
| `pytest -vv -q @nearest.txt` | `2 failed, 2036 passed, 2 skipped, 677 warnings` in 31m28s, including all 30 new passes |
| `failures.ps1 near` | `build 2 base 2` |
| `docs.py impact --body-file waivers.md` | Initial routing check flagged three unchanged user guides. After review, `PASS` with three reasons in `waivers.md`. |
| `python -m tests.prose --path` on each changed page | 242, 382 and 24 long sentences respectively in inference, longitudinal TMLE and replicate weights. Advisory output ended with “Split one only where it carries more than one idea.” |
| `docs.py build` | `Could not import extension myst_nb` |
| `docstring.py` | `LTMLE passed GL06 GL07 PR01 PR02 PR04 PR10 RT01` |
| `git diff --check -- docs src tests/unit` | No findings |
| `archive.py` | `Matching comparison, smoke and failure lists. LF, each under 1 MB.` |

Two preliminary evidence runs needed script fixes. The bootstrap record contained a frozen set, and the cluster study helpers returned a single parameter estimate. I corrected the readers and reran the complete comparisons. Neither was a numerical discrepancy.

## Failures and checks left to CI

**Missing study files**, confirmed as sparse on both comparisons, prevented these checks.

- `tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz` blocked two red-cell ledger checks.
- `tests/canonical/replicate_weight_ltmle/pilot/pilot-rows.csv.gz` blocked pilot recomputation and caused a related skip.

**Other BASE failures** were 13 Bash startup failures in `test_ci_scope_sites.py` and the golden fit in `test_hazard_walk_blocks.py`. Both trees returned 0.08182591973346844 against 0.08182591960040923, a relative difference of 1.62612535e-9. No tolerance changed.

The lean-checkout size check and the Torch-dependent joint memory module skipped. The full Sphinx site needs missing documentation dependencies. The broader search list, `test_method_evidence.py` and the full suite remain for CI. No completed check passed on BASE and failed on the build.
