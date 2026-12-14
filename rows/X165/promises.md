# X165 promise inventory (C1)

Pinned cleverly-tmle commit: `7f92b9e2` (main, 2026-12-07). One line per promise, with the probe
(`probes/pNN_*.py`) or coverage item that tests it. Sources: `docs/user-guide/longitudinal-estimators.md`
(UG-E), `longitudinal-plans.md` (UG-P), `survival-competing-events.md` (UG-S), `capabilities.md`
(UG-C), `docs/technical-reference/structural-dynamic-effects.md` (TR-S), `blip-projections.md`
(TR-B), `longitudinal-tmle.md` sections "Separable effects" and "Learned regimens" (TR-L),
`scope-and-refusals.md` (SR), docstrings, support rows `G42`, `G47`, `G49`, `G66`
(`_support_rows.py`), and the tutorials `two-decision-rules` and `separable-effects`.

## Structural nested mean model (`StructuralNestedMean`, `snmm`)

| # | promise | source | check |
| --- | --- | --- | --- |
| P1 | the doc example runs; `blip(node)` is a features x coding matrix; `snmm()` is the one-call form of the class | UG-E "Estimate structural blips" | p01 (`snmm` equals the class exactly) |
| P2 | the static levels and contrasts follow from the blips and `ey_reference`; a reference swap inverts the contrast | UG-E, TR-S | p01 (exact) |
| P3 | at population weights with saturated `GLM` nuisances the fit equals the g-formula truth of every blip, level and contrast | TR-S "Identification", study exact cells | p02 exact (laws S2, S3, H, K, C: max error 1.4e-15) |
| P4 | cross-fitted influence-curve intervals cover under the linear SNMM with rate-conditioned nuisances | TR-S "Influence curves", "Status" | p02 smoke (S2, H; n = 2,000, 200 reps, 5 folds `GLM`): no alarm, coverage 0.92 to 0.96 |
| P5 | status table: cross-fitted and in-sample `GLM` show the interval; in-sample other learners take `adaptive_baseline_plugin` and `ci` raises; 3 to 19 clusters take `few_cluster_plugin`; fewer than 3 a no-variance plug-in | TR-S "Status" | p03 (in-sample `GLM`, in-sample forest, 10 clusters, one cluster) |
| P6 | every row carries the "valid under the linear SNMM" label in summary and `to_frame()`; survives `save()`/`load()` | TR-S | p01 |
| P7 | `supported` only on a `G42` key (cross-fitted, Gaussian, listed laws); everything else `experimental` | TR-S "Support label" | p01 (doc example binary: experimental), p03d (Gaussian two binary nodes: supported) |
| P8 | refusal table: rules/MTPs/stochastic, IPSI, censoring, survival, repeated, held decision, declared mechanism, `msm=`, `markov_order`, mixed node, covariate feature with a level, dose outside range, dose excluding 0, Jacobian block below `min_eigenvalue`, bad feature, `check_model` on a withheld status | TR-S "Refusals" | p03, p03b, p03c, p03d; **X165-F1** (the `min_eigenvalue` refusal misses a structural positivity violation) |
| P9 | `regression_learner=` is needed for a binary outcome with a dose or continuous feature when the outcome learner is a classifier; a classifier is refused with that advice | UG-E, docstring | p03b: sklearn classifier refused with advice; **X165-F3** (cleverly's own `GLM(binomial)` fails with a raw `GLM` error instead) |
| P10 | a feature may read baseline columns, covariates through its node, earlier treatments; a tuple is a product; node keys by number or treatment column | UG-E, `_blip_features` doc | p03 (each accepted and refused form) |
| P11 | `check_model()` refits `LTMLE` on the same rows and folds and reports a joint Wald statistic | UG-E, TR-S | p03 (cross-fitted check runs) |
| P12 | `positivity_margin` truncates nothing and only feeds the diagnostic share; diagnostics expose the smallest standardized eigenvalue | docstring | p03c, p03d |

## Blip projections (`BlipProjection`, `blip_projection`)

| # | promise | source | check |
| --- | --- | --- | --- |
| P13 | doc example runs; `blip(t)`, `node_fit(t)`, one joint covariance; `blip_projection()` equals the class | UG-E | p04 |
| P14 | intervals target the weighted least-squares summary without linearity; coverage 0.94 to 0.96 in the study's settings | UG-E, TR-B "Status" | p05 smoke (laws P, K; n = 2,000, 200 reps, cross-fitted saturated): no alarm |
| P15 | refusal table (link, `msm=`/`regimens=`, continuous node, held treatment, bad features, weights declarations, `nodes=`/`reference=`, `horizons=`, singular M_t, constant followers) | SR "Blip projections", TR-B | p04 (each), p04b (positivity: refused by the regimen-support check) |
| P16 | clusters and observation weights run and read `experimental` | UG-E, TR-B "Status" | p04: weights run; **X165-F2** (fewer than 40 clusters crash at the default `simultaneous=True`) |
| P17 | `diagnostics.refute()` refuses `implementation_gap` (X82); the E-value refuses `different_estimand` | TR-B "Assessment" | p04 |
| P18 | `supported` on the `G66.*` keys only | TR-B "Status" | p04, p05 (doc example: experimental) |

## Learned regimens (`LTMLE(regimens=LearnedRegimen())`)

| # | promise | source | check |
| --- | --- | --- | --- |
| P19 | doc example: interval, `supported`, record `describe()` with treated shares and disagreement | UG-P "Declare a dynamic rule" | p06 on the doc's panel (seed 11): interval 0.735 to 0.811, `supported`, shares 0.97 to 1 and 0.94 to 1, disagreement 3% and 14%, exactly as printed |
| P20 | target is the stacked value of the fold rules; interval covers it under correct mechanisms | TR-L "Learned regimens", G47 | p06c smoke (study law, n = 2,000, 200 reps, own seeds): bias -0.4 MCSE, coverage 0.950 |
| P21 | `fold_rules` shape (folds, rows, K), fold weights sum to one; record survives save/load | TR-L | p06 |
| P22 | refusals: one node, another regimen beside it, `n_folds=1`, `repeats>1`, `n_bootstrap`, weights, `id=`, one-step, selecting pseudo learner (any wrapper), SDR/IPSI, non-binary node, `msm=`, refit surfaces, `rule_kind="estimated"` | TR-L table, UG-P | p06, p06b (all fire; constant weights fold to unweighted) |
| P23 | three nodes read `supported` (G66), four or more `experimental` | UG-P, G66 | p06; **X165-F5** (TR-L table still says more than two nodes read experimental) |
| P24 | `planned_fits` refuses a learned regimen with a named alternative | refusal text | scale pilot (refused with the message) |

## Separable effects (`Separable`)

| # | promise | source | check |
| --- | --- | --- | --- |
| P25 | doc example runs through `CausalStudy`; contrasts reported per cause | UG-S | p07 |
| P26 | reduction: equal levels give the static arm exactly; the other `first=` gives a different functional | TR-L "Separable effects" checks table | p07 (exact equality; order moves the estimate) |
| P27 | refusals: non-hazard engines, iterative targeting, `n_bootstrap`, stopping, `ratio_trim`, two orders, `eliminate`, no static arm, bad arms / first / levels, one or three causes, positivity | SR "Separable effects" | p07 (each fires with the documented type) |
| P28 | separated cells and boundary nodes warn and take the documented status | TR-L, SR row 152 | p07b (`constant_node_plugin` with a `DataWarning`) |
| P29 | `supported` only on `G49` keys (the second cause counted first, held three-level baseline) | TR-L, G49 | p07 (two-level doc example: experimental, nearest row G49) |

## Shared surfaces

| # | promise | source | check |
| --- | --- | --- | --- |
| P30 | `to_frame()`, `summary()`, `save()`/`load()`, `n_jobs` and repeat runs give the same numbers; row/column order, index, float32, nullable ints, polars, pyarrow inputs agree | plan C2, `data-design.md` | p01, p04, p06, p07 (exact to 1e-14; float32 to 1e-8) |
| P31 | the user's frame is not mutated | plan C3 | p03, p04, p07 |
| P32 | summary notes describe the rows correctly | `_summary` vocabulary | **X165-F4** (the band note says the blip rows "have no interval") |
| P33 | `support` rows are identified unambiguously | `_support_rows.py` | **X165-F6** (`G66` names both the three-node learned regimen row and the blip projection rows) |
| P34 | a blip feature names a declared column | `_blip_features` doc ("a value lists columns") | **X165-F7** (a constant, duplicated or categorical baseline column is refused as "not a column of the data") |
