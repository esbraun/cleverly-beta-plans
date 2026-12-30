# X334 merge and repair report

## Open questions and limits

No statistical decision remains open. The rule, thresholds, study gates, seeds and draw declarations are unchanged.

- **Missing study data** accounts for 2 static failures and 20 failures in the broader list. The absent files are listed below. The three X334 pilot projections skipped because the external diagnostic tables were not configured. No individual design file failed to open.
- **Known local failures** remain in 13 Bash cases in `test_ci_scope_sites.py` with access denied and in `test_hazard_walk_blocks.py::test_the_one_block_fits_are_the_golden_fits`. The latter returned 0.08182591973346844 against 0.08182591960040923 for relapse at visit 1. The relative difference was 1.6261e-9 at a tolerance of 1e-9.
- **Offline documentation** passed the impact check with four waivers. The HTML build stopped at missing `myst_nb`. The environment also lacks `sphinx_copybutton`, `sphinx_design` and `pydata_sphinx_theme`. I used Sphinx with remote inventories disabled to avoid network access and dependency installation.
- **Verification scope** covers the selected fixtures and tests. I did not run the whole suite, a study campaign, pilot or chance projection. The unit tests used their own fixtures. The numerical comparison covers 97 records and does not establish equivalence on every possible input.

## Merge

The X334 branch remains at `b655388d96`, merging `origin/main` at `ef521ad4a5` from common ancestor `3447345d2c`. Both conflicted paths still show `UU` as requested. No markers remain. Nothing was staged or committed.

| Conflict | Resolution |
| --- | --- |
| Longitudinal bootstrap refit | Kept the branch’s common spread helper and main’s curve-only rule for learned folds. A refit excludes the node supplement, hidden variance and fold covariance. |
| Replay support rows | Collected the ordinary support rows of both estimates and their components, including hidden levels. |
| Replay call | Passed main’s full truncation map so each level can use its own row. |
| Return to the fitted bound | Used main’s lookup of displayed and hidden levels, taking the ordinary support before rebuilding the flag. |
| Replay support helper | Used the source’s ordinary support and the truncation sentence for that record’s own row, retaining the few-event check. |
| `tests/canonical/recorded-before.md` | Kept main’s X380 evidence for `few_cluster_point_estimands` and X334’s interval and flag readings for `hazard_multinode` and `hazard_time_varying`. |

### Outside the conflict blocks

I checked the 29 jointly changed paths listed in `merge.csv`. I corrected the moved `PairFitError` reference and updated the replay test for the new truncation map. The bootstrap helper needed the fold case above. The point forecast includes the extra arm prediction keys and X380 projection workspace. The longitudinal forecast keeps policy records in the resident draw while costing learned fold pairs separately. The blip forecast includes the projection correction workspace. I found no further array term to add.

The weightless-fold checks, constant-outcome withholding including costs, restricted levels, method availability, learned-regimen fold covariance and study registration remain in place. No status was reopened. The mixed-node audit now identifies the AdaptiveIPTW reader as a point-treatment reader.

## Six repairs

| Point | Repair and user-visible result | Regression evidence |
| --- | --- | --- |
| 1 | A difference rebuilt from means checks its own added variance as well as the inputs. Its bootstrap prints a diagnostic SD and range when resampling misses that variance. | `test_single_decision_bootstrap` and `test_longitudinal_bootstrap_and_bound_replay` cover one decision and the 120-row IPSI example, with 400 rows as a control. |
| 2 | The hidden supplement no longer overwrites `influence_curve_std_err` when policy variance is present. The curve, policy and hidden terms remain distinct. | `test_supplement_preserves_curve_error` uses unequal curve and policy variances. |
| 3 | Bootstrap summaries distinguish unseen outcomes in a policy difference from a boundary node. The reason survives reading the bootstrap on its own. | `test_policy_bootstrap_reason` checks the rendered diagnostic against the policy entry. |
| 4 | The twice-scaled contrast and its transform retain the flagged input’s warning without adding variance. Removed the unused risk inputs from the restricted-mean call. | `test_flag_unrepeated_contrast` covers both forms and direct transformation. Removing either inheritance assignment was detected. |
| 5 | A reported binary AdaptiveIPTW difference reads `experimental` when both regimes give positive weight to the treatment taken on a shared observed row. The reason explains that unchecked variance in deciding rows can make the interval too short. Means and disjoint pairs retain their labels. No variance or skew adjustment was introduced. | `test_shared_rows` covers `AI.known_regimes.targeted`, `.one_step` and both repeated rows, including the splits. Only `some vs never` changes there. `always vs never` stays supported. The shared missing-outcome tests name `rule vs never` and `tilt vs never`. Removing the label was detected. |
| 6 | Contrasts and transforms explain a lost unflagged supplement without changing the label. Repeated fits check each selected input by its fit key, requiring at least half the splits. Both inference pages explain the exclusions. | `test_dropped_supplement` checks zero or one of one split and one or two of three splits, with and without a transform. Removing the reason was detected. |

The new reason reads “An input difference has variance added for outcomes that few deciding rows show. None was added here, so this interval can be too short.”

The Windows process-memory call now declares the handle, pointer, size and return types. A direct `peak_bytes()` call returned 236,949,504 bytes. The declarations explain that the smallest hazard control cannot fail with complete data at 800 fits and is informative only. Its gate stands.

## Numerical comparison and checks

I froze `tmle/src` in `scratch/merged/src` after resolving the merge and before the repairs. Separate processes verified the imported library path. All **97 numeric digests matched** across the two imports. They cover point estimates, variance, SE, limits, curves, hidden and added parts, difference p-values and available bootstrap draws, spreads and limits. The 12 label changes are the four shared-row AdaptiveIPTW reports and their eight split records.

Commands used the supplied interpreter, bytecode disabled and temporary directories outside the checkout. Pytest used three workers and one list at a time. The broader list includes only failed cases from the initial and static lists alongside the additional modules. Evidence is in `plans/rows/X334/evidence/repair-d1/`.

| Command or selection | Last line or result |
| --- | --- |
| `pytest -q -n 3 --dist loadgroup` on `test_hidden_flag.py`, `test_hidden_variance_refits.py`, `test_adaptive_iptw_support.py` and `test_x334_design.py` | 2 failed, 88 passed, 3 skipped, 55 warnings in 37.56s. Both failures passed after fixing the split lookup and shared label expectations. |
| `CLEVERLY_TEST_TIER=static pytest -q -n 3 --dist loadgroup tests/unit` | 16 failed, 12163 passed, 1 skipped in 241.09s. The new reader audit passed on rerun. |
| `pytest -q -n 3 --dist loadgroup @units.txt` using the evidence list | 21 failed, 7598 passed, 3 skipped, 15181 warnings in 2185.02s. Skips require Torch, sysconf or glibc. |
| `pytest -q -n 3 --dist loadgroup tests/unit/test_method_evidence.py -k …` | 178 passed, 32 skipped in 75.87s. Selected published tables, grid and quoted measurements for the affected studies. |
| `python -m ruff check .` and `python -m ruff format --check .` | All checks passed! 4066 files already formatted. Final changed-file checks passed too. |
| `python -m mypy` | Success: no issues found in 413 source files |
| `python compare.py before`, `python compare.py after` | All numeric bytes match. Labels changed: 12 |
| `python mutations.py` on both imports | All selected defects detected. Last controls were `5 one_step/3 detected` and `6 3 detected`. |
| `python -m tests.prose --path` on each edited page | Advisory review completed. |
| `python impact.py --worktree --body-file waivers.txt` | PASS. The wrapper runs `tests.docs_impact` with Git queries restricted to explicit paths, including the two canonical ledgers. |
| `python docs.py` | Could not import extension myst_nb. |
| `python tools/plans_check.py` in `plans` | plans-check: 0 error(s), 5 warning(s). Five archive commits were unavailable locally. |

### Missing study files

Paths below are relative to `tests/canonical/`. Individual cases and outcomes are in `failures.csv`.

| Missing data | Failures |
| --- | ---: |
| `continuous_time_longitudinal/longitudinal-rows.csv.gz` | 2 static |
| `adaptive_iptw_repeats/sizing-replicates.parquet` | 2 |
| `adaptive_iptw/property-replicates.parquet` | 11 |
| `adaptive_iptw_regime_missing_crossfit/property-replicates.parquet` | 1 |
| Incomplete `tmle3_stratified/`, including `interval-audit.parquet` | 3 |
| `asymmetric-refit/canonical-ltmle/settle.csv` missing from the audit replay | 1 |
| `ctmle_sequences/r_folds.csv.gz` | 2 |

## Files changed

The manual edits in `tmle` are listed below. The incoming merge also contains main’s existing changes.

- `src/cleverly/` — `_support_families/_adaptive_iptw.py`, `estimators/base.py`, `estimators/iptw.py`, `estimators/tmle.py`, `inference/_summaries.py`, `inference/bootstrap.py`, `inference/influence.py`, `inference/results.py`, `longitudinal/estimator.py`.
- `tests/` — `canonical/recorded-before.md`, `studies/mtp_boundary_pilot.py`, `studies/x334-declarations.md`, `unit/test_adaptive_iptw_support.py`, `unit/test_hidden_flag.py`, `unit/test_hidden_variance_refits.py`, `unit/test_longitudinal_mixed_node_sites.py`.
- `docs/` — both inference pages, `technical-reference/adaptive-iptw.md` and the `adaptive-iptw`, `adaptive-iptw-repeats` and `adaptive-iptw-regime-missing-crossfit` method-evidence pages. The last page covers the shared missing-outcome case.
- `plans/rows/X334/` — `build-report-repair-d1.md` and `evidence/repair-d1/`. Handoff notes are in `scratch/progress-d1.md`.

## Documentation waivers

```text
Docs-waiver: docs/development/pull-requests.md: Tier membership and memory accounting change no pull request step or CI profile.
Docs-waiver: docs/development/testing-strategy.md: Existing tiers and memory budgets apply unchanged to the added cases.
Docs-waiver: docs/user-guide/data-design.md: The checks and display changes use existing designs and require no new data fields.
Docs-waiver: docs/user-guide/estimands.md: The compared interventions, targets and their definitions are unchanged.
```
