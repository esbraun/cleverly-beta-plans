# X341 implementation review

**Verdict: merge after fixes.** Reviewed `7a92b8cf..c5d1f5fd` against plan rev 3.

Counts: 0 blocker, 2 major, 4 minor, 1 nit.

## Verified, no finding

- **Plan conformance.** Items 1 to 8 of section 3 are built. The declared departures are sound. Recording the models when the fit runs is right because the result keeps the user's own learner. A mixed search has an infinite count, so it stays outside every capped row. No line for release notes is in the diff; the repository writes its notes at release time.
- **Code paths.** `TMLE.fit` to `arm_model_columns`, `fit_configuration`, `mismatches`, `limit_causes` and the note were read end to end. The diff to the library touches the recorded configuration, the label, its text and the column count. No line computes an estimate, standard error, bound or limit. The before and after comparison of 11 fits was not repeated.
- **Learner walk.** 31 learners were read by `_reading`. Trees, neighbors, a nested pipeline, a calibrated or searched forest, a threshold tuner and a nested or default Super Learner are in the set. Bagging, voting, stacking, AdaBoost, SVM, a Gaussian process, naive Bayes, a subclass of a forest and linear models behind an unread step are infinite, so every capped row refuses them. No wrapper was found that passes for a counted model.
- **Tests.** 503 passed over the two new modules, `test_design_width.py`, `test_crowded_fits_registry.py` and `test_sensitivity_limit_causes.py`. Two mutations in a separate worktree (drop the intermediate from `_bound_models`, `all` for `any` in the Super Learner) made 5 tests fail, as they should.
- **Registry.** All 33 rows with a column cap name a model. No row without the cap names one.
- **Numbers.** The committed `summary.csv` equals the plan's file byte for byte, and the table and the ranges that the page prints match it.
- **Docs impact.** The run passes. The waivers for `index.md`, `point-treatment-tmle.md` and `results-assessment.md` were checked against the pages and are true.
- **Refusals, plots.** The plan names no new refusal or plot kind.

## Findings

### 1. Major: the page leaves out the booster's settings and the worst measured result

`docs/technical-reference/validation-methods.md:2331` and `:2340`, `docs/user-guide/sensitivity.md:498`, `docs/technical-reference/method-evidence/ovb-limit-plain.md:936`

The pages say "boosting" and never give its settings: 100 trees of 7 leaves at rate 0.05 (`tree_probe.py`). The forest has none either. The same `summary.csv` holds `boost_default`, scikit-learn's own settings, at the same n:

- the `ey0` limits cover 0.483 (lower) and 0.586 (upper) at the stronger confounder, from 87 draws;
- they cover 0.851 at the default strengths;
- 63 of the 150 `ey0` bounds are refused, and by finding 9 of the plan every bound of the other four estimands is.

The page mentions none of this. A reader who fits a default `HistGradientBoostingClassifier` reads "0.925 or more" at the default strengths, which that learner's own rows contradict. `test_x341_uncounted_learners_reading.py` selects `learner="boost"` and so cannot see it.

Fix: state the settings of the booster and the forest under the table. Add one bullet with the default booster's refusals and coverages, and hold it in the reading test. Limit the sentence on default strengths to the booster of the table.

### 2. Major: the governing policy page contradicts the new rule

`docs/architecture-invariants.md:58` ("Support labels do not track nuisance learners"), and `docs/technical-reference/nuisance-learners.md:632` and `:655`

The invariant says that no row "singles out a nuisance learner class or its settings, the default library included", and that support code may read a learner "only in three forms". Its theorem form lists a Donsker class of an in-sample fit and a parametric score. The change makes cross-fitted rows ask whether a named model has a column count, and a fit loses its label because it used the default library. That read is in neither list. `nuisance-learners.md:655` also says "The package reads two properties of a learner".

The plan's argument, that the count is a theory condition, holds under point 2 of the nuisance standard: the rule treats every learner without a count alike and reads no measured performance. The committed pages do not say so, and the docs impact run does not route to them.

Fix: add the condition to the theorem form on both pages (the squared error of a model that a limit or tilt carries, capped through its columns, so that model needs a count), and link the new section. The invariant reserves policy changes for the project owner, so name this edit to them in the PR.

### 3. Minor: the `response` row does not name the response model

`src/cleverly/validation/_interpretation.py:3125` and `_sg_rows`, `docs/technical-reference/validation-methods.md:2296`, `tests/unit/test_uncounted_learner_limits_registry.py` (`_named`)

The plan says that no capped row covers a bound with missing outcomes. Row O1 does: its rule is `response` and its law has the outcome missing at random. Its representer holds the response model, so by the rule of section 2 that model needs a count. The row names the treatment alone, and `_named` holds it to that.

No label is wrong today. O1 is in sample, and a forest for the response is refused through the Donsker condition (checked on a fit at n = 4,000). The row, its printed scope and the docs table still state the rule wrongly, and a later cross-fitted row would copy it.

Fix: name `"response"` for O1, in the docs table and in `_named`. Add a `flexible_response` kind in the same edit. Without it `_FLEXIBLE_KINDS[flexible[0]]` (`:4669`) raises `KeyError` for an in-sample fit whose response model alone has no count, because `limit_causes` reads the crowding before it checks the other axes.

### 4. Minor: a sentence of the user guide is false for some outcome models

`docs/user-guide/sensitivity.md:502`

"A flexible model of the outcome alone does not raise this note." It does for a bagged, stacked, voting, AdaBoost or SVM outcome model and for a class of the user's own: their count is infinite, the column cap refuses it, and the same note prints with the `uncounted` clause.

Fix: "A tree, a random forest, gradient boosting, a neural network or the default library for the outcome alone does not raise this note", plus one clause that a model whose terms `cleverly` cannot count does, whichever model it is.

### 5. Minor: the PR body claims more than the probes show

`rows/X341/pr-body.md`, first paragraph

"The probes ... show such fits below the coverage that the label states" follows a list that includes tilted intervals, neighbors, networks and the default library. The tilted intervals showed no clear shortfall, the default library added no more than a linear model, and neighbors and networks were not probed.

Fix: limit the sentence to bounds with boosting or a forest for the treatment model, and say that the other labels go because the row's condition cannot be checked.

### 6. Minor: the PR body leaves out two behavior changes

`rows/X341/pr-body.md`, "What this changes"

- A bound past its caps on covariates or columns now prints `limits_descriptive_crowding` with a cause, where it printed the general note.
- A `PolynomialFeatures` step that returns its input no longer adds columns (`_design_width.py`, `_returns_its_input`). `design_width` reads the same count, so an in-sample estimate near the width limit can gain a supported label. That is the one place where the change can widen a label.

Fix: one bullet for each.

### 7. Nit: the new registry test runs on one interpreter

`tests/tiers.py:414`

`test_uncounted_learner_limits_registry.py` checks library behavior through the public API and borrows a study's law, which the header of `tests/tiers.py` assigns to `EVERY_WITH_STUDY_IMPORTS`. The sibling registry modules are in `ONCE` too, and the walk itself is tested on every interpreter in `test_design_width.py`.

Fix: move it if the time budget allows, or leave it with its siblings.

## Answers

All fixed at `3669e165e6eb`, except finding 7.

1. The page states the settings of the booster and the forest, and reports the default booster. The reading test holds it.
2. Both pages list the column count as a theory condition. The PR body names the edit to Eric.
3. O1 names the response model. `flexible_response` is a kind, with a test of the in-sample case.
4. The sentence names the models whose terms cannot be counted.
5. and 6. The PR body is corrected.
7. Left in `ONCE` with its sibling registry modules, to stay in the time budget.
