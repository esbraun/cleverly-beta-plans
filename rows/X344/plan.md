# X344 plan: count the columns of hazard and dose models, and cap them on the global calibration tests and the dose bound

Rev 1, 2026-12-28

Code is cited at cleverly-tmle `0c2e4d0b`. `interp` is `src/cleverly/validation/_interpretation.py`, `width` is `src/cleverly/_design_width.py`. "Licensed" means that the registry tells
the user a study measured the reading. p is the number of covariates of a row's scope and d the most columns that one model builds beside the treatment's own.

**In short.** The global calibration tests of the survival and longitudinal fits print `passed=False` for a correct model when that model has many columns for its rows. The bound of a dose shift has the same gap, and it is mild inside today's scope: its limits lose about .007 of coverage when the
outcome model alone is wide. Both answer to a cap on p and count no columns, because the count of [X328](../../archive/closed/2026-12-25-X328.md) is defined for a point treatment with arms. This row defines the count for hazard, censoring, visit, panel and dose
models, records it when the fit runs, and gives these rows X328's second cap, d^2/n. A cap at the current cells would take the verdict from the default hazard library, so one new study, `calibration-columns`, measures the tests with that library.
No test statistic, p-value, estimate or limit changes. What changes is which readings are licensed.

## 0. What was checked, and sources

No paper is cited. The row uses expansions that X328's plan (section 2, commit `26292329^`) and the study pages already hold. Every number is in [columns.csv](evidence/columns.csv) (the tests), [dose.csv](evidence/dose.csv) (the bound) and [pit-basis.csv](evidence/pit-basis.csv) (45 columns), written by the scripts beside them, or in the committed `gates.csv` of the two studies.
A rejection rate is that of a **correct** model at level .05 unless the line says "wrong law"; Monte Carlo errors are in brackets; stat/df is the mean Wald statistic over its degrees of freedom. A registered size cell passes at a 95% Wilson upper limit of at most .075.

| # | finding | numbers |
| --- | --- | --- |
| 1 | **The rejection rate grows with d^2/n.** Law C, 2,000 rows, `ContinuousSurvivalTMLE`. The cells of `survival-calibration-continuous` have 3 columns | survival, censoring: 3 columns .016, .015 (3,000 fits); 6 (default library, 3 covariates) .022, .013 (600); 20 .032, .022 (600); 30 .058, .078 (.010; 600); 45 .150, .184 (.019; 387). stat/df: .74, .91, 1.07, 1.38 at 6, 20, 30, 45 columns (survival) |
| 2 | **The columns count, not the covariates.** 20 columns that are 20 covariates, 17 bounded functions of 3 covariates, or the products of 10 covariates and the treatment | survival .030, .032, .045 (.007 to .009); censoring .033, .022, .033; stat/df .83 to .91 in all six |
| 3 | **16 columns at 2,000 rows hold the size**, also on the laws with heavy censoring (Ch) and a competing cause (Cc). 20 columns come close to .05 | Ch, 16 main terms: .026, .020 (1,200 fits); Ch, 8 covariates with products: .035, .012 (600); Ch, 20 main terms: .052 (.009), .017 (600); Cc, 20 main terms: .032, .040 (600) |
| 4 | **The same d^2/n at 8,000 rows** (32 columns) gives a similar result | 32 main terms: survival .038 (.015), censoring .031 (.014), stat/df .86 and .83 (160 fits), against .82 to .89 at 16 columns and 2,000 rows |
| 5 | **The panel test is far more sensitive.** `LTMLE`, six nodes, 2,000 rows. The cells of `longitudinal-calibration` have 7 columns | survival, censoring: 7 columns .018, .015 (3,000); 16 columns .030, **.058** (.010; 600); 45 columns **.973**, **.997** (300) |
| 6 | **Power at 16 columns, on the wrong laws.** With main terms it equals that of the 3-column cells. With the default library, or products, one law of four loses half | main terms: NPH .955, CW .91, CWc .92 (200 each). Default library: NPHc .933, CWc **.55** (.045) (120 each); the 3-column cells read .934, .879, .943 (NPHc), .881 (CWc). With the switch of CWc raised from 1.2 to 1.6 the default library reads .95 (.022; 100) |
| 7 | **The dose bound** (cell O5's law, 2,000 rows; 95% limits at the stronger strength; drift in standard errors; "inward" loses coverage). Equal widths drift outward. A wide outcome model alone drifts inward, and its limits cover too little | cell: .06 outward. Pairwise products of 10 covariates in both models: 1.9 outward, coverage 1.0 (300). The same in the outcome model alone: .19 to .24 **inward**, coverage .900 to .935 (.013; 400). Inside every scope of main, so **licensed today**: 20,000 rows, 6 covariates, every product of three inputs in the outcome model (104 columns by the count of section 3), a density with none of the extra covariates: .062 to .082 inward (.005 to .009; 120), 7 errors or more at each end. That costs a 95% limit about .007 of coverage |
| 8 | **Many density bins** drift outward, so those limits cover more. All these fits are licensed on main | contrast, 4, 13 and 25 atoms with 2 covariates: .08, .22, .41 outward; coverage .944 to .992 (1,500, 800, 600) |
| 9 | **The nuisance phase alone gives the reading of the full fit** | statistic and p-value equal to the last digit at 3 and at 20 columns; about 1.2 s against 3.5 s |
| 10 | **Continuous-time longitudinal fits** hold the size with 14 to 16 columns and keep their power with the default library | size at 2,000 rows, survival and censoring: 16 main terms .007, .013 (300); default library, 14 columns, .020, .000 (100). Power, default library: .98 (survival, 4,000 rows, 60), 1.00 (censoring, 8,000 rows, 32) |

The scope file says that the drift of the dose bound "rests on theory and was not run". It has now been run, and finding 7 replaces that sentence.

## 1. Scope

**Ships**

1. A column count for five kinds of model (section 3): the hazard and censoring libraries of `ContinuousSurvivalTMLE`; those and the visit library of `ContinuousLongitudinalTMLE`; the node hazards and node censoring models of `LTMLE`; the outcome and density models of a dose.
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

**Refused**, each with the existing texts of the plain-word mismatches (`interp:5140`): "a model with more columns for this number of rows than studied" and "a model whose columns for this number of rows cleverly cannot count". No new refusal text is needed.

**Out of scope**

- A test corrected for the estimation of the curves. Its null distribution with d growing is a new limit theorem, so it is a method of its own.
- `path_step` and `censored_pit_local`. More nuisance error makes them reject less, and a rejection is their only verdict (X328, finding 9).
- The bins of a dose density. Their own columns are not counted, because they move the limits outward (finding 8).
- A dose bound through a classifier ratio. No row covers it (`ratio_routes`, `interp:3060`).

**How it fits with X328.** X328 (merged, cleverly-tmle PR 1326) put p^2/n on these seven rows and d^2/n on the arm rows only, and named this row for the rest. X344 completes it: the same axis, the same slack (`exceeds_studied`), the same rule that a cap is the largest value of the row's own cells, the same treatment of
unknown learners, and the same recording at fit time. It changes no arm row and no cap that X328 set elsewhere. X328 raised no cap because it ran no study; the raised p^2/n of `censored_pit` comes from the new cells.

**How it fits with X336.** X336 (merged, PR 1333) changed the *score* calibration of effect estimates with few sampling units (`_score_cells.py`, `effect_curves.py`, `inference/_projection_leverage.py`). X344 is about the *calibration tests of nuisance curves*. The two share a word and no code:
X336 touched none of `_interpretation.py`, `_design_width.py` and `survival/`. Neither changes what the other reads, and no result of X336 reruns.

## 2. Theory

**The test.** With U = F_hat(T | W) for held-out units, the global test is a Wald test that the censoring-weighted masses of merged bins of U equal those of a uniform. Its null treats F_hat as known.

**What the estimate of F adds.** Let e = F_hat - F for a correct model with d columns, fitted on the other folds. A bin's mass moves by a term linear in e and one of order e^2.

- The linear part has mean zero over the training samples to first order. The held-out rows that it moves also serve as training rows for the other folds, and the two effects offset, as they do when a goodness-of-fit test uses fitted parameters. That is why the committed cells reject .009 to .016 and not .05.
- The second-order part has mean of order E[e^2] = O(d/n) and one sign across units. Over the standard error n^(-1/2) it is a shift of order d/sqrt(n), so the noncentrality of the Wald statistic is of order d^2/n.

At a fixed cap on d^2/n the noncentrality is bounded at every n. At a fixed cap on d/n, or on p, it is not. Finding 1 shows the shape: stat/df grows with d^2/n, and at equal d it does not matter whether the columns are covariates, functions of three covariates or products with the treatment (finding 2).

**The panel.** An `LTMLE` survival curve is a product over nodes, each node fits its own d coefficients on its own shrinking risk set, and the second-order errors add. The constant in front of d^2/n is therefore larger and depends on the number of nodes. The row allows six nodes only (`interp:2790`), so the constant is that of its cells.

**The dose bound.** The row covers in-sample fits. In sample, a wide outcome model makes the residual variance sigma^2 too small by O(d_Q/n), which pulls both ends inward. A wide density model makes nu^2 too large by O(d_g/n), which pushes them outward. Which one wins depends on the two widths. The cells had both, and
with equal widths the outward part wins on this law (finding 7). The dangerous fit has a wide outcome model beside a narrow density. The cap takes the larger of the two counts, so it bounds both.

**Linear remainder.** The form does not arise: no reduced regression is fitted on an estimated index, and no interval changes status.

**Learners.** The column count is a condition of the theory, as in X326 and X328. No verdict reads a learner's name or its penalty. A library that mixes learners counts its widest, and one that cannot be read is past every cap.

## 2a. Early challenge

**1. Can it work at all?** Three things could have ended it.

- *No cap both holds the size and spares the default fit.* It does: with 16 columns at 2,000 rows the two tests reject at most .035 (finding 3), against a ceiling of .075 and a nominal level of .05. The default library with 3 covariates has 6.
- *A version that knows the truth is no better.* The true curves reject .048 to .064 (committed cells O1 to O3), which is the best any repair can do. The capped test rejects less than that, so a corrected test would gain nothing in size inside the cap.
- *The d^2/n law fails at other sizes, so that a cap measured at 2,000 rows does not carry.* It carries to 8,000 rows with 32 columns (finding 4).

**2. Which routes reach the code?** The count is read once per fit and compared once, in `CalibrationScope.mismatches`.

| route | state |
| --- | --- |
| folds | covered: ten-fold only, as today. In-sample readings are withheld before the registry |
| repeats, clusters, weights, competing panels, other node counts | refused already: no affected row covers them |
| `SurvivalCTMLE`, iterated means, a joint network, an end-of-study outcome | refused already by method and procedure; the count reads infinite where it is asked |
| default libraries of the Cox estimators | covered: counted, and run by the new study |
| default library of `LTMLE` or of a dose (Super Learner with trees and a lasso) | counts no column, as in X328; the covariate cap answers |
| a user's Cox subclass, a stratified Nelson-Aalen on a covariate, any other class | refused as uncounted unless it declares `cleverly_design_columns`. Tests: section 4 |
| stored copies | the count is stored with the fit. A learner changed after the fit does not change it (test 5) |
| refits, bootstrap | untouched: they license no calibration reading |
| contrasts | the dose row covers a mean and a contrast; both read one count |
| empty cells, unconverged Cox fits | untouched: the fit refuses or warns before a reading. The pilots had 0 errors |
| the clock that was not wide | covered: each clock reads its own library only, so a wide visit model does not withdraw the survival reading |

**3. Which input would break the rule?** Tried: columns that are covariates, bounded functions, or products (findings 2, 3); heavy censoring and a competing cause (finding 3); 8,000 rows (finding 4); the panel (finding 5); a wide outcome model beside a narrow density (finding 7); many bins (finding 8).

- The panel broke the idea of one cap for all tests. With 16 columns at 2,000 rows its censoring test already rejects .058, and with 45 it rejects .997. It keeps the cap of its own cells.
- The products of the treatment and the covariates cost power on one wrong law (finding 6). The size holds there. The study measures it, and the row says it.

**4. What ends the row?**

- A size cell of the study fails. Its row then falls back to the cap that its remaining cells support: 3^2/2,000 for `censored_pit`, 7^2/4,000 and 7^2/8,000 for continuous-time `path_pit`. The default library loses its verdict there, which is a correct outcome and not a reason to move the ceiling.
- The control at 45 columns does *not* over-reject. Then columns are not the cause, and the row stops with no change.
- The count cannot be read at fit time for one of the five kinds without fitting. Then that kind is infinite, and the row ships for the others.

## 3. Code

1. **`width`: the Cox count.** `hazard_columns(library, covariates) -> float`, the widest member. `CoxHazard` by exact type: 0, q or 2q for `terms` "treatment", "main" and "interaction", with q the columns of the design beside the treatment (`survival/cox.py`). The penalty is ignored. `StratifiedNelsonAalen` by exact
   type: 0 when `by` names the treatment alone, else infinite. Any other class: its `cleverly_design_columns(columns)` declaration, less the treatment's column, else infinite. An exception reads infinite, as in `arm_model_columns` (`width:516`).
2. **`width`: the panel count.** `node_columns(learner, data)`: the largest `_countable(learner, columns, treatment, indicators=True)` (`width:546`) over the nodes, on `data.history_design(t, include_current=True)`. The survival clock reads the learner that fits the node hazards, and the censoring clock the learner that fits the
   censoring nodes, with the fallback that the fit itself uses. A joint network reads infinite.
3. **`width`: the dose count.** `arm_model_columns` becomes `model_columns`, with a branch for a continuous dose.
   - Outcome model: the covariates and the dose block (`CausalData.treatment_block`). When every recorded dose is a declared atom, the block of k atoms counts as k arms, because the dose is a linear combination of their indicators. This gives 9 for the cell (2 covariates, 4 atoms, all pairwise products).
   - Density model: the hazard table of `learners/density.py` (`_long_expansion`), with the bin block in the place of the treatment block and `indicators=True`. The bins' own columns are left out and their products with the covariates count. The cell gives 9 again.
   - A classifier ratio reads infinite. A vector treatment stays `None`: no affected row covers it.
4. **Recording.** `ContinuousSurvivalRecord` (`survival/engine.py:260`) gains `hazard_columns` and `censoring_columns`; `ContinuousLongitudinalRecord` (`survival/longitudinal.py:235`) those and `visit_columns`; `LongitudinalConfig` (`longitudinal/estimator.py:2064`) `hazard_columns` and `censoring_columns`, set on a fit with
   `survival_model="hazard"`. Each is filled where the record is built (`engine.py:2352`, `survival/longitudinal.py:2377`, `estimator.py:8626`). The default is `"unread"`, and a reader that meets it counts the live estimator, as `fit_configuration` does (`interp:524`). `TMLE` records through the renamed function (`estimators/tmle.py:5225`).
5. **`interp`.** `censored_pit_configuration` (`:969`) and `path_calibration_configuration` (`:1062`) set `fitted_columns` from the clock's own count. `_censored_pit_rows`, `_path_calibration_rows` and `_SG_COLUMNS["O5"]` take the caps of section 1, each written as d^2 / n of its cells beside the comment that names them.
   `path_step` and `censored_pit_local` keep `None`. `_crowding_of_a_test` says what is capped, with the 45-column figures as the reason, and `_crowding` loses its `counted=False` form, which no row uses any more.
6. **Study cells.** The four Cox rows cite the new cells beside the committed ones (`StudyCells`). `check_scope_containment` (`:5256`) then reads the largest passing value of each kind of cell and takes the smaller of the two.
7. **Docstrings** of `FitConfiguration.fitted_columns` (`:233`) and `CalibrationScope.columns_squared_per_row_max` name the five kinds. The methods page gets the declaration for a hazard class.

[X346](../X346/row.md) will make a result own its learners. The recorded count does not depend on it, and neither row waits for the other.

## 4. Tests

| # | rule | witness | mutation control that must fail |
| --- | --- | --- | --- |
| 1 | the Cox count | the count equals the number of coefficients of the fitted member less the treatment's, for each `terms` value, 1 to 5 covariates, both Cox estimators, and the default library | count q for "interaction"; leave the interaction member out of the library |
| 2 | the panel count | the count equals the largest coefficient count over the fitted node models, less the treatment, on law LD and with degree-2 features | read the first node only |
| 3 | the dose count | the count equals the rank of the fitted design less that of the treatment or bin block with the intercept, for the cell, for 13 atoms, and for a dose with no atoms | drop the bin products; count the atoms as the raw block |
| 4 | unknown classes | a Cox subclass, a stratified Nelson-Aalen on a covariate, a `ColumnTransformer` and a user class read infinite and are descriptive; the same user class with a declaration is counted | `None` in place of infinite |
| 5 | the record | a fit whose library is changed afterwards, and one that is saved and loaded, keep their count | read the live estimator |
| 6 | each clock reads its own library | a fit with a wide visit library keeps its survival verdict and loses the visit reading's coverage only | one maximum for all clocks |
| 7 | each cap | every configuration that main licenses among the committed cells stays licensed; a fit inside every other axis and past the cap is descriptive and names the columns. One per row | drop the axis from each row in turn |
| 8 | the cap equals the cells | recomputed from the recorded configurations | raise each cap by 1% |
| 9 | at the cap | every integer (d, n) on a cap up to 100,000 rows is inside, and d + 1 is outside | remove the slack |
| 10 | the failing fits of section 0 | law C with 45 columns of 3 covariates, and the wide outcome model of finding 7, are descriptive on the columns axis alone | the scope of main |
| 11 | what must not move | statistic, p-value and limits are bitwise equal to main on one fit of each kind | |

`test_crowded_fits_registry.py:173`, `test_survival_calibration_continuous_registry.py`, `test_longitudinal_calibration_registry.py`, `test_sensitivity_limit_coverage_registry.py`, `test_design_width.py` and `test_check_summaries.py` hold sentences or caps that change. Test 1 to 4 are fast; fits use small n.

## 5. Study: `calibration-columns`

A new registered study in `tests/studies/calibration_columns.py` and `tests/canonical/calibration_columns`. Laws, folds, bins, reading and thresholds are those of `survival-calibration-continuous` and `longitudinal-calibration`; only the columns change. Extra covariates are independent standard normal, in no hazard.

| cell | law | n | covariates | library | d | role | draws |
| --- | --- | ---: | ---: | --- | ---: | --- | ---: |
| S1, S2, S3 | C, Cc, Ch | 2,000 | 8 | default | 16 | size, both curves | 3,000 each |
| S4 | C | 2,000 | 3, and 13 bounded functions of them | main | 16 | size, both curves | 3,000 |
| S5 | C | 8,000 | 16 | interaction | 32 | size, both curves | 3,000 |
| P1, P2 | NPH, NPHc | 2,000 | 8 | default | 16 | power, survival | 1,000 each |
| P3, P4 | CW, CWc | 2,000 | 8 | default | 16 | power, censoring | 1,000 each |
| R1 | CWc at the switch of `survival-calibration-continuous` | 2,000 | 8 | default | 16 | reading, no gate | 1,000 |
| K1 | C | 2,000 | 3, and 42 bounded functions | main | 45 | control: must over-reject, both curves | 1,000 |
| T1 | CT | 2,000 | 3 | default | 14 | size, survival and censoring; visit is a reading | 3,000 |
| T2 | CTn-d | 4,000 | 3 | default | 14 | power, survival | 1,000 |
| T3 | CTn-c | 8,000 | 3 | default | 14 | power, censoring | 1,000 |

S4 passes the covariate cap as a passed design of 16 inputs, so its recorded p is 16; it supports the columns axis and is not used for the covariate cap. The registry reads that cap from S1 to S3, where p = 8.

**Gates**, unchanged from the two studies: size, 95% Wilson upper limit at most .075; power, 95% Wilson lower limit at least .75. Control K1: Wilson lower limit above .075 on both curves. It targets the failure that a cap does nothing because the study cannot see over-rejection.

**The switch of the wrong laws.** `survival-calibration-continuous` declared, for each wrong law, the first switch size whose median noncentrality reaches 20 at 2,000 rows (`survival_calibration_continuous_switch.py`). The same search, with the same target, pairs and step, runs with the default library and 8 covariates before the declaration,
on seeds of its own. Its result is declared with the study. This is the published rule applied to the fit under test, and not a law tuned to pass: R1 keeps the old switch, and its rate is printed in the row's sentence whatever it is.

**What the fits run.** The reading takes the curves before targeting, so the study runs the nuisance phase alone, as `longitudinal-calibration` does for its CT cells (`ct_fit`). The equality of the two routes is a test (as `ct_standin_matches`): 20 keys per estimator, statistic and p-value bitwise equal. It already holds on the pilots (finding 9).

**Pass probability** (`size_pass_probability`, `power_pass_probability` of the registered module). Twelve size readings, six power readings and two controls are gated.

| gate | rate assumed | from | probability |
| --- | ---: | --- | ---: |
| each size reading, 3,000 fits | .05 | above every pilot at 16 columns or fewer (highest .035) | .9999 |
| the same | .055 | a worse case | .993 |
| each power reading, 1,000 fits | .85 | the switch search aims at the noncentrality whose committed cells read .879 to .943 | above .9999 |
| the same | .80 | a worse case | .967 |
| each K1 reading, 1,000 fits | .15; .13 | finding 1; a worse case | above .9999; .9999 |

Joint, at the assumed rates: .999. With two size readings at .055 and one power reading at .80: .95. Both are above .90. A design test computes the joint figure again from the declared numbers, and after the switch search a pilot of 200 fits per power cell must read at least .85 before the declaration.

**Cost** in core-hours, from the pilots' times: S1 to S3 10, S4 1, S5 11, P1 to P4 and R1 6, K1 1, T1 9, T2 7, T3 13, the switch search about 2. In all about 60; budget 90. Cloud shards, no Google Cloud spending.

**Comparator.** None. No maintained package computes a censored calibration test; `equivalence.csv` stays empty and valid, as in the two studies.

**Declared reading of a red cell.** A size cell that fails is confirmed on 3,000 fresh draws once. A confirmed failure is a result: the cap falls back as section 2a, question 4 says, and the page prints the failed cell. No ceiling moves. A red power cell leaves the row without its wider cap. A red K1 stops the row.

**Registered studies on the changed path.** `survival-calibration-continuous`, `longitudinal-calibration`, `ovb-limit-coverage` and `ovb-limit-default-level` **stand**: no number that they record moves. Each gains a configuration axis that is recomputed from its declared learners (test 7). Nothing reruns.

## 6. Plots and assessment

No estimator, engine, target or option is added, so `KINDS` and the plot result matrix do not change. The affected operation is `diagnostics.nuisance_models()` and its calibration plot: supported as today, with `passed=None` and a cause where a fit is past its cap. `omitted_variable_bounds` and its plots: unchanged numbers, a descriptive label past the
cap. Every other refutation, validation and sensitivity operation is unchanged, because it reads neither axis of these seven rows.

## 7. Docs

- `docs/technical-reference/validation-methods.md`, "Covariates and columns against the rows" (:2245): the count for the five kinds, the caps, and why the panel's is tighter.
- `continuous-time-survival.md` (~:750), `continuous-time-longitudinal.md` (~:322) and the panel page of the same test: which columns count, and that a rejection past the cap is no verdict.
- `method-evidence/survival-calibration-continuous.md` (:141, :228), `longitudinal-calibration.md` (:226) and `ovb-limit-coverage.md` (:168): replace "not counted".
- A new page `method-evidence/calibration-columns.md`, its entries in `evidence.md` and the technical index, and the study registry.
- `user-guide/methods-learners.md` (:559): `cleverly_design_columns` for a hazard class.
- `docs/roadmap.md` has no X344 entry. `tests.docs_impact` lists the rest.

## 8. Order of work

1. The counts and their tests (section 3, items 1 to 4).
2. The axis on the panel and dose rows, whose caps need no study.
3. The study module, the switch search, the design test with the joint pass probability, then the declaration.
4. Implementation review and the independent review of the finished change, then the study in a run-only thread.
5. The caps of the four Cox rows, the sentences and the pages, from the committed cells.

Until step 5 the Cox rows keep today's caps on main: one pull request holds all steps, so no release has a half of them. Nothing waits for another row.

## 9. Open questions

1. **Should `censored_pit` get wider covariate caps in this row?** Yes. The cells that support d = 16 must hold 8 covariates to run the default library, so the wider cap costs no fit. Without it, a cap on columns that the default library reaches at 8 covariates would never bind.
2. **Should the panel get a study for a wider cap?** No. The pilot at 16 columns rejects .058, too near the ceiling to declare a cell on.
3. **Should the bins of a dose count?** No (finding 8). Counting them would withdraw the row from every dose with the default bins up to about a million rows, for an error on the safe side.
