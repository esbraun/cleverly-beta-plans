# X159 coverage

Every checklist item of plan sections 2 (C1 to C7) and 3 (T5) over X159's surface, with a verdict:
pass, a finding id, or not applicable with the reason. Pinned cleverly-tmle `main` 4e57880a.
Probes in [probes/](probes/); promises in [promises.md](promises.md).

## C1 Promise inventory

Pass: [promises.md](promises.md), P1 to P22, each with its check.

## C2 Correctness

| item | kind | verdict |
| --- | --- | --- |
| known truth: Linear projection recovers (1, 0.5) at n = 4,000 | asymptotic | pass (p01: 1.012 (0.032), 0.479 (0.055)) |
| constant basis equals the ATE (TMLE and EP) | exact | pass (p03: same digits, same SE) |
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

## C3 Input edge cases

Pass (p05, p06): NaN, inf and `pd.NA` in a modifier, undeclared or missing level, value outside the
domain (refused, or clipped with `outside="clip"`), domain low = high or reversed or infinite, a
one-level categorical, a string column read as continuous, a string categorical with `Indicators`,
pandas categorical, string and `float32` dtypes, collinear bases (duplicate component, tensor with
itself, a declared level with no rows), a basis wider than n, n = 40, 1% treated, a constant
outcome, a treated arm with no events on the log ratio (interval withheld with the reason), polars
and pyarrow frames. Each refusal is a `DataError` or `CapabilityError` naming the column, before
any learner.

Minors for the batch PR: `effect_curve(alpha=1.5)` raises NumPy's "Quantiles must be in the range
[0, 1]" while `predict` validates alpha; `predict` on an empty frame raises a raw reshape
`ValueError`; a modifier that is also a constant or duplicated adjustment column is dropped from
the adjustment set by the point fit and then refused as "not an adjustment column", which misleads
the user who declared it.

## C4 Errors and refusals

Pass (p06, fuzz): every row of the reference's refusal table on X159's surface refuses before any
learner with its reason. Fuzz (n = 600, L0, point cases): `ConditionalContrast` fits or refuses
cleanly under every option set; the C-TMLE listing on a conditional contrast is X147-F8; the
continuous-outcome `q_bounds` refusal is X145's X150 observation; DR-TMLE's `planned_fits` is a
stated upper bound (3,170 against 1,010) and belongs to X153.

## C5 Support labels

| item | verdict |
| --- | --- |
| EP label against the studies' outcome types | X159-F1 (blocker, label): fixed in cleverly-tmle #1027 |
| projection labels key outcome type, per-arm regression, compositions | pass (p01, p03, p12) |
| band label, own row | pass (p08: experimental with its reason on a continuous outcome) |
| EP fixed size `model=None` experimental, declared schedule supported | reported: `size=5` reads experimental and `size=lambda n: 5` supported for the same computation; the docs promise any declared rule, and EPL's theorems need the user to judge the rule, so it is not filed |
| 20 clusters read experimental, Hotelling reference, q > J - 2 refused | pass (p12) |

## C6 Scale

Pass at L0 ([X141 evidence](../X141/audit-evidence-X159.md)): every R0 overhead under 2 min
(largest 45 s, EP with a cross-validated size; 180 fits, exactly as planned), every R0 peak under
3 GB (largest 2.37 GB, EP on 70 modifiers), fitted overhead exponents 1.14 to 1.20 in n and 0.50
to 0.83 in p, peak above data 1 to 3 copies of the design and 5.8 to 6.9 GB extrapolated to 1M.
`planned_fits` is exact on every cell. CatBoost cells (R1, R2, threads, default) run by
[runner brief](brief-scale-L1.md).

## C7 API consistency

| item | verdict |
| --- | --- |
| global RNG, warning filters, rcParams, thread pools | pass (p10) |
| open figures after `curve.plot()` | owned by X180 (`EffectCurveResult.plot`); sent to X180 |
| argument names: `n_replicates`, `kind`, `random_state`, `alpha` match the multiplier bands | pass |
| result surface: `summary`, `to_frame`, `predict`, `save`, `replayability`, `sensitivity` | pass (p11) |

## T5

| item | verdict |
| --- | --- |
| simultaneous band labelled and computed as simultaneous; pointwise labelled pointwise | pass (p08, summary notes); X159-F2 |
| constant basis estimates the ATE | pass (exact, p03) |
| heterogeneity test level | pass (p02) |
| TOC, AUTOC, Qini; `rank_exposures` | not applicable: X160 |
