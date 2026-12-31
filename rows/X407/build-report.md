# X407 build report

## Open questions

None. **All six broken five-fold pairs now fit. All 64 pairs that fit on BASE returned identical comparison bytes.** Every failure in the static and selected runs also failed on BASE. The offline documentation build remains unverified.

## Implementation and departures

Built on `810f4aebbc2b856677c9b838e4770b27380f66d1` with X369. LTMLE computes the declared tilt once per regimen and prepared panel. Each fold keeps its own fitted policy and receives the same full density. Exact one-hot tilts collapse only on plans with fold plans, including their parent. Deletions resolve the declaration again on surviving rows.

The guard refuses the first missing tilt before any policy fit. It uses the mixed explanation only within a regimen. A separate regimen keeps the existing tilt refusal. Preview, policy preflight and public estimation agree. SDR and IPSI retain their own checks. No option, threshold, support rule, variance formula, serialization format or existing assertion changed.

- No departure from the scientific rule. I added a held-treatment regression test after finding that my initial guard counted event times. The resolver counts treatment decisions. Using `n_decisions` fixed the early refusal when one baseline decision spans two event times.
- The search found 676 candidate files. Under the requested large-list rule I ran 129 nearby files plus the static tier and reran only failures on BASE. After the held-treatment repair I reran the four affected files and focused checks.
- I used the installed Sphinx directly with remote inventories disabled because installation and network access were excluded. Docs impact used HEAD and path-limited Git diffs. Four unchanged pages have individual reasons in `waivers.md`.
- The supplied study screen found 251 studies and 616 scenarios on this BASE, versus 250 and 615 in the plan. No joint hit in the manifest module sets or 192,374 small CSV rows. No study rerun or evidence change.

## Files changed

Under `tmle/`

- `src/cleverly/longitudinal/regimen.py` handles the refusal and immutable fold conversion.
- `src/cleverly/longitudinal/estimator.py` calls them from LTMLE and documents the requirement.
- `src/cleverly/study.py` reports the reason without changing method availability.
- `tests/unit/test_fitted_policy.py` and `tests/unit/test_cluster_jackknife_fitted.py` add witnesses and reuse the scripted policies and hand-deletion helpers.
- `docs/user-guide/longitudinal-plans.md` and `docs/technical-reference/longitudinal-tmle.md` give a runnable example, the two targets and evidence limits.

Under `plans/rows/X407/`, `build-report.md` and `evidence/build/` contain this report, scripts, search results, test lists, waivers and compact outputs. No commit or push.

## Section 4 tests and mutations

The first eight tests failed before source edits. Each visit order failed independently and under both cluster variances. The other two reached the raising callback. The final BASE audit reproduced those eight and the held-treatment failure.

| Section | Witness and result | Mutation or control |
|---|---|---|
| A | Both orders matched explicit stochastic policies on parent and training rows, folds, assignments, masks and reachable densities. Varying binary probabilities, three levels, two tilts surrounding the fitted visit and a separate tilt passed. | Omitting child 0 reproduced the two-versus-three-column error. Swapping its density columns **with the fitted policy first** moved the estimate by 0.00014897. Copying the next fold’s policy moved it by 0.00062752. All failed, then passed after restoration. |
| A | Balanced enumeration gave 19/15. | Changing the odds multiplier from 2 to 1 lowered the mean by exactly 1/6 within numerical tolerance. |
| B | Both cluster variances, weighted reverse order, deterministic visits in both orders, two survival horizons, saved results and contrasts matched. The deletion codes, failure sets, refit values and full covariance matched independent hand deletions and centered outer products. | The script forbids a sixth call. Removing one particular cluster made only that deletion collapse. The weighted fit trained on 300, 325, 325, 325 and 325 rows and retained all 15 positive-cluster refits. |
| C | Fold-average TD and DT gave 0.862739 and 0.828107. Population TP and PT gave 0.851730 and 0.827981. Training caps varied and the nonzero tuning term matched in each draw. | TP gave 0.854161 with one fold and 0.859552 with cluster curve variance. Continuous jackknife stayed refused. Population bootstrap draws matched. |
| D | Exact and partial point masses gave 1.086081 and 1.020820. Multipliers 0.001, 1 and 1000 gave 0.501511, 1.085017 and 1.677511. Rescaling gave 158.160661. | Disabling collapse gave 1.079557 and failed, then passed after restoration. One bounded step gave 1.353223 with ConvergenceWarning. Constant outcome kept 1 and constant_node_plugin without an interval. Zero fold mass refused before fitting. |
| E | Missing and weighted sample declarations refused in both orders before callbacks, tuners or learners. Public success, preview, joint components, declaration order and existing target, split, bootstrap and MSM limits passed. | Bypassing the early check reached the raising callback for both mixed and separate regimens. Both passed after restoration. |

The independent estimate was 1.281607 [1.105629, 1.456726]. Ten clusters gave 1.391920 with curve interval [1.253124, 1.530717] and jackknife interval [1.128810, 1.655031]. Both retained `unmeasured_estimand_plugin`. The reloaded weighted difference was −0.667307 [−0.880515, −0.454098]. These fits retained `experimental`.

Saved and replayed fits matched across 16 combinations of clusters, weights, censored outcomes and fitted versus population policies. Repeated outcomes, competing causes, restricted means and linearized replicate weights also matched. The sequential baselines, survival subclasses, simulation and Riesz probes retained their refusals.

## Bit-for-bit comparison

`pairs.py` ran all 49 ordered pairs at one and five folds. It compared protocol-5 bytes directly for the estimate mappings, supplied standard errors and endpoints, per-draw estimates, fold assignments and warning categories. `basepairs.txt` and `pairfinal.txt` record lengths and hashes. This comparison excludes whole estimator objects and run metadata.

| Folds | Equal BASE successes | Newly fitting | Still refused |
|---|---:|---:|---:|
| 1 | 25 | 0 | 24 |
| 5 | 39 | 6 | 4 |

The new fits are TF, FT, TD, DT, TP and PT. T is the tilt, F the fitted rule, D the fold-average cap and P the population cap.

## Commands and last lines

Commands below use `evidence/build/run.ps1` from the workspace root with a tree and unique log name. It checks `cleverly.__file__`, sets the selected source and root first, disables bytecode and limits numerical threads to one. Python 3.13.7, NumPy 2.5.5. Pytest used fresh temporary directories and at most two workers.

| Command or script | Last line or result |
|---|---|
| `pytest tests/unit/test_cluster_jackknife_fitted.py tests/unit/test_fitted_policy.py -k tilt` | 8 failed on unchanged source, then 8 passed. Expanded run 89 passed, 245 deselected, 24 warnings. |
| `audit.py` on BASE and build | 9 BASE failures reproduced / audit PASS |
| `mutate.py`, `options.py`, `extra.py`, `routes.py` | late refusal separate restored PASS / 16 combinations PASS / extra routes complete / linearized replicate fit, save and replay equal |
| `pairs.py` on BASE and build | 25 and 39 equal, 6 new, 0 different |
| `studies.py` | 251 studies, 35 tilt only, 6 fitted or tuned only, 210 neither |
| `docs.py example`, `docs.py impact --body-file …/waivers.md` | 1.1527064907897326 influence_curve experimental / PASS |
| `python -m tests.prose --path` on each changed page | 20 and 382 long sentences across the respective pages. No flagged paragraph in the additions. |
| `docs.py build` | ExtensionError, no module named myst_nb |
| `python -m ruff check .`, `python -m ruff format --check .`, `python -m mypy` | All checks passed / 4084 files already formatted / Success, no issues found in 414 source files |
| `CLEVERLY_TEST_TIER=static pytest -n 2 --dist loadgroup tests/unit --ignore=tests/unit/test_method_evidence.py` | 15 failed, 12235 passed, 1 skipped |
| `select_tests.py`, then `pytest -n 2 --dist loadgroup --continue-on-collection-errors @selected.txt` | 129 files. 16 failed, 9155 passed, 9 skipped, 1 xfailed, 9223 warnings in 47m21s |
| BASE `pytest @static3-failed.txt` and `pytest @near-failed.txt` | 15 failed and 16 failed. Identical failure IDs. |
| `pytest -k held_tilt` before repair, then both edited test files, `test_time_to_event_input.py` and `test_longitudinal_mixed_node_sites.py` | 1 failed before repair / 373 passed, 27 warnings after repair |
| `git diff --check -- src docs tests/unit`, `collect.py` | Clean / Evidence size and LF checks passed |

## What I could not check

**Missing study data** accounted for 18 failures on both trees. Git marked each path below with S under `tests/canonical/`.

| Absent file | Blocked checks |
|---|---|
| `continuous_time_longitudinal/longitudinal-rows.csv.gz` | Two red-cell ledger probes |
| `npcausal_longitudinal_incremental/replicates.parquet` | Five cross-fitted IPSI rows |
| `longitudinal_incremental_dropout/replicates.parquet` | Ten dropout and survival IPSI rows |
| `ltmle/replicates.parquet` | One canonical bootstrap comparison |

**Environment and scope.** Bash could not start for 13 CI-scope tests on either tree. The site build needs the missing documentation extensions. Longitudinal data has no baseline-strata option. The frequency-weighted fast bootstrap excludes these mixed plans. The eligible explicit-policy control used it and matched the materialized tilt control. Fold-average bootstrap stayed refused. The full suite, `test_method_evidence.py` and study refits were outside this run.
