# X166 coverage

Pinned cleverly-tmle main `f89da19b`. Probes in `probes/` (`_common.py` holds the panel and the
fit helpers; the scale scripts in `probes/scale/` run from the audit folder, where they import
`harness`). Verdicts: pass, a finding id, or n/a with the reason. "exact" and "asymptotic" as in
plan section 2; asymptotic checks judge |z| <= 3 Monte Carlo SE.

Findings: X166-F1 (major, scale), X166-F2 to F7 (minor). Owned from X146: X146-F9 (major, fixed by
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
| study string form with a method's own setting | X166-F5 | p13 |
| point design with `"gcomp"`, `"ipw"`, `"parametric_gformula"` | pass: refused with a redirect to the point estimators | p07 |
| `estimators/iptw.py` (AdaptiveIPTW) redirections | pass: `axis_refusal`, `target_refusal` and `keyword_refusal` name TMLE as the alternative. Its estimator is X154's (roster) | read at `iptw.py:291-405` |

## C6 Diagnostics, assessment and run size

| item | verdict | evidence |
| --- | --- | --- |
| P25 support frame: one row per regimen and node, no `epsilon`/`converged` | pass | p08 |
| P26 `diagnostics.refute(estimand=...)` on all three | pass (about 1 s each at n = 1,000); without an estimand it reports `deferred` with the list, as for every multi-estimand fit | p10 |
| P26 simulated common-cause surface | pass by the library's tests (`test_simulated_confounding_longitudinal.py` runs it on all three) | |
| P27 `planned_fits` against counted fits | pass for gcomp and ipw (equal); g-formula: the counting GLM cannot see its template-built GLMs, so the count was checked by reading `plan_models` | p07 |
| P28 the memory guard does not cover these estimators | pass as documented; this leaves X166-F1's peak unguarded | p03 |
| P29 fixed and rule-set dose rows | pass (unit tests `TestFixedDose`, `TestRuleSetDose`) | |

## C7 Scale (plan section 4)

SCALE_PLACEHOLDER

## Global state

pass: no frame mutation, no warnings-filter or RNG leakage, no open figure (p02).
