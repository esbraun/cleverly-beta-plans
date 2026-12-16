# Audit evidence from X178 (diagnostics core)

Pinned cleverly-tmle `main` 4e57880a, harness of `external-review/library-audit-2026-12-06/`.
Route `external-review/library-audit-2026-12-06/evidence/X143/X178-scale/assess_route.py` (point TMLE ATE, binary outcome, cross-fitted, default
targeting), one cold and one warm fit, then each assessment operation timed cold (cache cleared).

| cell | fit wall | `nuisance_models` | `validate` | `run_all` | `assess()` | `assess(include_retargets=True)` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R0 (100k x 100, L0) | 7.8 s | 5.4 s | 5.6 s | 5.5 s | 5.5 s | 6.0 s |
| R1 (100k x 100, CatBoost) | 175 s | 5.2 s | 5.0 s | 5.6 s | 5.9 s | 6.3 s |

`support`, `score_equations` and `influence` each take under 0.1 s. Each check's RSS growth is at most 15.6 MB; the cells' whole-run peaks are 1.19 GB (R0) and 1.46 GB (R1). Raw numbers: `external-review/library-audit-2026-12-06/evidence/X143/X178-scale/cells/`. Nearly all of the combined
reports' time is `nuisance_models` (its inverse-weight calibration redraws). No threshold of plan
section 4 is breached: a no-refit diagnostic's bar is max(60 s, 0.5 x fit wall).

Not reproduced at this size: none of X143's chokepoints is in the no-flag combined report on this
route. The refit rows (`refute`, `benchmark`, `simulated_confounding`, `marginal_bounds`) are
X172 to X177's cells. Outside this route, a guarded DR-TMLE fit's no-flag `assess()` refits every
reduced regression for its E-value (X178-F2: 780 learner fits at n = 1,500). With CatBoost, a
binary-outcome fit must declare regressors for the reduced outcome and residual slots, and the
reduced treatment slot falls back to the CatBoost treatment classifier: 3,000 CatBoost fits on
one-column designs per `assess()`, set by the folds, about 65 minutes at n = 100,000 (`p15`, `p16`).
