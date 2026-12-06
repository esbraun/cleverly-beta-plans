# X146 coverage

Verdict per checklist item of plan sections 2 (C1 to C7) and 3 (T14), for the X146 surface.
Pinned cleverly-tmle main `7fec4e78`. Environment: cloud, 4 cores, Python 3.13, scikit-learn
1.9.1, NumPy 2.5.5, pandas 3.1.2, CatBoost 1.2.10, LightGBM 4.7.0 (`cleverly[dev]` plus CatBoost,
LightGBM, polars). Probe outputs are in [probes/out/](probes/out/). Promises are numbered P1 to
P35 in [promises.md](promises.md).

## C1 Promise inventory

| item | verdict |
| --- | --- |
| Promise list | pass: [promises.md](promises.md), each promise with its check |
| `learner-choice` tutorial, slow-tier refit | pass: `pytest tests/unit/test_documentation_runtime.py -k learner-choice -m slow`, 1 passed in 163 s |
| Tutorial claims checked against its outputs | pass: weights, risks, planned counts (10 and 180, then 120), the screen's kept columns and the swap reading match the committed outputs and the prose; the 200-repeat claims cite `reviews/notebook-review/probes/learner-choice/sweep.py`, not re-run |

## C2 Correctness against the promise

| item | verdict |
| --- | --- |
| Known-truth checks of an estimand | not applicable: the surface estimates no estimand. The estimands that use these learners are X150's and the other estimator rows' |
| Exact identities with oracle nuisances | not applicable for the same reason; the learner-level exact checks are below |
| SuperLearner meta-learners against a brute-force simplex search | pass (p04): `cc_ls` and `auto` reach the grid minimum of squared error (0.383252); `nnloglik` reaches log loss 0.577398 against the grid's 0.577401; weights sum to one; `nnls` rescales; `discrete` puts all weight on the min-risk candidate |
| Multiclass then binary refit (CDR-002) | pass (p04) |
| Binary target labelled other than 0/1 | finding [X146-F2](../../external-review/library-audit-2026-12-06/findings/X146-F2.md) (public class only; not reached through estimators, p09) |
| GLM against unpenalized scikit-learn fits | pass (p07): binomial max difference 1.9e-9, gaussian 2.7e-14 |
| GLM aliased and constant columns; zero weights equal the subset fit | pass (p07): aliased and constant columns inactive with identical predictions; zero-weight fit equal to the subset fit to 0 |
| GLM NaN input; screen NaN input | finding [X146-F3](../../external-review/library-audit-2026-12-06/findings/X146-F3.md) |
| Screen on a known law | pass (p07): keeps the confounder and the outcome-only covariate, drops the instrument and noise, as the screen promises |
| Invariances: arm relabelling | pass (p09): treatment coded {0,1} and {1,2} give identical ATE; {2,1} differs by 4e-6 (the inner stratified folds of a flipped target, as expected of an adaptive ensemble) |
| Invariances: row order, column order, dtypes, names | not applicable here: data ingestion is X147's; the folds are keyed to row position, so a permuted frame has a different split by design (`SplitPlan` binding, p06) |
| Path agreement: repeat with fixed `random_state` | pass (p03): logistic, CatBoost and the default library repeat bit for bit |
| Path agreement: `n_jobs=1` against `n_jobs=4` | pass (p03): estimate, SE and influence curve identical for all three learner sets |
| Path agreement: `keep_learners=True` against `False` | pass (p03): identical numbers; keys `outcome`, `propensity` |
| Path agreement: `max_memory_bytes` chunked path | not applicable: no point route on this surface reads it (P31); the guards are X163, X170, X171 |
| Path agreement: `save()`/`load()` | X148 |
| Nonzero witness for terms that vanish at the truth | not applicable: no targeting or estimating-equation term in this surface; the meta-learner checks above are exact against a search |
| Monte Carlo smoke | not run: nothing on this surface reports an interval; the screen's effect on the interval is X150's (`screen_treatment` row) |

## C3 Input edge cases (for the learner surface)

| item | verdict |
| --- | --- |
| n below the fold count (SuperLearner) | pass (p04): folds reduced to 4 with a warning |
| A class with one row (SuperLearner) | pass (p04): refused, "the rarer class has only 1 member(s)" (documented) |
| All-zero target (SuperLearner) | pass (p04): the logistic candidate drops (one class), the prior predicts [1, 0] |
| NaN in covariates (SuperLearner) | minor, folded into [X146-F6](../../external-review/library-audit-2026-12-06/findings/X146-F6.md): the candidate that cannot take NaN is dropped with an uninformative warning |
| NaN in covariates (GLM, screen) | [X146-F3](../../external-review/library-audit-2026-12-06/findings/X146-F3.md) |
| Constant, duplicated and collinear covariates | pass (p07): GLM aliases them; the screen keeps the duplicate (index 11) and skips the constant |
| p > n (screen) | pass (p07) |
| Constant outcome; one treatment arm (screen) | pass (p07): returns the `min_retain` floor |
| Perfect separation (GLM) | pass (p07): `DataError` naming separation, as for the parametric learners |
| String and categorical covariates, pandas input | finding [X146-F1](../../external-review/library-audit-2026-12-06/findings/X146-F1.md) for name-based pipelines; one-hot path works with CatBoost, LightGBM and index-based pipelines (p01) |
| String treatment labels | pass (p01) |
| String class labels (public SuperLearner) | [X146-F2](../../external-review/library-audit-2026-12-06/findings/X146-F2.md) |
| Weights; clusters (60 teams) | pass (p01): every learner set fits; labels as the design rules give |
| polars and Arrow inputs; the other C3 data cases | X147 |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| `CrossFitting` documented refusals | pass (p06): `repeats=0`, `repeats=2, enabled=False`, `n_folds` 0 or 1, `stratify_by="treatment"` raise `MethodConfigurationError` |
| `learner_folds` below 2 | [X146-F5](../../external-review/library-audit-2026-12-06/findings/X146-F5.md) (p10) |
| `SplitPlan` refusals | pass (p06): a label-only plan, a bound plan on other rows (other n: `DataError`; same n: fingerprint mismatch `DataError`), and a plan with more folds than declared (`MethodConfigurationError`); `unbound()` reuses |
| Un-cloneable learner, string learner | covered by `tests/unit/test_learner_object_contract.py`; not re-probed |
| Composition fuzzer output for this surface | waits for X145 |

## C5 Support-label honesty

| item | verdict |
| --- | --- |
| `nuisance_class` readings | pass (p05): `LogisticRegression` parametric; `LogisticRegressionCV`, scaler, spline and polynomial pipelines, an SL of those donsker; CatBoost, LightGBM, HGB, GridSearchCV, SL with CatBoost adaptive; a CatBoost subclass declaring `cleverly_learner_family = "donsker"` reads donsker |
| B2 in-sample label | pass (p05): every adaptive reading gives `experimental` in sample and the row's `supported` when cross-fitted; donsker readings stay `supported` in sample |
| A `ColumnTransformer` of a fixed scaler reads adaptive | pass, conservative: the reading names only fixed-basis transforms; not a finding |
| X145's automated cross-check | waits for X145 |

## C6 Scale

Waits for X145's harness (plan section 4). Cells owed by this row, recorded as not attempted:
R0 and R1 for the default library and a CatBoost and a LightGBM learner set on the point ATE; the
n and p ladders of the default stack's per-candidate cost; `planned_fits` against counted calls at
R0 (exact at small n, p08); `n_jobs=4` with CatBoost `thread_count` default and 1 (X146-F4);
`keep_learners=True` pickled size at R1 (23 MB at n = 1,000 with the default library, p03);
`GLM`, `screen_treatment=True` and the L1 path at R0 and R2. Evidence goes to
`rows/X138/audit-evidence-X146.md`.

## C7 API consistency

| item | verdict |
| --- | --- |
| Global RNG, warning filters, thread pools after a fit | pass (p03) for every study-API fit; [X146-F7](../../external-review/library-audit-2026-12-06/findings/X146-F7.md) for an unseeded public classification SuperLearner |
| Thread limit promise | [X146-F4](../../external-review/library-audit-2026-12-06/findings/X146-F4.md) |
| Warnings recorded at any `n_jobs` | pass (p03 path agreement; `result.fit_warnings` holds the fit's warnings) |
| Default library warning spam on scikit-learn 1.9 | pass (p05 follow-up): no warnings from the three default candidates |

## T14 Infrastructure (learner half)

| item | verdict |
| --- | --- |
| CatBoost, LightGBM, pipelines in the outcome and treatment slots | pass (p01) except [X146-F1](../../external-review/library-audit-2026-12-06/findings/X146-F1.md) |
| `sample_weight` to CatBoost, LightGBM and pipelines | pass (p01): fits complete with weights; no unweighted warning, as their `fit` names `sample_weight` and pipelines receive `step__sample_weight` |
| `predict_proba` column order and labels other than 0 and 1 | pass through estimators (p09); [X146-F2](../../external-review/library-audit-2026-12-06/findings/X146-F2.md) for the public class |
| `cleverly_learner_family` marker and `nuisance_class` | pass (p05) |
| SuperLearner weights, NNLS and `nnloglik` | pass (p04) |
| Screeners | pass (p07) except NaN ([X146-F3](../../external-review/library-audit-2026-12-06/findings/X146-F3.md)) |
| Fold plans | pass (p06): `random_partition` equals `KFold(shuffle)` and grouped `GroupKFold(shuffle)` as documented; clusters whole |
| `keep_learners` | pass (p03) |
| `thread_limit` | [X146-F4](../../external-review/library-audit-2026-12-06/findings/X146-F4.md) |
| `planned_fits` against counted fits | pass (p08): exact (60, 66, 90 fits) for the default library, an explicit SL with CatBoost, and missing outcomes |
| Data validation, inference plumbing, save and load | X147, X149, X148 |

## Tutorial run

`learner-choice`: pass (163 s on 4 cloud cores, 2026-12-06).
