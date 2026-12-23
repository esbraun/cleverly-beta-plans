# X322: where each setting of a fit is held (draft of the table for T11)

Draft from plan review 3. Plan rev 3 (`339199d8`), code cleverly-tmle `ceddc6a3`. The classes are those that a non-exact row names.
`SequentialGComputation` is one of them (rows B1). `SurvivalDRTMLE(guard=())` is `LTMLE` on the E4 row.

How to read the table. *Axis* names the field of `CalibrationScope`. *Learner* is not a scope axis (X129). *None* means no effect on the
measured statistic, with the reason. *GAP* means that a changed value still reads a verdict after rev 3. Its text belongs on `procedures` unless
stated. "Keeps" says whether a default fit still reads its row. Where a reason is "checked", the numbers are in [plan-review-3.md](plan-review-3.md).

## The gaps

Plan rev 5 closes G1 to G12, and holds where it differs from this table:
- G1 and G2: a bound is recorded when it is declared, with its value, and not only when it clips. O1 to O5 and E3 hold `propensity bounds (0.01, 0.99)` and the default.
- G12: the number of targeted times is recorded, as `3 target times`, with `restricted horizons` when there are any. A fit at three times keeps the row; another number loses it.

| id | setting | proposed text and rule | what the cells ran | keeps |
| --- | --- | --- | --- | --- |
| G1 | `g_bounds` on `TMLE`, `CTMLE`, `DRTMLE` | `declared propensity bounds`, when the pair is numeric and clips some fitted propensity to another value than `"auto"` does | `"auto"`, except O1 to O5 and E3: `(0.01, 0.99)`. Those give the same estimates and SEs as `"auto"`, so they record `None` | yes |
| G1 | `g_bounds` on `LTMLE`, `SDR` | the same rule on the cumulative probability. The status changes only above 5% of a node's rows | `"auto"` on every cell | yes |
| G1 | `g_bounds` on `ContinuousSurvivalTMLE` | the same rule on the received-arm product, against the `"auto"` floor | `"auto"` | yes |
| G2 | `nuisance_bound` | `declared nuisance bound`, when it clips a fitted missingness or intermediate probability to another value than 0.01 does. Only fits with `delta=`, `treatment_delta=` or `intermediate=` read it | 0.01 on every cell | yes |
| G3 | `intermediate=` (`fit`) | `intermediate held` | O2 and S5 ran it. No other cell did | yes |
| G4 | `strata=` (`fit`) | `baseline strata` | E3 and S4 ran it. No other cell did | yes |
| G5 | `weights_estimated=` (`fit`) | `estimated weights`. It matters on the four `+weighted` tilt rows: every other row is unweighted | `False` | yes |
| G6 | `calibrate_propensity` | `raw propensity curve`, when it is `False` and the fit would have calibrated: an estimated discrete mechanism read at its arms on plain `TMLE`. The rows of a study that `recorded-before.md` lists for X151-F18 hold both `None` and the text: their committed cells ran the raw curve, and the ledger carries the result to the default. The reassignment rows hold `None` only | raw: the point, E-value, omitted-variable, marginal and tilt studies. Calibrated: the reassignment study | yes |
| G7 | `screen_treatment` (with `min_retain`) | `treatment screening`, when `True`. It selects on the outcome, which no treatment learner can do | `False` | yes |
| G8 | C-TMLE selection: `loss`, `penalty`, `selection_folds`, `selection_inner_folds`, `selection_estimand`, `patience`, `selection_split` | one text for each value that is not the default, for example `selection folds 3`, `no selection penalty` | defaults: `"auto"`, `True`, 5, 2, `"ate"`, `None`, `None` | yes |
| G9 | `update_order` on `DRTMLE` | `benkeser update order` | `"drtmle"` | the default loses the row for `reduced_crossfit` only |
| G10 | `max_outer` on `DRTMLE` | `looser targeting`, when below 50. `Fluctuation.converged` is `True` on a fit that left at the cap | 50 | as G9 |
| G11 | `norm`, `step_size`, `tilt` on `ContinuousSurvivalTMLE` | `<norm> norm`, `step size <s>`, `factual tilt`, each when not the default | `"covariance"`, 0.1, `"all"` | yes |
| G12 | `horizons`, `restricted_horizons` on `ContinuousSurvivalTMLE` refuter rows | no axis, with this reason in the table: every converged walk solves the reported estimate's own equation to `1 / log n` standard errors, whatever else it targets. Needs `record.converged`, so record `looser targeting` when it is `False` | horizons 0.46, 1.12, 2.32; none restricted | yes |

G3, G4 and G5 are arguments of `fit`, so T11 must list those too.

## `TMLE`, and what `CTMLE` and `DRTMLE` inherit

| setting | held by |
| --- | --- |
| `outcome_learner`, `treatment_learner`, `missingness_learner`, `intermediate_learner`, `learner_folds` | learner |
| `family` | axis: outcome family |
| `fluctuation`, `targeting`, `alpha`, `target_weights`, `tol`, `max_iter`, `stopping` | axis: `procedures` (rev 3, item 8) |
| `step_bound`, `step_search`, `iterate` | none when the walk converged (checked to 4e-9 SE); otherwise `looser targeting` on `procedures` |
| `step_size` | none: only `targeting="one_step"` reads it, and that is recorded |
| `cross_fit`, `n_folds`, `repeats` | axis: `cross_fitting`, with repeats (item 8) |
| `targeting_scheme` | axis: `targeting_schemes` |
| `cv_evaluation`, `outcome_by_arm` | axis: `procedures` (item 8) |
| `stratify_folds` | none: every split refuses a value other than `"none"`, and an in-sample fit draws no split |
| `split_plan` | none: a fit accepts only a plan that `random_partition` drew and checks it (checked: the fit's own plan gives the same estimate). Its fold and repeat counts are on `cross_fitting` |
| `g_bounds` | **GAP** G1. Not the inference status. On a declared mechanism a binding pair is refused. A policy (PJ1, O5) does not read it (checked) |
| `calibrate_propensity` | **GAP** G6. No effect on `CTMLE`, `DRTMLE`, a declared mechanism, a policy, a regime, a working model, a learned rule or an intermediate |
| `nuisance_bound` | **GAP** G2. No effect on complete data without an intermediate |
| `screen_treatment`, `min_retain` | **GAP** G7. `min_retain` alone does nothing |
| `q_bounds` | none: the declared range of the outcome is part of the law. A range of five times the study's moves T1 by less than 1e-4 SE. A cross-fitted continuous outcome must declare it |
| `conditional_form` | axis: `known_mechanism`. `"known_score"` needs a declared mechanism, and every ATT row has an estimated one |
| `estimands` | axis: estimand kind. Extra arm means, contrasts or an ATT in one fit leave the ATE unchanged (checked) |
| `interventions`, `policies`, `msm`, `reference` | axis: estimand kind and `targets`. `reference` changes the sign only. Extra regimes in O3 leave its estimates unchanged (checked) |
| `incremental`, `effect_modification` | axis: estimand kind. No row covers either kind |
| `learned_rule` | axis: rule learner, and the feature rule of the row |
| `density_bins` | none on the rows: the classifier route refuses it (PJ1), and on declared `dose_atoms` it changes nothing (O5, 3 to 20 bins, checked). O5's law refuses a fit without the atoms |
| `ratio` | axis: `ratio_routes`, on every row with a continuous treatment |
| `alpha_sig` | axis: `levels` (X321) |
| `n_bootstrap`, `bootstrap_resampling` | none: they add a summary. Refits run none |
| `simultaneous`, `n_multiplier`, `multiplier_kind`, `band_scale`, `band_reference` | none: bands |
| `cluster_variance` | axis: clusters. It needs `id=`, and no row covers a clustered point fit |
| `replicate_variance` | axis: `weighted` and the inference status. It needs `replicates=`, which no cell ran. T11 needs a witness fit |
| `sampling_learner`, `phase_one_learner`, `sampling_bounds` | axis: `weighted`. They need `phase_two=`, whose fit records `weighted=True` (checked on T2). On the `+weighted` tilt rows T11 needs a witness fit |
| `random_state`, `run_id`, `n_jobs`, `threads_per_fit`, `keep_learners`, `max_memory_bytes` | none: seeds, records, computing |

`fit` arguments of the point classes:

| argument | held by |
| --- | --- |
| `outcome`, `treatment`, `covariates` | the data. The covariate count is an axis |
| `delta`, `treatment_delta` | axis: `coarsened` |
| `weights` | axis: `weighted` |
| `weights_type` | none: only `"probability"` is accepted |
| `weights_estimated` | **GAP** G5 |
| `id` | axis: clusters |
| `intermediate` | **GAP** G3 |
| `strata` | **GAP** G4 |
| `treatment_kind` | axis: treatment kind |
| `treatment_probabilities`, `mechanism_law` | axis: `known_mechanism` |
| `treatment_covariates` | learner: the same as a treatment learner that drops columns. It moves D2 by 0.12 SE, as another learner can |
| `continuous_treatment`, `dose_atoms` | axis: treatment kind; the atoms are part of the law |
| `treatment_support` | axis: `targets` (`band-capped`) |
| `phase_two`, `phase_one`, `sampling_probability`, `certain` | axis: `weighted` |
| `case_control` | axis: `weighted`, since the design sets unequal weights. Not run in this review, so T11 needs a witness fit |

## `CTMLE` (row C1)

| setting | held by |
| --- | --- |
| `strategy`, `oat_design` | axis: method, as `CTMLE[greedy]` |
| `preorder`, `ordering`, `candidates`, `lambdas`, `treatment_candidates` | axis: method. The greedy strategy reads none of them |
| `loss`, `penalty`, `selection_folds`, `selection_inner_folds`, `selection_estimand`, `patience`, `selection_split` | **GAP** G8. `selection_split` takes any labels, so also labels that read the outcome. On this draw `patience=1` and `penalty=False` moved the estimate by 0 and 0.006 SE, `selection_folds=3` by 0.020 SE |
| `calibrate_propensity`, `screen_treatment` | none: the class does not calibrate, and the screen does not reach the candidate models |
| `g_bounds` | **GAP** G1 |

## `DRTMLE` (rows D1, D2)

| setting | held by |
| --- | --- |
| `guard`, `reduction`, `reduced_crossfit` | axis: `procedures` (item 8). The default `reduced_crossfit="foldwise"` loses the rows, as the plan states |
| `reduced_outcome_learner`, `reduced_treatment_learner`, `reduced_mechanism_residual_learner` | learner |
| `update_order` | **GAP** G9 |
| `max_outer` | **GAP** G10 |
| `evaluation` | none: a companion sample that enters no fit (checked: equal estimate and SE) |
| `randomized` | axis: `coarsened`. Only a fit with `delta=` reads it (checked: no change on D2) |
| `g_bounds` | **GAP** G1 on D2. D1's declared mechanism refuses a binding pair |

## `LTMLE`, `SDR`, `IPSI` and the baselines (rows L1, S1, I1, B1, B2, B3, LJ1, E4)

`SequentialGComputation`, `SequentialIPW` and `ParametricGFormula` inherit the shared keywords.

| setting | held by |
| --- | --- |
| `regimens`, `reference` | axis: `regimens` and `targets` |
| `horizons` | axis: horizon. Each node's walk is its own (checked: `horizons=[2]` on L1 and `[5]` on E4 change nothing) |
| `restricted_horizons`, `msm` | axis: estimand kind. No row covers the kinds, and a restricted mean beside L1's risk changes nothing (checked) |
| the learners, `joint_learner`, `learner_folds` | learner. A joint network is on `procedures` |
| `joint_initial` | axis: `procedures`. It needs `joint_learner`, which is recorded and on no row |
| `n_folds`, `repeats` | axis: `cross_fitting` |
| `g_bounds` | **GAP** G1 on `LTMLE` and `SDR`: a pair that clips up to 5% of a node's rows keeps the status. `SequentialIPW` records any declared pair (axis: `procedures`). None on `IPSI`, `ParametricGFormula` and `SequentialGComputation` (checked on the first two; the third reads no mechanism) |
| `q_bounds` | none: the range of the outcome, as for `TMLE` |
| `alpha`, `tol`, `max_iter`, `stopping`, `node_bounds`, `isotonic`, `hazard_pooling` | axis: `procedures` |
| `step_bound`, `step_search`, `iterate` | axis: `procedures`, as `looser targeting`, when the walk did not converge; none otherwise (checked on L1) |
| `step_size` | none: only one-step hazard targeting reads it, and the scheme is an axis |
| `survival_model`, `targeting` | axis: survival model and `targeting_schemes` |
| `ratio` | axis: `ratio_routes` on LJ1. None on discrete nodes (checked on S1) |
| `density_bins` | none: refused beside the classifier route on LJ1, unread on discrete nodes |
| `ratio_trim` | inference status: `trimmed_ratio_plugin` (checked on L1, S1 and LJ1) |
| `variance` | none on the rows: `"policy_weighted"` is refused on cross-fitted fits and on survival fits (checked on L1, LJ1 and E4) |
| `cluster_variance`, `replicate_variance` | axis: clusters, and `weighted` with the inference status. Both need a design that no cell ran |
| `normalization` | axis: `procedures` (`hajek`) |
| `n_draws`, `n_derivative_draws` | axis: `procedures` |
| `covariate_types` | learner: it names the model family of a time-varying covariate |
| `alpha_sig`, bands, bootstrap, seeds, computing | as for `TMLE` |
| `guard`, `reduction` and the other `SurvivalDRTMLE` settings | axis: method. With `guard=()` nothing reads them |

`fit` arguments: `censoring` is on `coarsened`; `weights` on `weighted`; `id` on clusters; `treatment_probabilities`, `censoring_probabilities` and
`mechanism_law` on `known_mechanism`; `eliminate` on `procedures`; `continuous_treatment` and `dose_atoms` on the treatment kind;
`family` on the outcome family; `weights_type` and `weights_estimated` change nothing on these unweighted rows. A Markov order declared on the data is on `procedures`.

## `StructuralNestedMean` (rows SN1)

| setting | held by |
| --- | --- |
| `regimens`, `reference` | axis: `regimens` and `targets`. The reference of the blips has no effect on the contrast (checked by recoding each node) |
| `blip_features` | axis: `procedures` (`intercept blips`) |
| `outcome_learner`, `treatment_learner`, `regression_learner`, `learner_folds` | learner |
| `n_folds`, `repeats` | axis: `cross_fitting` |
| `positivity_margin` | none: it sets a warning (checked at 0.3) |
| `min_eigenvalue` | none: it sets a refusal (checked at 0.05) |
| `msm`, `pseudo_learner`, `censoring_learner`, `horizons` | none: the class refuses them |
| `alpha_sig`, bands, seeds, computing | as for `TMLE` |

`fit` arguments: as for the longitudinal classes. The class refuses censoring.

## `ContinuousSurvivalTMLE`

| setting | refuter rows (placebo, subset) | PIT rows |
| --- | --- | --- |
| `horizons`, `restricted_horizons` | **GAP** G12. The estimate's own time is on the event-share axis | axis: `observed_share`. The last time sets the fitted window, and the reading moves with it (checked) |
| `arms`, `reference` | none: labels, and a sign | none |
| `causes` | axis: causes | axis: causes |
| `cross_fit`, `n_folds` | axis: `cross_fitting` | the same |
| `learner_folds`, `hazard_library`, `censoring_library`, `treatment_learner` | learner | learner |
| `g_bounds` | **GAP** G1 | none: read before targeting (checked) |
| `norm`, `step_size`, `tilt` | **GAP** G11 | none (checked) |
| `max_iter`, `tol` | axis: `procedures` (item 8) | none (checked) |
| `variance` | axis: variance | none (checked) |
| `alpha` | none: the level of the intervals. The placebo and subset rules read estimates and SEs | none |
| bands, bootstrap, seeds, computing | none | none |

## `ContinuousLongitudinalTMLE` (path rows)

The reading takes the initial intensities at the largest visit cap (`record.clocks`), before any targeting.

| setting | held by |
| --- | --- |
| `horizons` | axis: `observed_share`. The last time sets the window |
| `regimens`, `reference` | none, except that the regimens set the visit cap. Every cell ran `always` and `never`. State this reason in the table |
| `causes` | axis: causes |
| `cross_fit`, `n_folds` | axis: `cross_fitting` |
| `hazard_library`, `visit_library`, `censoring_library`, `learner_folds` | learner |
| `treatment_learner`, `continuation_learner` | none: the clocks do not read them |
| `norm`, `g_bounds`, `max_iter`, `step_size`, `tol` | none: read before targeting (checked, all five changed at once) |
| `alpha`, `simultaneous`, seeds, computing | none |
| `fit`: `decision`, `resolution`, `strict` | the data: `resolution` coarsens the times, so the reading is of another law |
