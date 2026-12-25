# X341 plan: ask for a counted width before the omitted-variable limits are licensed

Rev 1, 2026-12-25

Code is cited at cleverly-tmle `d17551ff`, the head of X328's branch `claude/project-thread-pq4e4o`, on which this change is built. `interp` is `src/cleverly/validation/_interpretation.py`, `width` is `src/cleverly/_design_width.py`. "Licensed" means that the registry tells the user a study measured the interval. The implementation starts after X328 has merged.

**In short.** The one-sided limits of a cross-fitted omitted-variable bound, and a tilted interval, carry a bias that is a squared error of the nuisance models. Their study rows cap that error through d^2/n, d the columns of a linear or logistic model (X326 and X328). A tree, a forest, boosting, a network and the default library have no such number, and today they pass the cap as if it were 0. They can fall short: with boosting at 2,000 rows, a licensed 95% limit of the ATC covers .85 to .90, where the true nuisance functions give .95.
No repair is available, and no study can earn the label back, so the label is narrowed: a row that caps the columns covers a fit only when the columns of every nuisance model can be counted. No estimate, standard error, bound or limit moves. The docs give the measured shortfall.

## 0. What was checked, and sources

The scripts and their summary are in [evidence/](evidence/): `tree_probe.py`, `lr_probe.py`, `rule_probe.py`, `tilt_probe.py`, `rescale.py`, and [summary.csv](evidence/summary.csv) with every end, strength and estimand. Each draw of `tree_probe.py` is fitted twice in the same folds, with the learner and with the true nuisance functions. **Shift** is the difference of the two ends over the standard error, so the sampling noise cancels. A positive shift of a lower end, or a negative one of an upper end, loses coverage.
The law, folds, strengths and sizes are those of the study `ovb-limit-plain`: 10 covariates, 5 folds, cf_y .3 and cf_d .2 unless a line says otherwise. The registry licenses 99% to 100% of the fits of each line; the file gives the share, and the coverage among them, which differs by at most .002.

Shift and one-sided coverage of the 95% limits (error of a coverage: .005 at 4,000 draws, .010 at 1,000, .015 at 400, .03 at 100, .04 at 60):

| law | learner | n | draws | ATC lower | ATC upper | ATE lower | ATE upper | shift of the ATE itself |
| --- | --- | ---: | ---: | --- | --- | --- | --- | ---: |
| continuous | linear and logistic | 2,000 | 2,000 | +.10, .948 | -.10, .936 | +.02, .959 | -.02, .946 | .00 |
| | boosting, both models | 2,000 | 4,000 | **+.42, .885** | **-.36, .905** | +.11, .933 | +.04, .946 | +.07 |
| | boosting, treatment model only | 2,000 | 400 | **+.63, .853** | **-.64, .853** | +.28, .927 | -.30, .897 | -.01 |
| | boosting, outcome model only | 2,000 | 400 | -.20, .963 | +.10, .975 | -.27, .968 | +.21, .983 | -.03 |
| | boosting, both models | 8,000 | 400 | +.31, .925 | +.13, .958 | +.12, .940 | +.32, .975 | +.23 |
| | boosting, both models | 32,000 | 60 | +.51, .883 | +.53, 1.000 | +.29, .950 | +.69, 1.000 | +.51 |
| | forest, both models | 2,000 | 500 | +.39, .890 | +.53, .996 | +.18, .934 | +.73, .998 | +.47 |
| | forest, both models | 8,000 | 100 | +.47, .920 | +.38, .980 | +.15, .940 | +.65, .980 | +.38 |
| binary | boosting, both models | 2,000 | 1,000 | **+.46, .886** | **-.57, .874** | +.15, .931 | -.15, .926 | about 0 |
| the study's adaptive law, 3 covariates, 10 folds | boosting, both models | 2,000 | 600 | +.38, .921 | **-.55, .878** | +.10, .952 | -.15, .940 | -.03 |
| | forest, both models | 2,000 | 100 | +.10, .970 | -.16, .900 | -.12, .980 | +.06, .980 | -.04 |

Boosting has 100 trees of 7 leaves at rate .05, a forest 100 trees with 20 rows a leaf. A run with the default library is not finished; its result goes into the file and this table and does not carry the decision.

| # | finding | evidence |
| --- | --- | --- |
| 1 | **The report of X326's review is confirmed.** It read .89 on the ATC from 400 fits. 4,000 fits give .885 and .905 (error .005), 9 to 13 errors below .95. The same samples with the true nuisance functions give .954 and .950 | `tree_probe.py`, C5 |
| 2 | **The direction is that of the theory.** Boosting in the treatment model alone pulls both ends in, by .6 SE on the ATC and .3 on the ATE, and the estimate does not move. In the outcome model alone it pushes both ends out | the same |
| 3 | **It is not one law.** A binary outcome and the adaptive law show the same | B5, AC10 |
| 4 | At the default strength (cf_y and cf_d .03) boosting at 2,000 rows covers .925 or more over all estimands and laws, inside the study's band: there the ends stand close to the estimate | the same, strength `default` |
| 5 | **The learned-rule rows are affected too, on one law of two.** On X328's law, whose learned rule treats everyone, the 95% upper limit with boosting covers .897 (475 licensed fits at n = 3,000 with 2 covariates, error .014; 22% of fits refuse their limits). On the study's own law, S1, it covers .945 at both ends (1,500 fits), though the ends move in by .26 and .15 SE against the study's learners | `rule_probe.py`, `lr_probe.py` |
| 6 | **Rescaling is no repair.** With boosting nu^2 is low by 7.4% in arm 1 of the ATE and 17.7% in that of the ATC. The best multiple of the fitted representer leaves 6.4% and 14.0%, and the best member of its span with 1 and the odds leaves 4.2% and 10.2% (60 fits, errors up to 1.6 points) | `rescale.py` |
| 7 | **The estimate can move too, and that is another matter.** With both forests, and with boosting at 32,000 rows, the ends fall short mostly because the ATE itself is off by about .5 SE: the product of the two errors is not small there. Its two-sided interval still covers .94 with forests. That product is the rate condition of every TMLE, it is the user's to check, and this row does not touch it | the last column |
| 8 | Boosting with scikit-learn's own settings at 2,000 rows overfits the treatment model. In all of 150 fits for four estimands, and in 63 for the arm-0 mean, nu^2 comes out negative and the package refuses the bound. The 87 bounds of the arm-0 mean that it reports read licensed, and their 95% lower limit covers .48 | `boost_default` in the file |
| 9 | **Tilted intervals drift and still cover.** At gamma 2 with boosting the drift is .19 SE (416 fits, 2 covariates at 1,000) and .17 (92 fits, 6 at 9,000), and the two-sided 95% interval covers .964 and .967. With forests the second size drifts by .41 (16 fits, error .06; more are running) | `tilt_probe.py` |

No paper is needed beyond the one the rows already cite (Chernozhukov et al. 2026, Theorem 4). The two identities of section 2 are one line of algebra each, and the package states the second in its own refusal (`src/cleverly/sensitivity/omitted_variable.py:2168`).

**Severity: S2.** A user reads that a study measured the limit, and it covers well below its level at a common size with common learners. No number is wrong.

## 1. Scope

**What ships.** One rule: a learner with no column count is past every cap on columns. It reaches each row that has the cap `columns_squared_per_row_max`:

| rows | cap on d^2/n, unchanged | read by a cross-fitted tree today |
| --- | ---: | --- |
| `ovb_limit`, `plain`, 3 rows (`interp:3566`) | .05 | the two cross-fitted rows: licensed |
| `ovb_limit`, `plugin`, 1 row (`interp:3651`) | .016 | licensed |
| `ovb_limit`, `_lr_rows`, 8 rows (`interp:3413`) | .0125 or .0405 | licensed |
| `missingness_tilt_interval`, `_tilt_rows`, 17 rows (`interp:3825`) | .025 | the cross-fitted rows: licensed |
| `ovb_limit`, `_sg_rows` with a treatment in arms, 4 rows (`interp:3077`) | .0125 or .0405 | no: in sample, and `in_sample_adaptive=False` refuses it already |

No cap moves, and no row or axis is added. X328 asked that this row own the learned-rule and tilt rows too, because its caps reach them with the same gap.

**What a user sees.** `TMLE()` with its default library, or any tree-based learner, prints one note beside the limits of the bound and of the robustness value, and beside a tilted interval. The note names the cause (section 3). The numbers stay. A linear, logistic or GLM model, a spline or a product basis whose columns `cleverly` can count, and a class of the user's own that declares `cleverly_design_columns`, read as before.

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

**Why this is not a key on a learner.** The bias of these limits is of order d/sqrt(n) for a model with d columns: that is a condition of the theory (section 2), and the count is how the row checks it. A fit without a count has not been shown to meet the condition. The code reads less than today: the list of tree, network and booster classes that are waved through (`width:613`, `_without_columns`) is deleted. The default library gets no rule of its own.

**Left out.** A variance that includes the error of `benchmark()` (finding F1 of the [X326 check](evidence/x326-independent-review-check.md)) is a method of its own; the rows already say that it is not covered. Splitting the license by strength or estimand, so that a booster keeps the ATE at the default strength: the cells show that the split depends on the learner and the law.

**Smaller item, in the same change.** S5 of the X326 check: a `PolynomialFeatures(degree=1)` step in front of a two-knot spline makes the count 21 for a model that spans 10. Section 3, item 4.

## 2. Theory

For a fixed multiplier s the end is psi + s sigma nu. With cross-fitting, and given the training folds,

- E[sigma_hat^2] = sigma^2 + ||Q_hat - Q||^2, and
- E[nu_hat^2] = nu^2 - ||alpha_hat - alpha||^2, for nu_hat^2 = P_n[2 m(alpha_hat) - alpha_hat^2].

So the bias term s sigma nu is off by about s [(nu/sigma) ||Q_hat - Q||^2 - (sigma/nu) ||alpha_hat - alpha||^2] / 2. An error of the treatment model always pulls both ends toward the estimate, and one of the outcome model always pushes them out. The limits lose coverage when the first is the larger, and by the most when only the treatment model is flexible. In standard errors the bias is sqrt(n) times that. At s = 0 it is 0.

- **A correct linear or logistic model with d columns** has squared error of order d/n, so the bias is of order d/sqrt(n) and a cap on d^2/n bounds it at every n. This is the condition that the rows check.
- **Any other learner** meets the bound's own condition, o(n^-1/4) for each error, or does not. The condition is about a limit in n and gives no number at a given n. The package sees neither the error nor its rate.

**The tilt.** Its remainder holds -(1 - pi) h''(Q) (Q_hat - Q)^2 / 2, with h(Q) = expit(logit Q + gamma), beside the usual products (X328 plan, section 2). The same two lines apply to it: a count bounds the square, and without one nothing does. It has shown a drift and no shortfall so far (finding 9), so the reason to withdraw the license there is that the row's condition is not met, not a measured failure. The row's text must say no more than that.

**Why an unknown count is past the cap and not inside it.** `width:526` already says it for a class that `cleverly` does not know: "Everything else is infinite, so a class or a wrapper that this function does not know never passes for a narrow one." A tree is known, and what is known about it is that no count bounds its error.

**Linear remainder.** The form does not arise. No reduced regression is fitted on an estimated index, and no interval changes status. The change withdraws licenses only.

## 3. Code

1. `width:_countable` (`:519`). It returns a float for every learner. A constant model and a known function count 0, as `_fitted` has them. The default library, and every class that `_fitted` cannot count, is infinite. A Super Learner takes the largest count of its candidates, so one tree in it makes it infinite. A search takes the count of the model it tunes. `_without_columns` (`:613`) and `_NETWORKS` (`:516`) go, with the comments that name trees.
2. `width:fitted_columns` (`:455`) returns `float`. Its docstring gives the new rule: "Infinite where a model is not linear in columns that can be counted: a tree, a forest, boosting, a network, the default library, or a class that `cleverly` does not know".
3. `FitConfiguration.fitted_columns` keeps `None` for two cases and no third: a fit without arms, and a count set aside by `without_columns` (`interp:4337`), where a width fault already withdraws the reading. Its docstring (`:228`) and that of the scope's axis (`:1288`) say so. `_columns_squared_per_row` (`:1174`) does not change.
4. `width`, the loop that sets `transformed` (`:708`): a `PolynomialFeatures` step whose highest degree is 1 and that adds no bias column returns its input columns, so it does not set `transformed`. With `include_bias=True` it stays as it is, because the added constant repeats the intercept.
5. **The cause on a bound.** The tilt already names it: `Crowding`, `CROWDING_CLAUSES` (`interp:4289`) and `_crowding_fault` (`:4540`). `LimitCauses` (`:4615`) gains `crowding: Crowding | None`, and `limit_causes` (`:4707`) sets it as `studied_tilts` does, by reading the row with the covariates and columns set aside. `limit_cause_clauses` (`:4663`) prints it. A fit past any other axis keeps `configuration=True` and the generic note. `_limit_notes` (`src/cleverly/sensitivity/_summaries.py:292`) prints a new note, `limits_descriptive_crowding`, a warning, with the same `beside` rule as the other causes: "No validation study licenses the {what}: {cause}. Their bias grows with the error of these models, so read it as descriptive." The combined report reads the clause through `_limit_reason` (`src/cleverly/assessment.py`) without a change.
6. **The clause for `uncounted`.** Today it reads "the columns that the outcome, treatment or response model builds could not be counted, and the study ran few for its rows", which suggests a technical failure. It becomes: "the outcome, treatment or response model has no number of columns to check, as with a tree, boosting or the default library, and the error of a flexible model can make these limits miss their level". The tilt's note ends in "the bias of a tilted interval grows with them"; the sentence is adjusted so that it reads after each of the three clauses.
7. The words of a mismatch when the count is infinite: `mismatches` (`:1485`) says "fitted columns that cannot be counted" and not "squared fitted columns per row inf". The plain-word form (`:5126`) says "a nuisance model whose columns cannot be counted, such as a tree".
8. **Row sentences.** The cross-fitted `plain` rows (`:3622`), `_lr_rows` (`:3460`) and the cross-fitted `_tilt_rows` (`:3882`) say today that another learner "is covered under the rate condition, which no cell measured". They say instead: "A penalized or other linear model within the column cap is covered and was not measured. A model with no countable columns, such as a tree, a forest, boosting, a network or the default library, is not covered." The plug-in row, whose sentence names no other learner, gains the second sentence. The in-sample rows keep "Another learner in the Donsker classes", which is right.

The change does not touch `src/cleverly/_support_rows.py`, so X330's split does not matter here.

## 4. Tests

| rule | witness | mutation control |
| --- | --- | --- |
| no count, no license: bounds | through the public API on a draw of C5: boosting for both models, a forest for the treatment alone, a tree for the outcome alone, the default library in one slot, a Super Learner of a logistic model and a forest, a network. Each estimate is `supported`; the limits and the robustness value are descriptive and name the cause `uncounted`. The same fits with linear and logistic models are licensed | put the old `None` back: every one of them is licensed again |
| no count, no license: the other groups | one boosted fit on the law of S1 (`learned_rule`), one cross-fitted tilt with boosting for the response model alone, and one plug-in bound with a forest for the outcome | the same |
| every row with the axis | the configuration of its cell is licensed; the same with an infinite count is not, and the column axis is the only mismatch. `test_crowded_fits_registry.py` holds the list of rows | drop the axis from each row in turn |
| `None` has two meanings and no third | every row with the axis fixes `arms`; `fit_configuration` never gives `None` on a fit with arms, over the learners of the count's test | return `None` for a tree |
| the width fault keeps its place | an in-sample fit with the default library names the width alone, on a bound and on a tilt, as before | drop `without_columns` |
| the count | `test_design_width.py`, `test_the_columns_that_a_cross_fitted_fit_builds`: the cases that read 4.0 or `None` beside a tree, a forest, boosting, a network, neighbors or `SuperLearner()` become infinite; `DummyRegressor` and a known function count 0, and beside a logistic model leave its count | |
| the identity step | `PolynomialFeatures(1, include_bias=False)` before a two-knot spline of 10 covariates counts 10, the rank of the built matrix with its intercept less 1; before a five-knot cubic spline and before products the count equals the rank too; with `include_bias=True` nothing changes | set `transformed` for it again |
| the cause on a bound | covariates, columns and uncounted, each alone, with a level, with a strength, and with a third arm (generic note only); one note for the limit and the robustness value together; the clause in the combined report and in `to_dict()` | set the field for any mismatch |
| numbers | bounds, standard errors, limits, robustness values and tilted intervals of the fits above equal those before the change bit for bit | |
| sentences | no row that has the axis and covers a cross-fitted fit says that a learner is covered under a rate condition | |

`test_ovb_limit_plain_registry.py`, `test_ovb_limit_plugin_registry.py`, `test_learned_rule_ovb_limits_registry.py`, `test_missingness_tilt_interval_registry.py`, `test_sensitivity_limit_causes.py`, `test_check_summaries.py` and `test_refutation_gate.py` gain or change cases. No threshold is loosened and no allow-list grows. A test that fits a tree and expects a licensed limit is changed to a linear model, not exempted.

**The docs' numbers.** `tests/diagnostics/x341_uncounted_learners/` holds the probe scripts and `summary.csv` of this plan, in the form of `x326_moved_mean_limits`, and a reading test holds the table of the reference page to the file. Nobody reruns the scripts for this row.

## 5. Studies

None. The change only withdraws licenses. No registered cell loses its row: every cell that licenses a row ran counted models, which section 4 checks for each. The adaptive cells of `ovb-limit-plain` license nothing today. No result moves, so nothing reruns, and `recorded-before.md` gets no entry.

## 6. Plots and assessment

No estimator, option, target or result class is added. `robustness_value`, `SensitivityBounds`, their summaries, the contour and bounds figures and the combined report already print a descriptive reading; they gain one named cause. `test_sweep_coverage.py` and the plot result matrix need no new entry. The figure notes that repeat a limit's note are read once on a boosted fit.

## 7. Docs

- `docs/technical-reference/validation-methods.md:2114` and `:2261`: the paragraph that lets trees through becomes the rule and its reason, with a table: learner, shift and coverage of the ATC and ATE ends, from the summary. It says which way each model's error moves the ends, that the shortfall depends on the learner and the law, and that the user picks and validates learners, with a link to the tools.
- `missingness-tilt.md:189` and `:251`, and the "Limitations" of `learned-rule-ovb-limits.md` and `ovb-limit-default-level.md`, where they say that another learner is covered.
- `docs/technical-reference/method-evidence/ovb-limit-plain.md:936`: the row "No learner that is not linear".
- `docs/user-guide/sensitivity.md`: two sentences after the paragraph at `:159` that explains the limits. With a flexible treatment model the limits can be too short, `cleverly` then prints a note, and the estimate's own interval is not affected in the same way.
- Notebooks: read every page that prints a bound or a robustness value of a fit with a tree or the default library (`cross-fitting`, `interventions`, `learner-choice`, `plots`, `point-treatment-tmle`, `population-impact`, `survey-nonresponse`, `treatment-rules`, `twins-causal-inference` name both). Refresh an output only where the note now prints.
- The changelog or release-notes line: licenses withdrawn, no number moved. The roadmap has no X341 section to remove.

## 8. Order and dependencies

1. X328 first. If its final form differs from `d17551ff` in the names used here, follow it; the rule of section 1 stands.
2. X331 makes the value of the optimal rule `experimental` everywhere, which already caps the `+optimal_rule` row. Nothing here depends on it.
3. X330 is independent.
4. Then: the count and its tests; the cause and its texts; the sentences; the docs and the diagnostic.

The change is statistical (it alters a support rule), so the finished change takes one implementation review by a fresh session and one independent review before the merge.

**What ends the row early.** If X328 or another row has already made an uncounted learner descriptive on these rows, only the docs and the count's S5 item are left.

## 9. Open questions

None that need the owner. The narrowing follows his standing rule that the package does not vouch for a learner.
