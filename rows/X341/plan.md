# X341 plan: license omitted-variable limits only where the column count that they rest on exists

Rev 3, 2026-12-25

Code is cited at cleverly-tmle `d17551ff`, the head of X328's branch `claude/project-thread-pq4e4o`, on which this change is built. `interp` is `src/cleverly/validation/_interpretation.py`, `width` is `src/cleverly/_design_width.py`. "Licensed" means that the registry tells the user a study measured the interval. The implementation starts after X328 has merged.

**In short.** The one-sided limits of a cross-fitted omitted-variable bound carry a bias that follows the squared error of the treatment model, and a tilted interval one that follows the squared error of the outcome model. Their study rows cap that error through d^2/n, d the columns of a linear or logistic model (X326 and X328). A tree, a forest, boosting, a network and the default library have no such number, and today they pass the cap as if it were 0. A bound can then fall short: with boosting at 2,000 rows, a licensed 95% limit of the ATC covers .85 to .90, where the true nuisance functions give .95.
No repair is available, and no study can earn the label back, so the label is narrowed: a row covers a fit only when the models that it names (section 1) have a column count. No estimate, standard error, bound or limit moves. The docs give the measured shortfall and the fits where none was seen.

## 0. What was checked, and sources

The scripts and their summary are in [evidence/](evidence/): `tree_probe.py`, `lr_probe.py`, `rule_probe.py`, `tilt_probe.py`, `rescale.py`, and [summary.csv](evidence/summary.csv) with every end, strength and estimand. Each draw of `tree_probe.py` is fitted twice in the same folds, with the learner and with the true nuisance functions. The sampling noise cancels in the difference of the two. **Added** is the shift of an end less the shift of its own estimate, in standard errors: the bias that is the bound's and not the estimate's. A positive one at a lower end, or a negative one at an upper end, loses coverage. The probes ran on main `467d1647`; the plan review repeated eight draws at `d17551ff` and got the same numbers.
The law, folds, strengths and sizes are those of the study `ovb-limit-plain`: 10 covariates, 5 folds, cf_y .3 and cf_d .2 unless a line says otherwise. The registry licenses 99% to 100% of the fits of each line; the file gives the share, and the coverage among them, which differs by at most .002.

Added bias and one-sided coverage of the 95% limits. The error of a coverage is .005 at 4,000 draws, .010 at 1,000, .018 at 400, .03 at 75 to 100 and .04 at 60; that of an added bias is .025 or less.

| law | learner | n | draws | shift of the ATC estimate | ATC lower | ATC upper | ATE lower | ATE upper |
| --- | --- | ---: | ---: | ---: | --- | --- | --- | --- |
| continuous | linear and logistic | 2,000 | 2,000 | .00 | +.10, .948 | -.10, .936 | +.02, .959 | -.02, .946 |
| | boosting, both models | 2,000 | 4,000 | +.03 | **+.39, .885** | **-.39, .905** | +.03, .933 | -.04, .946 |
| | boosting, treatment model only | 2,000 | 400 | -.01 | **+.63, .853** | **-.63, .853** | +.29, .927 | -.29, .897 |
| | forest, treatment model only | 2,000 | 400 | -.01 | **+.34, .900** | **-.34, .887** | +.14, .940 | -.14, .927 |
| | boosting, outcome model only | 2,000 | 400 | -.05 | -.15, .963 | +.15, .975 | -.24, .968 | +.24, .983 |
| | forest, both models | 2,000 | 500 | +.48 | -.09, .890 | +.04, .996 | -.29, .934 | +.26, .998 |
| | default library | 2,000 | 75 | -.01 | +.09, .947 | -.09, .960 | +.02, .947 | -.02, .960 |
| | boosting, both models | 8,000 | 400 | +.23 | +.08, .925 | -.10, .958 | -.11, .940 | +.09, .975 |
| | forest, both models | 8,000 | 100 | +.44 | +.02, .920 | -.06, .980 | -.26, .940 | +.24, .980 |
| | boosting, both models | 32,000 | 60 | +.54 | -.04, .883 | -.01, 1.000 | -.21, .950 | +.18, 1.000 |
| binary | boosting, both models | 2,000 | 1,000 | -.04 | **+.50, .886** | **-.53, .874** | +.15, .931 | -.16, .926 |
| the study's adaptive law, 3 covariates, 10 folds | boosting, both models | 2,000 | 600 | -.09 | **+.47, .921** | **-.46, .878** | +.13, .952 | -.12, .940 |
| | forest, both models | 2,000 | 100 | -.03 | +.13, .970 | -.13, .900 | -.09, .980 | +.09, .980 |

Boosting has 100 trees of 7 leaves at rate .05, a forest 100 trees with 20 rows a leaf. The default-library line stopped at 75 of 100 planned fits for time, not for its result.

| # | finding | evidence |
| --- | --- | --- |
| 1 | **The report of X326's review is confirmed.** It read .89 on the ATC from 400 fits. 4,000 fits give .885 and .905 (error .005), 9 to 13 errors below .95. The same samples with the true nuisance functions give .954 and .950 | `tree_probe.py`, C5 |
| 2 | **The direction is that of the theory.** Boosting in the treatment model alone pulls both ends in, by .6 SE on the ATC and .3 on the ATE, and the estimate does not move. In the outcome model alone it pushes both ends out, and the limits cover .963 or more. A forest for the treatment alone does as boosting does, by half as much | the same |
| 3 | **It is not one law.** A binary outcome and the adaptive law show the same | B5, AC10 |
| 4 | At the default strength (cf_y and cf_d .03) boosting with these settings at 2,000 rows covers .925 or more over all estimands and laws, inside the study's band: there the ends stand close to the estimate | the same, strength `default` |
| 5 | **One of two learned-rule laws shows the bias, and a small shortfall.** Corrected on 2026-12-27 after the [independent review](independent-review-check.md) (finding 3): the first figures read the printed end, and a limit starts from the mean of the fold norms. With boosting on the study's own law, S1, the bound adds .02 SE at each end beyond the estimate, and both limits cover .945 (1,499 fits). On X328's binary law at n = 3,000 with 2 covariates, scored against the rules that each fit learned, the bound moves the limits in by .20 and .21 SE, and they cover .923 and .930 (874 licensed fits, error .009). Of the 1,160 draws, 284 had their limits withheld and 2 their bound refused | `lr_probe.py`, `rule_probe.py`, as corrected in the cleverly-tmle change |
| 6 | **Rescaling is no repair.** With boosting nu^2 is low by 7.4% in arm 1 of the ATE and 17.7% in that of the ATC. The best multiple of the fitted representer leaves 6.4% and 14.0%, and the best member of its span with 1 and the odds leaves 4.2% and 10.2% (60 fits, errors up to 1.6 points) | `rescale.py` |
| 7 | **Not every shortfall is the bound's.** With forests for both models, and with boosting at 32,000 rows, the lower limits fall short because the estimate itself is off by about .5 SE: the product of the two errors is not small there. The bound adds nothing, or pushes the ends out. That product is the rate condition of every TMLE, it is the user's to check, and this row does not touch it. For this booster the added bias on the ATC fades as n grows | the table |
| 8 | **The default library adds no more than a linear model on this law.** Its lasso fits a linear law well, so this is its easy case. It shows that a learner without a count can be fine, and not that the row can tell | the table |
| 9 | Boosting with scikit-learn's own settings at 2,000 rows overfits the treatment model. In all of 150 fits for four estimands, and in 63 for the arm-0 mean, nu^2 comes out negative and the package refuses the bound. The 87 bounds of the arm-0 mean that it reports read licensed, and their 95% lower limit covers .48 | `boost_default` in the file |
| 10 | **Tilted intervals drift and still cover.** At gamma 2 with boosting the drift is .19 SE (416 fits, 2 covariates at 1,000) and .17 (92 fits, 6 at 9,000), and the two-sided 95% interval covers .964 and .967. With forests at the second size it is .38 (92 fits, error .025), past the .3 SE at which X328 calls its own cap the wrong instrument, and the interval covers .935 (error .026) | `tilt_probe.py` |

No paper is needed beyond the one the rows already cite (Chernozhukov et al. 2026, Theorem 4). The two identities of section 2 are one line of algebra each, and the package states the second in its own refusal (`src/cleverly/sensitivity/omitted_variable.py:2168`).

**Severity: S2.** A user reads that a study measured the limit, and it covers well below its level at a common size with common learners. No number is wrong.

## 1. Scope

**What ships.** Each row names the models that need a column count, and a fit whose learner for one of them has none is outside the row. The named models are those whose error the interval carries, beyond a product of two errors, in a direction that can lose coverage (section 2), and no others.

| rows that have the cap `columns_squared_per_row_max` | models that need a count | read by a cross-fitted tree there today |
| --- | --- | --- |
| `ovb_limit`, `plain`, 3 rows (`interp:3566`), and `plugin`, 1 row (`interp:3651`) | treatment | the cross-fitted rows: licensed |
| `ovb_limit`, `_lr_rows` (`interp:3413`), 7 rows | treatment, and the intermediate where one is held | licensed |
| the same, `+optimal_rule` | outcome, whose error is the regret of the rule; the treatment is known | licensed |
| `missingness_tilt_interval`, `_tilt_rows`, 17 rows (`interp:3825`) | outcome | the cross-fitted rows: licensed |
| `ovb_limit`, `_sg_rows` with arms, 4 rows (`interp:3077`) | treatment, and the intermediate in O2 | no: in sample, and `in_sample_adaptive=False` refuses it already |

No cap moves. A learner whose columns cannot be *read*, such as a linear model behind a `ColumnTransformer`, stays past the cap in every model, as X326 set it. X328 asked that this row own the learned-rule and tilt rows, because its caps reach them with the same gap.

**What is measured and what is not.** A large shortfall is measured for the `plain` rows. The learned-rule rows show the bias, with a small shortfall, on one of two laws (finding 5). The tilt rows show a drift and no clear shortfall (finding 10). The plug-in row and the other learned-rule rows were not probed. They lose the license because their condition is not met, and their text says that and no more.

**What a user sees.** A fit with the default library, or a tree-based learner, for such a model prints one note beside the limits of the bound and of the robustness value, and beside a tilted interval. The note names the cause (section 3). The numbers stay. A linear, logistic or GLM model, a spline or a product basis whose columns `cleverly` can count, and a class of the user's own that declares `cleverly_design_columns`, read as before. So does a tree for the outcome of a bound, or for the treatment or response model of a tilt.

**Rows that do not change, each with its reason**

| rows | reason | basis |
| --- | --- | --- |
| the in-sample rows of every group | they ask for a learner in the Donsker classes, which already refuses these learners. The dose row `O5` has no arms and so no count; it is in sample too | the code |
| the PIT rows (`censored_pit`, `path_pit`) | their verdict is about the fitted curve itself. A correct parametric curve can be rejected too often, which X328 caps. A tree's curve is never exactly right, and its error is what the test looks for | the meaning of the test |
| `msm_bound_limit` | its drift is outward, so the limits cover more (X328 plan, section 1) | X328 |
| `placebo`, `negative_control_outcome`, `subset`, `evalue_limit` and every support label of an estimate | their remainder is a product of the two errors, which is the rate condition that the user answers for ([nuisance standard](../../guide/science.md#the-nuisance-standard)). It is not small for every booster: see finding 7. No key may read a learner there | theory |

**Why not a repair.** The bias is a squared error of the nuisance models, and no first-order correction is left: `nu^2` and `sigma^2` are already read through their orthogonal moments.

- *Estimate the squared error and subtract it.* This is the estimation of a quadratic functional. It needs a second model of the error, or higher-order influence functions with a growing basis, and each comes with its own rate conditions. That is a new method and a new limit theorem, which [science.md](../../guide/science.md#natural-extensions) rules out for a row like this.
- *A better member of a fixed span.* nu^2 is the maximum over a of E[2 m(a) - a^2], so the best multiple of the fitted representer, or the best member of its span with fixed functions, is still a lower bound and costs no new theory. It recovers too little (finding 6).
- *A limit that is wide enough whatever the learner does.* The error has no bound that the data show, so there is none.

**Why no study can earn the label.** Coverage with a tree depends on its settings and on the law, and not on the package. A cell would license one booster on one law, and the row could not say which fits it covers without a key on the learner, which the nuisance standard forbids (point 3: no learner certification in studies). The measurement goes into the docs as information instead.

**Why the nuisance standard allows it.** Its point 2 forbids a key on a learner's class, the default library included, and excepts a theory condition of the estimator. The condition here is that the squared error of one named model is small against 1/sqrt(n). For a model with d columns that is a cap on d^2/n, which the package can check. For a tree there is nothing to check. The rule asks only whether a count exists, treats every learner without one alike, reads no setting or performance, and applies only to the models that the row names (section 1). It replaces the reading of X129's fourth change for these rows, whose test licenses a forest for the intermediate.

**Left out.** A variance that includes the error of `benchmark()` (finding F1 of the [X326 check](evidence/x326-independent-review-check.md)) is a method of its own; the rows already say that it is not covered. Splitting the license by strength or estimand, so that a booster keeps the ATE at the default strength: the cells show that the split depends on the learner and the law.

**Smaller item, in the same change.** S5 of the X326 check: a `PolynomialFeatures(degree=1)` step in front of a two-knot spline makes the count 21 for a model that spans 10. Section 3, item 7.

## 2. Theory

For a fixed multiplier s the end is psi + s sigma nu. With cross-fitting, and given the training folds,

- E[sigma_hat^2] = sigma^2 + ||Q_hat - Q||^2, and
- E[nu_hat^2] = nu^2 - ||alpha_hat - alpha||^2, for nu_hat^2 = P_n[2 m(alpha_hat) - alpha_hat^2].

So the bias term s sigma nu is off by about s [(nu/sigma) ||Q_hat - Q||^2 - (sigma/nu) ||alpha_hat - alpha||^2] / 2. An error of the treatment model always pulls both ends toward the estimate, and one of the outcome model always pushes them out. The limits lose coverage when the first is the larger, and by the most when only the treatment model is flexible. In standard errors the bias is sqrt(n) times that. At s = 0 it is 0.

- **A correct linear or logistic model with d columns** has squared error of order d/n, so the bias is of order d/sqrt(n) and a cap on d^2/n bounds it at every n. This is the condition that the rows check.
- **Which model.** The lower and upper limits lose coverage through ||alpha_hat - alpha||^2 only, so a bound needs a count for the models in its representer: the treatment, and the intermediate where one is held. No capped row covers a bound with missing outcomes; a later one would name the response model too. The outcome model's square pushes the ends out. The optimal rule is the exception: its regret is of the order of the squared error of the outcome model (X328 plan, section 2), and nu is read at the learned rule, so a wrong rule also moves nu^2 at first order where 1/g differs between the arms. The plug-in row names the treatment model for another reason: E[alpha_hat^2] - nu^2 holds the square with the opposite sign, which pushes the ends out, and a first-order term of either sign that the curve corrects only for a model with a score.
- **Any other learner** meets the bound's own condition, o(n^-1/4) for each error, or does not. The condition is about a limit in n and gives no number at a given n. The package sees neither the error nor its rate.

**The tilt.** Its remainder holds -(1 - pi) h''(Q) (Q_hat - Q)^2 / 2, with h(Q) = expit(logit Q + gamma), beside the usual products (X328 plan, section 2). The errors of the treatment and response models enter through products alone: with the outcome model exact, the mean of the influence curve is 0 for an error in either one alone, and both together leave a product (checked on an exact law in the [first](plan-review.md) and [second](plan-review-rev2.md) plan reviews). So a tilt needs a count for the outcome model and for no other. It has shown a drift and no clear shortfall (finding 10), so the reason to withdraw the license there is that the row's condition is not met, not a measured failure.

**Linear remainder.** The form does not arise. No reduced regression is fitted on an estimated index, and no interval changes status. The change withdraws licenses only.

## 3. Code

1. `width`: a new `uncounted_models(estimator, data, *, known_mechanism=False) -> frozenset[str]`, over `"outcome"`, `"treatment"`, `"response"` and `"intermediate"`. It walks the same models as `fitted_columns` (`:455`), with the same fallbacks to the treatment learner and the same omission of a known mechanism; one private helper yields the (name, learner, columns) triples for both. A model is in the set when its learner holds a part with no count: the default library, or a class that `_without_columns` (`:613`) names. A Super Learner is in it when any candidate is, a search when the model it tunes is, a pipeline when its last step is. A constant model and a known function are not.
   `fitted_columns` and `_countable` (`:519`) do not change: `None` stays "no count", and infinite stays "could not be read".
2. `interp:FitConfiguration` gains `uncounted_models: frozenset[str] = frozenset()`, set beside `fitted_columns` (`:543`). `without_columns` (`:4337`) clears both, so a width fault of an in-sample fit still stands alone.
3. `interp:CalibrationScope` gains `counted_models: frozenset[str] | None = None`, the models that must have a count. `mismatches` (`:1485`) adds "no column count for the treatment model" and the like when the two sets meet. The plain-word form (`:5126`) says "a treatment model with no column count, such as a tree". `describe` and `plain_scope` gain the axis. `check_scope_containment` leaves it out of its `axes`: it is a rule on two sets, not a set of values, and a row with `None` would read as unrestricted. Section 4 checks it for every row that has it.
4. The rows set it as in section 1. `_lr_rows` and `_sg_rows` add `"intermediate"` where the rule holds one.
5. **The cause.** `Crowding` (`interp:4285`) gains `"flexible_treatment"`, `"flexible_intermediate"` and `"flexible_outcome"`: that model has no count and the row asks for one. `_crowding_fault` (`:4540`) returns the first that applies, in this order, after the covariates and before the columns. `studied_tilts` sets the new field aside with the other two. The clause of each names its model: "the treatment model has no column count to check, as with a tree, a forest, boosting or the default library". In `"columns"` and `"uncounted"`, "the outcome, treatment or response model" becomes "a nuisance model", because a bound can print them for an intermediate model.
6. **The cause on a bound.** `LimitCauses` (`:4615`) gains `crowding: Crowding | None`. `limit_causes` (`:4707`) sets it for rows of the instrument `ovb_limit` only, by reading the row with the covariates, columns and uncounted models set aside. `evalue_limit` and `msm_bound_limit` rows go through the same function and must not get it: their intervals have no such bias. `limit_cause_clauses` (`:4663`) prints it. A fit past any other axis keeps `configuration=True` and the generic note.
   `_limit_notes` (`src/cleverly/sensitivity/_summaries.py:292`) prints a new note, `limits_descriptive_crowding`, a warning, with the same `beside` rule as the other causes: "No validation study licenses the {what}: {cause}. This can make these limits too short, so read them as descriptive." The tilt's note (`tilt_descriptive_crowding`) ends "The bias of a tilted interval grows with them"; it becomes "This can add a bias that a tilted interval leaves out", which is true after each clause. `_limit_reason` (`src/cleverly/assessment.py`) needs no change.
7. `width`, the loop at `:708`: a `PolynomialFeatures` step that returns its input is skipped whole, as `StandardScaler` is, so `transformed`, `indicators`, the design and the treatment columns all stay. That is `include_bias=False` with `degree` 1 or `(1, 1)`. Every other form stays as it is.
8. **Row sentences.** The cross-fitted `plain` rows (`:3622`), `_lr_rows` (`:3460`) and the cross-fitted `_tilt_rows` (`:3882`) say today that another learner "is covered under the rate condition, which no cell measured". For the models that need no count that stays true. The text becomes: "Another {outcome} model is covered under the rate condition, which no cell measured. A {treatment} model with no column count, such as a tree, a forest, boosting, a network or the default library, is not covered." The names follow the row's `counted_models`. The plug-in row, whose sentence names no other learner, gains the second sentence. The in-sample rows keep "Another learner in the Donsker classes".

The change does not touch `src/cleverly/_support_rows.py`, so X330's split does not matter here.

## 4. Tests

| rule | witness | mutation control |
| --- | --- | --- |
| bounds | through the public API on a draw of C5, each treatment learner of: boosting, a forest, a network, the default library, a Super Learner of a logistic model and a forest, a search over a forest. Each estimate is `supported`; the limits and the robustness value are descriptive and name the cause `flexible_treatment`. With a logistic treatment model and a tree, or the default library, for the outcome they are licensed | empty `uncounted_models`: every one is licensed again; put `"outcome"` in the row: the last two are lost |
| tilts | one cross-fitted fit with boosting for the outcome: descriptive with the cause `flexible_outcome`. Boosting for the treatment or the response alone: licensed. The tipping row of the combined report (`_tipping_qualification`, `assessment.py:6073`) prints the same clause | swap the row's model for `"treatment"` |
| optimal rule | known mechanism and a boosted outcome model: descriptive. A boosted outcome under `learned_rule` with a logistic treatment model: licensed | drop the exception |
| intermediate | `test_a_fresh_fit_with_a_forest_intermediate_is_covered` (`test_learned_rule_ovb_limits_registry.py:394`) is turned round: the forest is the only mismatch, and the cause is `flexible_intermediate`. `test_the_rows_pin_the_rule_learner_and_no_nuisance_learner` (`:299`) states the new rule: other learners are covered for the models that the row does not name, and not for the others | drop `"intermediate"` |
| plug-in | a configuration of its cell with `{"treatment"}` uncounted is not covered | drop the axis |
| every row with the column cap | it fixes `methods` and `arms`, names its `counted_models`, and equals the table of section 1. Its cell's configuration is covered; with each named model uncounted it is not, and that is the only mismatch | drop the axis from each row in turn |
| the in-sample width fault | an in-sample fit with the default library names the width alone, on a bound and on a tilt, as before | keep the new field in `without_columns` |
| the walk | for each learner of `test_the_columns_that_a_cross_fitted_fit_builds`, whether the model is in the set; missing outcomes and an intermediate with and without their own learner; a known mechanism; `DummyRegressor` and a known function | `all` for `any` in the Super Learner; no fallback |
| the identity step | `PolynomialFeatures(1, include_bias=False)` and `(1, 1)` before a two-knot spline of 10 covariates count 10, the rank of the built matrix with its intercept less 1; before a five-knot cubic spline, before products and before `GLM(interactions=2)` the count equals the rank too; with `include_bias=True` nothing changes | set `transformed`, then `indicators`, for it again |
| the cause on a bound | each kind, alone, with a level, with a strength, and with a third arm (generic note only); one note for the limit and the robustness value together; the full text of each clause in each note; the clause in the combined report and in `to_dict()` | set the field for any mismatch |
| E-value and marginal bound | a crowded fit on each keeps `configuration=True` and today's text | lift the restriction to `ovb_limit` |
| numbers | bounds, standard errors, limits, robustness values and tilted intervals of the fits above equal those before the change bit for bit | |

`test_ovb_limit_plain_registry.py`, `test_ovb_limit_plugin_registry.py`, `test_learned_rule_ovb_limits_registry.py`, `test_missingness_tilt_interval_registry.py`, `test_crowded_fits_registry.py`, `test_sensitivity_limit_causes.py`, `test_check_summaries.py` and `test_refutation_gate.py` gain or change cases. No threshold is loosened and no allow-list grows. Apart from the two tests named in the table, no test is known to expect a license that the rule removes; one that turns up is turned round, not exempted.

**The docs' numbers.** `tests/diagnostics/x341_uncounted_learners/` holds the probe scripts and `summary.csv` of this plan, with the commit they ran on (`467d1647`) in the header, in the form of `x326_moved_mean_limits`, and a reading test holds the table of the reference page to the file. Nobody reruns the scripts for this row.

## 5. Studies

None. The change only withdraws licenses. No registered cell loses its row: every cell that licenses a row ran counted models, which section 4 checks for each. The adaptive cells of `ovb-limit-plain` license nothing today. No result moves, so nothing reruns, and `recorded-before.md` gets no entry.

## 6. Plots and assessment

No estimator, option, target or result class is added. `robustness_value`, `SensitivityBounds`, their summaries, the contour and bounds figures and the combined report already print a descriptive reading; they gain one named cause. `test_sweep_coverage.py` and the plot result matrix need no new entry. The figure notes that repeat a limit's note are read once on a boosted fit.

## 7. Docs

- `docs/technical-reference/validation-methods.md`: `:2114` and `:2261`, the two paragraphs that let trees through, become the rule and its reason, with a table from the summary: learner, shift of the estimate, added bias and coverage of the ATC and ATE limits. The text says which model's error moves the ends which way, that a forest for both models misses through the estimate and not the bound, that the added bias of the booster fades with n, that the default library showed no more than a linear model on a linear law, and that the user picks and validates learners, with a link to the tools. Also `:2152`, the list of causes; `:4173`, `:4188` and the paragraph after it, the tilt rows.
- `missingness-tilt.md:189` and `:251`, and the "Limitations" of `learned-rule-ovb-limits.md` and `ovb-limit-default-level.md`, which gain the limit; `missingness-tilt.md` says today that another learner is covered.
- `docs/technical-reference/method-evidence/ovb-limit-plain.md:936`: the row "No learner that is not linear".
- `docs/user-guide/sensitivity.md`: `:491-496`, the user's scope of the limits, gains the rule in plain words: with a flexible treatment model the limits can be too short, `cleverly` prints a note, and the user picks and validates the learner (link to the tools). `:579`, on the tilt, says that other models are covered when they predict well enough; it is corrected for the outcome model. `:519` says the same of the marginal bound, whose rows do not change, and stays.
- Notebooks: read every page that prints a bound or a robustness value of a fit with a tree or the default library (`cross-fitting`, `interventions`, `learner-choice`, `plots`, `point-treatment-tmle`, `population-impact`, `survey-nonresponse`, `treatment-rules`, `twins-causal-inference` name both). Refresh an output only where the note now prints. Rerun also each page that prints one with learners it does not name, because it may use the default library.
- Last, search the docs for "another learner", "other models" and "predict well enough" beside each of these tools, and run the docs impact check. A sentence about the marginal bound, the E-value or a refutation test stays.
- The changelog or release-notes line: licenses withdrawn, no number moved. The roadmap has no X341 section to remove.

## 8. Order and dependencies

1. X328 first. If its final form differs from `d17551ff` in the names used here, follow it; the rule of section 1 stands.
2. X331 makes the value of the optimal rule `experimental` everywhere, which already caps the `+optimal_rule` row. Nothing here depends on it.
3. X330 is independent.
4. Then: the set of uncounted models and its tests; the rows; the cause and its texts; the sentences; the docs and the diagnostic.

The change is statistical (it alters a support rule), so the finished change takes one implementation review by a fresh session and one independent review before the merge.

**What ends the row early.** If X328 or another row has already made an uncounted learner descriptive on these rows, only the docs and the count's S5 item are left.

## 9. Open questions

None that hold the work. One thing for the owner to know: bounds with the default library for the treatment model lose the license, though the default library showed no more added bias than a linear model on the one law where it was run. The row cannot tell that case from boosting at .85, and it was licensed only since X326 merged on 2026-12-25.
