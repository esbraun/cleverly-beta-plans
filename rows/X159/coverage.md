# X159 coverage

Every checklist item of plan sections 2 (C1 to C7) and 3 (T5) over X159's surface, with a verdict:
pass, a finding id, or not applicable with the reason. Pinned cleverly-tmle `main` 4e57880a.
Probes in [probes/](probes/); promises in [promises.md](promises.md).

## C1 Promise inventory

Pass: [promises.md](promises.md), P1 to P22, each with its check. The conditional-effects and
subgroup pages run in the fast tier (`test_documentation_runtime.py -k "conditional or subgroup"`,
19 passed on 4e57880a); the notebooks' refit cells are the CI `slow` tier.

## C2 Correctness

| item | kind | verdict |
| --- | --- | --- |
| known truth: Linear projection recovers (1, 0.5) at n = 4,000 | asymptotic | pass (p01: 1.012 (0.032), 0.479 (0.055)) |
| constant basis equals the ATE (TMLE and EP) | exact to solver tolerance | pass (p03: TMLE within 3e-7 to 8e-7 of the ATE, EP within 1.5e-6 to 7.7e-6; the SEs agree for TMLE; EP reports no SE) |
| arm relabel negates every coefficient (TMLE and EP) | exact | pass (p03: sums exactly 0) |
| EP debiasing score equations solved | exact | pass (p03: 1e-18 after) |
| TMLE against one-step ladder | asymptotic | not applicable here: X145's ladder is reviewed for the ATE only; the projection's influence curve and remainder are pinned by `test_effect_modification_exact.py` (Gateaux, mutation controls), not re-derived |
| band critical value against the Gaussian max-t quantile from the fit's covariance | asymptotic | pass (p08: 2.618 Rademacher, 2.625 normal, 2.634 Mammen at 20,000 draws against 2.632) |
| band contains the pointwise intervals | exact | X159-F2 (minor): with correlated grid points the 1,000-draw quantile falls below 1.96 about half the time (p09) |
| heterogeneity test level | smoke, R = 200 | pass (p02: 0.070, 0.015, 0.040, 0.065 at q = 1, 2, 10, 30; binary q = 2 0.070; bound 0.096) |
| bases against hand formulas (Cosine, BSpline vs scipy, Indicators, Linear, Tensor, interactions, UserBasis, Sieve nesting) | exact | pass (p05); Tensor's term order differs from its docstring's example (nit, minors PR) |
| invariances: fixed random_state repeats bit for bit; `n_jobs=4` equals `n_jobs=1`; `keep_learners` moves nothing | exact | pass (p11, projection and EP) |
| row permutation | exact only with folds keyed to ids | not applicable: the fit's folds follow row order; a permuted frame moves the curve by 0.013 (fold noise), as expected |
| save then load | exact | pass (p11: predictions identical, summary runs, projection and EP) |
| `max_memory_bytes` path agreement | exact | not applicable: a point fit refuses the setting ("runs no memory guard"), as documented |
| nonzero witness for terms that vanish at the truth | exact | pass by test: `test_effect_modification_exact.py` mutation controls (arm sign, third arm, log-ratio reference arm); X159-F1's fix adds the outcome-type witness |
| polars and pyarrow input | exact | pass (p12: identical coefficients) |
| column order, integer or string index, `x3` as bool or int, nullable boolean adjustment | exact | pass (p15: 0 difference, TMLE and EP) |
| outcome shifted by 10, scaled by 3 | equivariant to solver tolerance | pass (p15: shift 0 and 2e-16; scale within 1e-4 TMLE, 2e-5 EP, of 3 times the base) |
| an added noise covariate | asymptotic | pass (p15: moves the coefficients by 2.5e-3 TMLE, 2.8e-3 EP, against SEs near 0.03) |

## C3 Input edge cases

Pass (p05, p06, p15): NaN, inf and `pd.NA` in a modifier, undeclared or missing level, value outside
the domain (refused, or clipped with `outside="clip"`), domain low = high or reversed or infinite,
a one-level categorical, a string column read as continuous, a string categorical with
`Indicators`, pandas categorical, string, `float32` and nullable `Int64` (with its own domain) and
`Float64` modifiers, collinear bases (duplicate component, tensor with itself, a declared level
with no rows), a basis wider than n, n = 40, polars and pyarrow frames. Each refusal is a
`DataError` or `CapabilityError` naming the column, before any learner.

| edge (p06, p15) | verdict |
| --- | --- |
| n = 4 | pass: `DataError` (at least 10 observations), TMLE and EP |
| 3 treated rows, 1% treated, perfect separation on the modifier | pass: fits with a `PositivityWarning`, as the ATE does; positivity policy is X177's |
| a level on one row | pass: TMLE fits; EP refuses the schedule's 4 terms on a 3-level `Indicators` by name |
| 1,000-level categorical | pass: `DataError` (encode it first) |
| dotted modifier name; integer column name | pass: fits; `DataError` (names must be strings) |
| string or bool treatment | pass: the bool fit is identical; the string default pair (later label minus earlier) was not named in reports, fixed in #1036 |
| weights all 1; zero on half; one negative | pass: identical to unweighted; fits; `DataError` |
| clusters of size one; one giant cluster; a single cluster | pass: identical to unclustered; fits; `DataError` |
| p > n (83 covariates, 60 rows) | pass: fits, TMLE and EP |
| constant outcome Y = 0 without `q_bounds` | pass: `DataError` (read as binary, one class) |
| constant outcome Y = 3 with `q_bounds` | X159-F4 batch: coefficients 0 with SE 0, then `heterogeneity_test()` raised numpy's `LinAlgError`; now a `DataError` naming the rank (#1036). SE 0 on a constant continuous outcome is the ATE's behaviour too (the constant-arm rule reads binary outcomes only) |
| log ratio, treated arm all events-free | pass: `constant_arm_cell_plugin`, interval and SE withheld with the reason, as `RiskRatio` does |

Minors fixed in #1036 (X159-F4 batch): `effect_curve(alpha=1.5)` raised NumPy's "Quantiles must be
in the range [0, 1]" (also seen by X149-F2's review and X150-F1's alpha survey); `predict` on an
empty frame raised a raw reshape `ValueError`; a modifier that the point fit dropped from the
adjustment set as constant or duplicate was refused as "not an adjustment column".

## C4 Errors and refusals

Pass (p06, fuzz): every row of the reference's refusal table on X159's surface refuses before any
learner with its reason. Fuzz (n = 600, L0, point cases): `ConditionalContrast` fits or refuses
cleanly under every option set; the C-TMLE listing on a conditional contrast is X147-F8; the
continuous-outcome `q_bounds` refusal is X145's X150 observation; DR-TMLE's `planned_fits` is a
stated upper bound (3,170 against 1,010) and belongs to X153. `planned_fits` refuses exactly what
`estimate` refuses, with the same class (p17: domain, `model=None` with TMLE, `model=` with EP),
and counts 30 fits for 30 made.

## C5 Support labels

| item | verdict |
| --- | --- |
| EP label against the studies' outcome types | X159-F1 (blocker, label): fixed in cleverly-tmle #1027 |
| EP label against the studies' schedule | X159-F3 (blocker, label): a declared schedule read supported whatever its sizes; fixed on cleverly-tmle claude/x159-f3 (the measured `3 + floor(log2(n / 1000))` rule only) |
| projection labels key outcome type, per-arm regression, compositions | pass (p01, p03, p12) |
| band label, own row | pass (p08: experimental with its reason on a continuous outcome) |
| EP fixed size `model=None` experimental, declared schedule supported | X159-F3: `size=5` read experimental and `size=lambda n: 5` supported for the same computation; after the fix both read experimental (p13) |
| duplicate generated term names | X159-F4 (major): two coefficients collapsed into one `to_frame()` row; refused in #1036 (p14) |
| 20 clusters read experimental, Hotelling reference, q > J - 2 refused | pass (p12) |

## C6 Scale

Pass at L0 ([X141 evidence](../X141/audit-evidence-X159.md)): every R0 overhead under 2 min
(largest 45 s, EP with a cross-validated size; 180 fits, exactly as planned), every R0 peak under
3 GB (largest 2.37 GB, EP on 70 modifiers), fitted overhead exponents 1.14 to 1.20 in n and 0.50
to 0.83 in p, peak above data 1 to 3 copies of the design and 5.8 to 6.9 GB extrapolated to 1M.
`planned_fits` is exact on every cell. Memory guards: not applicable, a point fit refuses
`max_memory_bytes` and the largest peak is under 3 GB. Interactions cells (30 and 70 modifiers,
order 2) and CatBoost cells (R1, R2, threads, default; [runner brief](brief-scale-L1.md)) are
pending.

## C7 API consistency

| item | verdict |
| --- | --- |
| global RNG, warning filters, rcParams, thread pools | pass (p10) |
| open figures after `curve.plot()` | owned by X180 (`EffectCurveResult.plot`); sent to X180 |
| argument names: `n_replicates`, `kind`, `random_state`, `alpha` match the multiplier bands | pass |
| result surface: `summary`, `to_frame`, `predict`, `save`, `replayability`, `sensitivity` | pass (p11) |
| `repr` of the fit and the curve; reports name the compared arms as the ATE's does | fixed in #1036 (the question now ends "(t compared with r)") |
| each warning once per fit | pass (p17: one `PositivityWarning` per projection and EP fit at 40 treated, not one per fold) |

## T5

| item | verdict |
| --- | --- |
| simultaneous band labelled and computed as simultaneous; pointwise labelled pointwise | pass (p08, summary notes); X159-F2 |
| constant basis estimates the ATE | pass (exact, p03) |
| heterogeneity test level | pass (p02) |
| TOC, AUTOC, Qini; `rank_exposures` | not applicable: X160 |
