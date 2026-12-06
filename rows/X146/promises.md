# X146 promise inventory (C1)

Surface: `learners/` (not `torch/`, not the densities), `SuperLearner`, `ModelSpec`, `CrossFitting`,
`SplitPlan`, screeners, folds, `keep_learners`, `thread_limit`, `utils/parallel.py`,
`utils/memory.py`. Pinned cleverly-tmle main `7fec4e78` (2026-12-05). Probes in
[probes/](probes/), outputs in [probes/out/](probes/out/).

Sources: `docs/user-guide/methods-learners.md` (ML), `docs/technical-reference/nuisance-learners.md`
(NL), `docs/user-guide/run-time-and-memory.md` (RT), `docs/api/learners.md`, the docstrings of the
symbols in the X146 section of the symbol map, and the `learner-choice` tutorial.

| # | promise | source | check |
| --- | --- | --- | --- |
| P1 | Every nuisance slot takes any sklearn-compatible estimator (`fit`, `predict`/`predict_proba`, `get_params`/`set_params`), screened or not | ML "Learner choices" | p01 (CatBoost, LightGBM, pipelines, SuperLearner of them; plain, weighted, clustered) |
| P2 | A string learner is refused at configuration time | ML, NL | covered by `tests/unit/test_learner_object_contract.py`; not re-probed |
| P3 | A learner is cloned once per fold; the caller's object is never mutated and reusable | ML, NL, `clone_learner` | p03 (repeat fits from one object), p04 clone |
| P4 | A learner that cannot be cloned is refused by name | NL "checks that exist" | test suite; not re-probed |
| P5 | Unset `random_state` at any depth takes the fit's seed; explicit seeds kept; a seeded fit repeats bit for bit | NL, `seed_unset` | p03 repeat |
| P6 | `sample_weight` reaches a learner whose `fit` names it or takes `**kwargs`, and a pipeline's final step; otherwise a `UserWarning` (silent inside a Super Learner's CV) | NL | p01 weights (CatBoost, LightGBM, pipelines) |
| P7 | Cluster codes reach only a `fit` that names `groups`; internal resamplers warn `UngroupedResamplingWarning` | ML, NL | p01 cluster; test suite `test_ungrouped_resampling.py` |
| P8 | Default library: HGB, RF (300 trees, 1 job), lasso (`LassoCV` / L1 `LogisticRegressionCV` saga, 8 penalties, 5 folds); settings as tabulated; no optional package imported | NL "The default library", ML | read against `library.py:44-110`; p05 (no warnings from the default lasso on sklearn 1.9) |
| P9 | Default `SuperLearner(task, n_folds=learner_folds, clip=(0,1), random_state=seed, n_jobs=1)`; a classification role gives its task to an untasked SL | NL "The default learner" | p08 counts; test suite `test_untasked_super_learner_roles.py` |
| P10 | SL: inner folds stratified for classification, grouped with clusters, capped at the rarer class and the cluster count | NL "Super Learner" 1 | p04 (n below folds, one-row class), p06 |
| P11 | SL drops a candidate that raised on any fold, with a `UserWarning`; `DataError` when all raised | NL 3 | p04 |
| P12 | SL risk: squared error / clipped log-likelihood; `cc_ls` returns the simplex minimizer; `nnloglik` minimizes log loss on the simplex; `nnls` is R's NNLS rescaled; `discrete` selects the min-risk candidate; `auto` = nnloglik for classification, cc_ls otherwise | NL table, ML | p04 against a brute-force simplex grid |
| P13 | A >2-level target is fitted one-vs-rest, rows sum to one; a refit replaces every fitted attribute (CDR-002) | NL | p04 multiclass-then-binary |
| P14 | SL `predict_proba` columns follow `classes_` | `SuperLearner.predict_proba` docstring | p04 labels {1,2}, string labels |
| P15 | The candidates the caller supplies remain unfitted and reusable | ML | p04 clone, p03 |
| P16 | `nuisance_class`: parametric / donsker / known / adaptive as tabulated; CatBoost reads adaptive | NL table | p05 |
| P17 | B2: an in-sample fit with a learner not reading donsker shows its interval as experimental; cross-fitting keeps the row; a declared `cleverly_learner_family = "donsker"` reads donsker | NL, ML | p05 |
| P18 | `keep_learners=True` changes no reported number; kept learners map nuisance -> fold -> model trained without that fold; pickled size reported | ML "Keep the fitted models", NL | p03 (logistic, CatBoost, default library) |
| P19 | Kept learners do not depend on `n_jobs`; estimates identical at `n_jobs=1` and `n_jobs=4` | NL, C2 path agreement | p03 |
| P20 | `CrossFitting`: four refusals by `MethodConfigurationError` (`repeats<1`, `repeats>1` with `enabled=False`, `enabled=True` with <2 folds, a stratified policy) | ML "Two fold layers" | p06 |
| P21 | `learner_folds` "defines internal model-selection folds"; default 5 | ML | p06 + follow-up (values 0 and 1) |
| P22 | `random_partition` equals `KFold(shuffle)` and grouped equals `GroupKFold(shuffle)` (sklearn >= 1.6); depends on n, clusters, seed only | `random_partition` docstring | p06 |
| P23 | `make_folds` keeps clusters whole and covers each row once | docstring, ML | p06 |
| P24 | `SplitPlan`: reuse reproduces the fold fingerprint; label-only plans refused; bound plan refused on other rows; `unbound()` reuses; a plan the declaration cannot serve raises `MethodConfigurationError` | ML "Reuse an outer split" | p06 |
| P25 | `thread_limit`: each model fit is limited to one native thread by default, for gradient-boosted and BLAS-backed learners; `set_thread_limit`, `thread_limit(None)` | RT "Use more cores", `_threads.py` docstring | p02 |
| P26 | `planned_fits` counts the fits and candidate fits the fit makes | RT "Count the model fits" | p08 (default library, explicit SL with CatBoost, missing outcomes) |
| P27 | A fit leaves NumPy's global RNG, the warning filters and thread pools unchanged | plan C7 | p03, p06 |
| P28 | `GLM`: unpenalized ML with canonical link, R `glm` families; an aliased column takes a zero coefficient and leaves the score | NL "Parametric learners" | p07 against sklearn; aliased, separation, zero weights, NaN, labels {1,2} |
| P29 | `ParametricOutcome`/`ParametricMechanism`: non-convergence or ill-conditioning raises `DataError` | NL | p07 (non-0/1 target); the C-TMLE use is X153's |
| P30 | The covariate screen keeps covariates that predict the outcome with treatment fixed; `min_retain` floor; inner folds grouped by clusters | NL "Other learners", `screen_by_outcome` docstring | p07 (known law, constant/duplicate, p > n, NaN, constant outcome, one arm; `screen_treatment=True` with CatBoost, weighted) |
| P31 | `max_memory_bytes` accepted only by longitudinal and exact-time fits; others refuse | RT "Set a memory limit" | `check_max_memory_bytes`; the per-route guards belong to X163, X170, X171 |
| P32 | Memory guard: the budget is the available memory (cgroup-aware) or `max_memory_bytes` | `utils/memory.py` docstrings | read; scale cells (C6) |
| P33 | `map_parallel`: warnings recorded the same at any `n_jobs` | `utils/parallel.py` docstring | p03 n_jobs path |
| P34 | Learners receive the design as a float matrix (implicit: one-hot encoded, first level dropped, per `CausalData.from_frame`) | `CausalData.from_frame` docstring only; no reader page says what a learner receives | p01 (ColumnTransformer by name) |
| P36 | SuperLearner `n_jobs`: candidate fits in parallel give the same ensemble | NL, `SuperLearner` docstring | not probed directly; the study path at `n_jobs=4` is p03 |
| P37 | `clip` on the default ensemble keeps predictions in [0, 1] | NL "The default learner" | read (`_clip`); not probed |
| P38 | `keep_learners` is refused on CTMLE, continuous-time survival, mediation and `rank_exposures`; an un-picklable learner is refused by name at `n_jobs > 1` | NL "Fitted learners on the result" | p11 A (CTMLE); the review checked the pickling refusal at `n_jobs=2` (its message repeats "Fit with n_jobs=1", a nit) |
| P39 | No memory guard counts kept learners; `pickled_size()` gives their size | NL, RT | p03 sizes; C6 |
| P40 | Two-class probabilities read the right column for any two wanted classes | `predict_probabilities` contract | p12 |
| P35 | Scale: a cheap two-candidate SL costs 6-9x one fit; default stack 360 candidate fits per binary ATE | infrastructure review, RT | C6, waits for X145 |

## The tutorial

`docs/examples/learner-choice.ipynb` is this row's tutorial (roster). Its run and claim check
are listed in [coverage.md](coverage.md) under C1.
