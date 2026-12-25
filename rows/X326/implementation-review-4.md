# X326 Part B: fourth implementation review (narrow)

Scope: commit `e3a9064a` only. Nothing was edited in either repository. `_design_width.py`, `_support.py`, `_interpretation.py` and `test_design_width.py` are unchanged between that commit and HEAD `dcf7793c`.

**Verdict: not ready to merge.** 0 blockers, 1 major, 1 minor, 3 nits.
The major is one wrong branch with a small fix. Every learner named in the two earlier reports is now right.

## 1, major. A search over the package's own `GLM` hides its products

`_countable` (`src/cleverly/_design_width.py`) reads a search over any learner but a `Pipeline` or `SuperLearner` as that learner. The comment gives the reason: "a search can set the steps of a pipeline, so only a bare model in it is read." `cleverly.learners.GLM` is bare, but its `interactions` parameter sets its columns. The search is counted at the unsearched value.

Real public-API fits, one draw each, n = 2,500, 10 covariates, 5 folds, `atc`, strength .03:

| law | learner | count | reading | limits |
| --- | --- | ---: | --- | --- |
| C5 | treatment `GLM(interactions=2)` | 55 | descriptive | .90275, 1.19547 |
| C5 | `GridSearchCV(GLM(), {"interactions": [2]}, scoring="neg_log_loss")` | **10** | **licensed** | .90275, 1.19547 |
| B5 | treatment `GLM(interactions=2)` | 55 | descriptive | .12452, .25918 |
| B5 | the same search | **10** | **licensed** | .12452, .25918 |
| C5 | outcome `GLM(interactions=2)` | 65 | descriptive | .86395, 1.17382 |
| C5 | outcome search, `scoring="neg_mean_squared_error"` | **10** | **licensed** | .86395, 1.17382 |

The limits are the same and only the label differs. This is the fault of S1 by another route. A grid of `[1, 2]` also reads 10, whichever value each fold picks.

Why major: it uses the package's own learner and a standard search, and it needs no unusual class. It makes the row's sentence false for these fits. Why not a blocker: the user must pass `scoring`, because `GLM` has no `score` method, and must search that one parameter. I did not simulate coverage for pairwise products alone. The evidence check measured .77 to .79 (ATC) with all products, 65 columns.

**Fix.** Read a search as its inner model only when the inner class cannot change its columns: a tree-like class, or one under `sklearn.linear_model`. Everything else in a search is infinite, so `GLM` is too, as is a search or calibrator inside a search. (`GridSearchCV(CalibratedClassifierCV(LogisticRegression()), {"estimator": [products pipeline]})` also counts 4 of 14, on the count alone.) `CalibratedClassifierCV(GLM(...))` can keep its count, because a calibrator changes no parameter. Add the `GLM` search to the count's test.

## 2, minor. Classes on the "no columns" list that can hold a linear model

`_without_columns` tests the class, not its settings. These read `None`:

- `MLPClassifier(hidden_layer_sizes=())`, which is a logistic model, and any network with `activation="identity"`. Products and a scaler before the first gave a real C5 fit that is licensed at a count of 10.
- `GradientBoostingRegressor(init=<linear model>)` behind products. Licensed at 10 on a real C5 fit. (`init=<pipeline>` raises in `fit`, because a pipeline takes no weights.)
- `LGBMClassifier(linear_tree=True)`, by reading only. LightGBM is not installed here.
- `GridSearchCV(products + forest, {"randomforestclassifier": [LogisticRegression()]})`: count `None`, but the fit raises here, so it is harmless now.

None of these is ordinary code. **Fix:** infinity where `init` is an estimator, where `hidden_layer_sizes` is empty, where `activation` is `"identity"`, or where `linear_tree` is set; and for any search over a pipeline.

## 3, nit. Two comments

- The docstring of `_countable` lists "a mean" among the learners that give `None`. `DummyClassifier` gives 0. The verdict is the same.
- The comment on the search branch is not true of `GLM` (finding 1).

## 4, nit. A mutation that survives

With `parameter.arm == 1.0` changed to `== 0.0` in `_limit_reading`, all 303 tests pass, although the test chooses its labels to swap the arms. The two names read the same row, so no result changes. An assertion on the resolved kind would close it.

## 5, nit. Main-terms models behind a `ColumnTransformer`

Still descriptive, also with scalers alone (confirmed on a real fit). So are `PCA`, `SimpleImputer`, `SelectKBest` and a nested pipeline in front. This is the safe side, `validation-methods.md` now says it, and the reason names it. It can wait.

## What was checked

**(1) The count.** About 85 learners, as outcome model (4 covariates and the treatment) and as treatment model.

| learners | count | state |
| --- | --- | --- |
| products then logistic; the same after `StandardScaler`, `MinMaxScaler`, `RobustScaler` or `QuantileTransformer`; nested in the last place | 18, 14 | right |
| products in, or in front of, an explicit `SuperLearner`, nested or named | 18, 14 | right |
| products, then `LogisticRegressionCV`, `SGDClassifier`, `BayesianRidge`, `Perceptron`, `ElasticNetCV` | 18, 14 | right |
| products, then a search over, or a calibrator of, a bare logistic model | 18, 14 | right |
| products of degree (2, 2) without main terms (S3) | 10, 6 | right |
| `FunctionTransformer`, `Nystroem`, `KBinsDiscretizer`, `ColumnTransformer`, `FeatureUnion`, `PCA`, `SimpleImputer`, `SelectKBest` in front | infinite | right |
| a subclass of `LogisticRegression`, `Pipeline` or `SuperLearner`; a user's class; `TransformedTargetRegressor`; `RANSACRegressor` | infinite | right |
| linear `SVC`, `LinearSVC`, LDA, voting, stacking, bagging, one-vs-rest, AdaBoost, `CalibratedClassifierCV()` | infinite | right |
| a search over, or a calibrator of, a pipeline with products; products then `SuperLearner()` | infinite | right |
| a declared family without a width (S2) | infinite | right (test) |
| forest, boosting, neighbors, network, default library | `None` | right, but for finding 2 |
| a search over `GLM` interactions | 4 | **wrong**, finding 1 |

No learner was modified: pickles are equal before and after, for all that pickle. The property that raises and the learner that holds itself now give infinity and do not raise.

**(2) Narrow fits.** Real C5 fits at a count of 10 stay licensed with: plain main terms, `MinMaxScaler` pipelines, `SGDClassifier`, `LassoCV` with `LogisticRegressionCV`, and a `SuperLearner` of a linear model and trees. The registry modules redraw the licensed cells, and each reads its row.

**(3) Names and text.** `ey[...]` gives the estimate, limits, robustness value and sentence of its short name. The benchmark sentences are true, and are in every plain and plug-in row, the docstring, the reference and the user guide. I recomputed 0.9351, 0.9660 and 0.9869 from the committed table. All adaptive cells have n = 2,000, so 18 columns are past the cap. The limitations table has eleven rows, as the grid says. The only false claim is that uncounted or wide models are always outside the rows (findings 1 and 2).

**(4) Mutations**, in a scratch copy:

| mutation | result |
| --- | --- |
| unknown class gives `None` | fails |
| a search over a pipeline is read | fails |
| a lower bound is accepted | fails |
| the within-group floor is dropped | fails |
| the `RANSACRegressor` guard is dropped | fails |
| the default library behind products gives `None` | fails |
| a rescaling step is not read | fails |
| the fixed-strength sentence is dropped | fails |
| the arm codes of `ey[...]` are swapped | **passes**, finding 4 |

The test of the two undeclared checks carries its own two controls, and they work.

**Runs.** 303 tests pass in `test_design_width`, `test_ovb_limit_plain_registry` and `test_ovb_limit_plugin_registry`. 8,155 pass in `test_check_summaries` and `test_documentation_links`. `ruff check` passes on `src/cleverly` and the changed tests.

**Not run.** The fast suite, mypy, the docs build, the prose test, the notebooks, and coverage simulations.

## To merge

Fix finding 1 and add its test case. Finding 2 fits in the same edit. The rest can wait. No repeat review is needed if the change only turns counts into infinity.
