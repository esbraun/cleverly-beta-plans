# X150 promise inventory (C1)

Pinned cleverly-tmle `main` 7fec4e78. Sources: the technical reference
[point-treatment TMLE](https://github.com/esbraun/cleverly-tmle/blob/7fec4e78/docs/technical-reference/point-treatment-tmle.md)
(sections "What this solves" to "Covariate screening"; the later sections belong to X152, X156,
X157 and X161), [CV-TMLE](https://github.com/esbraun/cleverly-tmle/blob/7fec4e78/docs/technical-reference/cv-tmle.md),
the user guide (quickstart, `settings.md`, `reading-output.md`, `data-design.md`), the docstrings
of the 66 symbols and 24 modules of the `## X150` section of the symbol map, the support rows
`T01`, `T02`, `T52`, `T53`, `T54` and the multi-arm row, the implementation-matrix lines
"Counterfactual means; ATE; risk and odds ratios; multi-arm contrasts", "ATT and ATC",
"Cross-fitting and CV-TMLE" (targets) and "Targeting and fitting options", and the tutorials
`point-treatment-tmle`, `cross-fitting` and `twins-causal-inference`.

Probe ids are files in [probes/](probes/); "test" names an existing cleverly-tmle test that
already pins the promise and was not re-derived.

## Targets (T1)

| id | promise | source | check |
| --- | --- | --- | --- |
| P1 | `CounterfactualMean` is the targeted plug-in mean of $Q^*(a, W)$ for each arm | TR "Counterfactual means and arm contrasts" | p02, p04, p11: hand TMLE with oracle nuisances, exact to 1e-9 |
| P2 | `ATE` reports $\psi_a - \psi_{a_0}$ per non-reference arm; `ATE(reference=1)` is minus `ATE(reference=0)` | same | p04, p11 exact |
| P3 | `RiskRatio`, `OddsRatio` are smooth transforms with delta-method curves; ratio intervals are built on the log scale and contain the point | TR; inference.md "Transformed parameters" | p04, p11, p14 exact; summary note says the SE is on the log scale |
| P4 | binary and multi-valued discrete treatments run through the same code; the arm label is a structured key | TR | p11 (3 arms, every target, in sample and stacked) exact |
| P5 | `ATT`/`ATC` condition on the observed arm; their curves include the conditioning event; plug-in is the mean over the conditioning arm | TR "Conditional-population effects" | p04 (plug-in, efficient score solved, one-column hand TMLE), p11 (3 arms), p15 (weighted) exact |
| P6 | RR/OR refuse a continuous outcome | TR, scope-and-refusals | p07, p17: `CapabilityError` before any learner |
| P7 | the range-logit interval applies to every unclustered binary mean; a binary difference takes correlated MOVER; a continuous estimate the skew-widened t | inference.md "Small-sample scale"; quickstart | p04 (`interval_scale` column: `range_logit`, `mover`, `log`), p01 (`skew_t`) |
| P8 | a sample arm whose outcomes hold one value withholds its interval (`constant_arm_cell_plugin`) and the summary says why | TR "A binary outcome regression with one value" | p08 |

## Targeting and fitting options

| id | promise | source | check |
| --- | --- | --- | --- |
| P9 | `algorithm="one_step"` and `"iterative"` are pinned to agree by an exact identity | TR "Estimator options" | p10, p21: agree to 1e-10 on means, ATE, ATT, ATC, RR, weighted and unweighted |
| P10 | `target_weights=` and the clever-covariate form solve the same equation | same | p10: both solve the score; estimates differ at 6e-4 (different submodels, same equation: as promised) |
| P11 | `fluctuation="linear"` solves the score in one step; `Targeting` refuses an iterate, rule or step bound beside it | TR "Stopping rules" | p17: refused at construction |
| P12 | `g_bounds=` truncation is applied as declared and reported; `"auto"` is $5/(\sqrt n \log n)$ for means, 0.025 for ATT/ATC | TR; `utils/bounds.py` | p15 exact with clipped oracle g; summary prints the limits |
| P13 | `q_bounds=` scales a continuous outcome; a cross-fitted continuous fit refuses `q_bounds=None` | TR; cv-tmle "Fold and outcome-scale rules"; quickstart | p15 exact (logistic fluctuation on the scaled outcome); p07, p17 refusal before any learner |
| P14 | `stopping=`, `step_bound=`, `step_search=`, `iterate=`: defaults run the shipped path; declared rules widen the interval | TR "Stopping rules" | tests `test_stopping_rule*.py`, `test_step_bound.py`, `test_best_iterate.py`; p17 runs each |
| P15 | a missed rule or iteration cap warns with the pinned text and fails `score_check()` | TR | p08, p17 (`max_iter=0`) |
| P16 | the full-refit bootstrap is refused under a declared rule | TR | p17: refused before any learner, `planned_fits` refuses too |
| P17 | `outcome_by_arm=True` fits one regression per arm; ATT/ATC under it read experimental | TR "Per-arm outcome regression" | p17 (30 fits = 10 folds x 3), p20 (labels) |
| P18 | `treatment_adjustment=` restricts the mechanism; ATT/ATC under it read experimental; R-h1 to R-h6 refusals | TR "Treatment-mechanism covariates" | p17, p20; refusals pinned by `test_treatment_covariates.py` |
| P19 | `screen_treatment=` keeps every covariate unless p is large next to the effective n | TR "Covariate screening" | p17 runs; reads as a nuisance-estimator choice under the learner policy (coverage note) |
| P20 | `conditional_form="known_score"` needs a declared mechanism | TR | p17: `CapabilityError` before any learner |
| P21 | `cluster_variance="jackknife"` refuses without clusters, in sample and below 10 clusters | TR "Estimator options" | p17 (without `id=`) |
| P22 | invalid option values fail cleanly before work | plan C4 | p17: X150-F2 |

## Cross-fitting, CV-TMLE and repeats

| id | promise | source | check |
| --- | --- | --- | --- |
| P23 | stacked CV-TMLE is the default: one targeting regression over stacked out-of-fold predictions | cv-tmle "The algorithm as implemented" | p05: with oracle nuisances equals the hand TMLE exactly |
| P24 | `targeting_scheme="fold"` fits one fluctuation per validation fold | cv-tmle "Variations" | p05 exact |
| P25 | `cv_evaluation=True` averages fold plug-ins with weight 1/V | cv-tmle | p05 (ATE), p21 (ATT) exact |
| P26 | folds are disjoint and cover every row; `n_folds=1` and `repeats>1` in sample refuse at construction | cv-tmle | p05, p17 |
| P27 | `repeats=` reports the median over draws with the split-adjusted variance $\mathrm{median}_r\{\hat\sigma_r^2 + (\hat\psi_r - \tilde\psi)^2\}$, ratios on the log scale; even counts average the two central candidates | cv-tmle "The repeat rule is median-only" | p13 exact, R = 3, 4, 5, ATE, RR, OR |
| P28 | a repeated point fit refuses simultaneous bands | cv-tmle | p05, p06: refused, but also under the default band of a multi-estimand target: X150-F3 |
| P29 | `cv_evaluation=True` refuses `rr`, `or` and MSM coefficients | cv-tmle | p17 |
| P30 | `stratify_folds=` other than `"none"` refuses on every fit that draws a split | cv-tmle | p17: at construction |
| P31 | baseline strata: one score block per stratum; the marginal is the share mixture of the stratum estimates | cv-tmle; `_strata.py` | p15 exact (three strata, in sample) |

## Path agreement and API

| id | promise | source | check |
| --- | --- | --- | --- |
| P32 | `n_jobs`, `keep_learners` change no reported number; a fixed `random_state` repeats bit for bit | settings.md; `Runtime` docstrings | p10 exact |
| P33 | the study API and `TMLE(...).fit(...).single()` give the same fit | API docs | p10 exact |
| P34 | `summary()`, `to_frame()` and attributes agree; `save()` then `load()` round-trips | reading-output.md | p10 exact |
| P35 | `max_memory_bytes=` is a point-fit no-op and is refused | `Runtime` docstring | p10 (refused with `MethodConfigurationError`); the missing guard is X136's chokepoint |
| P36 | pandas, polars, Arrow-backed pandas and `pyarrow.Table` inputs | data-design.md "Accepted table backends" | p22 (identical numbers) |
| P37 | no global state changes (NumPy RNG, warning filters, thread pools) | plan C7 | p20 |
| P38 | `planned_fits` raises the same refusal as the fit | plan C4 | p17: holds except X150-F2 |

## Labels (C5)

| id | promise | source | check |
| --- | --- | --- | --- |
| P39 | cross-fitted fits with any learner read `supported` on the T02 rows; in sample an adaptive learner reads experimental (B2) | reading-output.md; decisions (nuisance policy) | p20 (LR and CatBoost) |
| P40 | `T52` covers declared stopping rules in sample; a rule with `step_bound=` or `iterate="best"` reads experimental | TR | p20, p21 |
| P41 | ordinary multi-arm TMLE is supported in sample (gated study); stacked multi-arm reads experimental | multi-arm evidence page; support rows | p11, p20 |

## Tutorials

| id | promise | check |
| --- | --- | --- |
| P42 | `point-treatment-tmle.ipynb` re-executes with its recorded outputs | `scripts/execute_notebook.py --check` (coverage.md) |
| P43 | `cross-fitting.ipynb` re-executes with its recorded outputs | same |
| P44 | `twins-causal-inference.ipynb` re-executes with its recorded outputs (cloud timeout 5,400 s) | same |
| P45 | the quickstart's numbers (ATE 1.51, CI 1.42 to 1.60, `supported`) | docs build runs it; p01 reproduces the shape |

## Docstrings

| id | promise | check |
| --- | --- | --- |
| P46 | each docstring example of the 24 modules runs | `pytest --doctest-modules` on the modules: 9 passed |
| P47 | `RepeatFit.psi` documents the per-draw numbers "the reported estimate is the mean of" | read against P27: X150-F4 (it is the median) |
