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
`BackdoorMeanContrast`, the record `identify()` builds for every route: pass (p15 E: target,
axis, reference and intermediate code for `ey_obs`, PAR, PAF, CDE on 0/1 and 1/2 coded Z, known
ATE). Tutorials `population-impact` and `randomized-pilot`: pass (`test_documentation_runtime.py`,
20 tests including the slow refit cells).

## C2 Correctness against the promise

| item | kind | verdict |
| --- | --- | --- |
| oracle identities: complete `mean(Y)`, PAR/PAF, missing-outcome natural course and arm means, stacked PAR/PAF coordinates, CDE at z = 0, 1, known mechanism with a wrong Q (P1, P3-P7, P17, P24) | exact | pass (p02; psi to 2e-15, SE by the centered rule) |
| a declared mechanism is never learned; perturbing the treatment learner moves nothing (P22, P23) | exact | pass (p01: tripwire never fires on 29 compositions; a constant learner gives identical psi and SE; p15 A: the same under one-step targeting, in sample and cross-fitted) |
| Monte Carlo smoke, 200 replicates, n = 2,000, oracle-family nuisances (k = 4 MCSE, coverage alarm below 0.90) | asymptotic | pass, no alarm (p11): `ey_obs`, PAR, PAF with missing outcomes cross-fitted, CDE z = 1 in sample, known ATE with a wrong Q; coverage 0.935 to 0.975, bias within 2.0 MCSE, SE/SD 0.98 to 1.07 |
| TMLE against one-step ladder | asymptotic | not applicable here: the ladder runs on the shared point fluctuation in X150 (X150 coverage, X145 harness). These routes only add clever-covariate terms; p02 pins each exactly with oracle and wrong nuisances, and p15 B shows each route's fluctuation solves its own score equations to 1e-15 (from 7e-4 to 2e-2 before targeting) |
| invariances: row order, column order, non-default index, float32 covariates, dotted and spaced names, arm relabel (ATE sign, PAR reference), Z relabel with z flipped, known-mechanism columns swapped, string arm labels | exact | pass (p14, 41 checks, max diff 5e-10) |
| path agreement: study API against `TMLE.fit`, `n_jobs` 1 against 4, `keep_learners`, save/load, fixed `random_state`, polars and pyarrow inputs | exact | pass (p13, missing PAR/PAF, CDE, known ATE, cross-fitted and in sample) |
| path agreement: `max_memory_bytes` | exact | not applicable: point fits refuse it by design (X148, X150 record the same) |
| nonzero witness for vanishing terms | exact | pass: the 1/pi response term (p02, pi below 1), the residual term under a wrong Q with a declared g0 (p02, p11), the q_z composition at both z (p02); the intermediate-level map has its own witness and identity-map mutation control in #1089 |
| CDE level named by the intermediate's own values (P18) | exact | [X152-F2](../../external-review/library-audit-2026-12-06/findings/X152-F2.md) (blocker): a 1/2-coded Z held at the wrong level while reading `supported`; fixed in cleverly-tmle #1089 |
| an arm the target reads with rows but no observed outcome (identification under MAR) | exact | [X152-F4](../../external-review/library-audit-2026-12-06/findings/X152-F4.md) (blocker): extrapolated estimates read `supported` (ATE 0.001 against 0.145), per stratum too; fixed in cleverly-tmle #1103 (p16) |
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
| route edges: an arm with no respondent; an intermediate level absent from one arm; a known mechanism with missing outcomes | X152-F4 for the first (fixed in #1103; p15 G and p16 refuse on the fix branch); the absent level refuses at that level and fits the other (p15 G); known plus missing fits `experimental` (p15 G) |
| the rest of the C3 list (positivity, weights, clusters, times, categories) | not applicable here: the point engine's edges are X150, ingestion X147, weights and clusters X151 |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| natural-course contracts: DRTMLE, CTMLE (other than per-arm `oat`), fold targeting, fold evaluation, one fold, stratified folds, in-sample repeats refuse before any learner (P12) | pass (p12, tripwire learners) |
| known-mechanism refusal table and bound refusals (P26, P27) | pass (p03, p04) |
| CDE design rules: `intermediate=` must request the CDE; a CDE without an intermediate; contrast as a string; `intermediate=` with the natural course (P15, P19, P21) | pass (p08) |
| bounds and provider refusals (P32, P35) | pass (p10) |
| `planned_fits` refuses what `estimate` refuses, with the same class, before any learner | pass (p15 C: DRTMLE, CTMLE PAR, fold targeting, fold evaluation, `stratify_by`, in-sample repeats; complete `ey_obs` plans 0 fits after #1103) |
| every composition fits or refuses with a named refusal | pass on this surface's compositions (p01, p08, p12, p15); the cross-surface fuzzer is X145's |
| warnings once and recorded, with counts | pass (p15 D: every package warning kind a fit emits is on `fit_warnings` once with its count; a learner's own scikit-learn warnings are outside the recorder by design) |

## C5 Support-label honesty

| item | verdict |
| --- | --- |
| labels against support rows: known ATE in sample Donsker `supported` (T31), adaptive experimental; known-score ATT `supported` (T55); stacked missing PAR/PAF `supported` (T26); stacked continuous, weights, clusters, repeats, alternative targeting experimental (P11, P30) | pass (p05, p06, p12) |
| `treatment_mechanism = "known"` recorded in config, summary, `to_frame`, kept by save/load (P29) | pass (p01, p03) |
| a wrong number reading `supported` | X152-F2 (fixed in #1089) |
| labels against the evidence grid | pass for this surface; the grid-wide cross-check is X182's. A label gap on this surface found there: [X182-F7](../../external-review/library-audit-2026-12-06/findings/X182-F7.md) (major, X182's): a narrow `nuisance_bound` on the missingness mechanism still reads `supported` on T25 |
| a wrong number reading `supported` when an arm has no respondent | X152-F4 (fixed in #1103) |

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
| global state: NumPy global RNG, warning filters, matplotlib rcParams and backend, thread pools | pass (p13, p15 F) |

## T1 Point-treatment targets (X152 part)

| item | verdict |
| --- | --- |
| estimand definitions with oracle nuisances (PAF = PAR over the mean, CDE at z) | pass (p02) |
| fluctuation: each route's targeting step solves its own score equations; complete `ey_obs` has none | pass (p15 B, max score 1e-15) |
| ratio interval of PAF on its documented scale and holding the point | pass (p05 `interval_scale`, p13) |
| binary means stay in range | pass (p02, p11) |
| `g_bounds="auto"` formula and reporting (P31, P33) | pass (p10) |
| known-mechanism route uses the declared mechanism, never a learned one | pass (p01) |
| cross-fitting folds, weights, clusters, two-phase, case-control | not applicable here: X150, X151 |
| `TrialATE` estimand truth | X154 (A1); X152 checks its validation and refusals (p10) |
