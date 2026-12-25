# X326 Part B: second implementation review

Scope: `git diff 9abbff7f 21e357e4` and what it touches. Probes and tests ran on HEAD `cf469eae`; the mutations ran on `21e357e4`. Nothing was edited.

**Verdict: merge after one fix.** 0 blockers, 1 major, 0 minors, 5 nits.
The first review's exact probe (a scikit-learn degree-2 pipeline) is closed. The same model behind any transform the package does not count still reads licensed, with the same poor coverage.

| # | severity | finding |
| --- | --- | --- |
| 1 | major | linear and logistic models with many columns still read licensed when the count cannot see them, and cover .55 to .80 |
| 2 | nit | "all products of 10 covariates is outside these rows" is false at large n |
| 3 | nit | the cross-fitted sentence is silent on a penalized model inside the cap |
| 4 | nit | two tutorials use "descriptive" before they define it |
| 5 | nit | `index.md` "the same bounds at the default level" points at the wrong study |
| 6 | nit | two branches of the count have no test |

## Findings

### 1, major. Columns the count cannot see

`_countable` (`src/cleverly/_design_width.py`) returns `None` for every learner that `donsker()` reads as adaptive, and `_columns_squared_per_row` turns `None` into 0. "Adaptive" there means "not on a known list", not "has no columns".
A pipeline whose transform is off the list is therefore treated like a tree, even when its last step is a logistic model.

Coverage of the one-sided 95% `atc` limits: law B5, 10 covariates, n = 2,500, 5 folds, the same learner for both models, every draw licensed:

| learner (unpenalized logistic last step) | draws | default strength, lower and upper | measured strength, lower and upper |
| --- | ---: | --- | --- |
| main terms (reference) | 400 | .940, .962 | .932, .955 |
| `FunctionTransformer` that returns the degree-2 products | 400 | .915, .925 | **.800, .775** |
| `Nystroem(n_components=100)` | 249 | .880, .920 | **.554, .675** |

(Standard error .01 to .03. One more Nystroem draw reported no bound. This is a probe, not registered evidence.)

Also licensed on a real fit:
- `MinMaxScaler`, then `PolynomialFeatures(2)`, then a logistic model, which is an ordinary scikit-learn pipeline;
- `PolynomialFeatures(2)`, then a `SuperLearner` of a logistic model and a forest. The same mix with the pipeline inside the `SuperLearner` is counted;
- a class that declares `cleverly_learner_family = "parametric"`, builds products, and declares no `cleverly_design_columns`. `design_columns` marks its count as a lower bound, and `_countable` drops that mark;
- an MLP.

The count is also `None` for `RobustScaler`, `KBinsDiscretizer`, `ColumnTransformer`, `FeatureUnion`, `PCA` and nested pipelines, and for `CalibratedClassifierCV`, `VotingClassifier`, `GridSearchCV`, `SGDClassifier`, `BayesianRidge` and a subclass of `LogisticRegression` over products. I did not fit those.

**This contradicts the scope text.** The row's own sentence, printed on these licensed fits, says that a linear or logistic model "with many product terms or spline columns, is not covered".
`validation-methods.md`, the page's limitation row, the attribute docstring and the sensitivity guide say the same. The MLP and a forest are in line with "a learner with no columns to count"; the linear cases are not.
The penalty matters: the `MinMaxScaler` pipeline with the default ridge penalty covered .930 to .965 over 400 draws. The harm is in weakly penalized fits.

**Fix, first choice.** Give `_countable` its own rule instead of `donsker()`:
- for a `Pipeline` whose last step (or a `SuperLearner` member of it) has columns, get the width of an unlisted transform by fitting a clone to the covariates, without the outcome, or return infinity where that is not possible;
- treat `MinMaxScaler` and similar scalers as width-preserving, so plain main-terms pipelines stay licensed;
- return infinity for a lower-bound count, and for wrappers around a counted learner that it cannot open.

**Fix, second choice.** Keep the code, and make the sentence, `validation-methods.md`, the limitation row, the docstring and the guide say which pipelines are counted and that any other reads licensed without a check, with the shortfall above. That leaves the harm in place.

### 2, nit. False at large n

`validation-methods.md` ("a model with all products of 10 covariates is outside these rows") and the page's limitation row hold only below a size. The treatment model has 65 columns, inside the cap from n = 84,500; the outcome model has 75, inside from n = 112,500.
**Fix.** Add "at n = 2,000", or "below about 100,000 rows".

### 3, nit. The cross-fitted sentence

It names the measured fits, learners without columns, and models past the cap. A ridge or lasso model on main terms is licensed and is none of these. The old text ("another learner is covered under the rate condition") did cover it.
**Fix.** "Another learner within these caps, or one with no columns to count, such as a tree, is covered under the rate condition".

### 4, nit. "Descriptive" before its definition

The new sentence in `cross-fitting` (cell 30) and `learner-choice` (cell 34) is the first use of the word on each page. The definition comes later, in cells 35 and 39. `documentation.md` asks for plain words at first use.
**Fix.** "No simulation study checked the value at the interval's limit for a confounder this strong, so do not count on its 95%." The new source lines are also not wrapped like their neighbors.

### 5, nit. The index list

In "the bound of a plain fit, the same bounds at the default level", "the same bounds" now includes the plain fit. `ovb-limit-default-level` studies the bounds of `ovb-limit-coverage` and the learned-rule study.
**Fix.** Move the link after the learned-rule one, or name it "the default level of the omitted-variable and learned-rule bounds".

### 6, nit. Two untested branches

Ignoring `outcome_by_arm`, and passing `known_mechanism=False` always, break no test in the five modules. No verdict can move today, because the capped rows refuse both settings. One case each would do.

## Were the 12 findings resolved?

| first review | state |
| --- | --- |
| 1 columns, major | **partly.** The degree-2 pipeline and a spline pipeline read descriptive on real fits; see finding 1 |
| 2 two-valued gaussian outcome | stated on the study page as decided; the statement is true |
| 3 ends below nominal | resolved. I rebuilt the table from `properties.csv`: the same 30 ends at 95% and 23 at 97.5%, every number equal, all at the measured strengths |
| 4 index list | resolved (nit 5 is new) |
| 5 `sampling-weights` | resolved |
| 6 strength cap in tutorials | resolved in the three notebooks and both evidence tables (nit 4 is new) |
| 7 `robustness_value()` estimator | a test now compares both estimators with their bounds. I did not rerun that mutation |
| 8 containment | resolved for both square caps; the mutation of the new clause is caught |
| 9 real fit for the estimate cap | resolved with a `treatment_covariates=` fit. The sparse-arm fit of plan section 4 is still absent; I do not ask for it |
| 10 "covers no less" | resolved |
| 11 `describe()` | resolved; the mutation is caught |
| 12 `docs_impact` | waived in the PR body, which I did not see |

## Verified, no finding

**The count.** It equals the matrix rank of the built design, less the treatment columns, for main terms, scaled main terms, polynomial, interaction-only, `GLM(interactions=2)` and spline models, with two and three arms.
- A `SuperLearner` (plain, named, nested) and a tuple that mix kinds count the widest member with columns.
- `outcome_by_arm` drops the treatment and its products. The default library, `None` and a bare `SuperLearner()` have no count.
- A width that raises reads infinite.

**`fit_configuration`.** No new error found.
- Direct fits ran for two and three arms, by arm, a vector treatment, clusters and `AdaptiveIPTW`.
- A known mechanism, a continuous treatment and no covariates were not reached by my direct script (its calls were refused before a fit). By reading, a treatment without arms skips the count, and `_input_columns` leaves out the zero column of a design without covariates.
- `CTMLE` and `DRTMLE` were not fitted directly.
- 1,237 tests pass over 12 modules that call it, which include generated point families, structural fits, population interventions, learned rules and fit records.

**Real fits on B5, n = 2,500.** Main terms: licensed. Degree-2 pipeline, spline pipeline, and a `SuperLearner` of a forest and the degree-2 pipeline: descriptive.

**The study page.** The adaptive cells do build 18 spline columns, so d^2/n is .162 and they are outside the cap. "No cell measured" a learner without columns is true.

**Mutations** in a scratch worktree, now removed. The five modules pass unmutated (435).

| mutation | result |
| --- | --- |
| plain cap .06; plain cap dropped; plug-in cap dropped | caught, all |
| clause off in `mismatches`, `plain_mismatches`, `check_scope_containment`, `describe` | caught, all |
| `fitted_columns` always `None`; treatment model skipped; `SuperLearner` not opened; unread width not infinite; a tree counted as 0; indicators off | caught, all |
| `known_mechanism` ignored; `outcome_by_arm` ignored | **survive** (nit 6) |

**Tests and tools.** Besides the above: 2,678 passed and 247 skipped in the plain-design and method-evidence modules (`-k "plain or grid or index"`), and 8,125 passed in the prose, links and docs-map modules. `ruff check`, `ruff format --check` and mypy on the two changed modules pass.
Not run: the fast suite, the docs build and the notebooks.
