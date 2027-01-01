# X385 transform loss
**Open questions** — None for the refusal. Point-fit support labels agree (`experimental`), but the delayed call retains a different explanation of the input’s provenance. The longitudinal records agree.

## Changes from ed1d27b3
- `src/cleverly/inference/influence.py:3002–3008,6265–6268` uses the saved level refusal only when the difference still supplies inference. Split means and medians apply it before combining statuses.
- `src/cleverly/inference/results.py:289,1792` applies the same rule to user functions and transforms. Lines 1715–1718 correct the claim of identical support records.
- `src/cleverly/estimators/tmle.py:12806` applies it when embedding a stratum’s curve in the full sample. BASE dropped the addition and exposed an interval there.
- `tests/unit/test_constant_level.py:1988–2175` adds the fits and regressions. No existing threshold, seed, floor or label changed.

## Paths
On BASE the rule difference carried 0.0000081969162 added variance. The delayed log transform dropped it and reported a 90% interval of [0.174620, 0.225267]. Both calls now withhold that interval.
For rule and stochastic policy, **held** means `constant_arm_cell_plugin`. For the longitudinal rule it means `constant_node_plugin`. D is the positive difference, T is log, and direct T is `f.contrast(diff, names, gradient=g, transform=T)`.

| Path | BASE → patch | Direct comparison |
|---|---|---|
| T after D, after save/load, or twice | Interval with zero addition → held on all three | Direct T held |
| T after point retarget or longitudinal bound replay | Interval → held | `smooth_contrast(..., transform=T)` on replayed means held |
| Three-repeat fit, direct or delayed T | Held → held | Repeated `f.contrast(..., transform=T)` held |
| `median_estimates` of restored inputs, then T, or `median_derived` mapping each draw | Interval → held | Direct T and repeated fit held. One-draw identity preserves D |
| Mixed split mean, restored input last (synthetic control) | Interval → held | Restored first held both times |
| Embedded stratum difference and 100× it | Interval → held | Direct subtraction and scaled subtraction of stratum means held |
| Difference of differences, square, 100× D, linear sum | Held → held | Direct scaled or squared function of means held |
| Separate score refusal, transform / user function | Separate / level → separate / separate | Input `separated_score_plugin` |
| `ratio()` RR and OR on means / difference input | Held / ValueError → same | Direct ratio of the two levels, either order |
| Joint band on D / delayed T / median | Refused / allowed / allowed → all refused | Direct T excluded, explicit band raises `CapabilityError`. Median band refused both times |
| Bootstrap diagnostic on delayed T or median | False → true | Direct T and D diagnostic |
| `interval_reference` on D or moved point | Same spread → same spread | D’s own SE, including the addition |

## Regression mutations
All 15 cases passed on the patch. Each failed under its listed mutation. All 11 defect cases failed on BASE. Names below follow `test_level_pair_`.
- `transform[True]` (rule, coin, long), `transform_saved`, `transform_retarget`, `transform_draws`, `transform_band` — copy `estimate.inference` in `transform_estimate` and ignore `_level_loss`.
- `transform[False]` (rule, coin, long) — discard the mapped addition. Unmutated calls agree on positive addition and limits.
- `transform_separate`, `contrast_separate` — prefer the saved loss unconditionally in each reader.
- `median`, `split_mean` — skip the restored-input check before pooling. `embedded` — copy `estimate.inference` when embedding the stratum.

## Checks and limits
- [Evidence and commands](evidence/transform-loss/checks.txt) — `transform.py base` failed on rule, coin and long. `transform.py tmle` ended with `transform statuses agree`.
- `readings.py` matched byte for byte across 42 fits and reloads, 450 readings including 20 restored differences. Compared point, variance, addition, curve, limits, status, label, support reason and warnings. `controls.py` matched another 22 stored readings across four fits, including pooled and no-hit stratum differences.
- `git diff -U0 9a72b6c8 c285abc5 -- src tests/unit` showed one file in common with `codex/interval-reference`, `src/cleverly/inference/influence.py`. Its lines 5191–5193, 5219–5221, 5240–5241 and 5284–5288 do not overlap our two ranges above.
- `pytest -q -n 3 --dist loadgroup` on 45 modules — 4,623 passed. Final `-k` selection of eligible `level_pair` tests — 25 passed.
- `CLEVERLY_TEST_TIER=static pytest -q -n 3 --dist loadgroup tests/unit` — 15 failed, 12,372 passed, 1 skipped. Known failures were 13 Bash launches in `test_ci_scope_sites.py` and two absent-data failures in `test_red_cell_ledger.py`.
- `ruff check .` — All checks passed! `ruff format --check .` — 4133 files already formatted. `mypy` — 2 errors in 1 file, both reproduced on BASE at `src/cleverly/estimators/iptw.py:2025,2034` (pair versus triple).
- `python tools/plans_check.py` — 0 errors, 5 archive warnings. No study or registered draw. Excluded `test_level_pair_reader`, `test_level_pair_whole_family`, two registered band tests and one blip draw.
- Left full-checkout evidence including `test_method_evidence.py` and installed-package checks in `test_package_metadata.py`, `test_plotting_diagnostics.py` and `test_refute_checkpoint.py` to CI.
