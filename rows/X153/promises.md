# X153 promises (C1)

Pinned cleverly-tmle `952a8ccf` (main, 2026-12-07). Sources: technical reference
`collaborative-tmle.md` (CT), `dr-tmle/` (DR), `scope-and-refusals.md` (SR), user guide
`methods-learners.md` and `run-time-and-memory.md` (UG), the collaborative-tmle tutorial (TU).
Each promise names the check that tests it; verdicts are in [coverage.md](coverage.md).

## Collaborative TMLE

| id | promise (source) | check |
| --- | --- | --- |
| P1 | C-TMLE fits point arm-axis `ate`, `ey`, `ey1`, `ey0`, `rr`, `or`; a study selects for the identified estimand when `selection_estimand` is unset (CT Variations) | p02 targets |
| P2 | a `selection_estimand` not among the reported estimands raises `MethodConfigurationError` (CT) | p03 |
| P3 | the selection path is deterministic under `random_state` (T2) | p02 reruns |
| P4 | `planned_fits` states the fit count before the fit; exact for the selector paths, an upper bound under `patience` (T2, UG) | p02 global sklearn spy |
| P5 | `CTMLESelection` counts `candidate_fits`, `mechanism_fits`, `target_solves` per branch; the selection summary's "Search work" line sums them (CT) | p02 |
| P6 | selector paths report no SE, CI or p-value; the derivative path takes the ordinary TMLE status (CT, inference refusal) | p02 |
| P7 | `id=` refused on every strategy but `"derivative"`; `available_methods` keeps `collaborative_tmle` on a clustered design (CT) | p03 |
| P8 | `targeting_scheme="fold"` and `cv_evaluation=True` refused (CT) | p03 |
| P9 | a selector fit refuses `stratify_by="treatment"` at every `cross_fit`; `oat` in sample accepts it (CT) | p03 |
| P10 | a cross-fitted continuous outcome needs `q_bounds` (CT) | p03 |
| P11 | the selection split gets its own preflight: a selection fold lacking an arm refuses before the first learner (CT) | p03 |
| P12 | `selection_split=` labels `0..V-1`, one per row; `selection_folds` must equal `V` (CT) | p03 |
| P13 | `lambdas=` two or more strictly decreasing non-negative penalties (CT) | p03 |
| P14 | `patience=` positive integer; refused on strategies that score no path (CT Patience) | p03 |
| P15 | `ordering=` must cover the pool, names known covariates; `candidates=` name covariates of the pool (CT, R-h5) | p03 |
| P16 | `oat` refuses `treatment_adjustment=` (R-h2); selectors search only `W_g` (CT) | p03 |
| P17 | `CTMLE` on an `incremental=` fit: "wrong by construction, not a gap" (CT) / `implementation_gap`, F5 (SR) | p03 |
| P18 | omitted-variable outputs refuse a collaborative fit except `"derivative"`; `assume_consistent_mechanism=True` lifts the bound and RV as points (CT) | X175 p06/p13 (bound), p05 here |
| P19 | retargeting holds the selection fixed; the continuation score is numerically zero (CT) | p04 |
| P20 | greedy search size and cache bounded or guarded; fit count stated before it runs (T2, extra focus) | scale cells |

## DR-TMLE

| id | promise (source) | check |
| --- | --- | --- |
| P21 | the three equations (8), (9), (10) are solved at the arrays the curve is built from, in sample and cross-fitted, foldwise and pooled (DR index) | p01: independent recomputation from the fluctuation state |
| P22 | the reported curve is `D = D* - D*_Q - D*_g`; the corrections' means are zero, so the point equals the plug-in of `Q*` (DR index) | p01: hand curve equals the library's to 1.8e-15 |
| P23 | `guard=()` is bit for bit the plain TMLE (DR index) | p01 |
| P24 | `guard` is crossed: `"Q"` adds equation (9), `"g"` equation (10) (DR index) | p01 |
| P25 | `reduced_crossfit="foldwise"` refused below three folds and with `targeting="one_step"` at a non-empty guard (DR Variations) | p05 |
| P26 | a classifier or `ParametricOutcome` in a regression slot refused before any learner fits (DR Variations) | p05 |
| P27 | `planned_fits` gives an upper bound with the 50-round limit; "at most 3170, at least 230" on the guide's data (UG) | plan_counts |
| P28 | DR-TMLE fit multiplier over TMLE at scale (extra focus) | scale cells |
