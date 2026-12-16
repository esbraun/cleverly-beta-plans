# X143 audit evidence from X175 (omitted-variable sensitivity and simulated confounding)

Audit row X175, pinned cleverly-tmle `4e57880a`, cloud session (4 cores, 15 GB), X145 harness,
route `external-review/library-audit-2026-12-06/evidence/X143/X175-scale/sens_route.py` (the base point TMLE fit runs in the build stage;
each timed call is one sensitivity operation). Point law, binary outcome, n = 100,000, p = 100
(355 encoded columns), L0, default cross-fitting (20 learner fits per fit).

| chokepoint | cell | result at 100k x 100 | reading |
| --- | --- | --- | --- |
| C1 `simulated_confounding(benchmark_covariates=)` | `X175-R0-calibration-k1` (zero grid, one covariate) | stopped by the harness at 13 GB after 449 s, peak 14.1 GB | reproduced, worse than a threshold: blocker X175-F2. LP alone: +0.31 / +0.94 / +2.17 GB at n = 5k / 10k / 20k, about 0.11 GB per 1,000 rows |
| C2 `omitted_confounding(nu2_estimator="plugin")` | `X175-R0-bound_plugin` (scikit-learn `LogisticRegression` on all 355 columns, so the stack runs) | 2.6 to 3.1 s per call, peak 1.64 GB (3 to 3.4 designs above the data) | not reproduced at this size (P = 356) |
| (no chokepoint) doubly robust bound, robustness value, 20 x 20 contour | `X175-R0-bound` | 0.12 to 0.14 s, peak 1.25 GB | clean |
| (no chokepoint) `benchmark()`, one covariate | `X175-R0-benchmark` | 6.8 to 8.0 s, one refit of 20 learner fits against an 8.9 s base build | clean, per-refit cost below 1.3 x |
| (no chokepoint) `benchmark()`, one covariate, R1 (CatBoost) | `X175-R1-benchmark` | 147 to 160 s for one refit of 20 learner fits against a 158 s base build, peak 1.86 GB | clean, usable: 0.93 to 1.01 x the fit |
| (no chokepoint) 3 x 3 planted-confounder surface, no calibration | `X175-R0-simulated` | 54 to 58 s for 8 refits (160 learner fits), 6.4 s learner, peak 1.32 GB | clean, about 7 s per refit |
| (no chokepoint) 3 x 3 planted-confounder surface, R1 (CatBoost) | `X175-R1-simulated` | 1,334 s for 8 refits (160 learner fits) against a 187 s base build, peak 1.57 GB | clean, usable: 0.89 x the fit per refit |

Records: `external-review/library-audit-2026-12-06/evidence/X143/X175-scale/scale-*.json`. The C1 p ladder is X143's (it owns the X175-F2 fix).
