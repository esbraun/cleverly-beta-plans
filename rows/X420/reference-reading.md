VERDICT: not clear — 0 blockers, 1 major, 2 minors

9a72b6c8 fixes the reported double count. A separate public replay still counts the same variance twice on both revisions.

## Findings

- **Major, pre-existing** — `src/cleverly/inference/influence.py:3020-3039,5290-5310,6343`. Take the median of three identical test differences and call `interval_reference(m, components=(a,b))` with their original arms. The arms match the point and curve. The stored variance already includes the hidden variance H. Reattaching the arms adds H again, moving variance from .0034478783 to .0041062612 and returning [.389182, .647232]. The median has no `_contrast`. Its own identity interval is [.404914, .635086]. Reject component overrides when `_split_added` is true. Add this regression case. No internal caller supplies those arms.
- **Minor** — `src/cleverly/inference/influence.py:5219-5221,6385-6391`. The new SE instruction misses repeat medians. For three identical shared ratios, passing the unsupplemented log SE .116604 gives [1.808257, 2.901613] instead of [1.776270, 2.952070]. Specify that the SE must include additions already pooled across splits (.125256 here). Exclude only a supplement the rule applies separately.
- **Minor** — `tests/unit/test_policy_ratio_interval.py:218-224`. The regression test passes when the fix runs only at the original point with no supplied SE. Add a changed point and SE and check both limits against the calculation below.

## 1. Independent 95% limits

`tests/unit/test_asymmetric_default.py:65-84` and `tests/unit/test_correlated_contrast_interval.py:103-109` give .92 − .40 = .52. With seed 1 skip 100 common normals, then center the difference of the next two blocks scaled by √.0736 and √.24. Call it u and set Q = Σu².

The hidden-outcome records have 50 zeros per arm. The upper unseen probability p solves (1−p)^50 = .025. Policy mass differences are ±.5, so with z = Φ⁻¹(.975), H = 2 × (.5p/z)² = .0006583829.

V = Q/(100×99) = .0027894955. The degrees of freedom are 2Q²/Σ(u²−Q/100)² = 94.02205, giving t = 1.985517. Acceleration Σu³/(6Q^1.5) = −.00644503 gives shift c = (2z²+1)×acceleration = −.055962.

Only the lower side widens. Adding √(V+H) × [−t+c, t] to .52 gives **[.400127, .636587]**. Both revisions give this for `e.ci`. Explicit `psi=.52` on 584db511 gave **[.389182, .647232]**, exactly the result with V+2H.

## 2. Replacement and mutation

Explicit `psi` bypasses the own-interval shortcut at `influence.py:5283`. The fitted difference holds a dormant record. After folding H into variance and switching on skew, clearing that record prevents `__post_init__` at line 3005 from applying it again.

Deleting line 5307 in memory fails the new test. Clearing only when `point == estimate.psi and std_error is None` passes it but gives [.150666, .504418] when both inputs move.

Replacing .52 by the new point and V by the supplied SE squared gives the limits seen on 9a72b6c8 for `psi=.33` alone [.210127, .446587], `std_error=.08` alone [.348487, .686812], and both **[.158487, .496812]**.

## 3. Other routes

I found no second internal route combining a live `_contrast` with an already supplemented variance. Shared ratios and log maps retain the record and apply it once. Ordinary repeat replay carries no record. One-decision additions enter before pooling. Multi-decision flags travel separately (`influence.py:2977-2979,6343-6391`).

[The script](evidence/reference-reading/check.py) checked direct and bound replay, medians, ratios, log maps and plot limits (`plotting/_core.py:1829-1839`). Tests exercised weighted bound replay, tilt by gamma, repeated tilt, saved results, covariance and bands (`test_correlated_contrast_interval.py:663`, `test_policy_ratio_interval.py:546-591,653,729,1062`).

Tilt reads the retargeted estimate's own CI (`sensitivity/missingness.py:853-873`). Bands separate curve standardization from displayed spread (`inference/multiplier.py:1527-1557`).

## 4. Caller contract

For this single difference pass √V ≈ .052816. Passing `e.std_error` includes H already and reproduces the bad limits even on 9a72b6c8. The median exception above makes the new sentence too broad.

The only production calls are `sensitivity/_limits.py:50,54`. Both forward options unchanged. The withheld-status and range-edge fallbacks change the estimate without adding variance. Line 170 uses the bounded mean's own error.

`sensitivity/omitted_variable.py:3890-3901,4056-4098` uses estimate plus signed bias curves, fold covariance where applicable, repeat displacement and leverage. `sensitivity/marginal.py:1646,1862-1887` uses endpoint curves, repeat displacement and leverage, keeping ratio errors on the log scale. Neither feeds a supplemented SE back. No mismatch found for their supported targets.

## Commands and limits

- `python $check` (`$check` points to `rows/X420/evidence/reference-reading/check.py` in plans) ran from each library root with its own src and root on PYTHONPATH. Both verified `cleverly.__file__` and ended `checks complete`.
- `rg -lw 'interval_reference|_contrast' tests -g 'test*.py'` found 30 files. `python -m pytest -q -n 2 --dist loadgroup -p no:cacheprovider --basetemp=<fresh tmp child> --tb=line` on 25 full files ended `4 failed, 2073 passed, 1 skipped, 339 warnings in 273.99s (0:04:33)`.
- All four failures were in `test_asymmetric_audit.py`. `git ls-files -t` confirmed S for `tmle3_stratified/interval-audit.parquet` and `ltmle/property-replicates.parquet` under `tests/canonical`. Leave those to CI.
- Same pytest command with `-k` on selected cases in `test_{hazard_mtp_study_design,hazard_time_varying_study_design,ltmle_competing_method_study,ovb_limit_plain_design,sensitivity_limit_causes}.py` ended `45 passed, 9 skipped in 36.25s`. I limited these files to avoid registered draws. The hazard pilots were absent. No study reruns or full suite.
- Installation-dependent checks in `test_package_metadata.py`, `test_plotting_diagnostics.py` and `test_refute_checkpoint.py`, plus `test_method_evidence.py`, remain for CI.
- `python -m ruff check --no-cache .` ended `All checks passed!` and `python -m ruff format --check --no-cache .` ended `4132 files already formatted`. The evidence script also passed lint.
- In plans, `python tools/plans_check.py` ended `plans-check: 1 error(s), 5 warning(s)`. X352 is closed, so the requested folder lacks `row.md`. Five archive commits were unavailable. I left the row closed.
