# X374 · Keep a passing bounded projection update

## Open question

Should direct `TMLE.retarget` preserve the fit's `sparse_arm_plugin` withholding status?
On both BASE and this build, retargeting at the original settings returns `influence_curve`
for all eight terms of three missing-outcome fits and three of four continuous-dose terms.
Point estimates, standard errors and support labels agree. See `evidence/build/retarget.py`
and the two identical `retarget-*.txt` files. This question concerns the existing retarget
path. No change to withholding, support, warning policy or thresholds is included.

**Pending Google check** · `runner-brief-checks.md` covers the three unfinished unit modules. No study is pending.

## Scope and departures

The plan and the checkout name the same BASE, `ab7b9df6ae9d323ca24831803b1a2ad1e06a211b`.
There are no intervening merged rows. The last solver change is `5d1c26c2d`.
X385, X396 and X413 were already accounted for. X372 overlaps only on the longitudinal
reference page. The hazard table is untouched. The supplied facts name no branch, so the
worktree remains detached. No commit or push.

The executable change follows §3. All five review minors are included. The documentation
map additionally routes the MSM reference. Three longitudinal overview pages do not discuss
selection and have explicit waivers in `evidence/build/body.md`. That file also holds the
release draft for the repository's GitHub release workflow. No pull request link exists yet.

## Change

- `src/cleverly/fluctuation/iterative.py:1450` retains the live state under bounded
  `iterate="best"` on a free basis when the existing test passes. Otherwise the snapshot
  restores the earliest minimum. A walk with no step reports zero. Separation still fails.
- The step, predictions, carried arms, score, thresholds, ratio and diagnostics stay together.
  Only reporting changes. There is no new test of convergence, reranking or caller override.
- Under `src/cleverly`, see `methods.py:901`, `estimators/tmle.py:2143`,
  `estimators/targeting.py:393,728`, `longitudinal/estimator.py:14182`,
  `longitudinal/msm.py:674`, `fluctuation/iterative.py:490,734,1343` and
  `fluctuation/_score.py:491` for the API and solver documentation.
- Under `docs/user-guide`, see `settings.md:114` and `methods-learners.md:1361`.
  Under `docs/technical-reference`, see `point-treatment-tmle.md:1395,1420,1450` including D5,
  `longitudinal-tmle.md:468`, `msm-projections.md:160` and `evidence.md:533,540`.

## Witnesses

The five-fold MSM at seed 937409101 stops after two steps. Independent per-unit covariance
calculations give scaled variance ratios 5.298390 and 0.962971. The old report warned at
step 1. The new report retains step 2 with no warning. Both read experimental.

| Coefficient | BASE | Build | Solved relative fit | Absolute distance in solved SE, before → after |
|---|---:|---:|---:|---:|
| a | 0.252226 | 0.282567 | 0.283745 | 0.566 → 0.021 |
| b | 0.252652 | 0.289063 | 0.290178 | 0.707 → 0.021 |
| c | 0.278921 | 0.270329 | 0.278735 | 0.003 → 0.145 |

The maximum fell from **0.707 to 0.145** standard errors. The third term alone moved
farther from the solution. Its interval changed from [0.165321, 0.392521] to
[0.147824, 0.392833]. This comparison measures numerical agreement, not coverage.

## Tests and mutations

All additions are in `tests/unit/test_projection_basis.py`. No existing test changed.
Seven cases failed before the edit and passed afterward. All twelve new cases passed.
`evidence/build/mutations.py` applied one mutation at a time in memory. Each failed and
its control passed again after restoration.

| Line | Test or control | Result |
|---|---|---|
| 1493 | Passing step and complete capped walk, point, pairs, six terms and relative | All four passed. Restoring the snapshot and changing only the flag each failed |
| 1502 | Distance over all three coefficients | Old snapshot failed, solved reference passed |
| 1516 | Two-node iterated-mean MSM, seed 0, scaled variance | BASE warned, all six estimates and curves agreed with last after repair |
| 1558 | Exact Gram tolerance and moving companion | Strict comparison and dropped carry each failed |
| 1593 | Balanced two-cell law | Both coefficients 0.25, zero score and index 0 |
| 1618 | Index 65 with cap 4 | Always last failed. Kept step 3 at 14.194921 despite step 4 at 11.420809 |
| 1628 | Event-free cell at tolerance 0.001 | Ignoring separation failed. Kept `separation_suspected` |
| 1652 | Shear and tenfold rescaling | Back-transformed coefficients and curves agreed |
| 1666 | Fixed folds, masked sentinel, zero weights and permutation | Row-aligned predictions agreed |
| `test_best_iterate.py:215` | Raw-column reversal | Extending passing-step preference to raw columns failed |

## Bit comparison and second paths

- `compare.py` ran in each checkout with its own imports. All 38 SHA-256 records matched.
  They include floating-point bytes, arrays, solver records where available, intervals,
  labels, inference statuses and captured warning messages and categories. Object addresses were excluded. See `base.txt`, `tmle.txt` and the empty `delta.txt`.
- Cases cover raw columns, both Newton policies, one-step and hazard paths under three rules, bounded and unbounded last, oscillation, unresolved best, plain arms, linear, policy, dose response, analytic Riesz and sequential nodes.
- `routes.py` checked 654 calls in 41 completed batches against BASE on each call's inputs. These cover strata, weights, clusters, missingness, folds, repeats, limits, target weights, dose grids, both modifier scales, collaborative fits, reduction, saved fits and replay. One separated fold remained unsolved. The aggregate has no best index.
- The paired ratio fell from 1.117070 to 0.466768. The six-term f minus c contrast is −0.001796 after serialization. The plot pixels and subset refutations matched the passing prefix. All three relative point bootstrap draws matched. Declared-rule bootstrap, single-class cross-fitting, in-sample repeats and missing continuous-dose outcomes refused. Cross-fitted dose repeats and fold targeting passed.
- `panel.py` checked six longitudinal cases, including censored outcomes and repeated splits. All bootstrap draws equalled a separate local prefix oracle. Forcing the entire fit to last differed by up to 2.61e−8 because one node correctly retained 399 of 400. Saved node fits reproduced at their fitted bounds.

## Registered cells

Zero moved, zero Recorded before entries and zero reruns. The registry still lists 253 records. The plan's audit at this exact BASE found zero best mentions in 430,648 table rows.
The option fixture uses raw arm columns. The 913 absent file entries in that audit preclude individual replicate counts. No study, screen, registered draw or Google study job was needed.

## Commands and last results

Both repositories used `git clone --filter=blob:none --no-checkout` and sparse checkout.
The lean comparison worktree and the library both resolved to BASE. The plans checkout is `281d74590678eee1fc7c63b21f066eeef807c91f`. Both imports resolved to their own source trees. Python 3.13.5, one core, one numerical thread and no xdist workers. Reproduction commands are in `evidence/build/verify.sh`, `checks.sh` and `tools.sh`.

| Command or script | Last result |
|---|---|
| `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` | `+ wcwidth==0.9.4` |
| `pytest -q tests/unit/test_projection_basis.py -k 'passing or distance_to_solved'` | 7 failed on BASE, then 7 passed |
| New tests including controls | 12 passed, 133 deselected |
| `python mutations.py` | raw ranking restored and passed |
| `cmp base.txt tmle.txt` and `cmp retarget-base.txt retarget-tmle.txt` | exit 0, no differences |
| `python routes.py` | continuous-dose missingness refused as expected |
| `python panel.py` | PASS bootstrap 22 changed 7 |
| `python readers.py` | dose fold passed |
| `python registry.py` | 253 registered records |
| Scoped `tests.docs_impact --worktree` and `python -m tests.prose --path` | exit 0, six pages reviewed |
| Offline Sphinx | Both trees lack `myst_nb` in the development extra |
| `CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit` | 12,410 passed, 1 skipped, 2 missing-file failures |
| `ruff check` and `ruff format --check` | All checks passed, 3,470 files plus 6 named fixtures formatted |
| `mypy` | Success, no issues found in 418 source files |
| Core five modules from `core.list` | 490 passed, 131 warnings in 237.81 s |
| Point and longitudinal memory guards | 360 passed, 1 skipped in 182.11 s |
| Nearby modules from `close.list` | 138 passed in 86.22 s before budget stop |
| `git diff --check` on edited trees | exit 0, no output |
| `git add -A -N`, then `git diff --binary BASE` | 41,559 bytes, identical to step 7 |

## Limits

The two static failures read the absent `continuous_time_longitudinal/longitudinal-rows.csv.gz`. The lean-size test skipped. The joint longitudinal guard module skipped for missing Torch. No other test failed on the changed tree. No registered data was fetched. The search returned 673 files, above the 150-file cut. The static list and three focused lists name the checks. `evidence/build/omitted.list` names the 652 candidates outside those lists. The local CPU cutoff interrupted `test_drtmle_projection_coding.py`. The final two modules,
`test_longitudinal_score_label.py` and `test_score_check_units.py`, did not start. The projection module remains in the every-interpreter tier. Its entire five-module run was below the 1,500-second group budget. No tier, cost ceiling or shared test was revised.
Ruff excluded the general canonical tree and checked the option fixtures by name. The documentation build used the locked development environment with external inventories disabled. A full HTML build and a full-checkout test run remain unverified.

Only GitHub for the two clones and pypi.org and files.pythonhosted.org for the locked installation were used. No search, publication or push.
