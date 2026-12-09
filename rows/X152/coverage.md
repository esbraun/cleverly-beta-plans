# X152 coverage

Pinned cleverly-tmle `main` 7f92b9e2 (p14 and the tutorials ran at the head of the X152-F2 fix
branch, PR #1089, which changes only intermediate-level handling). Each item: pass, a finding id,
pending (with what it waits on), or not applicable with the reason. Promise ids are in
[promises.md](promises.md); probes in [probes/](probes/). Findings live in the plan's
[findings folder](../../external-review/library-audit-2026-12-06/findings/README.md).

Surface: `NaturalCourseMean`, `PopulationAttributableRisk`, `PopulationAttributableFraction`
(complete and missing outcomes), `ControlledDirectEffect`, the known treatment mechanism
(`treatment_probabilities=`), `TrialATE`, `ExplicitAdjustmentProvider`, `BackdoorMeanContrast`,
`utils/bounds.py`.

## C1 Promise inventory

Pass: [promises.md](promises.md), 36 promises, each with its check. Support rows read: `T02`,
`T25`, `T26`, `T31`, `T55`; implementation-matrix lines "Known treatment mechanism",
"Natural-course mean, PAR, and PAF", "Missing outcomes and controlled direct effects".
Tutorials `population-impact` and `randomized-pilot`: pass (`test_documentation_runtime.py`,
20 tests including the slow refit cells).

## C2 Correctness against the promise

| item | kind | verdict |
| --- | --- | --- |
| oracle identities: complete `mean(Y)`, PAR/PAF, missing-outcome natural course and arm means, stacked PAR/PAF coordinates, CDE at z = 0, 1, known mechanism with a wrong Q (P1, P3-P7, P17, P24) | exact | pass (p02; psi to 2e-15, SE by the centered rule) |
| a declared mechanism is never learned; perturbing the treatment learner moves nothing (P22, P23) | exact | pass (p01: tripwire never fires on 29 compositions; a constant learner gives identical psi and SE) |
| Monte Carlo smoke, 200 replicates, n = 2,000, oracle-family nuisances (k = 4 MCSE, coverage alarm below 0.90) | asymptotic | pass, no alarm (p11): `ey_obs`, PAR, PAF with missing outcomes cross-fitted, CDE z = 1 in sample, known ATE with a wrong Q; coverage 0.935 to 0.975, bias within 2.0 MCSE, SE/SD 0.98 to 1.07 |
| TMLE against one-step ladder | asymptotic | not run here: X145's ladder runs on the shared point fluctuation (X150). These routes add terms to the clever covariate, and p02 pins each one exactly with oracle and wrong nuisances, which is stronger than a slope test for them |
| invariances: row order, column order, non-default index, float32 covariates, dotted and spaced names, arm relabel (ATE sign, PAR reference), Z relabel with z flipped, known-mechanism columns swapped, string arm labels | exact | pass (p14, 41 checks, max diff 5e-10) |
| path agreement: study API against `TMLE.fit`, `n_jobs` 1 against 4, `keep_learners`, save/load, fixed `random_state`, polars and pyarrow inputs | exact | pass (p13, missing PAR/PAF, CDE, known ATE, cross-fitted and in sample) |
| path agreement: `max_memory_bytes` | exact | not applicable: point fits refuse it by design (X148, X150 record the same) |
| nonzero witness for vanishing terms | exact | pass: the 1/pi response term (p02, pi below 1), the residual term under a wrong Q with a declared g0 (p02, p11), the q_z composition at both z (p02); the intermediate-level map has its own witness and identity-map mutation control in #1089 |
| CDE level named by the intermediate's own values (P18) | exact | [X152-F2](../../external-review/library-audit-2026-12-06/findings/X152-F2.md) (blocker): a 1/2-coded Z held at the wrong level while reading `supported`; fixed in cleverly-tmle #1089 |
| complete-outcome natural course "estimates no nuisance" (P2) | exact | [X152-F1](../../external-review/library-audit-2026-12-06/findings/X152-F1.md) (major at R1): 20 learner fits for `mean(Y)` |

## C3 Input edge cases

| item | verdict |
| --- | --- |
| response support: all observed, one nonrespondent, Y recorded where D = 0, NaN where D = 1, D as bool, `Int64`, with NaN, coded 1/2; missing Y with no indicator (P8, P13, P14) | pass (p08): complete branch taken or named `DataError` |
| all-zero outcome on `ey_obs` and PAF (P9) | [X152-F3](../../external-review/library-audit-2026-12-06/findings/X152-F3.md) (minor): raw scikit-learn `ValueError` |
| continuous outcome with and without `q_bounds`, cross-fitted and in sample; PAF continuous (P10, P11) | pass (p08): admitted as documented, refusals named |
| three arms; string arm labels; a reference that is not a level (P16) | pass (p08, p14) |
| intermediate constant, three-valued, with NaN, boolean, 1/2-coded, `z=True` (P18, P20) | pass after #1089 (p08, p09); before it, X152-F2 |
| polars, Arrow-backed pandas, `pyarrow.Table` | pass (p13) |
| the rest of the C3 list (positivity, weights, clusters, times, categories) | not applicable here: the point engine's edges are X150, ingestion X147, weights and clusters X151 |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| natural-course contracts: DRTMLE, CTMLE (other than per-arm `oat`), fold targeting, fold evaluation, one fold, stratified folds, in-sample repeats refuse before any learner (P12) | pass (p12, tripwire learners) |
| known-mechanism refusal table and bound refusals (P26, P27) | pass (p03, p04) |
| CDE design rules: `intermediate=` must request the CDE; a CDE without an intermediate; contrast as a string; `intermediate=` with the natural course (P15, P19, P21) | pass (p08) |
| bounds and provider refusals (P32, P35) | pass (p10) |
| every composition fits or refuses with a named refusal | pending: X145 fuzzer output for this surface |
| warnings once and recorded | pass on the probe workloads (no unrecorded warning seen in p05, p13) |

## C5 Support-label honesty

| item | verdict |
| --- | --- |
| labels against support rows: known ATE in sample Donsker `supported` (T31), adaptive experimental; known-score ATT `supported` (T55); stacked missing PAR/PAF `supported` (T26); stacked continuous, weights, clusters, repeats, alternative targeting experimental (P11, P30) | pass (p05, p06, p12) |
| `treatment_mechanism = "known"` recorded in config, summary, `to_frame`, kept by save/load (P29) | pass (p01, p03) |
| a wrong number reading `supported` | X152-F2 (fixed in #1089) |
| labels against the evidence grid | pending: X182 cross-check |

## C6 Scale

X145 harness, route [probes/scale/x152_routes.py](probes/scale/x152_routes.py), n = 100,000,
p = 100. R0 (L0): every cell under threshold, peak 1.12 GB or less, library overhead 13 s or
less, counted fits equal `planned_fits`
([R0-table.md](probes/scale/records/R0-table.md)). R1 (CatBoost, five cells): every cell
completes, peak 1.42 GB or less (3.0 designs above the input or fewer), library overhead 9 s or
less, counted fits equal planned ([R1-table.md](probes/scale/records/R1-table.md)); every
default usable (under 4 min). The complete-outcome natural course spends 136 s in 20 learner fits
it does not need: [X152-F1](../../external-review/library-audit-2026-12-06/findings/X152-F1.md)
(major). Evidence for X136: `rows/X136/audit-evidence-X152.md`.

## C7 API consistency

| item | verdict |
| --- | --- |
| argument names and defaults against sibling point estimands (`random_state`, folds, learners, `keep_learners`) | pass (p13; the routes share the point `estimate()` signature) |
| result surface: `summary`, `to_frame`, `plot`, save/load | pass (p13) |
| error text names the user's columns and levels | pass after #1089 (messages print the column's own values); p14 dotted and spaced names |
| global state: NumPy global RNG, warning filters | pass (p13) |

## T1 Point-treatment targets (X152 part)

| item | verdict |
| --- | --- |
| estimand definitions with oracle nuisances (PAF = PAR over the mean, CDE at z) | pass (p02) |
| ratio interval of PAF on its documented scale and holding the point | pass (p05 `interval_scale`, p13) |
| binary means stay in range | pass (p02, p11) |
| `g_bounds="auto"` formula and reporting (P31, P33) | pass (p10) |
| known-mechanism route uses the declared mechanism, never a learned one | pass (p01) |
| cross-fitting folds, weights, clusters, two-phase, case-control | not applicable here: X150, X151 |
| `TrialATE` estimand truth | X154 (A1); X152 checks its validation and refusals (p10) |
