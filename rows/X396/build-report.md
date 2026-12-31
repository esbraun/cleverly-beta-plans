# X396 and X384 build report

## Open question

**Should §5 use 253 registered studies and 430,648 table rows for BASE, keeping the same 20 candidates?** The required inventory stop fired before the red tests. Both rows remain open.

The only new registration is `msm-cumulative-bound` at `tests/studies/evidence/registry.py:777,1232`. Its `c4_open` study contributes 1 summary, 42 property, 1 performance and 0 equivalence rows. Neither the source nor table filter selected it. No prior study disappeared or changed row count, module count or candidate tags.

| Inventory | Rev 2 | BASE |
|---|---:|---:|
| Registered studies | 252 | 253 |
| Table rows | 430,604 | 430,648 |
| Candidates | 20 | 20 |

[Reproducer](evidence/build/check.py) runs the reviewed inventory with its output redirected beside the script. [Comparison](evidence/build/check.txt), [full inventory](evidence/build/inventory.txt) and [independent table count](evidence/build/tables.txt) are saved. To reproduce from the workspace root with the supplied interpreter, bytecode off and one numerical thread, run

```powershell
$env:PYTHONPATH = "$(Resolve-Path base/src);$(Resolve-Path base)"
python plans/rows/X396/evidence/build/check.py
python plans/rows/X396/evidence/build/tables.py
```

## Scope and departures

Both worktrees resolve to `aa07f60949df2b08d2d32ab7ac6a0d887ed4a542`. Plans are at `0ce48ed6`. I followed the step 0 stop and made no statistical decision. Only this report and its five evidence files were added. No library, test, study, recorded result or library documentation changed. No X352 edits or functions jointly edited with X395. The planned overlap with X395 includes the estimate fields, `median_estimates`, `interval_reference` and the stratum rebuild in `AdaptiveIPTW._assemble`.

## What BASE already implements

References below are relative to `src/cleverly`. This is a source comparison for §§2, 2a and 3. No fit results were inferred from it.

| Functions and lines | BASE behavior and remaining work |
|---|---|
| `estimators/iptw.py:755–792,1472,1575,1713` | `_specs`, `_solve_key` and `_retarget_detailed` supply the keys. `_ht_terms` selects initial arrays for one-step and fitted arrays for targeted. `_residual_parts` sums residuals by owner. The new credit needs the two signed loads by observed level before squaring. |
| `estimators/iptw.py:1109–1165,2044–2120,2324–2370` and `targets/builtin.py:708–760` | Preserve `_has_known_keys` and `_inference_status`. X352's `_assemble.with_records` builds arm and natural-course records for par/paf. `_level_per_code` and `_difference_against_reference` identify the regime outputs. `_leveraged` finds shared followers within scope and still gives the omission reason. Separate regime records and checked reasons remain to build. |
| `inference/_hidden.py:64–164,218–274` | `PolicyRecord.compatible/shared/identical` serve ordinary policies. `_gap` uses relative 1e-12. `_cuts` calls `_reach` with relative 1e-9 ties. Only AdaptiveIPTW prediction cuts would add the absolute 1e-10 tolerance. No zeroing. |
| `inference/_hidden.py:275–576` and `inference/results.py:1121–1198,1311–1445` | `smooth_contrast` passes scaled slopes to `policy_contrast`. `hidden_variance`, `_groups`, `_factor_groups`, `_factor_gaps` and `_shared_views` already carry signed slopes. `attributable` uses `observed_variance` for natural-course comparisons. Preserve these solves and `withhold_tilt`. Custom regime subtraction needs its own scope, slope, point and curve checks. |
| `inference/influence.py:2947–3047,3236–3324` | `__post_init__` checks X352 contrasts before the bounded-difference guard. `_apply_bound` subtracts node credit and gates several decisions. `_difference_arms`, `_mover_arms` and `_takes_skew` already distinguish shared and disjoint arms, including MOVER at .3 for eligible disjoint arms. A checked regime pair needs a separate path even at zero addition. |
| `inference/influence.py:2977–2979,5974,6007,6340–6397` and `inference/results.py:878,1997–2013` | After status reconciliation, `median_estimates` and one-name `median_covariance` use `_median_adjusted_variance` with `_split_variance`. The latter omits several-decision additions. Joint `estimate_covariance` already adds on the diagonal before ordering. The median carries `_split_added`, tilt and flag decisions but takes only unanimous explicit skew. Complete variance, implicit skew and a separate base are pending. |
| `inference/influence.py:2896–2915,3553,4217,4948` and `inference/multiplier.py:1537,1869` | `variance_source` and `to_dict` read median provenance. `_bootstrap_std_error`, `apply_leverage` and direct `_critical_std_error` lack the separate base. `median_bands` reads splits. |
| `inference/results.py:1107–1119,1794,1931–1945,2795,3127–3134` | `as_reported` and `median_derived` handle draw support and restamping. `_input_reason` can return unchecked before the loss notice. `median_derived` counts supplemented draws. `derived_bootstrap` and `attach_bootstrap` already read both markers. The two subtractions in §4E still need testing. |
| `inference/influence.py:2430,5299–5306` and `inference/results.py:1686–1778` | `_PolicyInterval.mapped` scales variance terms by slope squared. `interval_reference` transports implicit skew additions once. A regime endpoint would need to clear pair context. Both known `transform_estimate` faults remain. A pooled median's variance is rescaled without carrying its split markers, and a second transform multiplies the already mapped curve by another slope. |

The shared reducer also reaches `estimators/base.py:1717`, `estimators/tmle.py:7053,7094`, `longitudinal/estimator.py:10331,17053`, `longitudinal/structural.py:2397` and `sensitivity/{_derived.py:73,missingness.py:984,positivity.py:1782}`. X352's separate `tests/studies/policy_ratio_interval.py:611,648–653` exercises repeats and a median control outside the registered inventory.

## Checks and limits

| Command | Last lines |
|---|---|
| `git -C tmle rev-parse HEAD` and `git -C base rev-parse HEAD` | Both returned `aa07f60949df2b08d2d32ab7ac6a0d887ed4a542` |
| `python plans/rows/X396/evidence/build/check.py` | `BASE 253 430648 20`, `changed msm-cumulative-bound None 44 []`, `removed []` |
| `python plans/rows/X396/evidence/build/tables.py` | `performance-tests.csv 1`, `equivalence.csv 0` |

A–F and their mutations were not run. No bit-for-bit comparisons, option or second-path checks, screen module, runner brief, smoke, replays, registered-cell recount, documentation changes, static tier, lint, typing or targeted tests followed the stop. The plan's 16 moving cells remain unverified on BASE. No reserved stream or seed was drawn. No commit or push.
