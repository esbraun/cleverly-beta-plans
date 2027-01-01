VERDICT: clear — 0 blockers, 0 majors, 0 minors

**1. The scale matches main exactly.** All ten five-fold LTMLE cases agreed with main on ea5f5ec6 and 1235b049. Universal agreement across estimators is false because stacked g-computation deliberately scores different rows. No fix is indicated.

In `src/cleverly/longitudinal/sequential.py:5291–5309` on main and `:5341–5359` on ea5f5ec6, survival, binomial, simulation, missing steps and hazard fits return false before rounding. Both read the actual horizon outcome.
Main takes the maximum absolute outcome over rows uncensored through that horizon with weight > 0. The helper in `src/cleverly/inference/influence.py:1915–1923` does exactly that on float outcomes. Weight magnitude never scales an outcome. Both start the maximum at zero.
Both require a nonempty scored set with range ≤ 8 × float epsilon × that maximum. At scale zero only exact equality passes. For ordinary fits, `sequential.py:5293–5304` adds the same horizon training mask and nonzero clever covariate as main.

**Fits.** I means `influence_curve` with inference, C means `constant_node_plugin` withheld, O means `out_of_range_plugin` withheld. Triples give always, never, then always minus never. The 306 never rows had no level hit. The other arm had outcomes 0.9 and 1 unless noted.

| Input | Main d876936250 | Parent 45ef1684 | Fix ea5f5ec6 | Head 1235b049 |
|---|---|---|---|---|
| Never spread 1e-15 | ICC | III | ICC | ICC |
| 1e-13 | III | III | III | III |
| 1e-10 | III | III | III | III |
| 1e-13, 30 unscored outcomes at 90 | ICC | III | ICC | ICC |
| Same 30 with weight 0.01 | ICC | III | ICC | ICC |
| Same 30 with weight zero | III | III | III | III |
| Same 30 censored, outcomes missing | III | III | III | III |
| Never exactly zero | ICC | ICC | ICC | ICC |
| All zero, Gaussian | CCC | CCC | CCC | CCC |
| All zero, automatic binomial | OOO | OOO | OOO | OOO |
| Stacked, flat scored rows | I | C | C | C |
| Stacked, noise in one level | I | C | C | C |
| Stacked, noise in both levels | I | I | C | C |

**Why stacked differs.** At `sequential.py:5299–5300` and `longitudinal/baselines.py:302–303`, X385 uses the final regression multiplier as specified in `rows/X385/plan.md:82–85`. Main scores all 400 rows here. X385 excludes 50 zero-multiplier rows with outcome 10 from the spread, while keeping them in the scale.
With noise in both levels, the other 350 outcomes near 2 span 1.02e-14. This exceeds the parent's tolerance at scale 2 but fits the restored tolerance at 10. Neither level triggered X385. Main saw a spread of 8. With noise in just one level, the other level independently withheld inference on X385.

**2. Yes.** `sequential.py:5307–5338` still uses scored outcomes for the varying-outcome level check. All 20 selected cases in `tests/unit/test_constant_level.py` passed on parent, fix and head. At lines 66–73, LTMLE, SDR and IPSI withheld the affected mean and contrast, then released both after one outcome changed.

**3. Yes.** A scratch copy of `tests/unit/test_constant_arm_any_outcome.py:412–421` failed at line 421 on the parent, which lacks exactly the four-line replacement. All three estimates supplied inference. Only always supplied it on fix and head.

**4. Yes.** The merge retained the function and test unchanged. At `tests/unit/test_few_cluster_point_estimands_record.py:71–78,299–303`, X392 limits SE exceptions to `RATIO_KINDS` (msm_log and msm_logit), with 144 SE and one paired exception. X385 checks both against `_MEASURED_POINT_FLOORS`. The verdict comparison remains. All five affected record tests passed.

**Commands and last lines.** Each tree used its own src and root, a fresh interpreter and a checked `cleverly.__file__`.
- `git show -s --format='%h %p' 1235b049` → `1235b049bf ea5f5ec6bf d876936250`. Path-limited diffs against both parents confirmed the resolution. `git diff ea5f5ec6 1235b049 -- src/cleverly/longitudinal/sequential.py tests/unit/test_constant_arm_any_outcome.py tests/unit/test_constant_level.py` → empty.
- `python -W ignore rows/X385/evidence/scale-reading/fits.py` per tree → final `stack-both` statuses in table order were `influence_curve/1`, `influence_curve/1`, `constant_node_plugin/0`, `constant_node_plugin/0`.
- `python -m pytest -n 2 -p no:cacheprovider --basetemp <fresh-dir> -q --disable-warnings` with selected test IDs. Parent rounding → `1 failed in 7.40s` as expected. Parent level tests → `20 passed, 19 warnings in 10.32s`.
- Fix with level, panel, clever covariate, rounding, weight and carried-outcome tests → `32 passed, 29 warnings in 11.02s`. Head adding the five record tests → `37 passed, 29 warnings in 24.26s`.
- `python tools/plans_check.py` → `plans-check: 0 error(s), 5 warning(s)`. Five archive commits were unavailable.

**Limits.** I checked stored few-cluster results only. I skipped registered draws, including the two level-pair tests that use them. No selected test lacked study files.
