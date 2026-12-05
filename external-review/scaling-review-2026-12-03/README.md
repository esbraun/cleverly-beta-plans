# Wide-feature scaling review, 2026-12-03

Eric asked (2026-12-03 07:51Z) where scaling to about 1,000,000 rows with several hundred features
breaks down across the estimators, which methods get a clean pass, and for priority rows that
assess each problem and identify fixes. This review reads cleverly-tmle main `628f4134` and builds
on the [2026-11-14 assessment](../scaling-assessment-2026-11-14.md) (n up to 1m, p = 4) and the
fixes of closed row X106. The new angle is wide p.

Method: five exploration passes (shared infrastructure, point estimators, longitudinal, survival,
diagnostics) read the hot paths and ran small single-thread benchmarks (n up to 100k, p up to
about 800) with cheap explicit learners, measuring tracemalloc or RSS peaks, then extrapolated to
1e6 x 500. Nothing ran at 1e6 x 500; every large figure is an extrapolation or source arithmetic,
labelled in the area reports. One float64 copy of a 1e6 x 500 covariate matrix is 4.0 GB.

| area | report |
| --- | --- |
| shared infrastructure (data, learners, inference, serialization) | [infrastructure.md](infrastructure.md) |
| point-treatment estimators, Riesz, exposure ranking | [point.md](point.md) |
| longitudinal estimators and interventions | [longitudinal.md](longitudinal.md) |
| survival (continuous and discrete time) | [survival.md](survival.md) |
| diagnostics, sensitivity, validation, plotting | [diagnostics.md](diagnostics.md) |

## Clean passes at 1e6 x 500 (given the learner's own cost)

- Fluctuation and targeting code, influence curves, cluster, bootstrap and replicate variance
  plumbing, multiplier bands (bounded buffer; about 85-125 s per 10,000-draw band).
- Conditional / effect-modification TMLE, EP learner (fixed and cross-validated sieve), point MSM
  and effect curves, AdaptiveIPTW; DR-TMLE except its leave-two-out fit multiplier; derivative
  C-TMLE search.
- Regimen MSM, `LearnedRegimen`, structural nested mean, hazard LTMLE with baseline-only
  covariates, SurvivalDRTMLE, the classifier density-ratio route for longitudinal MTPs (all
  beyond the shared history-design copies in X137).
- Continuous-time survival walk memory (X106 C2 holds; under 3 GiB predicted at 1e6, p-free).
- Default `assess()` / `validate()` (about 4 s at 1e6, p-free), truncation curves, the doubly
  robust omitted-variable family, positivity, e-values, missingness and tipping points,
  `benchmark()`, simulated-confounding cells, the placebo refuter, every plot except
  `balance`, study report construction.
- Data ingestion's duplicate-column detection (hash plus byte check, O(np)).

Point TMLE (all its targets) passes on time (library overhead about 90 s at 1e6 x 500) but holds
about 3.1 copies of X plus the user's frame, so it needs about 16 GB with no-op learners (X136).

## Rows

| row | chokepoints (area report ids) | worst severity |
| --- | --- | --- |
| X136 | point-route copies of X (infra 2, 3, 13; point C1, C6, C9, C10), no memory preflight on point routes (infra 12), `n_jobs` memory (infra 11), data fingerprint copies (infra 10, diag C8), saved artifacts carry X twice (infra 9) | major |
| X137 | longitudinal history designs R+2 live copies and per-(fold, regimen, node) rebuilds (long C1), sequential g-comp/IPW (C2), parametric g-formula projections (C3), pooled hazard stacks (C7), long-panel ingestion loop (C8), Deep LTMLE token padding (C9), hazard one-step walk in T (C10), survival hazard-route copies (surv C-7) | blocker |
| X138 | library `GLM` Gram-Schmidt and alias checks, `ParametricOutcome` copies, outcome screener, L1 logistic path, SuperLearner candidate-major gathers and missing fit-cost gate, default random-forest cost (infra 1, 4, 5, 6) | blocker (default stack time) |
| X139 | Cox Newton Hessian O(n q^2) without BLAS (exact gemm form prototyped at 36-140x), Cox working memory, stale continuous-survival memory guard that refuses fits about 100x too early, serial nuisance phase, quadratic walk time, unchunked continuous-time longitudinal TMLE (surv C-1 to C-6, m-1 to m-3) | blocker |
| X140 | greedy C-TMLE O(p^2) fits and unbounded cache, per-arm designs and lasso candidate retention (point C2-C4); SurvivalCTMLE about 2p^2 targeting solves, no guard (surv C-8, long C4) | blocker |
| X141 | adaptive TMLE p^2/2 dictionary with 13 copies and a Python solver (point C5), Riesz tensor dictionary J^d (point C8), blip projection kron design (long C5) | blocker |
| X142 | binned density at wide p (infra 7, point C7, long C6, sparse route off above p about 22, longitudinal guard lacks a p x B term), classifier ratio and `DoseSecondOrder` copies (infra 8), `learners()` density coverage test (diag C4) | blocker |
| X143 | `simulated_confounding(benchmark_covariates=)` (diag C1), plugin nu2 stack (C2), continuous `marginal_bounds` quantile LP (C3), `covariate_balance` (C5, C10), refute per-draw copies and checks (C6, C7, C9, C11, C12), balance plot height (C14) | blocker |

Each row first assesses its chokepoints (confirm the diagnosis on a bounded large cell, separate
exact fixes from analysis changes) and writes a fix plan under the
[review procedure](../scaling-assessment-2026-11-14/review-procedure.md). Analysis changes (fewer
bins, folds, draws or candidates, screening, a different learner) are user choices, not fixes.
