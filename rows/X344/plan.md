# X344 plan: count the columns of hazard and dose models, and cap them on the global calibration tests and the dose bound

Rev 5, 2026-12-28

Code is cited at cleverly-tmle `0c2e4d0b`. `interp` is `src/cleverly/validation/_interpretation.py`, `width` is `src/cleverly/_design_width.py`. "Licensed" means that the registry tells
the user a study measured the reading. p is the number of covariates of a row's scope and d the most columns that one model builds beside the treatment's own.

**In short.** The global calibration tests of the survival and longitudinal fits print `passed=False` for a correct model when that model has many columns for its rows. The bound of a dose shift has the same gap, and it is mild inside today's scope: its limits lose about .007 of coverage when the
outcome model alone is wide. Both answer to a cap on p and count no columns, because the count of [X328](../../archive/closed/2026-12-25-X328.md) is defined for a point treatment with arms. This row defines the count for hazard, censoring, panel and dose
models, records it when the fit runs, and gives these rows X328's second cap, d^2/n. A cap at the current cells would take the verdict from the default hazard library, so one new study, `calibration-columns`, measures the tests with models as wide as that library can choose.
No test statistic, p-value, estimate or limit changes. What changes is which readings are licensed.

## 0. What was checked, and sources

No paper is cited. The row uses expansions that X328's plan (section 2, commit `26292329^`) and the study pages already hold. Every number is in [columns.csv](evidence/columns.csv) (the tests), [dose.csv](evidence/dose.csv) (the bound) and [pit-basis.csv](evidence/pit-basis.csv) (45 columns), written by the scripts beside them, or in the committed `gates.csv` of the two studies.
A rejection rate is that of a **correct** model at level .05 unless the line says "wrong law"; Monte Carlo errors are in brackets; stat/df is the mean Wald statistic over its degrees of freedom. A registered size cell passes at a 95% Wilson upper limit of at most .075.

| # | finding | numbers |
| --- | --- | --- |
| 1 | **The rejection rate grew with d^2/n in these designs.** Law C, 2,000 rows, `ContinuousSurvivalTMLE`. The cells of `survival-calibration-continuous` have 3 columns | survival, censoring: 3 columns .016, .015 (3,000 fits); 6 (default library, 3 covariates) .022, .013 (600); 20 .032, .022 (600); 30 .058, .078 (.010; 600); 45 .150, .184 (.019; 387). stat/df: .74, .91, 1.07, 1.38 at 6, 20, 30, 45 columns (survival) |
| 2 | **The columns count, not the covariates.** 20 columns that are 20 covariates, 17 bounded functions of 3 covariates, or the products of 10 covariates and the treatment | survival .030, .032, .045 (.007 to .009); censoring .033, .022, .033; stat/df .83 to .91 in all six |
| 3 | **16 columns at 2,000 rows hold the size**, also on the laws with heavy censoring (Ch) and a competing cause (Cc). 20 columns come close to .05 | Ch, 16 main terms: .026, .020 (1,200 fits); Ch, 8 covariates with products: .035, .012 (600); Ch, 20 main terms: .052 (.009), .017 (600); Cc, 20 main terms: .032, .040 (600) |
| 4 | **The same d^2/n at 8,000 rows** (32 columns) is consistent with the same rate | 32 main terms: survival .038 (.015), censoring .031 (.014), stat/df .86 and .83 (160 fits), against .82 to .89 at 16 columns and 2,000 rows. 50 columns at 20,000 rows, products alone: .021 (.021), .042 (.029), stat/df .85 (.06) and .82 (.07) (48 fits; [check](independent-plan-review-check.md), finding 3) |
| 5 | **The panel test is far more sensitive.** `LTMLE`, six nodes, 2,000 rows. The cells of `longitudinal-calibration` have 7 columns | survival, censoring: 7 columns .018, .015 (3,000); 16 columns .030, **.058** (.010; 600); 45 columns **.973**, **.997** (300) |
| 6 | **Power at 16 columns, on the wrong laws.** With main terms it equals that of the 3-column cells. With products, or with the default library that may choose them, the censoring test loses a quarter to a half | 3-column cells: NPH .934, NPHc .943, CW .879, CWc .881. 16 main terms: NPH .955, CW .91, CWc .92 (200 each). Products alone: NPH .915, NPHc .910, CW **.56**, CWc **.52** (.035) (200 each). Default library: NPHc .933, CWc **.55**, CW **.64** (.045; 120 each; CW from the [plan review](plan-review.md)). With the switch of CWc raised from 1.2 to 1.6 the default library reads .95 (.022; 100). At larger switches it is no weaker than the products alone: CW at 1.3 .875 against .86, CWc at 1.5 .875 against .85 (.03; 120 and 200; [check](independent-plan-review-check.md), finding 4, and plan review) |
| 7 | **The dose bound** (cell O5's law, 2,000 rows; 95% limits at the stronger strength; drift in standard errors; "inward" loses coverage). Equal widths drift outward. A wide outcome model alone drifts inward, and its limits cover too little | cell: .06 outward. Pairwise products of 10 covariates in both models: 1.9 outward, coverage 1.0 (300). The same in the outcome model alone: .19 to .24 **inward**, coverage .900 to .935 (.013; 400). Inside every scope of main, so **licensed today**: 20,000 rows, 6 covariates, every product of three inputs in the outcome model (104 columns by the count of section 3), a dose model with none of the extra covariates: .062 to .082 inward (.005 to .009; 120), 7 errors or more at each end. That costs a 95% limit about .007 of coverage |
| 8 | **More atoms** drift outward, so those limits cover more. All these fits are licensed on main | contrast, 4, 13 and 25 atoms with 2 covariates: .08, .22, .41 outward; coverage .944 to .992 (1,500, 800, 600) |
| 9 | **The default library mostly fits the narrower model.** It chooses one member per fold. On a correct main-terms law that is main terms, so a cell with the default library records 16 columns and fits 8 | law C, 8 covariates: 315 of 320 choices were main terms; law CT: 143 of 160 ([plan review](plan-review.md), finding 1) |
| 10 | **16 columns that matter hold the size too**: added columns with effects, lognormal columns, indicators of 3% prevalence, on laws C, Cc and Ch | six laws, both curves: .020 to .040 (.006 to .008; 600 each) ([plan review](plan-review.md), numerical checks) |
| 11 | **The nuisance phase alone gives the reading of the full fit** | statistic and p-value equal to the last digit at 3 and at 20 columns; about 1.2 s against 3.5 s |
| 12 | **Continuous-time longitudinal fits** hold the size with 14 to 16 columns and keep their power. Many more columns do move the test | size at 2,000 rows, survival and censoring: 16 main terms .007, .013 (300); 16 columns with products .005, .015 (200); 45 main terms **.33, .45** (.05; 100), visit .05. Power at 14 columns: products alone .98 (survival, 4,000 rows, 60) and .97 (censoring, 8,000, 32); default library .98 (survival, 4,000 rows, 60), 1.00 (censoring, 8,000, 32) |

The scope file says that the drift of the dose bound "rests on theory and was not run". It has now been run, and finding 7 replaces that sentence.

## 1. Scope

**Ships**

1. A column count for five kinds of model (section 3): the hazard and censoring libraries of `ContinuousSurvivalTMLE`; the same two of `ContinuousLongitudinalTMLE`; the node hazards and node censoring models of `LTMLE`; the outcome model of a dose; its mechanism, the classifier of the dose atoms.
2. The axis `columns_squared_per_row_max` on the seven rows below, and wider covariate caps on the two `censored_pit` rows.
3. The study `calibration-columns` that supports the caps of the four Cox rows.
4. The sentences, summaries and pages that now say "columns are not counted".

| rows | p^2/n today | p^2/n after | d of the cells | cap on d^2/n | columns at n = 2,000; 8,000; 50,000 | support |
| --- | ---: | ---: | --- | ---: | --- | --- |
| `censored_pit`, survival and censoring | 3^2/2,000 | 8^2/2,000 | 16 at 2,000 (new) | .128 | 16; 32; 80 | new study |
| `path_pit`, continuous time, survival | 3^2/4,000 | same | 14 at 4,000 (new) | .049 | from n = 4,000; 19; 49 | new study |
| `path_pit`, continuous time, censoring | 3^2/8,000 | same | 14 at 8,000 (new) | .0245 | from n = 8,000; 14; 35 | new study |
| `path_pit`, panel (`LTMLE`), survival and censoring | 7^2/2,000 | same | 7 at 2,000 | .0245 | 7; 14; 35 | the committed cells |
| `ovb_limit`, `shift` | 2^2/2,000 | same | 9 at 2,000 | .0405 | 9; 18; 45 | the committed cells |

`censored_pit` also moves its p/n cap from 3/2,000 to 8/2,000. Every learner of a Cox row is counted or refused, so on those rows the covariate cap no longer stands in for the columns; it follows the cells.

**What a user sees.** A default `ContinuousSurvivalTMLE` with up to 8 covariates at 2,000 rows (3 today) gets a verdict. The default library of a continuous-time longitudinal fit with 3 covariates keeps its verdict at the sizes that the rows allow. A fit past a cap, or with a learner whose columns cannot be read, keeps its
statistic and p-value, prints no verdict, and names the cause.

**Refused**, each with the existing texts of the plain-word mismatches (`interp:5135` to `:5152`): "a model with more columns for this number of rows than studied" and "a model whose columns for this number of rows cleverly cannot count". No new refusal text is needed.

**Out of scope**

- A test corrected for the estimation of the curves. Its null distribution with d growing is a new limit theorem, so it is a method of its own.
- `path_step` and `censored_pit_local`. More nuisance error makes them reject less, and a rejection is their only verdict (X328, finding 9).
- The number of dose atoms. It is not counted, because more atoms move the limits outward (finding 8). The row's target stays "+1 capped at 3", alone or against the natural course.
- A dose with a continuous part. The bound itself refuses it (`_atomic_policy_doses`, `sensitivity/omitted_variable.py`), so its density table is never read. Its count is infinite.
- A dose bound through a classifier ratio. No row covers it (`ratio_routes` in `_SG_DESIGNS`). It is the default route of a policy on a dose (`TMLE.ratio_route`), so a dose fit with default settings is outside the row whatever its columns: the user sets `ratio="density"` or `density_bins`. The docs say this beside the cap.
- The visit library. The registry has no global visit verdict, only `path_step`, which has no cap.
- A strong penalty on the mechanism of a dose. It pulls the limits inward by up to .46 standard errors ([check](independent-plan-review-check.md), finding 7). No column count can see it, and the row's rate condition covers it as today.

**How it fits with X328.** X328 (merged, cleverly-tmle PR 1326) put p^2/n on these seven rows and d^2/n on the arm rows only, and named this row for the rest. X344 completes it: the same axis, the same slack (`exceeds_studied`), the same rule that a cap is the largest value of the row's own cells, the same treatment of
unknown learners, and the same recording at fit time. It changes no arm row and no cap that X328 set elsewhere. X328 raised no cap because it ran no study; the raised p^2/n of `censored_pit` comes from the new cells.

**How it fits with X336.** X336 (merged, PR 1333) changed the *score* calibration of effect estimates with few sampling units (`_score_cells.py`, `effect_curves.py`, `inference/_projection_leverage.py`). X344 is about the *calibration tests of nuisance curves*. The two share a word and no code:
X336 touched none of `_interpretation.py`, `_design_width.py` and `survival/`. Neither changes what the other reads, and no result of X336 reruns.

## 2. Theory

**The test.** With U = F_hat(T | W) for held-out units, the global test is a Wald test that the censoring-weighted masses of merged bins of U equal those of a uniform. Its null treats F_hat as known.

**What the estimate of F adds.** Let e = F_hat - F for a correct model with d columns, fitted on the other folds. A bin's mass moves by a term linear in e and one of order e^2.

- The linear part has mean zero over the training samples to first order. The held-out rows that it moves also serve as training rows for the other folds, and the two effects offset, as they do when a goodness-of-fit test uses fitted parameters. That is why the committed cells reject .009 to .016 and not .05.
- The second-order part follows the curvature of F in the fitted index. Its mean is of order E[e^2] = O(d/n), and nothing makes it vanish within a bin. Over the standard error n^(-1/2) it is a shift of order d/sqrt(n), so the noncentrality of the Wald statistic is of order d^2/n.

This is an order-of-magnitude argument, as in X328. For a fit whose information per coefficient stays bounded below, d^2/n bounds the order of the squared standardized bias. The rejection rate need not follow it, and d is a count and not the effective number of parameters: five columns of zeros raise it and change nothing. A cap on it is conservative there.

At a fixed cap on d^2/n the noncentrality is bounded at every n. At a fixed cap on d/n, or on p, it is not. Finding 1 shows the shape: stat/df grew with d^2/n in these designs, and at equal d it does not matter whether the columns are covariates, functions of three covariates or products with the treatment (finding 2).

**The panel.** An `LTMLE` survival curve is a product over nodes, each node fits its own d coefficients on its own shrinking risk set, and the second-order errors add. The constant in front of d^2/n is therefore larger and depends on the number of nodes. The row allows six nodes only (`interp:2792`), so the constant is that of its cells.

**The dose bound.** The row covers in-sample fits. In sample, a wide outcome model makes the residual variance sigma^2 too small by O(d_Q/n), which pulls both ends inward. A wide mechanism has two effects on nu^2: its optimism makes nu^2 too large, which pushes the ends outward, and a fixed error in the representer makes it too small, which pulls them inward. In sample, more columns pushed outward on every law tried; shrinkage pulls inward, and the count does not speak to that. Which one wins depends on the two widths. The cells had both, and
with equal widths the outward part wins on this law (finding 7). The dangerous fit has a wide outcome model beside a narrow mechanism. The cap takes the larger of the two counts, so it bounds both.

**Linear remainder.** The form does not arise: no reduced regression is fitted on an estimated index, and no interval changes status.

**Learners.** The column count is a condition of the theory, as in X326 and X328. No verdict reads a learner's name or its penalty. A library that mixes learners counts its widest, and one that cannot be read is past every cap.

## 2a. Early challenge

**1. Can it work at all?** Three things could have ended it.

- *No cap both holds the size and spares the default fit.* It does: with 16 columns at 2,000 rows the two tests reject at most .035 (finding 3), against a ceiling of .075 and a nominal level of .05. The default library with 3 covariates has 6.
- *A version that knows the truth is no better.* The true curves reject .048 to .064 (committed cells O1 to O3), which is the best any repair can do. The capped test rejects less than that, so a corrected test would gain nothing in size inside the cap.
- *The d^2/n law fails at other sizes, so that a cap measured at 2,000 rows does not carry.* At 8,000 rows with 32 columns the pilot is consistent with the law (finding 4, 160 fits). At 20,000 rows with 50 columns the mean statistic does not grow (48 fits). Cell S5 checks the ceiling at a second size.

**2. Which routes reach the code?** The count is read once per fit and compared once, in `CalibrationScope.mismatches`.

| route | state |
| --- | --- |
| folds | covered: ten-fold only, as today. In-sample readings are withheld before the registry |
| repeats | covered. The panel reading takes the first split, so a ten-fold fit with `repeats=2` is licensed on main and stays so inside the cap (test 7) |
| clusters, weights, competing panels, other node counts | refused already: no affected row covers them |
| `SurvivalCTMLE`, iterated means, a joint network, an end-of-study outcome | refused already by method and procedure; the count reads infinite where it is asked |
| default libraries of the Cox estimators | covered: counted by the widest member, and run by the new study |
| selection inside a library | covered. The count is what the library *may* fit, and the fold's choice is often narrower (finding 9). So the cells that support a cap use one member that always builds the columns, and default-library cells run beside them |
| default library of `LTMLE` or of a dose (Super Learner with trees and a lasso) | counts no column, as in X328; the covariate cap answers |
| a user's Cox subclass, a stratified Nelson-Aalen on a covariate, any other class | refused as uncounted unless it declares `cleverly_design_columns`. Tests: section 4 |
| stored copies | the count is stored with the fit. A learner changed after the fit does not change it (test 5) |
| refits, bootstrap | untouched: they license no calibration reading |
| contrasts | the dose row covers a mean and a contrast; both read one count |
| empty cells, unconverged Cox fits | untouched: the fit refuses or warns before a reading. The pilots had 0 errors |
| the clock that was not wide | covered: each clock reads its own library only, so a wide censoring model does not withdraw the survival reading, and a wide visit model withdraws nothing |

**3. Which input would break the rule?** Tried: columns that are covariates, bounded functions, or products (findings 2, 3, 10); heavy censoring and a competing cause (finding 3); 8,000 rows (finding 4); the panel (finding 5); a wide outcome model beside a narrow mechanism (finding 7); many atoms (finding 8).

- The panel broke the idea of one cap for all tests. With 16 columns at 2,000 rows its censoring test already rejects .058, and with 45 it rejects .997. It keeps the cap of its own cells.
- The products of the treatment and the covariates cost power on one wrong law (finding 6). The size holds there. The study measures it, and the row says it.

**4. What ends the row?**

- A cell that a cap names (section 5), or a default-library cell beside it, fails. The curve then falls back to the cap of its committed cells: 3^2/2,000 for `censored_pit`, 7^2/4,000 and 7^2/8,000 for continuous-time `path_pit`. The default library loses its verdict there, which is a correct outcome and not a reason to move the ceiling.
- A control at 45 columns does *not* over-reject: K1 for `censored_pit`, K2 for continuous-time `path_pit`. The study then cannot see the failure that the pilots saw. That does not make wide models safe. The outcome is in this table, per test. The panel and dose caps do not depend on it, because their failures are measured on their own fits (findings 5 and 7).

A control passes when both of its readings, survival and censoring, have a 95% Wilson lower limit above .075. One failed reading is a failed control. It gives the caps of the committed cells to both curves and stops the row, also when an ordinary gate fails too.

| control of the test | size, power and default-library cells of the curve | outcome |
| --- | --- | --- |
| over-rejects | all pass | the new caps |
| over-rejects | one fails | the caps of the committed cells |
| does not | any | stop: no wider cap; the caps of the committed cells; find out why the control differs from its pilot before the row merges |

- No switch size passes the step-up rule of section 5 for a curve. Then that curve has no wide power cell, and its cap falls back as above.
- The count cannot be read at fit time for one of the five kinds without fitting. Then that kind is infinite, and the row ships for the others.

## 3. Code

1. **`width`: the Cox count.** `hazard_columns(library, covariates) -> float`, the widest member. `CoxHazard` by exact type: 0, q or 2q for `terms` "treatment", "main" and "interaction", with q the columns of the design beside the treatment (`survival/cox.py`). The penalty is ignored. `StratifiedNelsonAalen` by exact
   type: 0 when `by` names the treatment alone, else infinite. Any other class: its `cleverly_design_columns` declaration, read by `_declared` (`width:848`) as
   the larger of the total less the treatment's column and the count without the treatment, as `_countable` does; else infinite. An exception reads infinite, as in `arm_model_columns` (`width:516`).
2. **`width`: the panel count.** `node_columns(learner, data)`: the largest `_countable(learner, columns, treatment, indicators=True)` (`width:546`) over the nodes, on `data.history_design(t, include_current=True)`. The survival clock reads the learner that fits the node hazards, and the censoring clock the learner that fits the
   censoring nodes, with the fallback that the fit itself uses. A joint network reads infinite.
3. **`width`: the dose count.** `arm_model_columns` becomes `model_columns`, with a branch for a continuous dose.
   - When every recorded dose is a declared atom, the fit has two models. The outcome model reads the covariates and k atoms, which count as k arms with `indicators=True`, because the dose is a linear combination of their indicators. The mechanism is one classifier of the atoms on the covariates, and it counts its covariate
     columns alone. The cell gives 9 (2 covariates, 4 atoms, all pairwise products in the outcome model) and 3 in the mechanism, so 9.
   - The count of the mechanism holds for the density route, read from the route that the fit resolved. A classifier ratio reads infinite: its mechanism is a stacked classifier over dose and covariates, one per policy.
   - Any other dose, one with a continuous part or with no declared atoms, reads infinite. The bound refuses it, and no row covers it.
   - A vector treatment stays `None`: no affected row covers it.
   - [fix.patch](evidence-review/fix.patch) is a tried prototype and not a reviewed change. Its limits are bit-identical to main.
4. **Recording.** `ContinuousSurvivalRecord` (`survival/engine.py:260`) gains `hazard_columns` and `censoring_columns`; `ContinuousLongitudinalRecord` (`survival/longitudinal.py:235`) the same two; `LongitudinalConfig` (`longitudinal/estimator.py:2064`) `hazard_columns` and `censoring_columns`, set on a fit with
   `survival_model="hazard"`. Each is filled where the record is built (`engine.py:2352`, `survival/longitudinal.py:2377`, `estimator.py:8626`). The fields of the two records are required, because each record is built in one place; the study's stand-in results
   (`longitudinal_calibration.py:639`, `:694`) fill them too. On `LongitudinalConfig` the default is `"unread"`, for a fit without a hazard model, and it reads infinite. `TMLE` records through the renamed function (`estimators/tmle.py:5225`).
5. **`interp`.** `censored_pit_configuration` (`:969`) and `path_calibration_configuration` (`:1062`) set `fitted_columns` from the clock's own count. `_censored_pit_rows`, `_path_calibration_rows` and `_SG_COLUMNS["O5"]` take the caps of section 1, each written as d^2 / n of its cells beside the comment that names them.
   `path_step` and `censored_pit_local` keep `None`. `_crowding_of_a_test` says what is capped and takes its reason from the row's own test: the 45-column figures of K1 for `censored_pit`, those of K2 for continuous-time `path_pit`, finding 5 for the panel. And `_crowding` loses its `counted=False` form, which no row uses any more.
6. **Study cells.** The four Cox rows cite the new cells beside the committed ones (`StudyCells`). `check_scope_containment` (`:5256`) then reads the largest passing value of each kind of cell and takes the smaller of the two.
7. **Docstrings** of `FitConfiguration.fitted_columns` (`:233`) and `CalibrationScope.columns_squared_per_row_max` name the five kinds. The methods page gets the declaration for a hazard class.

[X346](../X346/row.md) will make a result own its learners. The recorded count does not depend on it, and neither row waits for the other.

## 4. Tests

| # | rule | witness | mutation control that must fail |
| --- | --- | --- | --- |
| 1 | the Cox count | the count equals the number of coefficients of the fitted member less the treatment's, for each `terms` value, 1 to 5 covariates, both Cox estimators, and the default library | count q for "interaction"; leave the interaction member out of the library |
| 2 | the panel count | the count equals the largest coefficient count over the fitted node models, less the treatment, on law LD and with degree-2 features | read the first node only |
| 3 | the dose count | on independent covariates the count of each model equals the rank of its fitted design, less that of the atoms with the intercept in the outcome model and less the intercept in the mechanism: 9 at 4 atoms and 27 at 13. On O5's own law the count is 9 and the rank 8, because `W1` and `W2` exclude each other, so the test there is "at most the count". A fit with 2,000 rows, 2 covariates, 13 atoms, a main-terms outcome model and a pairwise mechanism, fitted with `density_bins=13` and the other settings of O5, records 3 and keeps its label. The same fit on the default route records infinity: the test asserts the recorded value, because O5 withholds the label there on another axis. A dose with a continuous part reads infinite | count the mechanism as a table of bins by covariates (25 columns for that fit); count the atoms as the raw block; leave the outcome model out |
| 4 | unknown classes | a Cox subclass, a stratified Nelson-Aalen on a covariate, a `ColumnTransformer` and a user class read infinite and are descriptive; the same user class with a declaration is counted, and so is one that drops the treatment's column and keeps its products | `None` in place of infinite; the total less one alone |
| 5 | the record | a fit whose library is changed afterwards, and one that is saved and loaded, keep their count | read the live estimator |
| 6 | each clock reads its own library | a wide censoring library beside a narrow survival library withdraws the censoring verdict alone, and the reverse; a wide visit library changes no verdict | one maximum for all clocks |
| 7 | each cap | every configuration that main licenses among the committed cells stays licensed; a fit inside every other axis and past the cap is descriptive and names the columns. One per row. A panel fit with ten folds, `repeats=2` and no censoring learner is among those that stay licensed | drop the axis from each row in turn |
| 8 | the cap equals the cells | recomputed from the recorded configurations of the cells that section 5 names for it, all of which must have passed | raise each cap by 1%; name the default-library cells in their place; mark S5 as failed |
| 9 | at the cap | every integer (d, n) on a cap up to 100,000 rows is inside, and d + 1 is outside. A value one `np.nextafter` above each cap is inside, which tests the slack | remove the slack |
| 10 | the failing fits of section 0 | law C with 45 columns of 3 covariates, and the wide outcome model of finding 7, are descriptive on the columns axis alone | the scope of main |
| 11 | **the cells fit what they claim** | every size or power cell cited for a columns cap fits that many columns on every fold, read from the fitted models | the default-library cell, which must fail this test |
| 12 | the declared outcomes | the table of section 2a, question 4 read from planted gate results: each line of it, a control that fails on one curve only (each curve in turn), and a failed control beside a failed ordinary gate | send a failed control to the rows of main |
| 13 | what must not move | statistic, p-value and limits are bitwise equal to main on one fit of each kind | |

`test_crowded_fits_registry.py` (`:173`, `test_the_survival_calibration_page_states_the_boundary`, `test_a_capped_row_says_which_models_it_leaves_out`), `test_survival_calibration_continuous_registry.py`, `test_longitudinal_calibration_registry.py`, `test_sensitivity_limit_coverage_registry.py`, `test_design_width.py` and `test_check_summaries.py` hold sentences or caps that change. Test 1 to 4 are fast; fits use small n.

## 5. Study: `calibration-columns`

A new registered study in `tests/studies/calibration_columns.py` and `tests/canonical/calibration_columns`. Laws, folds, bins, reading and thresholds are those of `survival-calibration-continuous` and `longitudinal-calibration`; only the columns change. Extra covariates are independent standard normal, in no hazard.

| cell | law | n | covariates | library | d fitted | role | draws |
| --- | --- | ---: | ---: | --- | ---: | --- | ---: |
| S1, S2, S3 | C, Cc, Ch | 2,000 | 8 | interaction alone | 16 | size, both curves | 3,000 each |
| S4 | C | 2,000 | 3, and 13 bounded functions of them | main | 16 | size, both curves | 3,000 |
| S5 | C | 8,000 | 16 | interaction alone | 32 | size, both curves | 3,000 |
| D1, D2, D3 | C, Cc, Ch | 2,000 | 8 | default | 8 or 16 | size, both curves | 3,000 each |
| P1, P2 | NPH, NPHc, switch by the rule below | 2,000 | 8 | interaction alone | 16 | power, survival | 1,000 each |
| P3, P4 | CW, CWc, switch by the rule below | 2,000 | 8 | interaction alone | 16 | power, censoring | 1,000 each |
| R1 to R4 | NPH, NPHc, CW, CWc at the registered switches (.8, 1.2, 1.1, 1.2) | 2,000 | 8 | default | 8 or 16 | reading, no gate | 1,000 each |
| R5 to R8 | the same four laws at the final switches | 2,000 | 8 | default | 8 or 16 | reading, no gate | 1,000 each |
| K1 | C | 2,000 | 3, and 42 bounded functions | main | 45 | control: must over-reject, both curves | 1,000 |
| T1 | CT | 2,000 | 3 | interaction alone | 14 | size, survival and censoring; visit is a reading | 3,000 |
| T2 | CTn-d | 4,000 | 3 | interaction alone | 14 | power, survival | 1,000 |
| T3 | CTn-c | 8,000 | 3 | interaction alone | 14 | power, censoring | 1,000 |
| T4 | CT | 2,000 | 3 | default | 7 or 14 | size, survival and censoring | 3,000 |
| K2 | CT | 2,000 | 41 | main | 45 | control: must over-reject, survival and censoring; visit is a reading | 1,000 |

The columns cap of `censored_pit` rests on S1 to S5 with P1 and P2 (survival) or P3 and P4 (censoring), and that of continuous-time `path_pit` on T1 with T2 (survival) or T3 (censoring), because only those cells fit the width. Every named cell must pass.
`check_scope_containment` alone does not enforce this: it would take the same cap from one passing cell, or from a default-library cell. Test 8 does. D1 to D3 and T4 are gated and cited beside them, since the default library is what users run. The study publishes, per cell, the share of folds that chose each member.
S4 records p = 16, but containment takes the smaller of the size and the power cells, so P1 to P4 hold the covariate cap at 8^2/2,000 and p/n at 8/2,000.

**Gates**, unchanged from the two studies: size, 95% Wilson upper limit at most .075; power, 95% Wilson lower limit at least .75. K1: Wilson lower limit above .075 on both curves. It targets the failure that a cap does nothing because the study cannot see over-rejection. K2 is the same control for the continuous-time path test, with the same gate.

**The switch of the wrong laws.** At the registered switches the wide models detect less (finding 6), so a power cell there would fail, and that says something true about the test. Power is therefore measured at a stated larger error, and the loss is published.

- The registered study chose its sizes in two steps: a large-sample noncentrality search (`survival_calibration_continuous_switch.py`), and a step-up of .1 for NPH and NPHc after pilots read .77 and .81.
- The rule here, fixed before any pilot of it runs: start at the registered switch; run 400 fits of the cell on seeds of their own; if they reject less than .85, raise the switch by .1 and run 400 new ones; stop at the first size that reads .85 or more, or after 10 steps. The declaration states the size reached and every pilot rate.
- Each step recomputes the law's t80 (`laws.t80`), the target time of the fit, because a larger switch moves it (CWc: .8755 at 1.2, .817 at 1.6). The declared cell uses the time of its final switch. R1 to R4 keep the registered times.
- Pilots seen before the rule was written, none of them used: the four starting sizes with products (finding 6), CWc at 1.6 with the default library, and, from the plan review, CW at 1.3 (.86) and CWc at 1.5 (.85) with products. All kept the registered time.
- If no size passes, that curve has no wide power cell and section 2a, question 4 applies.
- R1 to R4 keep the registered switches. Their rates go in the row's sentence whatever they are, so a reader learns how much less the default library detects of the same error.

- R5 to R8 show the fit that users run at the errors where power is gated. The row's sentence says that the power of at least .75 was measured with products alone. A lower power of the default library means fewer warnings and never a false assurance, because a fit that does not reject prints no verdict.

T2 and T3 keep the registered laws CTn-d and CTn-c, where finding 12 shows no loss.

**What the fits run.** The reading takes the curves before targeting, so the study runs the nuisance phase alone, as `longitudinal-calibration` does for its CT cells (`ct_fit`). The equality of the two routes is a test (as `ct_standin_matches`): 20 keys per estimator, statistic and p-value bitwise equal. It already holds on the pilots (finding 11).

**Pass probability** (`size_pass_probability`, `power_pass_probability` of the registered module). Twenty size readings, six power readings and four controls are gated.

| gate | rate assumed | from | probability |
| --- | ---: | --- | ---: |
| each size reading, 3,000 fits | .05 | above every pilot of 600 fits or more at 16 columns (highest .040). Two of 200 fits read .045 and .050 (.015) | .9999 |
| the same | .055 | a worse case | .993 |
| each power reading, 1,000 fits | .85 | the step-up rule accepts no pilot below it | above .9999 |
| the same | .80 | a worse case | .967 |
| each K1 reading, 1,000 fits | .15; .13 | finding 1; a worse case | above .9999; .9999 |
| each K2 reading, 1,000 fits | .33; .20 | finding 12; a worse case | above .9999 |

Joint, at the assumed rates: .998. With two size readings at .055 and one power reading at .80: .95. Both are above .90. A switch whose true power is .80 passes one pilot of 400 with probability below .01. A design test computes the joint figure again from the declared numbers.

**Cost** in core-hours, from the pilots' times: S1 to S3 3, S4 1, S5 11, D1 to D3 10, P1 to P4 1, R1 to R4 5, R5 to R8 5, K1 1, T1 5, T2 3, T3 8, T4 9, K2 3, the step-up pilots at most 5. In all about 70; budget 90. Cloud shards, no Google Cloud spending.

**Comparator.** None. No maintained package computes a censored calibration test; `equivalence.csv` stays empty and valid, as in the two studies.

**Declared reading of a red cell.** A failed cell is a result, and section 2a, question 4 says what follows for each kind: a failed size, power or default-library cell gives the caps of the committed cells, and so does a failed control, which also stops the row until the difference from its pilot is explained. A failed default-library cell counts even when the wide cells pass, because the wide cap would license the fit that failed. The wider covariate cap of `censored_pit` falls with its columns cap.
The page prints every failed cell. No ceiling moves and no cell reruns.

**Registered studies on the changed path.** `survival-calibration-continuous`, `longitudinal-calibration`, `ovb-limit-coverage` and `ovb-limit-default-level` **stand**: no number that they record moves. Each gains a configuration axis that is recomputed from its declared learners (test 7). Nothing reruns.

## 6. Plots and assessment

No estimator, engine, target or option is added, so `KINDS` and the plot result matrix do not change. The affected operation is `diagnostics.nuisance_models()` and its calibration plot: supported as today, with `passed=None` and a cause where a fit is past its cap. `omitted_variable_bounds` and its plots: unchanged numbers, a descriptive label past the
cap. Every other refutation, validation and sensitivity operation is unchanged, because it reads neither axis of these seven rows.

## 7. Docs

- The page of the study states that sizes above 8,000 rows rest on the scaling, with the 48 fits at 20,000 rows as its support.
- `docs/technical-reference/validation-methods.md`, "Covariates and columns against the rows" (:2245): the count for the five kinds, the caps, and why the panel's is tighter. Its line "Two kinds of row ... count no columns" (:2276) goes.
- `continuous-time-survival.md` (:749 to :752, which also states the caps in words), `continuous-time-longitudinal.md` (~:322) and `longitudinal-tmle.md`, "Calibration of the fitted hazards": which columns count, and that a rejection past the cap is no verdict.
- `method-evidence/survival-calibration-continuous.md` (:141, :228), `longitudinal-calibration.md` (:226) and `ovb-limit-coverage.md` (:168): replace "not counted". The last one also names the density route that the dose row needs.
- A new page `method-evidence/calibration-columns.md`, its row in `method-evidence/validation-grid.md`, its entries in `evidence.md` and the technical index, and the study registry.
- `user-guide/methods-learners.md` (:559): `cleverly_design_columns` for a hazard class.
- `docs/roadmap.md` has no X344 entry. `tests.docs_impact` lists the rest.

## 8. Order of work

1. The counts and their tests (section 3, items 1 to 4).
2. The axis on the panel and dose rows, whose caps need no study.
3. The study module, the step-up pilots, the design test with the joint pass probability, then the declaration.
4. Implementation review and the independent review of the finished change, then the study in a run-only thread.
5. The caps of the four Cox rows, the sentences and the pages, from the committed cells.

Until step 5 the Cox rows keep today's caps on main: one pull request holds all steps, so no release has a half of them. Nothing waits for another row.

## 9. Open questions

1. **Should `censored_pit` get wider covariate caps in this row?** Yes. The cells that support d = 16 with products hold 8 covariates, so the wider cap costs no fit. Without it, a cap on columns that the default library reaches at 8 covariates would never bind.
2. **Should the panel get a study for a wider cap?** No. The pilot at 16 columns rejects .058, too near the ceiling to declare a cell on.
3. **Should the atoms of a dose count?** No (finding 8). More atoms move the limits to the safe side, and a cap on them would withdraw fits that cover.
