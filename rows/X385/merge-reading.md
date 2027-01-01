VERDICT: clear — 0 blockers, 0 majors, 0 minors

# X385 merge reading

I found no defect introduced by joining `398581750498` and `29e2d2fc544f` at `45ef1684`. No failing merge reproducer or library fix is indicated. The scripts and their outputs are in `rows/X385/evidence/merge-reading/`.

## What held

**Returned differences.** At `src/cleverly/inference/results.py:1341–1412`, the transform path skips difference construction. The other path attaches components before checking the level exception. All six helper exits were reached, including controlled vetoes.

| Line | Decision |
|---|---|
| 1352 | The difference does not match the ordered arms. Keep the ordinary result. |
| 1358 | A stored ordinary difference already covers these names. Keep its veto. |
| 1363 | The matching stored difference lost inference. Do not rebuild it. |
| 1364 | Reuse the restored difference in the requested direction and at the requested alpha. |
| 1398 | Without a stored answer, use the eligible private calculation with the public arms. |
| 1399 | Otherwise keep the ordinary result. |

Every helper exit rejoins the incidence check. Lines 1405–1412 combine the public inputs’ signed contributions, preserve prior refusals and check the range only while inference is available.

`contrast.py` checked 64 differences across level only, incidence only, both screens and neither, plus 64 totals with and without a log transform. It varied stored versus omitted differences, order, alpha 0.05 versus 0.10 and original versus reloaded fits. The incidence-only difference retained inference while the terminal sum lost it.

The two screens can apply on a real competing-risk fit, but restoration excludes competing risks and incidence needs multiple causes (`src/cleverly/longitudinal/estimator.py:6128,7199`). To test the otherwise unreachable order, I attached a full terminal path to a public arm of a restorable pair. All 16 combinations lost inference and the added variance. Disabling only the range veto restored all 16.

**Coefficients.** At `src/cleverly/longitudinal/estimator.py:8534–8579,12610–12639,17130–17142`, the second report removes the level plans and keeps the diagnostic. Replay uses the recipe’s plans and prefix, the draw’s mechanism and the requested bounds. The precedence table puts cumulative truncation ahead of a constant level in either order (`src/cleverly/_inference_status.py:1631,2079,2814`).

`msm.py` gave the same coefficient these readings.

| Lower bound | Ratio | Reach | Status |
|---|---:|---:|---|
| 0.001 | 1 | 0 | `constant_node_plugin` |
| 0.12 | 0.879100 | 2.067939 | `truncated_cumulative_plugin` |

At the lower setting, disabling the level screen exposed separation. With varying outcomes the two settings gave ordinary inference and truncation respectively. All four coefficients matched fresh fits on replay in both directions, before and after reload, including status, design status, degrees of freedom, support label and reason, point, diagnostics and curve bytes. Deferring the coefficient decision also gave the same result. The support label was `experimental` at both bounds. Each fit warning named `a0` under the winning status only.

`refits.py` checked jackknife and replicate refits. A level-only loss kept the column available to the second report for covariance. Forcing a diagnostic hit in both reports kept the column withheld in both. The other coefficient retained inference.

**Silent joins.** Against base `145084bbcbb9`, `inventory.py` found 17 shared files in scope, including 11 documentation pages. Every distinct nonblank line added by either parent was present in the shared files outside the two resolved source files. The three coefficient paths match the signature at `estimator.py:8343`. The independent estimate fields coexist at `src/cleverly/inference/influence.py:2800,2837–2845`. The fold and regret allow-list includes the nested helper at `tests/unit/test_learned_rule_fold_covariance_sites.py:62`.

`tests/tiers.py:146,517,521` keeps the design checks in the once tier and both study-importing behavior modules in the every tier. Incidence tests use the ordinary default. The serialization field list, sparse incidence fixture, floor snapshots and differential loss counts passed. The guide keeps both warnings, and `docs/technical-reference/method-evidence/few-cluster-longitudinal-msm.md:406` distinguishes historical clipping counts from the current decision. Both branches’ entries remain in `tests/canonical/recorded-before.md`.

**Bit comparisons.** `bits.py` matched 9 of 9 fits against each parent. Seven common fits covered single and repeated point estimation, binary and continuous longitudinal outcomes, SDR, clustering and projection. Main also matched on a clipped coefficient and a saturated incidence total. X385 also matched on a restored difference and a constant cost. The digests cover numeric bytes, curves, available intervals, tests and bands, statuses, support and references, plus the relevant parent-specific diagnostics. They do not compare entire serialized objects.

## Commands and last lines

I used each tree’s own source and root, verified `cleverly.__file__`, disabled bytecode and pytest caching, and set numerical thread limits to one. `E` denotes the evidence directory. Pytest ran serially with a fresh base directory under `tmp` for each invocation. `summary.txt` lists the module groups, failure IDs and individual last lines.

| Command or selection | Result |
|---|---|
| `git show 45ef1684` and `python E/inventory.py` | 17 shared files. Paths changed on just one branch matched that parent. |
| `python E/contrast.py` | `helper returns [1352, 1358, 1363, 1364, 1398, 1399]` |
| `python E/msm.py` | `warning 0.12 truncated_cumulative_plugin mentions msm_regimen[a0] 1` |
| `python E/refits.py` | `jackknife forced truncated_cumulative_plugin truncated_cumulative_plugin influence_curve` |
| `python E/bits.py TREE` in each tree, then `python E/summary.py LOGS` | `main 9 exact matches`, `x385 9 exact matches` |
| `python -m pytest -q -n 0` on `test_constant_level.py`, `test_coefficient_bound.py`, `test_longitudinal_incidence_total.py`, `test_msm_cumulative_bound_design.py` | 7 failed, 407 passed, 536 warnings in 347.51s |
| Same command on the 33 other changed nonstatic modules except `test_method_evidence.py`, in 11 groups | 3,952 passed, 12 failed, 5 errors, 1 expected failure |
| `CLEVERLY_TEST_TIER=static python -m pytest -q -n 0 --dist loadgroup tests/unit` | 15 failed, 12344 passed, 1 skipped in 289.08s |
| `python -m ruff check --no-cache .` | All checks passed! |
| `python -m ruff format --no-cache --check .` | 4126 files already formatted |
| `python tools/plans_check.py` in plans | `plans-check: 0 error(s), 5 warning(s)` from missing archive commits |

## Limits and failure accounting

- All seven focused failures were in the design module. Six hit the Unix-only `resource` import at `tests/studies/msm_cumulative_bound_pilot.py:152`. One needed the omitted property table. Main reproduced all seven. X385 has neither the pilot nor that test module.
- The 12 further failures and five errors came from omitted study files, including two cases where sizing CSVs remain without their compressed gates. Both parents reproduced those two assertions and the partial-record refusal. `summary.txt` records the Git `S` markers. I could not recompute the omitted study results.
- Static failures were the 13 known Bash cases and two ledger cases requiring omitted rows. The lean size check skipped.
- Pytest exceeded the approximate 700 MB target. I observed about 1.6 GB during the combined focused run and about 810 MB during static checks. I split subsequent functional checks into smaller runs.
- I left `test_method_evidence.py` and installation-dependent checks in `test_package_metadata.py`, `test_plotting_diagnostics.py` and `test_refute_checkpoint.py` to CI. I did not run the full suite, rerun studies or change any library worktree.
