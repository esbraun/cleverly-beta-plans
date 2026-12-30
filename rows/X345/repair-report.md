# X345 repair report

## Open questions

None on the three findings. All are repaired on `codex/x345` over `9318aa3d`. The 1,036 targeted tests passed. The static tier has 13 local Bash failures reproduced on `3447345d`. The offline documentation build could not resolve external references.

Plan revision 8 is unchanged. T1 keeps the diagnostic standard error before leverage correction. T18 keeps simulated confounding’s point estimates. No threshold, seed, law, gate, floor or label changed. Nothing was committed or pushed.

## Finding 1 · Weighted group membership

`group_interval.py` reproduced the incorrect interval in **10 of 20** fits. In `targeting_fit`, two normalized cumulative weights could differ by rounding above both cuts. A positive difference admitted rows from outside the group, making its constant control arm appear to vary.

Membership now uses the upper minus lower clipped block shares from `_shares`, strictly above zero. The first lower share is zero. Estimate and draw calculations retain their original weights.

`test_weighted_fifths` failed on `9318aa3d` because all five groups showed intervals. After repair only the fourth group, (0.6, 0.8], loses its interval. All five estimates remain finite. The review reproducer now shows **0 of 20** incorrect intervals. In 2,298 groups the old membership rule disagreed with block overlap 578 times and the repaired rule disagreed zero times.

The source search found no other membership test on a difference of cumulative weights. Point values, half-sample draws and mean scores use the weights arithmetically. Gain and TOC already use clipped shares. Other positive cumulative checks count events or inspect individual longitudinal weights. Search commands and matches are in `search.ps1` and `search.txt`.

## Finding 2 · One tolerance scale per fit

The spread is still compared with eight times machine precision times the largest absolute scored outcome in original units. The maximum now spans all strata, restricted to observed rows of positive weight and the fixed intermediate level when applicable. The arm or modifier cell still supplies the values whose spread is tested.

`_estimates_for`, `_modifier_cells`, `AdaptiveIPTW._targets` and the marginal-bounds fallback now pass the fit scale to the cell checks. The other callers already use their full scored population. These include score equations, outcome-floor and separation checks, mediation, score assessment and calibration. ATMLE scores the trial rows. Targeting curves and longitudinal checks already use the evaluation sample, observed horizon or pooled model rows appropriate to the fit.

- `test_fit_scale_by_stratum` fails with the stratum maximum because rounding noise looks like variation. It covers TMLE, declared-probability AdaptiveIPTW and a marginal bound for an unreported mean.
- `test_modifier_scale_by_stratum` fails when the modifier scan recomputes the scale on its subset. Both arms vary within the stratum. Only `msm[M][V=1]` and `msm[a:M][V=1]` read the constant cell and lose intervals.
- In `stratum_scale.py`, `ate[V=1]` previously showed a standard error of 9.746993707146756e-12. It now takes `constant_arm_cell_plugin`, as do the two arm means there. Its estimate remains 1.2830080602036575e-10.

## Finding 3 · Tests of the surviving faults

The implementation already followed these rules. Each fault was applied separately in memory, failed its named test, and was removed. The runner restored the loader and verified unchanged source bytes. Both additional questions have separating inputs.

| Test | Fault that made it fail |
|---|---|
| `test_joint_regime_kept` | Dropping a joint regime equation when **any** member is withheld hides the failed score of a group with a shown member. |
| `test_withheld_att_dropped` | Never dropping a joint equation lets a withheld ATT’s failed score count against a shown treated mean. |
| `test_corrections_by_arm` | Keeping every DR-TMLE correction retains arm 0 alongside arm 1. Only arm 1 should remain. |
| `test_score_fixed_level` | Using all observed rows counts control variation at the other intermediate level and retains the failed control column. |
| `test_regimen_indicators` | Flagging every coefficient withholds the independent `always` indicator when only `never` is constant. |
| `test_trial_refit_status` | Copying the original status misses a newly constant trial arm. The test also checks the reverse refit restores inference. |
| `test_cost_range` | Removing the yes/no condition makes a continuous ATE inherit a range refusal when a linear fluctuation puts the treated mean below zero. |

## CI and local failures

No CI failure was supplied. `ci-failures.md` was still absent at the final check. The three pending shards and eight property-differential parts have no locally available verdict.

The local static failures all returned Bash `E_ACCESSDENIED`. The same 13 cases failed on the base in `tests/unit/test_ci_scope_sites.py`.

| Test | Failing cases on both trees |
|---|---|
| `test_an_event_decides_the_profile` | draft, library-change, study-change, labelled, labelled-draft, schedule, schedule-already-run, push, by-hand, push-without-a-recent-full-run |
| `test_the_differential_check_passes_only_when_every_part_did` | enabled with two successful parts, enabled with an empty list and a skipped job, disabled with a skipped job |

`checks.txt` records the individual IDs and Bash output. No test was weakened or manually skipped.

## Exact comparison with 9318aa3d

**133 ordinary rows matched exactly** across plain, weighted, stratified, weighted-and-stratified, binary, constant-arm and AdaptiveIPTW fits and two targeting curves. The comparison used hexadecimal floating-point values, influence-curve byte hashes, inference statuses, support labels and all targeting table fields.

Of 45 additional rows in the two defect examples, seven changed.

- The weighted fourth group lost its standard error and interval and gained the withholding reason. Its estimate stayed −0.713234 to six decimals.
- For TMLE and AdaptiveIPTW, `ate`, `ey0` and `ey1` in `V=1` lost standard errors, intervals and p-values. Their status, variance and diagnostic error changed because withheld estimates bypass leverage correction. Marginal and `V=0` rows stayed identical.

Every compared point estimate and influence-curve hash matched. The comparison establishes equality for these inputs only.

## Files changed

In `tmle` the changes are in the following files.

- `src/cleverly/targeting_curves.py`
- `src/cleverly/inference/influence.py`
- `src/cleverly/estimators/tmle.py`
- `src/cleverly/estimators/iptw.py`
- `src/cleverly/sensitivity/marginal.py`
- `tests/unit/test_constant_arm_any_outcome.py`
- `docs/technical-reference/inference.md` clarifies that the scale spans arms and strata. The other five mapped pages needed no changed statement.

In `plans`, `rows/X345/repair-report.md` holds this report. `rows/X345/evidence/repair/` holds the scripts, selected test manifest, outputs and exact comparisons.

## Commands and last lines

Commands used Python 3.13 with bytecode disabled and the selected source verified through `cleverly.__file__`. Pytest ran alone with fresh temporary directories. Script names below refer to the repair evidence directory.

| Command | Last line or result |
|---|---|
| `python group_interval.py` | `constant group shown with an interval: 0 of 20` |
| `python group_rows.py` | `groups 2298 today wrong 578 with the share difference wrong 0` |
| `python stratum_scale.py` | `ey0[V=1] constant_arm_cell_plugin 6.3163598377323e-12 1.6002403795010834e-12 experimental` |
| `python witnesses.py ref-9318aa3d` and `python witnesses.py tmle` | Three failures before, three passes after |
| `python mutate.py <fault> <run>` | One expected failure per fault, seven restorations in `mutations.txt` |
| `python compare.py ref-9318aa3d` and `python compare.py tmle` | `fifths 27 {'group_effect:0.8': ['lower', 'status_reason', 'std_error', 'upper']}` |
| `ruff check .` | `All checks passed!` |
| `ruff format --check .` | `4033 files already formatted` |
| `python -m mypy` | `Success: no issues found in 412 source files` |
| `CLEVERLY_TEST_TIER=static pytest -q -n 2 --dist loadgroup tests/unit` | `13 failed, 12115 passed, 1 skipped in 318.61s (0:05:18)` |
| Base `pytest -q tests/unit/test_ci_scope_sites.py` | `13 failed, 8 passed in 6.31s` |
| `pytest -q -n 2 --dist loadgroup @tests.txt` | `1036 passed, 277 warnings in 190.91s (0:03:10)` |
| `python -m tests.prose --path docs/technical-reference/inference.md` | No finding on the changed sentence |
| `python docs.py` | Documentation map `PASS` with five reasons in `docs.txt` |
| `python -m nox --no-venv --no-install -s docs -- -q` | `Session docs failed.` |
| Scoped `git diff --check` | No output |

## What could not be checked

The offline Sphinx build used a temporary copy with external inventories disabled. All 623 warnings were unresolved Python, NumPy or scikit-learn references. `offline.txt` lists the six messages and counts. A clean online build remains unverified.

The lean checkout lacks 14,669 study files, including `tests/canonical/asymmetric-refit/canonical-ltmle-crossfit/settle.csv`. The checkout-size test skipped itself because it cannot measure omitted files. No selected repair test was blocked by a missing row. I did not run a sweep, study reruns or `test_method_evidence.py`.
