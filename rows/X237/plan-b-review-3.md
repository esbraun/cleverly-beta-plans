# X237 Part B plan review 3

**Verdict: amend then implement.** The rule, `E` and the study stand. Five points need a change of text or code table before code. None asks for a new derivation.

Read: [plan-b.md](plan-b.md) rev 3 at plans main `25fb48cd`; code at cleverly-tmle `40bdbdc3`.
**Counts:** 0 blockers, 5 majors, 7 minors, 0 nits.
Scripts and output: [pilot/longitudinal/review3](pilot/longitudinal/review3), run with `OMP_NUM_THREADS=1 .venv/bin/python`: `checks.py`; `persistent.py 2500 2 2,17` (stopped at its time limit after the first cell) and
`persistent.py 1500 1 17`; `who.py 20 point-treatment-survival isotonic-binding point-treatment-survival-policies` and `who.py 3 hazard-time-varying hazard-time-varying-multinode`.

## Findings of review 2

| finding | resolved? | note |
| --- | --- | --- |
| 1 weighted `E` | Yes | The new formula is right (checks below). The law is a gated cell, but no reading tests its size (finding 5) |
| 2 common, well-predicted outcome | Partly | The exception is stated, but as a ceiling that does not hold (4) |
| 3 continuous outcome | Yes for `q_bounds` | Node bounds (6) and the g-formula's covariate models (3) are open |
| 4 missing rows | Yes | The count is now first. One row of the table names the wrong regression (1) |
| 5 pair rule | Partly | It no longer fails open. Its "governs" condition now excludes regressions that the table needs (1) |
| 6 `Support.width` | Yes | `compare=False` works, because `_combine` picks the width itself. One constructor is missing (8) |
| 7 second reading | Partly | Twins, error, z and probabilities are right. The cluster twin cannot tell anything (5) |
| 8, 9, 11, 12, 13, 14 | Yes | 11: the named carriers are short-lived (8). 13: cell 34 does not close the gap (7) |
| 10 logistic test | Partly | Right without weights, wrong for the second law (9) |

The remediation table is otherwise true. "Adopted" for findings 5 and 7 is true of the text, with the gaps above.

## Findings

### 1. Major. The "governs" condition rules out every pair for a continuation, and the `G14`, `G18` row names the wrong regression

Section 4 allows a pair only from "the last [regression] its horizon reads". A continuation is never that: node `k` fits it for the later visits, and the last regression is a hazard. The same holds for an earlier node with a wider `pseudo_learner`.
Yet the table lists `G63.held.in_sample` and `G63.multinode.in_sample` for their continuations. `who.txt`, with the plan's Kish `E` over 3 draws of each primary: `d/(4E)` passes .02 in .17 and .12 of the continuation fits, with `E` down to 26 for 4 to 6 columns.
A fit has several of them and a late horizon reads them all. So late estimates of two calibrated rows lose their label often, and no pair can answer, although their cells passed with those regressions inside.

The table also says that for `G14.*` and `G18.*` "the first visit reads 2 on 17". It does not. Over 20 draws:

| regression of `point-treatment-survival` | `E`, median | share past .02 |
| --- | --- | --- |
| arm 1, cause death, visit 1 of horizon 1 | 28 | .15 |
| the same, visit 2 of horizon 2 | 27.5 | .25 |
| the same, visit 3 of horizon 3 | 24.5 | .50 |
| the same, visit 4 of horizon 4 | 17.5 | **.95** |

It is the **last** visit of the competing panel, and only for one cause. `survival_t5` and `policy_t5` stay inside in every draw (the largest median there is .014). So `G14.competing` can have a pair, from `competing_t4` at horizon 4, and its visits 2 and 3 move in a part of the draws.
Review 2 made the same misreading (its finding 5), and the diluted first visit was the reason for the condition.

**Remediation.** Correct the row: `G14.competing` only, by cause and visit. Restate the condition: the pair names its role (outcome node, hazard, continuation), its visit and its horizon. It comes from a passing cell that reads that regression, and answers only the same role, at the same visit or later, for estimates at the cell's horizon or later.
For the last node this is the plan's rule. State in the row's limits that a pair for a continuation rests on the calibration of the late estimate. Then read `G63` again.

### 2. Major. The key of `NodeWidths` holds neither cause nor horizon, so a rare cause takes the label of a common one

The entry is `(plan or None, visit, role, DesignWidth)` and the reader is `of(plans, horizon)`. The iterated-mean recursion runs once for **each** plan, cause and horizon (`longitudinal/estimator.py:4536` to `:4538` and `:4993` to `:4995`, and `_fit_key(label, cause, horizon, …)`).

- *Cause.* In the panel above, death reads .029 at visit 4 and relapse .012, with no draw past. Without the cause in the key the governing width of the plan is that of death, and the relapse estimate reads experimental with a sentence about another regression. That breaks "per estimate", scope item 2.
- *Horizon.* Visit 1 is fitted again for each horizon, on another target and with another learner (`sequential.py:4120`). A three-horizon fit has three values of `E` at visit 1.

**Remediation.** Key each entry by plan, cause, horizon, visit and role, with `None` for a fit that several share (a hazard has no plan and no horizon). Make the reader `of(plans, causes, horizon)`: one cause for an iterated-mean estimate, all causes for a hazard one, whose incidence reads each cause's hazard. The sentence names the cause.
Test a competing panel with one rare and one common cause under both survival models, and a mutation that drops the cause.

### 3. Major. The g-formula's covariate and treatment models have no event rule and no carrier

Section 2 counts events for "a binary outcome, a survival or competing outcome, a hazard, a continuation, and an earlier node's prediction". `ParametricGFormula` also fits, by logistic regression:

- each binary or categorical time-varying covariate (`gformula.py:1514` to `:1547`, `:1084` to `:1113`);
- the natural treatment, for an odds tilt or a modified policy (`:1586` to `:1626`).

Its curve is `w(Φ̂ - ψ̂) + Σ_k D_k' M_k⁻¹ S_k,i` over **every** model (`gformula.py:20` to `:33`). So it reads the training residuals of these too, and `v = p(1 - p)` governs them as it does the outcome. A rare binary covariate is judged on rows only.
The natural-treatment model is not in the table of units either, and "Mechanisms are not counted" would read as leaving it out.

The code table cannot supply the sums: the g-formula calls none of the four fit functions named there. It fits through `_fit_response` (`gformula.py:999`) and keeps `FittedModel`.

**Remediation.** Define the target by its type: any 0/1 or categorical target of a model whose score enters the curve. For a categorical target take the smallest class, against the columns of one class. Add the covariate and the natural-treatment models (when `stack=True`) to the table of units, and `_fit_response` and `FittedModel` to the code table.
Give cell 23 a rare binary covariate at the event limit, or add such a cell, and test that a rare covariate moves the label.

### 4. Major. "Up to about one point" is not a ceiling

The claim is "a loss of about half a point … and up to about one point where the covariates nearly determine the outcome". The bound `v ≤ 1/4` runs the wrong way for a ceiling: `K` can be far below `4E` when most events have risk near one and a few rows hold most of `Σ v²`.

- *The plan's own source.* `review2/kish.txt` at an index SD of 6 gives `(1 - F) d/K` of .040 to .058 at the edge. That is a loss of up to 1.5 points.
- *The numbers quoted are not `d/K`.* ".029 to .036" is `(1 - F) d/K` at SD 4. `d/K` itself is .039 there, and .044 at intercept -3.5.
- *A persistent state,* common in longitudinal data: 10% of the rows have the state and keep it (risk .97), 2% are uncertain, the rest enter it at .004. No weights. At `d/(4E)` = .02 and `d/m` = .009, `d/K` is **.09**, and the linearized SE/SD is **.919** (`persistent.txt`).
  With 20% persistent and 1% uncertain `d/K` is .18 (`checks.txt`).
- *Library fits of that law,* two visits, about 1,975 rows on the plan: contrast SE/SD .953, coverage .935 at 17 columns (1,493 draws), against .983 and .944 at 2 columns (2,484). The ratio is .970 with error about .022. So the fits do not confirm the linearized size and do not exclude it. They also do not exclude no loss.
- *The sentence leaves out the plan's second exception.* The weighted stratum (.044) has risk .6, which nearly determines nothing.

The rule may stand: no count of the outcome alone can see `K`. The claim cannot.

**Remediation.** Say that the loss is about half a point when the residual variance is spread over many rows, that the count does not bound it otherwise, and give the measured sizes as examples and not as a maximum. Name the three designs: covariates that nearly determine the outcome, a state that persists, and heavy weights on high risk.
Quote `d/K` or `(1 - F) d/K` under its own name. Add the persistent law as a **reported** cell with a twin, so that the page gives its measured loss. Put the exception in the decision card's text, because it is part of what .02 on events does not promise.

### 5. Major. Two of the claims have no reading that can fail

- **Cell 20 (clusters)** is defined as "enough for 2 columns", and its twin has 1 or 2. By the plan's formula the two differ by one column on 100 clusters, so the true ratio is .99. The reading flags it half of the time only at .964, which is 3.6 times the loss that the formula gives. Twice the predicted loss is flagged with probability .0006 (`checks.txt`).
  The cluster family would pass this reading whatever is true within that range, and the pilot at this design reads .968, .927 against no narrow control.
- **Cell 33 (weights that follow the risk)** has the largest loss that section 2 predicts for a gated cell, .044. It has no twin. The family gate takes any SE/SD whose interval lies in .93 to 1.07 (`in_sample_design_width_properties.py:14`), so it passes at about .942 or above and does not test the .044. The weights of cell 18 do not follow the risk.

**Remediation.** For the cluster family use a design with at least 8 columns at the limit (400 following clusters, small ones to hold the cost), and a twin at 1. Add a twin for cell 33 with the reading at the size claimed, as for cell 32. Recompute z for ten families and the budget (about 60,000 more fits).

### 6. Minor. A declared node bound rescales the target that `E` reads

At a bounded node the learner fits `(target - lower)/span` (`sequential.py:4122`, `NodeBound.scale`), and the plan reads `E` from the target the fit saw. A bound of (0, .1) makes `E` ten times as large. `d/K` does follow the scaled target, so the scaled sum bounds the leverage, but it is not a count of events, and "one column per 12.5 events" is then false in the text.
**Fix:** state which one is used. The unscaled target is the safe choice: it is the smaller for a bound that starts at zero, and the label then does not move with the declaration. Add it to the `q_bounds` test.

### 7. Minor. Cell 34 cannot be built as described, and tests little

Section 2 says that the last node is the worst, because `m_t` falls and `d_t` grows. `E_t` falls as well. So an earlier node governs only with a wider `pseudo_learner`, and the cell does not say so. For a rare outcome the first of two visits holds at most .19 of the variance at an index SD of 2.5, all of it in the later covariate, and .01 at an SD of 1 (`checks.txt`).
A loss there is diluted by that share. **Fix:** name the two learners, and say that the cell shows safety and not the size of the loss at that node.

### 8. Minor. The path from the fit to the label step is incomplete

- `_NodeRegression` is dropped once `NodeInputs` is built (`sequential.py:4457` to `:4495`), and the fit keeps `SequentialStep` and `RegimenFit`. `sdr.py:132` and `ipsi.py:340` have a `_Node` of their own. **Fix:** name the retained record for each engine, or pass one collector through the fit.
- `longitudinal/estimator.py:3375` builds a `Support` for a restricted mean without a calibration from the combined record. It is not in the list of constructors and loses `width`. **Fix:** add it.
- `_read_width` unpacks triples into a dictionary keyed by the unit (`_design_width.py:665`), so a row with two pairs in one unit keeps the last one. With a horizon a row can have several (`G11.nodes4`). **Fix:** iterate over the pairs, and update `test_design_width_studies.py:213` and `test_in_sample_design_width_design.py:246`.

### 9. Minor. The weighted half of the logistic test cannot pass

The test compares with `Σ v h / Σ v`. With weights the share is `Σ w v h / Σ w v`, which is `d/Kish(w v)`. On the stratum law of `event_units.py` the first gives .028, the second .045, and the exact loss is .044, so the tolerance of .01 fails (`checks.txt`).
**Fix:** use the weighted form, which is the same at equal weights.

### 10. Minor. The sizing text contradicts section 2

"Expected SE/SD at the limit is .98 or more by the formula" is false for cells 32 and 33, for which section 2 gives about .97 and .956. **Fix:** put each cell's expected value in the declaration, and use those in the joint pass probability.

### 11. Minor. "Rows only" and "longitudinal only" leave the reading unadjusted

Under "rows only" cells 25 and 26 go, and with them two of the nine readings. **Fix:** say that the twins go too and that z follows the number that remains.

### 12. Minor. The stop rule does not say what it counts

"A registered row whose every estimate would lose its label" can mean a user's fit at any size or the row's measured targets. An interval kind can also lose all its cells while the row keeps others: `boot_risk4_survival` has 2 columns on about 6 events, so 99.5% of its draws may not hold the floor, and the row's percentile levels move.
`isotonic-binding` reads `E` of 2 to 3 for 2 columns at visit 2, past in every draw, and gets no pair. **Fix:** count the row's measured targets at the `n` of their cells, for each kind, and list a kind that loses all of them for Eric.

## Checks with no finding

- **`d/K` with `K = Kish(w v)`.** Derived again for a balanced contrast: the residuals and the spread share the terms in `Σ w³v²`, which cancel, and what remains is SE²/SD² = 1 - 2 `d Σ w²v² / (Σ wv)²`. So review 2's third-moment share is the loss of the residual variance and not of SE/SD, and the author's change is right.
- **The bound.** `v² ≤ v/4` gives `K ≥ 4 (Σ wv)² / Σ w²v` for any weights. The step from `v` to the outcome is the only approximation, and finding 4 is about that step.
- **The comparison of the formulas** matches `event_units.txt`. The Kish form also overstates for light weights on high risk (.016 against .006), less than the other (.025). `weight_units.txt` supports the count of rows.
- **Family and engines.** `data.family` and `is_survival` decide the rule for `LTMLE`, `SDR`, `IPSI`, `SequentialGComputation`, both hazard targetings and `SurvivalCTMLE`, which calls `fit_hazards` (`collaborative.py:2277`). The g-formula is the exception (3).
- **Four sums** are enough for a node, a hazard, a pooled hazard and a continuation, whose soft weights enter as `w`.
- **Isotonic curves.** The projection moves the level only, so the interval reads its own horizon's residuals.
- **The ratio reading.** Error .005, z = 3.26 for nine families at 99%, and .77, .96 and .10 at .96, .955 and .97 are right.
- **Budget.** 9 cells and 9 twins at 40,000, 25 cells at 20,000 and 11 controls at 8,000 make 1,308,000 fits. Cell 8, not timed before, takes .46 CPU-seconds a fit and cell 4 .50, inside the stated range.
- **Pilots that ended since.** `gcomp.txt`: .977 and .978 at 10 columns against .990 and .996 at 2 (4,000 draws), so the .916 and .933 of `routes.txt` were noise. Add these to section 0.
- **Other tests** have a control or mutation that can fail.
- **Linear remainder.** Not applicable.

## Remediation, rev 4 (2026-12-23)

| finding | verdict | section |
| --- | --- | --- |
| 1 | adopted | Section 4: the `G14.competing` row, and pairs named by role, visit and horizon |
| 2 | adopted | Section 3: the key holds plan, cause, horizon, visit and role; tests in section 5 |
| 3 | adopted | Section 2: "When a target counts events" and the table of units; section 3: `_fit_response`; a test and cell 36 |
| 4 | adopted | Section 2, "What the count does not bound": three designs with measured sizes and no maximum; cell 35 is reported with a twin |
| 5 | adopted | Section 6: cell 20 has 8 columns on 400 clusters, cell 33 has a twin and a reading, z for ten families |
| 6 | adopted | Section 2: `E` is read before the node bound's scaling |
| 7 | adopted | Section 6, cell 34 |
| 8 | adopted | Section 3: one collector, the missing constructor, several pairs for one unit |
| 9 to 12 | adopted | Sections 4, 5, 6 |
