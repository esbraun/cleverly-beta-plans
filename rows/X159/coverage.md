# X159 coverage

Every checklist item of plan sections 2 (C1 to C7) and 3 (T5) over X159's surface, with a verdict:
pass, a finding id, or not applicable with the reason. Pinned cleverly-tmle `main` 4e57880a.
Probes in [probes/](probes/); promises in [promises.md](promises.md).

## C1 Promise inventory

Pass: [promises.md](promises.md), P1 to P22, each with its check. The conditional-effects and
subgroup pages run in the fast tier (`test_documentation_runtime.py -k "conditional or subgroup"`,
19 passed on 4e57880a); the conditional-effects notebook's refit cell passes in the `slow` tier
(`-k conditional -m slow`, 1 passed on #1040's branch, findings review 2).

## C2 Correctness

| item | kind | verdict |
| --- | --- | --- |
| known truth: Linear projection recovers (1, 0.5) at n = 4,000 | asymptotic | pass (p01: 1.012 (0.032), 0.479 (0.055)) |
| constant basis equals the ATE: TMLE | exact on the oracle; within the targeting stopping rule otherwise | pass: the 1e-12 identity is pinned by `test_effect_modification_exact.py::test_a_constant_basis_is_the_ate`; p03 at n = 3,000 reads 3.5e-7 with a well-specified outcome learner and 6.1e-5 and 3.2e-5 with misspecified ones (a dummy, a depth-2 tree), under the rule's se/(sqrt(n) log n), about 1e-4; SEs agree to 3e-6 |
| constant basis equals the ATE: EP | asymptotic (EP with `Constant()` is a one-step estimator at k = 1) | pass: p03 reads 1.5e-6, 1.2e-4 and 4.6e-5 from the ATE (under 0.004 SE); EP reports no SE |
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
| keyword shortcuts against `TMLEMethod` and `EPMethod` objects | exact | pass (p17: 0 difference, projection and EP) |
| Monte Carlo smoke of projection coverage and bias | asymptotic | not applicable: the registered rows T49 and T50 (`conditional-projection`, `projection-evidence`) measure it; p01 checks the known truth once |
| column order, integer or string index, `x3` as bool or int | exact | pass (p15: 0 difference, TMLE and EP) |
| nullable boolean adjustment with a rounded `Float64` modifier | exact up to the rounding | pass (p15, TMLE only: the same four decimals as the base) |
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
| log ratio, treated arm all events-free | pass: `constant_arm_cell_plugin`, interval and p-value withheld with the reason and the spread reported as `plugin_std_err`, as `RiskRatio` does |
| outcome exactly at its bounds | pass (p18): a 0/1 float outcome is read as binary and `q_bounds` refused (a plain `ValueError`, not a `DataError`; the point fit's, owned by X147); a continuous outcome clipped to `q_bounds=(-2, 2)` fits |
| extreme weights | pass (p18): weights over 1e-6 to 1e6 fit (EP `experimental`, weighted); one weight of 1e9 refused by its effective sample size (1.00 of 2,000) |
| NaN, inf, `pd.NA` in the treatment, the outcome, the weights | pass (p18): `DataError` each; inf in the treatment or outcome is reported as a missing value |
| times, panel ids | not applicable: a point design has neither |

Minors fixed in #1036 (X159-F4 batch): `effect_curve(alpha=1.5)` raised NumPy's "Quantiles must be
in the range [0, 1]" (also seen by X149-F2's review and X150-F1's alpha survey); `predict` on an
empty frame raised a raw reshape `ValueError`; a modifier that the point fit dropped from the
adjustment set as constant or duplicate was refused as "not an adjustment column".

## C4 Errors and refusals

Pass (p06, fuzz): every row of the reference's refusal table on X159's surface refuses before any
learner with its reason. Fuzz (n = 600, L0, point cases): `ConditionalContrast` fits or refuses
cleanly under every option set; the C-TMLE listing on a conditional contrast is X147-F8; the
continuous-outcome `q_bounds` refusal is X145's X150 observation; DR-TMLE's `planned_fits` is a
stated upper bound (3,170 against 1,010) and belongs to X153. The second fuzz (point-bin-bin and point-weights, 1,934 records,
`harness crosscheck` read) adds, on X159's surface: a DR-TMLE projection with `repeats=2` whose
withheld SE crashed `to_frame()` and `summary()`, [X159-F6](../../external-review/library-audit-2026-12-06/findings/X159-F6.md)
(major, fixed in #1036); EP fits listed as "no estimates" are curves, which carry none by design;
EP's refusals of `cross_fit=False`, `repeats`, `fluctuation`, `bootstrap` and `simultaneous` name
the reason before any learner. The incremental and C-TMLE entries belong to X157 and X147. `harness crosscheck` on it lists no
conditional-contrast fit whose matched row reads every estimate experimental; its "label emitters
outside the row machinery" on this surface are `ep.py` (`ep_status`, reviewed under X159-F1 and
F3) and `effect_curves.py` (the band labels, p08 and p17). `planned_fits` refuses exactly what
`estimate` refuses, with the same class (p17: domain, `model=None` with TMLE, `sieve=` together with `model=`),
and plans 30 exact fits where the projection and the EP fit each make 30 (p17).

## C5 Support labels

| item | verdict |
| --- | --- |
| EP label against the studies' outcome types | X159-F1 (blocker, label): fixed in cleverly-tmle #1027 |
| EP label against the studies' schedule | X159-F3 (blocker, label): a declared schedule read supported whatever its sizes; fixed in cleverly-tmle #1040 (the measured `3 + floor(log2(n / 1000))` rule only) |
| EP label against the sieve family, the modifiers and n | not keyed, as in the projection rows: `BSpline`, `Tensor` sieves and n = 60 read `supported` (findings review 2). #1040 states it in the supported reason and the reference: the studies ran `Sieve.default`'s cosines at 1,000 to 4,000 rows, and anything else rests on the theory alone |
| EP compositions through a real fit: weights, clusters, pooled regression | pass (findings review 2): each reads `experimental` with its reason |
| band label, supported branch | pass (p17: binary outcome, T49's composition, default band `supported`; 500 draws and the normal multiplier `experimental`, each naming what T49 measured) |
| projection labels key outcome type, per-arm regression, compositions | pass (p01, p03, p12) |
| band label, own row | pass (p08: experimental with its reason on a continuous outcome) |
| EP fixed size `model=None` experimental, declared schedule supported | X159-F3: `size=5` read experimental and `size=lambda n: 5` supported for the same computation; after the fix both read experimental (p13) |
| duplicate generated term names | X159-F4 (blocker): two coefficients collapsed into one `to_frame()` row, every row `supported` on a binary outcome; refused in #1036 (p14) |
| 20 clusters read experimental, Hotelling reference, q > J - 2 refused | pass (p12) |

## C6 Scale

Pass at L0 except X159-F5 ([X141 evidence](../X141/audit-evidence-X159.md)): every R0 overhead
under 2 min (largest 63 s, the 30-modifier interactions projection), fitted overhead exponents
1.14 to 1.20 in n and 0.50 to 0.83 in p, peak above data 1 to 3 copies of the design and 5.8 to
6.9 GB extrapolated to 1M. Every R0 peak is under 3 GB (largest 2.37 GB, EP on 70 modifiers)
except `interactions(..., order=2)`: 4.47 GB at 30 modifiers (466 terms, about 9 copies of the
basis) and killed past 14 GB at 70 (2,486 terms). That is
[X159-F5](../../external-review/library-audit-2026-12-06/findings/X159-F5.md) (major), routed to
X141. `planned_fits` is exact on every completed cell. Memory guards: not applicable, a point fit
refuses `max_memory_bytes`. CatBoost EP cells (runner B): R1 overhead 8.6 s on 187 s of learner, threads
unchanged, R2 at p = 300 21 s; `n_jobs=4` crosses 3 GB at 10.7 designs, which is X150-F8 (X136's);
the default library timed out in its first fit, recorded for X138. The projection CatBoost cells
(runner A) read the same: R1 overhead 12.9 s on 213 s, R2 25.5 s, `n_jobs=4` 3.54 GB (X150-F8),
default library timed out. C6 is complete.

## C7 API consistency

| item | verdict |
| --- | --- |
| global RNG, warning filters, rcParams, thread pools | pass (p10) |
| open figures after `curve.plot()` | owned by X180 (`EffectCurveResult.plot`); sent to X180 |
| argument names: `n_replicates`, `kind`, `random_state`, `alpha` match the multiplier bands | pass: `effect_curve`, `ProjectionCurve.band` and `simultaneous_bands` share the four names and defaults (signatures read at 4e57880a); `band(alpha=)` is checked by X149's #1017 |
| result surface: `summary`, `to_frame`, `predict`, `save`, `replayability`, `sensitivity` | pass (p11) |
| reports name the compared arms as the ATE's does | fixed in #1036: the question ends "(t compared with r)" on the fit, the curve and a one-coefficient projection |
| `repr` of the fit and the curve | pass: neither names the arms, and the ATE's `repr` does not either (c7 probe, findings review 2) |
| each warning once per fit | pass (p17: one `PositivityWarning` per projection and EP fit at 40 treated, not one per fold) |

## T5

| item | verdict |
| --- | --- |
| simultaneous band labelled and computed as simultaneous; pointwise labelled pointwise | pass (p08, summary notes); X159-F2 |
| constant basis estimates the ATE | pass (exact, p03) |
| heterogeneity test level | pass (p02) |
| TOC, AUTOC, Qini; `rank_exposures` | not applicable: X160 |
