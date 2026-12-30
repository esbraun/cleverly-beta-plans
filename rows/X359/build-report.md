# X359 build report

## Open questions

**How should section 2a.4 judge a curve when equivalent codings of the reference itself differ by more than 1e-8 SE?** The estimated fit on `strata`, seed [0, 1000], missed the largest-row limit at **3.1866e-8 SE**. The point passed. The reference changed by 3.8221e-8 SE between centered and original basis columns after mapping both back to the same coefficients. Both tilts solved. I retained the supplied comparison and stopped. The build is incomplete.

**Does the additional 300-row draw count when the reference tilt fails?** On `two`, seed [0, 300], both solvers reported `bounds_pinned`. The reference score was 0.0019083. The supplied script includes this draw in its verdict. Seed [1, 300] independently exercises raw probabilities outside the bounds and passes. I kept both.

Reproduce from the workspace in PowerShell. The first script writes the gate results. The second isolates the tilt in memory and restores the reference function.

```powershell
$env:PYTHONDONTWRITEBYTECODE = "1"
$env:PYTHONPATH = "$pwd/tmle/src;$pwd/tmle"
$env:OPENBLAS_NUM_THREADS = $env:MKL_NUM_THREADS = $env:OMP_NUM_THREADS = "1"
$b = "plans/rows/X359/evidence/build"
& ./env/Scripts/python.exe "$b/compare.py"
& ./env/Scripts/python.exe "$b/stages.py"
```

## Reference gate and departures

I used rev 5. The local plans HEAD was `b9e69df53128378303a51e003154ed4b3851a0ff`. Only the earlier report and build evidence differed under X359 from the requested revision. I used BASE as the negative control and applied the stop after implementing the two forms and guard routing. No threshold, seed, law, floor or gate was changed.

The supplied script uses `ref9.new` for estimated probabilities, `addform.Cof` with nearest indices for declared probabilities, and the initial arrays of each fit. It compares first-order curves before leverage, dividing each discrepancy by the reference column's sample SD over √n. Each primary group has five binary draws per law with cubic regressions, seeds [0…4, 1000]. The extra group uses [0…4, 300].

| Group | Point failures | Curve failures | Max point gap in SE | Max row gap in SE |
| --- | ---: | ---: | ---: | ---: |
| Ordinary control | 0/25 | 0/25 | 4.39e-11 | 6.58e-10 |
| Declared | 0/25 | 0/25 | 4.41e-11 | 6.54e-10 |
| Estimated primary | 0/25 | 1/25 | 7.75e-11 | 3.19e-8 |
| Estimated extra | 1/5 | 1/5 | 2.44e-7 | 3.82e-5 |

The earlier BASE comparison failed all 25 primary guarded draws of each form for both point and curve. The new fit passes the active-bound case `two` [0, 1000] and the interior case `trial` [0, 1000]. There were 110 FutureWarnings.

On the failing primary draw the first targeted predictions agreed within 3.34e-16. The cubic predictions after undoing centering differed by up to 2.65e-10. Both tilts kept five directions. Their maximum scores on the span were 4.35e-17 and 1.69e-17. The tilted probabilities differed by 1.80e-10. A logit round trip of the initial predictions moved the reference curve by 1.05e-7 SE. Replaying the library tilt reproduced its probabilities exactly on all three diagnostic draws. Holding that tilt fixed reduced the primary and extra curve gaps to 1.12e-9 and 3.59e-12 SE. This diagnostic isolates sensitivity to the tilt and cannot substitute for the failed independent comparison. I found no build defect explaining the miss.

## Section 3 on BASE

Plan rev 5 at `c230462fe465b1a89f5050e283d5214860186e1c` cites library `3e2fe8ff7`. Both library worktrees were at `fcae02df915bfdb07c1e94d8c87d6d709453331f`. The working branch was `codex/x359`. Paths below are under `src/cleverly`. Locations without an arrow retain their earlier meaning and location unless noted.

| Item | BASE location and meaning |
| --- | --- |
| 3.1 | In `estimators/tmle.py`, `_retarget_detailed` resolves group bounds at 10062 → 10143 and dispatches at 10081 → 10162. `_solve` 11031 → 11118, `_solve_rows` 11349 → 11436. Same dispatch and ordinary solve. `_solve_reduction` is at 11294. `estimators/drtmle.py` has the refit closure in `_reduction` at 1441. `estimators/targeting.py` has `_Companion.slabs_of` at 1738 and `outcome_carry` at 1803. |
| 3.2 | `estimators/reduced.py` has `fit_reduced` at 471, column dispatch at 1005, foldwise, pooled and slab predictions at 1167, 1252 and 1320. No nearest-index rule. |
| 3.3 | `inference/influence.py` has `effect_modification_coefficients` at 7253 → 7272. Corrections still enter only the curve. In `estimators/tmle.py`, `_estimates_for` at 11743 constructs `TargetContext` at 11849 and passes corrections at 11781 → 11867. The call in `targets/base.py` moves 665 → 667. X345 added `outcome_arms` and changed downstream cell checks. |
| 3.4 | `estimators/targeting.py` has `needs_reduction` at 1560, `_reduction_submodel` at 1977 with the raw-basis override, `solve_with_reduction` at 1994 and the initial floor at 2286. The projection still alternates. `fluctuation/mechanism.py` has `solve_bounded_mechanism` at 644. |
| 3.5 | `fluctuation/_span.py` and `solve_projection_once` are proposed additions. `fluctuation/reduced.py` has `reduced_mechanism_covariate` at 206. No change to the original score columns or rank checks. |
| 3.6 | `estimators/targeting.py` has `ReductionFluctuation` at 1421. Mechanism, trace and exit still describe the alternation. The three proposed fields are absent. |
| 3.7 | `estimators/reduced.py` has `_replace_families` at 158, `ReducedSet` at 187, `__post_init__` at 237, `bounded_gr1` at 286 and full and slab construction at 875, 901 and 923. It still requires all three arrays. |
| 3.8 | `estimators/tmle.py` has `correction_parts` at 12575, near the plan's 12486 anchor. `inference/influence.py` has `reduced_correction_parts` at 6444 → 6463. Same reported mechanism for divisor and residual. |
| 3.9 | `validation/drtmle.py` has `correction_check` at 638 and `_term_rows` at 887. `validation/score.py` reads reductions at 775, 852, 914 and 1126 and builds correction rows around 1149. `validation/_score_summary.py` at 581 and 605, `_summary/vocabulary.py` at 1511 and `estimators/_method_summary.py` at 720–825 still describe solved or unsolved terms. X345 changed the subsequent support verdict. |
| 3.10 families | In `estimators/drtmle.py`, `_plan_extras` 1247, `_fit_reduced` 1601 with resolution at 1627 and `kept_roles` at 1641, `_fit_reduced_at` 1660 and `_refuse_classifier_regression_slots` 1882 retain the old families. `_support.py` has `_in_sample_learners` at 2286 and `_fixed_basis_transforms` at 2131. |
| 3.10 guard | `estimators/drtmle.py` still uses the declared guard in `_uses_corrections` 839, `_inference_status` 842, `_foldwise` 905, refusals 914 and 931, `_reduction_configuration_refusal` 938, `_nuisances` 1093 and `_reduction` 1441. The corresponding hooks are in `estimators/tmle.py` 2552 and `estimators/iptw.py` 1082. The flag at 5593 feeds `assessment.py` 1523 and 1824, `sensitivity/positivity.py` 1478 and `sensitivity/_tilt_targeting.py` 423. |
| 3.10 labels and records | `_support.py` 2888–2892 reads the declared guard and fold mode. `_support_families/_build.py` 75–77 retains the arm-mean default and `_projection.py` 405 and 415 hold the two existing rows. `ReducedFit` and `describe` are at 254 and 308, guard text and note at `estimators/_method_summary.py` 720–729, `GUARD_SENTENCES` at 4367, `validation/_fit_record.py` 493, `validation/_learner_assessment.py` 477–479 and `effect_modification.py` 280. `group_clipping` at 1233 checks the record at 1262. `inference/replicate.py` 560 and `validation/score.py` 1126 still branch on record presence. |
| 3.11 | `estimators/drtmle.py` has `projection_refusal` at 457, class documentation at 532, settings validation at 1010 and `_check_drtmle` at 1743. Existing refusal order remains ratio, bivariate, missing outcomes, strata, then one-step or evaluation. The proposed option refusals are absent. |

**X345 and status order.** The precedence table did not change. Withheld statuses win over shown ones. Among the relevant statuses, reduced regression precedes estimated weights, then constant arm, then separation. `bounded_status` preserves an existing withholding and checks a constant cell before range. X345 extended the check to continuous outcomes, uses positive-weight scored rows and a tolerance of eight machine epsilons times the outcome scale, and tracks which arms a coefficient reads. The checks at `tmle.py` 11921–12029 include the saturated modifier scan at 12956. `_score_equations` at 1508 filters constant-cell scores before `score_verdict_support`. `_support.score_reason` now reports the largest absolute ratio and its name.

**X366.** Commit `0a4e337e2` is separate from BASE. It adds fold checks in `_repeat_draws` and `_retarget_detailed` before group bounds, changes the fold report, `_submodel` and `_average_over_folds`, and tracks weightless bootstrap failures in `_run_draws`, `BootstrapResult` and `derived_bootstrap`. DRTMLE already refuses fold targeting and CV evaluation at `drtmle.py` 1074. Its foldwise reduced learners are a separate route. No X366 status change applies on BASE.

## Files changed

Under `tmle/src/cleverly` the shared edits are in `estimators/tmle.py` (`_uses_corrections`, `_fit_single`, `_retarget_detailed`, `_solve`, `_solve_reduction`, `_solve_rows`, `_estimates_for`, `correction_parts`), `inference/influence.py` (`reduced_correction_parts`, `effect_modification_coefficients`) and `_support.py` (`_in_sample_learners`, `point_key`). No edit to `inference/bootstrap.py`, `inference/results.py` or the projection study page.

- Solver and fit changes cover `estimators/drtmle.py`, `estimators/iptw.py`, `estimators/reduced.py`, `estimators/targeting.py`, new `fluctuation/_span.py` and `targets/base.py`.
- Routing and labels cover `_support_families/_projection.py`, `effect_modification.py`, `inference/replicate.py` and `sensitivity/positivity.py`. The continuous support row remains unlicensed. Declared probabilities leave out equation (10). A wrong declaration is not repaired.
- Reporting changes cover `_summary/vocabulary.py`, `estimators/_method_summary.py`, `validation/_fit_record.py`, `validation/_learner_assessment.py`, `validation/_score_summary.py`, `validation/drtmle.py` and `validation/score.py`.
- Under `plans/rows/X359` I updated `build-report.md`, saved the prior comparison as `evidence/build/comparison-base.txt`, refreshed `evidence/build/comparison.txt` and added `evidence/build/stages.py` and `stages.txt`. The earlier mapping and comparison scripts remain in place. No commit or push.

## Section 4 and bit-for-bit checks

Only the reference comparison ran. The stop came before test edits. No mutation was applied and no shared test changed.

| Check | Mutation or comparison | Result |
| --- | --- | --- |
| Reference | Omit C from both outputs, reverse one arm, change outcome scale | Unmutated results above. Mutations unrun |
| Wrong nonzero reduction on an exact law | Omit C separately from point and curve | Unrun |
| Ordinary targeting and residual | Stopping, step bound and iterate choices | Unrun |
| Nearest index and recoding | Predict directly, clip index to range, clip values to targets | Unrun |
| Collinear columns | Remove span step | Unrun |
| Logit stability | Restore alternation | Unrun |
| Equation (10) | Compare guards, folds, weights, summaries and estimated scores | Unrun |
| Index | 0.25 against 0.20 and 0.30 | Unrun |
| Learners and labels | Slot refusals, counts, tree, spline and cubic | Unrun |
| Correction checks | Signed 0.02 identity and collinear scores | Unrun |
| Routes | Leave-two-out floor, bounds, refits, replays, saved results and sensitivity | Unrun |
| Unaffected fits | BASE estimates, standard errors and intervals bit for bit | Unrun |

The ordinary control is a tolerance check only. No bit-for-bit claim follows. The code remains provisional, including guard records, status and support behavior on untested paths. Section 7 documentation and docstrings, study checks, joint control mutation, smokes, planted shift, runner brief, test selection, memory and reviewed-function checks, static tier, lint, mypy and paired pytest runs were not reached. No pilot, full probe or declared run took place. No absent study file affected the gate.

## Commands and last lines

| Command | Last line or outcome |
| --- | --- |
| `git -C tmle rev-parse HEAD` and `git -C base rev-parse HEAD` | `fcae02df915bfdb07c1e94d8c87d6d709453331f` |
| `git -C plans diff --name-only c230462f HEAD -- rows/X359` | `rows/X359/evidence/build/x366.txt` |
| `git -C tmle rev-parse codex/x366` | `0a4e337e240c900744cf2e361f07414d3922598d` |
| Source-only `git diff -U0 3e2fe8ff7 HEAD -- src/cleverly` and site searches | Mapping above, earlier `sites.txt` ends in `src/cleverly/fluctuation/reduced.py` |
| From tmle, `python -m ruff format (git diff --name-only -- src) src/cleverly/fluctuation/_span.py` | `11 files reformatted, 9 files left unchanged` |
| `compare.py` with the supplied interpreter, twice | Both ended in `STOP`, exit 1 |
| `stages.py` with the supplied interpreter | `roundtrip Q build vs reference 3.921543000187159e-12 7.041972645589817e-10` |
| `git -C tmle diff --check -- src` | No output |
| `git -C tmle status --short -- src` | `?? src/cleverly/fluctuation/_span.py`. Git warned it could not read the global ignore file |

Both numerical scripts verified `tmle/src/cleverly/__init__.py`. The comparison recorded Python 3.13.7 and NumPy 2.5.5.
