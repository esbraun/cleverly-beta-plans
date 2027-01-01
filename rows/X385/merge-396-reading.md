# Merge reading — `d9fedaf1`

**Verdict — the merge is right. The PR can proceed.**

No rule was lost, doubled or applied in the wrong order in the reviewed paths. All 316 comparison records matched the applicable parent. The only test failures were the three expected ones.

First parent **A** is `a5cee545`, second parent **B** is `f53face3`. Their merge base is `584db511`.

## 1. Rules and resolution

Line numbers refer to the merge. Unqualified numbers are in `src/cleverly/inference/influence.py`.

| Parent | Rule from its own diff | Merge location |
|---|---|---|
| A | Detect constant outcomes among scored followers of a treatment level. Preserve the refusal and warn. | `estimators/tmle.py:13540–13634`, `estimators/iptw.py:2015–2044`, `longitudinal/sequential.py:5307–5337` |
| A | Keep private eligible means separate from publicly withheld means. | 3030–3045, 5319–5333 |
| A | Resolve the constant-level exception before any ordinary contrast. | 3065–3071 |
| A | Require an eligible binomial difference, matching points, curves, records, compatible policies and a genuine comparison. Exclude MOVER and unsupported designs. | 3087–3132, 3445–3478, 5336–5362 |
| A | Distinguish an empty comparison from a valid zero bound. Require the full bound, finite skew-t inference and no fold diagnostic. | 3132–3140, 3218–3226, `_hidden.py:542–585` |
| A | Explain restored inference. Otherwise retain the refusal and remove inappropriate additions. | 3141–3170 |
| A | Restrict restoration to the original subtraction. Preserve refusal through derived estimates and repeats. Bootstrap is diagnostic and bands exclude the restored difference. | 597, 625, 672, 3035–3039, 6384–6388, `multiplier.py:1499,1525,1592` |
| A | An explicit skew contrast applies its own bound once. A moved endpoint must not add it again. | 3067–3068, 3073–3085, 5572–5587 |
| B | Record adaptive predictions, effective probabilities and residual loads for eligible known-mechanism fits. Preserve records through strata. | `estimators/iptw.py:2076–2127,2225–2230` |
| B | Require shared population, overlapping followers and distinguishable policies. Respect prediction ties and residual credit. | `_hidden.py:222–282,285–347` |
| B | Recognise genuine adaptive subtraction using slopes, values and curves, including reversed order. | `results.py:1654–1693` |
| B | Resolve eligible adaptive pairs, explain identical policies and handle a zero curve with positive variance. | 3172–3198 |
| B | Preserve checked skew inference across splits. Include each split's own addition in the median and retain the base variance separately. | 3009–3022, 6624–6629, 6671–6686 |
| B | Apply leverage to the base without multiplying the supplement. Preserve derived warnings. | 5243–5247, `results.py:1120–1135,2035–2057`, `multiplier.py:1558–1559` |
| B | Widen eligible static log risk ratios when twice the absolute acceleration exceeds the final standard error. | 3399–3401, 3516–3553, 6686, 8482 |
| B | Transport an adaptive endpoint's addition once and detach the adaptive pair. | 5572–5587 |

The decisive order is `__post_init__` at 3047–3071. It rebuilds support and curve diagnostics, then selects level restoration, explicit skew contrast, or adaptive resolution followed by ordinary assembly.

The adaptive builder returns a pair without ordinary components. Consequently the subsequent ordinary assembly exits at 3201–3202. The explicit contrast branch never enters either fallback.

## 2. Comparison

Fourteen fixed-seed fits per tree covered point treatment, two visits, AdaptiveIPTW and static risk ratios, with one and three repeats.

| Case | Evidence |
|---|---|
| Neither | Ordinary single-split point and longitudinal fits matched both parents. |
| A only | The constant follower level withheld the mean. The eligible point difference recovered inference with an addition of `5.185475973688786e-06`. |
| B only | Adaptive subtraction added `4.827828719977634e-05`. Static ratios selected `log_skew_t`. |
| Both | In the same sparse fit, the narrow intervention retained A's refusal where required, while the eligible wider intervention retained B's adaptive or repeat rule. |

**186 records matched both parents, 62 matched A alone and 68 matched B alone. Zero unexpected differences.**

Compared estimates, byte-level curve hashes, variances, standard errors, limits, p-values, statuses, support labels and reasons, warnings, and own and moved interval references. All saved/loaded estimates and reconstructed contrasts matched their originals.

A useful numerical witness is `point1.1`, contrast `w`. At endpoint SE `0.01`, the merge and A give `0.01016049927109185`. B gives `0.010318502356239616` because it counts the addition twice. The merge retains A's correction.

Retargeting matched the applicable parent. Its variance can differ from the final fit because arm leverage is applied after draw combination (`estimators/tmle.py:10031–10036`). Adaptive fit-level support explanations can also differ from replay.

## 3. Other shared files

I reconstructed three-way merges against the common base. Fourteen other files matched byte for byte. Two required combined resolutions.

| File | Result |
|---|---|
| `estimators/iptw.py` | Level checks and adaptive records both retained. |
| `estimators/tmle.py` | Level restoration and static-ratio propagation retained. |
| `inference/_hidden.py` | Required-group handling and adaptive bounds retained. |
| `inference/multiplier.py` | Band exclusions and split-base standardisation retained. |
| `inference/results.py` | Correct combined resolution at 1523. Slope-aware recognition runs inside level restoration. |
| `longitudinal/estimator.py` | Level checks and interval-check interface retained. |
| `docs/roadmap.md` | Both additions retained. |
| `docs/technical-reference/adaptive-iptw.md` | Both qualifications retained. |
| `docs/technical-reference/inference.md` | Combined resolution retains both sections at 372–473. |
| `docs/technical-reference/point-treatment-tmle.md` | Both edits retained. |
| `docs/technical-reference/scope-and-refusals.md` | Both refusal sets retained. |
| `docs/user-guide/inference.md` | Both explanations retained. |
| `tests/canonical/recorded-before.md` | Both sets of evidence entries retained. |
| `tests/tiers.py` | Both sets of registrations retained. |
| `tests/unit/test_longitudinal_mixed_node_sites.py` | Both reader classifications retained. |
| `tests/unit/test_policy_ratio_interval.py` | Endpoint, ratio and median assertions retained. |

No unintended duplication or omission found.

## 4. Commands and results

| Command | Last line or result |
|---|---|
| `git merge-base a5cee545 f53face3` | `584db51158ca43ac5843ada03417cfbe4732752c` |
| Parent source diffs against base, parent-to-parent diff and combined `git show --cc d9fedaf1` | 2,293 / 2,308 / 4,526 / 338 lines |
| `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` | `+ wcwidth==0.9.4` — 116 packages installed |
| `python compare.py` in each tree, then `python compare.py ours.json main.json tmle.json` | `both, first only, second only [186, 62, 68]` |
| `pytest -q -p no:cacheprovider --tb=short` on ten primary files | `3 failed, 683 passed, 2 deselected, 593 warnings in 240.47s` |
| Same command on five additional files | `466 passed, 129 warnings in 188.76s` |
| Three expected cases on B | `3 passed in 3.73s` |
| `git status --porcelain` | Empty in all three library trees. |

Primary test files were `constant_level`, `constant_arm_any_outcome`, `hidden_flag`, `hidden_variance_refits`, `adaptive_iptw_repeats`, `static_rr_interval`, `interval_reference`, `policy_ratio_interval`, `longitudinal_mixed_node_sites` and `contrast_conveniences`.

Additional files were `skew_interval`, `correlated_contrast_interval`, `arm_leverage_compositions`, `interval_check` and `riesz_hidden_variance`. All are `tests/unit/test_*.py`.

The expected failures were `test_hidden_variance_refits.py:452` (`test_policy_replay[strata]`) and `test_adaptive_iptw_repeats.py:844` (`test_shared_follower_difference[1]` and `[5]`). A's constant-level refusal takes precedence. These tests are absent from A.

**Total — 1,149 passed, three expected failures, no unexpected failures.**

## Limits

Excluded `test_level_pair_reader` and `test_level_pair_whole_family` from `test_constant_level.py` because they explicitly draw registered study keys. No registered validation study or full suite was run. The comparison uses synthetic cases and same-tree serialization. Longitudinal replay uses `_refit_bound`. All three imports were checked against their respective source trees. No library changes were made.

