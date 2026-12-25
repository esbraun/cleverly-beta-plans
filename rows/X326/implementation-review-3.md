# X326 Part B: third implementation review

Scope: `git diff cf469eae HEAD` at HEAD `9c12b36d`. Nothing was edited in the repository.

**Verdict: not ready to merge.** 0 blockers, 1 major, 2 minors, 3 nits.
The learners that the second review measured (`FunctionTransformer`, `Nystroem`) are now refused. Some linear models over products still read licensed, one of them on the second review's own list.

## 1, major. Linear models the walk does not recognize still read licensed

`_linear_models` (`src/cleverly/_design_width.py`) recognizes a linear model by exact class, by a class module under `sklearn.linear_model`, or behind an attribute named `estimator` or `estimators`. Anything else yields nothing, so the count is `None` and the column cap passes.

Real fits, one draw each, n = 2,500, 10 covariates, 5 folds, `atc`, strength .03, degree-2 products and an unpenalized last step:

| law | learner | count | limits read | limits at 95% |
| --- | --- | ---: | --- | --- |
| B5 | products, `LogisticRegression` (reference) | 75 | descriptive | .12968, .26360 |
| B5 | products, a **subclass** of `LogisticRegression` | `None` | **licensed** | .12968, .26360 |
| B5 | a user's class holding the reference pipeline in `model` | `None` | **licensed** | .12968, .26360 |
| C5 | products, `LinearRegression` (reference) | 75 | descriptive | .89746, 1.19006 |
| C5 | products, `TransformedTargetRegressor()` | `None` | **licensed** | .89746, 1.19006 |

(On C5 the treatment model of the `TransformedTargetRegressor` fit is the reference pipeline inside the user's class.)
The numbers are the same as the reference's, so the poor coverage already measured for this model applies, and only the label differs.
The row's sentence says that a linear model "whose columns cannot be counted is not" covered, and `validation-methods.md` says the same. Both are false for these fits.

Also `None`, on fake fits only:
- a subclass of `Pipeline` or of `SuperLearner` that holds products and a logistic model;
- products, then `LinearSVC`, `SVC(kernel="linear")` or `LinearDiscriminantAnalysis`;
- products, then `CalibratedClassifierCV()` with its default linear model;
- products, then a `StackingClassifier` of forests with `passthrough=True` and a linear final step;
- products, then `SuperLearner()`. The default library holds a cross-validated lasso, so the harm is probably smaller.

**Fix.**
- Replace the two attribute names with a walk over `get_params(deep=False)` values, one level at a time. This opens `regressor`, `final_estimator`, `model` and similar.
- Test linear models with `isinstance`: the classes on the package's lists, and scikit-learn's `LinearModel` and `LinearClassifierMixin`. Give a subclass infinity, because it may build columns.
- Do the same for a subclass of `Pipeline` or `SuperLearner`: infinity.
- Read an empty wrapper (`TransformedTargetRegressor()`, `CalibratedClassifierCV()`) and the default library as holding a linear model on their input columns.
- A class that exposes no parameters cannot be seen through. Say so in the sentence and in `validation-methods.md`.

## 2, minor. Ordinary main-terms pipelines now read descriptive

These give infinity in front of a linear model: `ColumnTransformer` (also one that only scales some columns), `SimpleImputer`, `SelectKBest`, `PCA`, `KBinsDiscretizer`, `FeatureUnion`, and a scaler or basis inside a nested pipeline in front (`make_pipeline(make_pipeline(StandardScaler()), LogisticRegression())`).
I confirmed `ColumnTransformer([scaler], remainder="passthrough")` on a real B5 fit: 10 main terms, inside the cap, descriptive.
The error is on the safe side and the reason names it, so it does not block. `ColumnTransformer` with scalers is a common idiom.
**Fix, optional.** Open a nested pipeline of transforms; count `SelectKBest` and `PCA` as at most their input; count a `ColumnTransformer` of counted parts.

## 3, minor. Two undercounts

- `RANSACRegressor(products pipeline)` counts 4 of 18 on a 4-covariate design. It is in `sklearn.linear_model`, so its `estimator` is never opened.
- `GridSearchCV` over `polynomialfeatures__degree` of 1 to 3 counts the degree in the pipeline (2), not the largest searched. With the package's weights a searched pipeline failed in `fit` in my run, so users may only meet this with metadata routing on.

**Fix.** Open the held estimator before the module test; give a search over a transform's parameters infinity.

## 4, nit. It can raise

An `estimator` property that raises anything but `AttributeError` propagates, and a learner that holds itself gives `RecursionError`. The walk is outside the `try`. Both are artificial.
**Fix.** Put the walk inside a `try` that gives infinity.

## 5, nit. The docstring on `None`

"`None` where no learner holds a linear model" is not true of the default library, which holds a lasso. The verdict is unaffected there: its count would equal the covariates.

## 6, nit. Untested shapes

The new cases cover pipelines, a library and `GridSearchCV`. None covers a subclass, a user's wrapper or `TransformedTargetRegressor`, which is how finding 1 passes the suite.

## The learners of the second review

Counts on 4 covariates, as outcome and as treatment model. 18 and 14 are the right counts for degree-2 products.

| learner | count | state |
| --- | --- | --- |
| `FunctionTransformer`, `Nystroem`, `KBinsDiscretizer`, `ColumnTransformer`, `FeatureUnion`, `PCA`, then logistic | infinite | resolved |
| `StandardScaler`, `MinMaxScaler` or `RobustScaler`, products, logistic | 18, 14 | resolved |
| products, then `SuperLearner` of logistic and forest; the same inside it; tuples, named or not | 18, 14 | resolved |
| nested pipeline in the last place | 18, 14 | resolved |
| `CalibratedClassifierCV`, `VotingClassifier`, `StackingClassifier`, `GridSearchCV`, one-vs-rest, bagging, over products | 18, 14 | resolved |
| products, then `LogisticRegressionCV`, `SGDClassifier`, `BayesianRidge`, `Perceptron` | 18, 14 | resolved |
| declared family, no declared width | infinite | resolved (test) |
| subclass of `LogisticRegression` over products | `None` | **not resolved**, finding 1 |
| forest, boosting, MLP, neighbors, AdaBoost of trees; a forest behind `ColumnTransformer`; `None` | `None` | right |

No learner was modified (pickles equal before and after), and only the two artificial ones in finding 4 raised.

## The five nits

All resolved. "Below about 112,000 rows" is right: 75 columns give 112,500. The cross-fitted sentence now names a penalized model. The tutorials no longer use "descriptive". The index links are right. `outcome_by_arm` has a test, and the known mechanism has one.
Changed sentences are true except the "cannot be counted" claim of finding 1, in the row and in `validation-methods.md`.

## Checks run

- 348 tests pass: `test_design_width`, `test_ovb_limit_plain_registry`, `test_ovb_limit_plugin_registry`, `test_check_summaries`. The registry module redraws each licensed cell and reads its row.
- `ruff check` and `ruff format --check` pass on the changed modules.
- Not run: the fast suite, mypy, the docs build, the notebooks, and new coverage simulations.
