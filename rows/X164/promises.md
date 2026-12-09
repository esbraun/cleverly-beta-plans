# X164 promise inventory (C1)

Pinned cleverly-tmle commit: `7f92b9e2` (main, 2026-12-09). One line per promise, with the probe
(`probes/pNN_*.py`) or coverage item that tests it. Sources: `SDR` and `SDRMethod` docstrings,
`Repeated` and `LongitudinalRepeat` docstrings, the `sdr.py` and `frequency.py` module docstrings,
`docs/technical-reference/longitudinal-tmle.md` (TR: "Repeated outcomes", "The full-refit
bootstrap", "Replicate-weight designs", "The sequentially doubly robust estimator" and its
subsections), `docs/user-guide/longitudinal.md` (UG-L "Repeated outcomes", "Long horizons"),
`docs/user-guide/longitudinal-estimators.md` (UG-E "Fit the sequentially doubly robust
estimator", "Weight trimming"), `docs/technical-reference/replicate-weights.md` (TR-R), and the
SDR support rows G23 to G26, G38, G39.sdr, G41.sdr, G44.law_d.sdr, G46.sdr, G56.sdr.

Owned by other rows and not inventoried here: LTMLE (X163); IPSI on a repeated outcome (X157);
MTP and density routes (X156); survival and competing-risk targets beyond the SDR recursion
(X168); MSM projections (X158). The roster gives X164 no tutorial; `weekly-outcomes` (X163) fits
SDR on a repeated outcome and is read there.

## SDR estimator

| # | promise | source | check |
| --- | --- | --- | --- |
| P1 | the docstring and TR examples run and report `ey_regimen[...]`, `ate_regimen[...]`; `config.estimator == "sdr"` | SDR docstring, TR | doctest in the fast suite; p03 |
| P2 | estimate is the weighted mean of phi_1; curve `w(phi_1 - psi)`; SE the empirical SD of the curve | TR "The transform", module docstring | p05 (cluster and replicate variances rebuilt from the stored curve to 1e-15) |
| P3 | sequentially doubly robust: consistent when, per node, the ratio or the regression is consistent | TR, Lemma 4 | unit tests `test_sdr_double_robustness.py`, E2/E2b (read); p06 SDR against LTMLE and truth |
| P4 | cross-fitting is the training-fold recursion; estimate pools every row | TR "Cross-fitting" | unit tests (mutation controls, read); p03 (n_jobs, repeats exact at 5 folds) |
| P5 | `g_bounds` bounds each partial path probability; binding share in `diagnostics.support()` | TR "Choices" | p04 (support table renders); code read `partial_weights` |
| P6 | fluctuation keywords (`alpha`, `max_iter`, `tol`, `stopping`, `step_bound`, `step_search`, `iterate`) and `node_bounds` raise `MethodConfigurationError` | SDR docstring, TR | p04 |
| P7 | classifier `outcome_learner` and no `pseudo_learner` beyond node 1 raises `MethodConfigurationError` before any learner | SDR docstring, UG-E | p04 |
| P8 | default pseudo learner is a regression `SuperLearner(clip=None)` | SDR docstring, TR "Choices" | p06 |
| P9 | `score_equations()` is `not_applicable` | TR "Choices" | p04 |
| P10 | `ratio_trim` trims each per-node ratio before the partial products; trimmed fit reports `trimmed_ratio_plugin` | SDR docstring, UG-E | p01 (fast-path control); G56 study (read) |
| P11 | `replicate_variance="refit"` refused; linearized replicate variance from the stored curve | SDR docstring, TR-R | p04, p05 (JK1 to 4e-15) |
| P12 | weights, clusters behave as for LTMLE | TR "Choices" | p05 (scale invariance, cluster variance by hand) |
| P13 | `variance="policy_weighted"` refused on a repeated outcome before any learner | TR "heavy cumulative density ratios" | p04 (refuses; message wording **X164-F2**) |
| P14 | full-refit bootstrap: percentile `experimental`; BCa `supported` on in-sample fits matching `G46.sdr` | SDR docstring, `SDRMethod` | p01, coverage C5 |
| P15 | `planned_fits` counts every learner fit, with `repeats` and `n_bootstrap` | TR "Memory", plan C6 | p04 (18/18, 120/120, 240/240, 72/72) |
| P16 | `keep_learners=True` changes no number; `n_jobs` changes no number; fixed seed repeats | SDR docstring | p03 |
| P17 | study API (`method="sdr"`, `SDRMethod`) equals the direct class; point functional refuses | TR, `SDRMethod` | p03 |
| P18 | `repeats=R`: each `LongitudinalRepeat` equals a `repeats=1` fit at its seed; estimate is the median | `LongitudinalRepeat` docstring | p03 (exact) |
| P19 | memory guard predicts the whole call's peak before any learner | SDR docstring | scale cells (C6) |

## Bootstrap fast path (`frequency.py`)

| # | promise | source | check |
| --- | --- | --- | --- |
| P20 | the frequency-weighted replicate equals the materialized refit to rounding, on every fit it takes | module docstring, TR "The full-refit bootstrap" | p01: holds for the default and `markov_order`; fails under `ratio_trim` (**X164-F1**) |
| P21 | only learners declared `frequency_exact` take it; a subclass does not inherit the declaration | `frequency_exact` docstring | unit tests (read) |

## Repeated outcomes

| # | promise | source | check |
| --- | --- | --- | --- |
| P22 | `Repeated([...])` refuses a string, an empty list, a repeated column; length must match the nodes | `Repeated` docstring | p04 |
| P23 | horizon h is the end-of-study fit of the panel truncated after h, with earlier Y as covariates | TR "Repeated outcomes", "SDR on a repeated outcome" | p03 (exact at h = 2) |
| P24 | missing `Y_t` on an uncensored row refused; an outcome column in `time_varying` refused | TR, UG-L | p04 |
| P25 | `rmst`, `rmtl`, `incidence_total`, `ratio(view="survival")`, `curve(scale="risk")` refused; `curve()` is the mean scale | TR | p04 |
| P26 | `horizons=` subset equals the full fit at its horizons | SDR docstring | p03 |
| P27 | joint band covers every plan and horizon from stacked curves | TR "The band" | p04 (band present, label) |
| P28 | known truth recovery and coverage at 3 nodes (registered `repeated-outcome-sdr`) and at 5 nodes (extra focus) | TR, roster | p02 |
| P29 | per-horizon range check: SDR warns with `ParameterSpaceWarning` naming that horizon's range | TR | unit test W16 (read); p04 found no witness on the shipped law |
| P30 | input formats: polars, pyarrow, string and nullable boolean treatment labels | UG data-design | p04 |

## Labels

| # | promise | source | check |
| --- | --- | --- | --- |
| P31 | 3 binary nodes, censoring, repeated binary outcome: in sample `G38.in_sample` (point, wald, band); cross-fitted `G38.cross_fitted` (point, wald) | support rows | p04 |
| P32 | other node counts, weights, clusters and replicate designs read experimental where no row lists them | support rows | p04, p05 |
