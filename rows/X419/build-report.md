# X419 build

## Open questions

None on the warning rule. No Google run is needed.

## Scope and departures

- Applied rev 2 and second reading 6. One warning covers all repeats. A fully affected arm gets one sentence with the whole used sample size. Partial hits retain their places.
- No change to a threshold, law, inference decision, support label, caution or existing test. The review's natural-course example used `ey`. The explicit unfitted control here uses `ey_obs`. A fitted arm mean can warn.
- The original shell ended during the first clone. The retry succeeded in a replacement shell. Both source imports were verified separately on Python 3.13.5. One core, one numerical thread. No installation of the project.
- Used the locked development environment. The offline Sphinx attempt stopped at missing `myst_nb`. The docs extra and external inventories were outside the allowed installation and network scope.

## Anchors at BASE

- From ab7b9df6 to f53face3 the merge of X396 and X384 changed policy differences and interval reporting. Neither edited the three functions in this patch. X385's constant-level behavior stands.
- Inference lines 8174–8198 became 8251–8275. AdaptiveIPTW lines 2375–2384 became 2453–2462. The contrast method still starts at 1258, with a change inside at 1274. Other cited ranges stayed put. See `evidence/build/anchors.txt`.
- In `src/cleverly/estimators/tmle.py`, 2403 marks the default, 5476 calls the scan in `TMLE._fit_single`, and 9883 starts `TMLE._warn_on_zero_arm_probability`. It reads raw columns and positive-weight rows, restricts two-phase membership, and preserves fold, stratum and arm order.
- `src/cleverly/estimators/two_phase.py:1813` marks the private first copy in `fit_two_phase`. The reported engine keeps the default.
- `docs/technical-reference/point-treatment-tmle.md:100` describes the diagnostic and learner checks. `docs/development/releases.md:9` records the next release. Existing docs mapping covers both modules. The new unit module takes the default every-interpreter tier. Its whole run was under the 1,500-second unit cap.

## Tests and mutations

In `tests/unit/test_zero_arm_probability.py`, the initial 15 cases failed on BASE, 13 for a missing warning and two for the missing helper. All 28 final cases passed. Section 4 names no specific code mutations. The following controls include 13 deliberate changes applied individually in memory and removed after each failure.

| Line and test | Result and control |
| --- | --- |
| 71 either arm | Both directions for ATT, ATC, ATE, joint and unused-arm requests passed. Scanning just column one failed. |
| 90 small stratum | 20 of 600 detected with no general warning. Pooling strata failed. |
| 109 all cells | Three repeats, five folds, one sentence, seven limits, saved summary and contrast passed. Disabling compression failed. |
| 123 ensemble | Two majority learners retained an exact zero. |
| 170 second repeat | Fold updates and evaluation found the same two rows. First draw only, pooled folds and including zero weights each failed. |
| 179 exact law | Both signs passed with crude magnitude .0375 and true ATT magnitude .15. |
| 194 controls | Positive constant and logistic stayed silent. Muting the helper preserved curves, covariance, values, intervals and statuses. |
| 211 exclusions | Unfitted, known, incremental and direct skipped. Reading known or direct predictions failed. |
| 227 phase mask | Empty cells skipped. Including phase fills, tolerating small positives and multiplying by weights each failed. |
| 239 mixed hits | Permuted labels and partial hits retained traversal order. Collapsing partial hits failed. |
| 258 clusters | Weighted and stratified ATT matched .000916 within .000001 across the fixture. Reordering and scaling weights preserved the warning. Constant outcome refused. |
| 289 sampling | One reported record with the phase-two count. Removing the guard failed. |
| 320 unconverged | The warning remained on an unsolved update. |
| 328 three labels | Both reference choices named just the two zero arms. |
| 336 missing outcomes | Two outcome scales counted all 500 rows. |
| 366 absent arm | Single-level treatment still refused. |

## Comparisons and registrations

- Separate interpreters compared hashes of numeric bytes for point estimates, available interval endpoints, influence curves and covariance, plus inference, support and prior emitted and recorded warnings. Each new warning count was checked separately. The comparison covers selected outputs, not entire serialized files.
- All 27 first-path rows agreed. They include both arm directions, logistic, constant, known, incremental, natural course, continuous shift, direct Riesz, CTMLE, DRTMLE, AdaptiveIPTW, case-control, two-phase, three arms, a stopped update, a refusal, longitudinal and two shared intermediate levels. The shared set attaches both level occurrences as one record of count two to each member. Longitudinal and shared rows compare estimate snapshots and warnings separately from the ordinary covariance check.
- All 23 second-path rows agreed. Saved results, summaries, retargets and sweeps produced no extra warning. Cases include strata, weights, clusters, repeats, missing outcome or treatment, bootstrap draws and failure counts, fold evaluation, fold updates, refit and sampling designs. Both versions refused strata combined with fold targeting. The helper test covers that intersection directly.
- No numerical registered cell moves. Registry scan matched 253 records, 1,298 CSV visits, 770,498 rows, 16 declaration matches and 208 literal ATT/ATC rows in 13 studies without warning fields there. Missing draw files and summary-only data prevent reconstructing historical warning counts. No study, simulation, registered key, threshold screen or runner brief.

## Integration

- `git fetch origin codex/x374 codex/x413-repair` ended with both heads in FETCH_HEAD. Compared each branch against its merge base on the changed source files.
- X374 at 84d2ff98 shares no function. Its edit in the TMLE class concerns the stopping-rule docstring.
- X413 repair at d78172a3 shares no function. It changes `TMLE._retarget_detailed`, `TMLE._bootstrap_point_estimates`, `_warn_level_hits`, `_point_findings`, `_mapped` and `_rebuilt` among others. Neither branch changes `TMLE._fit_single`, `TMLE._warn_on_zero_arm_probability` or `fit_two_phase`. See `branches.txt` for the function lists.

## Commands and limits

Evidence is in `evidence/build/`. Run `checks.sh` from the checkout parent for the comparisons and test selections.

| Command | Last result |
| --- | --- |
| Filtered clones, lean worktree and pinned checkouts | f53face3 in both worktrees, 3248ddc6 for plans |
| `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` | wcwidth 0.9.4 |
| `pytest -q tests/unit/test_zero_arm_probability.py --tb=short` | 15 failed before implementation, 28 passed in 2.82s after controls |
| `python mutate.py` | 13 detected, last was first arm only |
| `python verify.py` on each pair of comparison logs | 27 and 23 rows identical except new warning counts |
| `python registry.py` | 208 matches, no warning header in those rows |
| `python -m tests.docs_impact --base HEAD --worktree --body-file ../body.md` | PASS |
| `python -m tests.prose --path` for both pages | No finding on added lines |
| `python docs.py` with external inventories disabled | Missing myst_nb |
| `CLEVERLY_TEST_TIER=static pytest -q tests/unit --tb=short` | 2 failed, 12,414 passed, 1 skipped in 230.74s |
| `ruff check src scripts tests/unit docs` and `ruff format --check` on those paths | All checks passed, 2,338 files already formatted |
| `mypy` | Success on 418 files |
| `pytest -q --tb=short --durations=8` on selected nodes with the real executor excluded | 2 failed, 382 passed, 1 deselected, 17 warnings in 311.64s |
| `pytest -q --tb=short` on BASE for the four failures | Same four failures in 29.65s |
| Memory previews with normal Joblib backend restored | 2 passed in 0.85s |
| `git diff --check` | Clean |

- The two static ledger cases need the absent continuous-time longitudinal rows. The lean size check skipped. The two memory previews expect a process backend and failed under disabled multiprocessing on both trees. Their normal-backend rerun starts no workers. No build-only failure remains.
- Search found 610 candidate files. Selected 73 file, class or test entries across 52 files plus static. The reviewed-function scan ran in static. The real warm-executor test requires workers and helper processes beyond the cap. The full suite, full docs build, and unavailable study artifacts remain unchecked.
- `nearest.txt`, `direct.txt` and `route.txt` list the search by file. `selected.txt` names the targeted subset. No old warning counts were edited.
