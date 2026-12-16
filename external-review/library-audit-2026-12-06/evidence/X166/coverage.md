# X166 coverage

Pinned cleverly-tmle main `f89da19b`. Probes in `probes/` (`_common.py` holds the panel and the
fit helpers; the scale scripts in `probes/scale/` run from the audit folder, where they import
`harness`). Verdicts: pass, a finding id, or n/a with the reason. "exact" and "asymptotic" as in
plan section 2; asymptotic checks judge |z| <= 3 Monte Carlo SE.

Findings: X166-F1 (blocker by extrapolation, g-formula memory), X166-F8 (major, the longitudinal memory guard with a `GLM` density learner), X166-F9 (major, sequential IPW memory at R0), X166-F2 to F4, F6 and F7 (minor). F5 merged into X182-F4 at the findings review. The F1 and F8 measurements were repeated on main `5535a74b`: since the pin only #1084 has touched `gformula.py`. Owned from X146: X146-F9 (major, fixed by
cleverly-tmle #1084). Known and not refiled: X146-F8 (X146 fixes it).

## C1 Promise inventory

pass: [promises.md](promises.md), P1 to P29, each with its check. Tutorial `model-based-over-time`
(roster): its paths are the one-call forms and the study method objects, both run in p01.

## C2 Correctness

| item | verdict | evidence |
| --- | --- | --- |
| P5 g-computation equals LTMLE's untargeted first step | pass (exact) | p04; unit test W8 |
| P6 regimen means and contrast consistent under correct GLMs, all three estimators | pass (asymptotic) | p04, n = 50,000, k = 4 draws: every |z| < 1.5 against the law's truth |
| P7 Hajek in range; Hajek and HT ignore `q_bounds=` containing the outcome | pass | p08 |
| P8 `g_bounds=` moves only g-computation's diagnostics; bounds IPW's cumulative mechanism | pass | p08 |
| P9 g-formula repeats exactly at a fixed seed; regimens share uniforms | pass (exact) | p02, p08 |
| P10 `monte_carlo_share` reported; `MonteCarloWarning` above 10% | pass | p08 |
| P24 categorical covariate model fits any classifier | X146-F9 (untasked SuperLearner crashed; fixed in #1084 for covariate, natural-treatment and cause-hazard models and the preview) | `X146-F9-repro.py`; new unit tests |
| a one-class observed outcome | X166-F7 (g-formula refuses; the baselines fit a constant) | p05b |
| nonzero witnesses | pass: W8 (first step), `TestCategoricalCovariate` non-monotone witness, the new F9 tests fail on main | unit tests |
| invariances: `n_jobs`, `keep_learners`, save/load, polars and Arrow, dtypes (float32, nullable boolean treatment, string and categorical baselines), names, index, column order | pass (exact) for gcomp and ipw; the g-formula is exact except row order | p02, p05, p05b |
| g-formula under a row permutation | pass (asymptotic): estimates move about 3e-4, within Monte Carlo error, because the uniforms are keyed by unit position (documented) | p02 |
| path agreement: study method objects against the direct classes | pass (exact) | p07 |

## C3 Edge cases

| input | verdict | evidence |
| --- | --- | --- |
| NaN, inf or `pd.NA` in a baseline; a missing node value of a unit still at risk; a missing uncensored outcome | pass: `DataError` naming the column and the remedy, before any learner | p05 |
| constant or duplicated baseline column | pass: fits (aliased GLM column) | p05 |
| string or categorical baseline; nullable boolean treatment; string treatment labels with string regimens | pass | p05, p05b |
| 463-level string baseline | pass: refused with an encoding remedy | p05 |
| zero, negative and extreme weights | pass: zeros fit; negative refused; an effective sample size of 1 refused | p05 |
| clusters of size one; a single cluster | pass (size one equals unclustered; one cluster refused) | p05 |
| no censoring | pass | p05b |
| all-zero or all-one observed outcome | X166-F7 | p05b |
| n = 30; p > n | pass for the g-formula (names the model); X166-F6 for gcomp and ipw (unlocated message) | p05, p13 |
| separation in the diagnostic mechanism | pass for the fit and warning; X166-F4 for `share_truncated` | p12 |
| P23 a three-level text covariate at node 2 | pass: refused before any learner | p08 |

| rule regimen (A1 = 1, A2 = 1{L2 > 0}) on all three | pass: estimates agree within SE (contrast -0.034, -0.054, -0.041; SE 0.011 to 0.015) | p15 |
| one node against point TMLE | pass: ATE 0.2300, 0.2310, 0.2300 against 0.2309 (SE 0.016) | p15 |
| survival, competing-risk, three-arm and policy laws | pass by the library's exact-law tests W1, W2, W4 (`test_sequential_baselines.py`) | |

## C4 Inference, status and labels

| item | verdict | evidence |
| --- | --- | --- |
| P11 all GLMs: `influence_curve` | pass | p06 |
| P12 another learner on a read model: `adaptive_baseline_plugin`, `std_error` raises `CapabilityError`, `plugin_std_error` kept | pass | p06 |
| P13 data-adaptive `treatment_learner` on g-computation keeps its interval | pass | p06 |
| P14 `weights_estimated=True`: `estimated_weight_plugin` | pass | p08 |
| P15 `supported` only on a G28/G29 configuration | pass | p06; support cross-check |
| P16 clusters are the curve's unit; the 20-cluster floor | pass | p05, p08 |
| P17 bootstrap percentile under `experimental`; `bca` refused | pass | p03, p08 |
| constant outcome on the baselines | pass: `constant_node_plugin`, point estimate only | p05b |

## C5 Refusals and redirection

| item | verdict | evidence |
| --- | --- | --- |
| P1 auxiliary role; cross-fit, MSM, trim, pooled-hazard and repeats refusals redirect to `LTMLE`/`SDR` | pass | p03 |
| P18 every SB and PG refusal row: named error and code, no learner fit first | pass (counted with a counting GLM) | p03 |
| P19 `survival_model=`, `targeting=`, `isotonic=`, `cluster_variance=`, `max_memory_bytes=` raise `TypeError` | pass | p03 |
| refusal text on the g-formula | X166-F2 (names the sequential estimators) | p03 |
| P20 a GLM family other than `"auto"` refused | X166-F3 (outcome learner accepted) | p08 |
| P21 a prediction through an aliased GLM column refused | pass | p05; unit tests |
| study string form with a method's own setting | X182-F4 (also seen here; was X166-F5) | p13 |
| point design with `"gcomp"`, `"ipw"`, `"parametric_gformula"` | pass: refused with a redirect to the point estimators | p07 |
| `estimators/iptw.py` (AdaptiveIPTW) redirections | pass: `axis_refusal`, `target_refusal` and `keyword_refusal` name TMLE as the alternative. Its estimator is X154's (roster) | read at `iptw.py:291-405` |

## C6 Diagnostics, assessment and run size

| item | verdict | evidence |
| --- | --- | --- |
| P25 support frame: one row per regimen and node, no `epsilon`/`converged` | pass | p08 |
| P26 `diagnostics.refute(estimand=...)` on all three | pass (about 1 s each at n = 1,000); without an estimand it reports `deferred` with the list, as for every multi-estimand fit | p10 |
| P26 simulated common-cause surface | pass by the library's tests (`test_simulated_confounding_longitudinal.py` runs it on all three) | |
| P27 `planned_fits` against counted fits | pass: gcomp and ipw equal (p07); g-formula 6 planned, 6 `GLM.fit` calls counted (p15) | p07, p15 |
| P28 the memory guard does not cover these estimators | pass as documented; this leaves X166-F1's peak unguarded | p03 |
| longitudinal MTP memory guard (owned): prediction against the traced peak, density route, in range | pass with `LogisticRegression` (1.33 at 20,000 x 10, the documented floor); X166-F8 with `GLM()` (0.30 at 20,000 x 10, 0.32 at 5,000 x 10) | p14 on main `5535a74b` |
| P29 fixed and rule-set dose rows | pass (unit tests `TestFixedDose`, `TestRuleSetDose`) | |

## C7 Scale (plan section 4)

Harness longitudinal law (5 nodes, 10 Gaussian covariates per node), route
`probes/scale/baseline_route.py`, every read model a `GLM` (the methods' defaults), one cold fit,
4-core cloud session. Records in `/tmp/audit-X166` on the session (not committed: the tables
below copy them, and [audit-evidence-X166.md](../X137/audit-evidence-X166.md) holds the specs).

| cell | wall s | peak RSS GB | peak above data, designs | verdict |
| --- | ---: | ---: | ---: | --- |
| gcomp 20k x 20 | 13 | 0.46 | 9.5 | pass |
| ipw 20k x 20 | 14 | 0.81 | 27.9 | pass at this size; R0 below |
| g-formula 5k x 20 / 20k x 20 / 40k x 20 | 56 / 254 / 515 | 0.91 / 2.35 / 3.11 | 100 / 101 / 68 | time linear in n |
| g-formula 5k x 50 / 5k x 100 / 20k x 100 | 122 / 212 / 1,043 | 1.49 / 2.33 / 4.00 | 132 / 125 / 55 | X166-F1 |
| g-formula R0 (100k x 100), extrapolated | about 5,200 (slow class) | about 13 | | X166-F1 (memory); the time is the method's own GLM fits and simulation, a note to X137 |
| gcomp R0 (100k x 100), cold / warm | 413 / 392 | 2.85 | 5.8 | pass (usable) |
| ipw R0 (100k x 100), cold / warm | 401 / 411 | 8.15 | 21.9 | X166-F9 (memory; time usable) |
| g-formula 20k x 100 / 40k x 100 after the F1 fix (#1158) | 778 / 1,589 | 1.41 / 1.60 | 14.7 / 8.2 | F1 fixed: the peak grows about 0.19 GB per 20k units, so R0 extrapolates to about 2.2 GB (about 5 designs), under the major line |

R1 (CatBoost) reaches only gcomp's outcome and pseudo-outcome and ipw's treatment and censoring
models, and the g-formula's outcome model; its learner time is the cell's, and the overhead is the
L0 row's. The g-formula's Gaussian covariate models must be `GLM`, so R1 does not change F1.
The harness counts no `GLM` fit (fits 0), so `planned_fits` was checked against a counting learner in p07 instead.

## Global state

pass: no frame mutation, no warnings-filter or RNG leakage, no open figure (p02).
