# X151 promises (C1)

Pinned cleverly-tmle `7fec4e78`. One line per promise, with the check that tests it. Sources:
`docs/user-guide/data-design.md` (two-phase and case-control, observation weights, replicate
designs), `docs/technical-reference/point-treatment-tmle.md#two-phase-and-case-control-samples`,
`docs/technical-reference/replicate-weights.md`, `docs/technical-reference/inference.md`
(clusters, unequal sizes, few clusters, replicate weights), `data/weighting.py` module docstring,
support rows `T59`, `T-two-phase-tmle`, `T-case-control`, the cluster floors in
`_inference_status.py`. Status: in progress (first pass written 2026-12-06; tutorials and the
weights docs pass still to add).

## Clusters and the few-cluster floors

| # | promise | source | check |
| --- | --- | --- | --- |
| K1 | the clustered variance sums the curve within clusters; it "holds at unequal sizes" (delta method of the ratio of cluster means, Wang, Park, Small and Li 2024 with cluster size a bounded random attribute) | inference.md "Unequal cluster sizes", natural-extension-verdicts (g) | S1 study (alarm X150-F5): coverage and SE ratio over a ladder of dominant-cluster shares |
| K2 | below 40 positive-mass clusters a t(J-2) reference; below the fit's floor `few_cluster_plugin` and experimental; below 3 no interval | inference.md "Few clusters" | probe (to do): J = 2, 3, 9, 10, 39, 40 with zero-weight clusters |
| K3 | `cluster=` changes the unit for covariance and folds, not the estimand; a cluster stays intact in every split | inference.md "Clusters" | probe (to do): fold record vs cluster labels; in-sample psi unchanged by cluster= |
| K4 | the floors count clusters, never their mass | `cluster_inference_status` docstring | S1 (reads J only); finding if S1 confirms |

## Observation weights

| # | promise | source | check |
| --- | --- | --- | --- |
| W1 | the estimand is Psi(P_w); the estimator is TMLE on P_{n,w}: weights all one equal no weights; psi and SE invariant to w -> c w | weighting.py docstring | p03 (a), (b): pass, exact |
| W2 | integer weights reproduce the duplicated-row point estimate; the SE is a probability-weight SE, and a count-like column warns with the factor sqrt(mean w) | weighting.py, `warn_if_counts` | p03 (c): psi exact; SE ratio 1.53 against the warning's "roughly 1.42" (pass, "roughly") |
| W3 | zero weights drop rows | data-design | p03 (d): psi exact; SE differs 8e-5 relative (pass) |
| W4 | the SE is Var_n(IC)/n of the weighted curve | weighting.py | p03 (e): exact |
| W5 | concentrated weights warn with the effective sample size, and `g_bounds='auto'` resolves from it | `warn_if_concentrated` | p03 (f): warns at Kish n 20; Kish n below 3 crashes: X150-F2 (filed by X150, not refiled) |

## Two-phase samples

| # | promise | source | check |
| --- | --- | --- | --- |
| P1 | a declared `sampling_probability=` is used, never a learned one | data-design, plan T1 | p01: `sampling_learner` that raises on fit, a prior-only dummy and logistic give identical psi and SE, in sample and cross-fitted: pass |
| P2 | each curve is C/pi* D^F - (C/pi* - 1) G on all n rows, nonzero off phase two; variance Var_n(IF)/n | technical reference | p04: SE^2 == Var_n(IC)/n exact; IC nonzero on every off-phase-two row: pass |
| P3 | `result.extra["two_phase"]` records counts, route, bounds, bound share, tilt steps and scores, basis, R^2, first pass | technical reference | p04: all keys present: pass |
| P4 | support: in sample, binary outcome, arm means and contrasts, declared or fitted pi read supported; cross-fitted reads experimental | `T-two-phase-tmle` | p01, p04: in sample supported, cross-fitted experimental: pass |
| P5 | refusals of the table, before any learner | technical reference "Refusals" | to do (with X145 fuzzer output) |
| P6 | `phase_one_learner` regresses the full-data curves on V | technical reference | p01: a classifier passed as `phase_one_learner` fails with scikit-learn's raw "Unknown label type: continuous" (candidate minor, class api) |

## Case-control samples

| # | promise | source | check |
| --- | --- | --- | --- |
| Q1 | no sampling learner is consulted; weights q0/n1 and (1-q0)/n0 | technical reference | p01: a raising `sampling_learner` is never fitted: pass |
| Q2 | design I variance is the within-stratum variance with n_y/(n_y-1) | technical reference | p04 plus code read (`case_control_estimates` rescales the stored curve): exact: pass |
| Q3 | `prevalence_se` adds sigma^2 a0^2 | technical reference | p05: added variance 1.08e-8 against a refit derivative's 0.82e-8 (first-order agreement; the derivative includes nuisance refits): pass, reported |
| Q4 | an estimated prevalence reads experimental; in sample exact prevalence supported | `T-case-control` | p04: pass |

## Replicate designs

| # | promise | source | check |
| --- | --- | --- | --- |
| R1 | BRR on a balanced Hadamard equals sum_h (T_h1 - T_h2)^2 / n^2; JK1 equals the cluster IC variance of the PSUs | inference.md "Replicate weights" | p02: exact to 1e-15, in sample and cross-fitted: pass |
| R2 | "the point estimate is unchanged" by `replicates=` | replicate-weights.md, data-design | p02: in sample exact; cross-fitted with `strata=` the estimate moves (0.2325 vs 0.2317) because folds are PSU-balanced within strata (candidate docs nit) |
| R3 | t reference on the design df (16 for BRR at 16 strata, 31 for JK1 at 32 PSUs) | inference.md | p02: pass |
| R4 | T59 rows cover a continuous outcome in sample, bounded cross-fitted; others experimental with the nearest row named | `T59` | p02: binary outcome reads experimental "differing on outcome": pass |
| R5 | replicate variance at R0 (100k x 100) costs no refit on the linearized route | roster extra focus | scale cell, waits for X145 |
| R6 | PSUs independent "with bounded size" | replicate-weights.md "Conditions" | same mechanism as K1; S1 result applies to the replicate tier's PSU sizes (to read after S1) |
