# X359 build report

## Open question

**Should section 2a.4 gate the new implementation after section 8 steps 1–3, with BASE serving as a negative control?** The requested pre-code gate failed. I stopped before changing the library. BASE still calls the alternation. The references compute the proposed estimators. This result establishes a difference on BASE and says nothing about whether a new build would pass.

Reproduce from the workspace in PowerShell with the supplied environment.

```powershell
& ./plans/rows/X359/evidence/build/check.ps1
```

## Reference result

The limit was **1e-8 SE**. Each row below covers five draws of each of `trial`, `strata`, `score`, `two` and `strong`, with binary outcomes, cubic reductions, 1,000 rows and seeds `[s, 1000]` for `s = 0…4`. A failure means at least one coefficient exceeded the limit.

| Fit | Point failures | Curve failures | Max point gap in SE | Max row gap in SE | Max RMS gap divided by √n in SE |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ordinary control | 0/25 | 0/25 | 4.39e-11 | 6.58e-10 | 2.71e-12 |
| Declared, both guards | 25/25 | 25/25 | 1.1773 | 299.74 | 0.5213 |
| Estimated, both guards | 25/25 | 25/25 | 2.3817 | 2316.38 | 3.9820 |

On `two`, seed 0, the declared point gaps were 0.3054, 0.4584 and 0.0346 SE. The estimated gaps were 0.1783, 0.8731 and 0.5630 SE. Two rows hit the bound after the tilt and the reference score was 1.49e-16. On `trial`, seed 0, no row hit the bound and the estimated point still missed by up to 0.1873 SE. All 25 primary reference tilts converged.

No primary draw started outside the bounds. Five extra estimated draws of `two` at 300 rows used seeds `[s, 300]` for the same five values of `s`. Seed 1 had three raw probabilities outside, 21 at the bound after targeting, a reference score of 1.52e-14 and a point gap of 0.8768 SE. Seeds 0 and 2 returned a false convergence flag with scores of 1.91e-3 and 2.61e-12 respectively. Neither is needed for the finding. The run recorded 112 warnings across fits, of types `ConvergenceWarning` and `FutureWarning`.

## Reference choices and departures

- I followed the explicit pre-code stop. Section 4 also lists this comparison as a build test. No section 8 implementation step ran.
- `evidence-check/ref9.py` implements only the estimated form. I captured `D` and `Mi` at the return of `new` and applied its coefficient map and outcome scale to the curve. For declared probabilities I used `evidence/addform.py` with its nearest-index option `n` and the section 2 formula. The ordinary control sets the correction to zero.
- I used the initial arm predictions, propensity and outcome scaling from each library fit and `tests.conftest._first_order_curves`. The denominator was each reference curve's sample SD divided by √n. The table gives both the largest absolute row discrepancy and the RMS discrepancy divided by √n, each in those units. I did not compare leverage-adjusted standard errors. The ordinary point result is of the same order as the review's 3.5e-11 SE check.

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

**X366.** The branch advanced during inspection. Commit `0a4e337e2` is separate from BASE. It adds fold checks in `_repeat_draws` and `_retarget_detailed` before group bounds, changes the fold report, `_submodel` and `_average_over_folds`, and tracks weightless bootstrap failures in `_run_draws`, `BootstrapResult` and `derived_bootstrap`. DRTMLE already refuses fold targeting and CV evaluation at `drtmle.py` 1074. Its foldwise reduced learners are a separate route. No X366 status change applies on BASE.

## Files and commands

Only `plans/rows/X359/build-report.md` and the following files under `plans/rows/X359/evidence/build/` were written. No shared function, test, support label or library file changed. No commit or push.

| Command | Output and last line |
| --- | --- |
| `git -C plans rev-parse HEAD` | `c230462fe465b1a89f5050e283d5214860186e1c` |
| `git -C base rev-parse HEAD` and `git -C tmle rev-parse HEAD` | `fcae02df915bfdb07c1e94d8c87d6d709453331f` |
| `& ./plans/rows/X359/evidence/build/check.ps1` | Source-only diff and searches in `sites.txt`, last line `src/cleverly/fluctuation/reduced.py`. Invokes `compare.py` with `env/Scripts/python.exe`. Import verified as `tmle/src/cleverly/__init__.py`, Python 3.13.7, NumPy 2.5.5. `comparison.txt` ends in `STOP`, exit 1. |
| `& ./plans/rows/X359/evidence/build/overlap.ps1` | `x366.txt` ends in `@@ -2523,0 +2524 @@ def derived_bootstrap(` |
| `git -C tmle status --short --untracked-files=no` | No tracked changes. Git warned that the global ignore file was inaccessible. |

## Checks not reached

Only the section 4 reference comparison ran. No mutation was applied. The stop preceded the joint omission, arm sign and outcome scale mutations, the exact-law point-only and curve-only omissions, both nearest-index alternatives, target clipping, removal of the span step and the alternation mutation. The ordinary control does not establish bit-for-bit equivalence of targeting or unaffected estimates, standard errors and intervals.

No guard, learner, label, identity, route, replay, saved-result, memory or reviewed-function tests ran. No static tier, Ruff, mypy, BASE test comparison, documentation build, study checks, control mutation, smoke, planted shift or runner brief followed the stop. No pilot, full probe or declared run took place. No absent study file affected the pre-code comparison.
