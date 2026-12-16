# X151 promises (C1)

Pinned cleverly-tmle `7fec4e78`. One line per promise, with the check that tests it. Sources:
`docs/user-guide/data-design.md` (two-phase and case-control, observation weights, replicate
designs), `docs/technical-reference/point-treatment-tmle.md#two-phase-and-case-control-samples`,
`docs/technical-reference/replicate-weights.md`, `docs/technical-reference/inference.md`
(clusters, unequal sizes, few clusters, replicate weights), `data/weighting.py` module docstring,
support rows `T59`, `T-two-phase-tmle`, `T-case-control`, the cluster floors in
`_inference_status.py`. Status: complete (2026-12-07). Each promise points at its verdict;
the full verdict per checklist item is [coverage.md](coverage.md).

## Clusters and the few-cluster floors

| # | promise | source | check | verdict |
| --- | --- | --- | --- | --- |
| K1 | the clustered variance sums the curve within clusters; it "holds at unequal sizes" (delta method of the ratio of cluster means, Wang, Park, Small and Li 2024 with cluster size a bounded random attribute) | inference.md "Unequal cluster sizes", natural-extension-verdicts (g) | S1 study (alarm X150-F5): coverage and SE ratio over a ladder of dominant-cluster shares | [X151-F1](../../external-review/library-audit-2026-12-06/findings/X151-F1.md) (blocker) |
| K2 | below 40 positive-mass clusters a t(J-2) reference; below the fit's floor `few_cluster_plugin` and experimental; below 3 no interval | inference.md "Few clusters" | probe p06, p07: J = 2, 3, 9, 10, 39, 40 with zero-weight clusters | pass (p06, p07): J = 2 no interval; 3, 4 `few_cluster_plugin`; 9, 10, 39 `supported` on t(J-2); zero-weight clusters counted out of the df |
| K3 | `cluster=` changes the unit for covariance and folds, not the estimand; a cluster stays intact in every split | inference.md "Clusters" | probe p06: fold record vs cluster labels; in-sample psi unchanged by cluster= | pass (p06): in-sample psi unchanged exactly; folds keep clusters whole (`learners/crossfit.py:1378`) |
| K4 | the floors count clusters, never their mass | `cluster_inference_status` docstring | S1 (reads J only); finding if S1 confirms | [X151-F1](../../external-review/library-audit-2026-12-06/findings/X151-F1.md) (the floors read J only); row-sparse arms [X151-F5](../../external-review/library-audit-2026-12-06/findings/X151-F5.md) |

## Observation weights

| # | promise | source | check | verdict |
| --- | --- | --- | --- | --- |
| W1 | the estimand is Psi(P_w); the estimator is TMLE on P_{n,w}: weights all one equal no weights; psi and SE invariant to w -> c w | weighting.py docstring | p03 (a), (b): pass, exact | pass, exact (p03 a, b) |
| W2 | integer weights reproduce the duplicated-row point estimate; the SE is a probability-weight SE, and a count-like column warns with the factor sqrt(mean w) | weighting.py, `warn_if_counts` | p03 (c): psi exact; SE ratio 1.53 against the warning's "roughly 1.42" (pass, "roughly") | pass (p03 c); does not carry over to two-phase: [X151-F12](../../external-review/library-audit-2026-12-06/findings/X151-F12.md) |
| W3 | zero weights drop rows | data-design | p03 (d): psi exact; SE differs 8e-5 relative (pass) | pass (p03 d) |
| W4 | the SE is Var_n(IC)/n of the weighted curve | weighting.py | p03 (e): exact | pass, exact (p03 e) |
| W5 | concentrated weights warn with the effective sample size, and `g_bounds='auto'` resolves from it | `warn_if_concentrated` | p03 (f): warns at Kish n 20; Kish n below 3 crashes: X150-F2 (filed by X150, not refiled) | pass at Kish n 20 (p03 f); Kish n below 3: X150-F2 |

## Two-phase samples

| # | promise | source | check | verdict |
| --- | --- | --- | --- | --- |
| P1 | a declared `sampling_probability=` is used, never a learned one | data-design, plan T1 | p01: `sampling_learner` that raises on fit, a prior-only dummy and logistic give identical psi and SE, in sample and cross-fitted: pass | pass (p01); a declared pi is clipped silently: [X151-F13](../../external-review/library-audit-2026-12-06/findings/X151-F13.md) |
| P2 | each curve is C/pi* D^F - (C/pi* - 1) G on all n rows, nonzero off phase two; variance Var_n(IF)/n | technical reference | p04: SE^2 == Var_n(IC)/n exact; IC nonzero on every off-phase-two row: pass | pass, exact (p04) |
| P3 | `result.extra["two_phase"]` records counts, route, bounds, bound share, tilt steps and scores, basis, R^2, first pass | technical reference | p04: all keys present: pass | pass (p04) |
| P4 | support: in sample, binary outcome, arm means and contrasts, declared or fitted pi read supported; cross-fitted reads experimental | `T-two-phase-tmle` | p01, p04: in sample supported, cross-fitted experimental: pass | pass (p01, p04); with user `weights=`: [X151-F12](../../external-review/library-audit-2026-12-06/findings/X151-F12.md) |
| P5 | refusals of the table, before any learner | technical reference "Refusals" | p10 by hand (X145's fuzzer has no two-phase case) | pass (p10): 0 fits before each refusal, `planned_fits` raises the same; declared pi = 1 gets the fitted text: [X151-F13](../../external-review/library-audit-2026-12-06/findings/X151-F13.md) |
| P6 | `phase_one_learner` regresses the full-data curves on V | technical reference | p01: a classifier passed as `phase_one_learner` fails with scikit-learn's raw "Unknown label type: continuous" (candidate minor, class api) | [X151-F8](../../external-review/library-audit-2026-12-06/findings/X151-F8.md) |

## Case-control samples

| # | promise | source | check | verdict |
| --- | --- | --- | --- | --- |
| Q1 | no sampling learner is consulted; weights q0/n1 and (1-q0)/n0 | technical reference | p01: a raising `sampling_learner` is never fitted: pass | pass (p01) |
| Q2 | design I variance is the within-stratum variance with n_y/(n_y-1) | technical reference | p04 plus code read (`case_control_estimates` rescales the stored curve): exact: pass | pass, exact (p04 plus code read) |
| Q3 | `prevalence_se` adds sigma^2 a0^2 | technical reference | p05: added variance 1.08e-8 against a refit derivative's 0.82e-8 (first-order agreement; the derivative includes nuisance refits): pass, reported | pass, first order (p05) |
| Q4 | an estimated prevalence reads experimental; in sample exact prevalence supported | `T-case-control` | p04: pass | pass (p04) |

## Replicate designs

| # | promise | source | check | verdict |
| --- | --- | --- | --- | --- |
| R1 | BRR on a balanced Hadamard equals sum_h (T_h1 - T_h2)^2 / n^2; JK1 equals the cluster IC variance of the PSUs | inference.md "Replicate weights" | p02: exact to 1e-15, in sample and cross-fitted: pass | pass, exact (p02) |
| R2 | "the point estimate is unchanged" by `replicates=` | replicate-weights.md, data-design | p02: in sample exact; cross-fitted with `strata=` the estimate moves (0.2325 vs 0.2317) because folds are PSU-balanced within strata (candidate docs nit) | in sample pass; cross-fitted with `strata=`: [X151-F9](../../external-review/library-audit-2026-12-06/findings/X151-F9.md) |
| R3 | t reference on the design df (16 for BRR at 16 strata, 31 for JK1 at 32 PSUs) | inference.md | p02: pass | pass (p02) |
| R4 | T59 rows cover a continuous outcome in sample, bounded cross-fitted; others experimental with the nearest row named | `T59` | p02: binary outcome reads experimental "differing on outcome": pass | pass (p02, p09); type check [X151-F2](../../external-review/library-audit-2026-12-06/findings/X151-F2.md) |
| R5 | replicate variance at R0 (100k x 100) costs no refit on the linearized route | roster extra focus | X145 harness cells (C6); refit route by findings review 1 | pass: linearized BRR 2.3 s, JK1 7.0 s at R0; the refit route (JK1, 100 reps) 122.9 s, 1.05 GB peak ([X136 evidence](../../external-review/library-audit-2026-12-06/evidence/X136/audit-evidence-X151.md)) |
| R6 | PSUs independent "with bounded size" | replicate-weights.md "Conditions" | same mechanism as K1; S1 result applies to the replicate tier's PSU sizes (to read after S1) | [X151-F1](../../external-review/library-audit-2026-12-06/findings/X151-F1.md) ("also applies", not measured on PSUs) |
