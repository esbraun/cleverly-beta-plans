# X343 implementation review

**Verdict: merge after fixes.** Read at `184f042a` against merge base `f51e492a`, plan rev 10. The rule itself is built as section 2.2 states it. One crash must go first. The crash fix is one argument; the other fixes are one mask, route tests and text. None of them changes the theory or a study law.

Counts: 1 blocker, 6 majors, 4 minors, 0 nits.

## Verified, no finding

- **Rule against section 2.2.** Sides, the .9 and .8, the top group, ties, the size condition, the rule of three, the netting and its cap, the cuts, and netting by cause match in `_silent_outcomes.py`. The formulas of `inference.md` match the code.
- **Units.** Costs at scales 1, 1,000 and .001 with matching `q_bounds` gave the same shares to 8 decimals on `LTMLE`, `SDR`, `IPSI`, blip, point `msm`, projection, and a weighted and clustered projection.
- **Silent parts.** On saturated models with one silent cell, the parts equal the loadings of the silent rows (relative error below 1e-13; one log-ratio case 7e-12 on a loading of 12,000). Checked on `LTMLE`, `SDR`, survival, one-cause hazard, blip, point `msm`, and projections on both scales, with weights. So the code is right where M1 finds no test.
- **Variance form.** Rows, weights, clusters and replicates equal the reported variance; refits and the jackknife read the linearized form (read, and covered by the shipped tests).
- **Study control.** `before()` equals the library at `f51e492a` on all 26 cells of the rule: 2,149 readings of estimate, standard error, limits and p-value, relative tolerance 1e-9, and the same intervals shown. No varying fit of a decision cell was withheld in these draws.
- **Study code.** Truths, classification, counting of attempts, order of the decision samples and the gates: read, no error found. Design module, `test_projection_deciding_outputs.py` and `test_working_model_constant_cells.py`: 137 passed.
- **Reader text.** Summary of a withheld `msm`, and the note of a labelled contrast, are true and name no row count as the reason for a silent share. Saved results and the truncation replay are tested. No new exemption.
- **Project rules.** Ruff check and format pass on the tree; mypy passes on the four changed modules checked. No compatibility code. The nuisance standard is met: nothing reads a learner. The 132 tests of the rule pass.
- **Not run here:** the static tier, `nox -s docs`, Python 3.11 and 3.12, the forest and curve plots.

## Blocker

### B1. A fit stops with `IndexError` when an arm has fewer rows than the projection has terms

`src/cleverly/inference/_silent_outcomes.py:143` (`one_value_directions`), reached from `received_block`, line 346.

`np.linalg.svd` of the triangular factor returns a `(p, p)` `right` and only `min(m, p)` singular values. The mask `right[full]` then has the wrong length. Before this row the only caller passed all rows of a node. `received_block` passes the rows of one arm.

Input: `TMLE(effect_modification=EffectModification(Linear(names), Modifiers(names), "difference"))`, 200 rows, yes/no outcome, in sample. Each of these raises `IndexError: boolean index did not match`:

| treated rows | modifiers | main |
| --- | --- | --- |
| 4 | 6 | returns the fit, `sparse_arm_plugin` |
| 8 | 10 | the same |
| 12 | 15 | the same |
| 20 | 25 | the same |
| 3 | 3 | returns the fit, `constant_arm_cell_plugin` |

The whole fit is lost, not one interval.

**Fix.** `full_matrices=False` in that call. Tried in a copy: all five fits return and the 132 tests pass. Add a test with an arm of fewer rows than terms.

**Pattern.** The other calls of `svd` that keep the right vectors slice them by rank and are safe (`_projection_leverage.py:1409, 2044`). `received_block` serves the projections of every point estimator. `silent_cell_parts` (longitudinal and hazard) can meet it when fewer cells show an outcome than the model has terms. `one_value_rows` (structural nested means) had the same line before. The score route cannot: it has two terms, and one row never reaches the call. One fix covers all of them.

## Major

### M1. No route test sees the silent parts, the log-ratio scale or the outcome's units

`tests/unit/test_silent_outcome_routes.py`. On every law of that file a leading set decides, so the second half of the rule can be wrong on a route unseen. Mutations that both rule test files pass:

| mutation | place |
| --- | --- |
| silent parts dropped, or their sign turned | `longitudinal/msm.py:1392-1394` |
| parts read only at the horizon, not at the node of an earlier event | `longitudinal/msm.py:1383` |
| survey weight left out of the scale | `longitudinal/msm.py:1389` |
| block residual left in scaled units | `longitudinal/msm.py:1374` |
| arms of a projection pooled | `influence.py:7050` |
| factor of a log-ratio projection given the wrong sign, or set to 1 | `influence.py:7041` |
| sign turned, or factor dropped, in `received_block` | `_silent_outcomes.py:349` |
| outcome left in scaled units, point `msm` and projection | `influence.py:6767, 7047` |
| score: silent parts dropped; risk columns kept | `effect_curves.py:2926, 2908` |
| hazard: sign of the silent parts | `longitudinal/hazard.py:4390` |

Killed: hazard parts dropped or read at the wrong nodes, blip map dropped, the shared record of two causes, the row variance on clustered data, double counting, the 5% condition, the one-value tolerance. Plan section 4 asks for these witnesses ("an average with a silent thin cell", "scale the outcome", "the design pools the arms", "the risk columns").

**Fix.** Three tests. (1) A saturated model with one silent cell on each route, both contrast scales and the score: `parts` equals `loadings` on the silent rows. Use weights, and for survival a silent cell and rows with an event at node 1. (2) A cost at scales 1 and 1,000 with `q_bounds`: the same shares. (3) An average with a silent thin cell on `LTMLE` and a projection, whose share changes when the parts are dropped.

### M2. A regimen of projection weight 0 changes the decision of a hazard fit

`src/cleverly/longitudinal/hazard.py:4358-4362, 4381`. `clever`, and so the entries and `max H`, is taken over all cells. Cells with $h = 0$ carry no loading. The iterated route masks them (`longitudinal/msm.py:1364`), and plan 2.2 takes entries "with a nonzero covariate".

Input: two event nodes, `survival_model="hazard"`, regimens never and always, known weights. Adding the regimens (1,0) and (0,1) with weight 0 leaves the estimate unchanged. Node 2 then has 475 entries in place of 225. In 1 of 40 draws the share went from .122 to .093, so a withheld interval is shown.

**Fix.** Skip a cell where `self.model.weights[:, c]` is 0 when `clever` is formed. Test: the decision and the entries do not change with an added regimen of weight 0. No other route has this pattern.

### M3. "Known misses" lists a case that the rule finds

`docs/technical-reference/inference.md`, "Known misses", second bullet. It says that the interval is shown for a group read only through a product. The row's own test `test_a_group_read_through_a_product_alone_is_found` asserts the opposite, `progress.md` records 60 of 60 withheld, and 20 of 20 seeds here were withheld.

The third bullet (a direction read by a cell without events and a cell of events alone) has no test, although plan 2a (3) asks for a pin of each miss.

**Fix.** Drop the second bullet, or state the condition under which it is missed and pin it. Pin the third.

### M4. The coverage that is left is stated too well

`docs/technical-reference/inference.md`, last paragraph of the new section: groups of 24 or more "covered 0.93 to 1.00 on most of the laws, and 0.90 with 80 rows over four nodes". Plan 2.5 and `probes/results.md` also have .85 to .92 (24 high doses and a cost), .57 (4 of 7 shown intervals, a hazard fit of eight nodes with 24 rows) and .91 (200 of 1,000 rows at a risk of .5%). A reader takes .90 as the worst case. `docs/roadmap.md` F44 gives the .85 to .92, so the two pages disagree.

**Fix.** List the exceptions of plan 2.5.

### M5. The waiver for `longitudinal-estimators.md` is false

`pr-body.md`. The reason is that the page "says nothing on the intervals of working-model coefficients". `docs/user-guide/longitudinal-estimators.md:490-492` says when a coefficient of `BlipProjection` has no interval: "none when fewer than 3 people or clusters decide it". The rule adds a second case for that estimator.

**Fix.** Add the case to that sentence and drop the waiver.

### M6. The waiver for `point-treatment-tmle.md` is false, and its formula is now wrong

`docs/technical-reference/point-treatment-tmle.md:3859-3862` gives the kept vectors of a working model as $3p + \lceil p(q+1)/2\rceil$, or $3p + p(q+1)$ with clusters. `coefficient_vectors` (`estimators/_memory.py`) now adds $2p + 2\lceil p/q\rceil$. The waiver says that the check "keeps its form".

**Fix.** Add the term and what it holds; drop the waiver.

## Minor

- **m1. A cost row names the wrong estimate.** `inference.md`, "What it costs", last row: "an average effect in a model with ten rare modifiers", 4% to 6%, .72 to 1.00. In `probes/results.md` section 2 the regimen coefficient lost 4% (.722); the 6% and 1.000 are those of a modifier's coefficient. Fix: "the coefficients of the regimen and of a modifier".
- **m2. Tests of plan section 6 are missing.** No test draws a forest plot or an effect curve of a silent fit, reads an omitted-variable bound on one, or reads the changed branch of `_summary/_estimates.py:212-217`. The summary text was read here and is right. Fix: one short test each.
- **m3. Pointwise intervals of a curve take about three times as long.** `silent_variances` sorts every entry for each point. `effect_curve().predict(..., interval=True)` at 1,000 distinct points of a 20,000-row fit took 11.1 s against 3.8 s on main, on a busy machine. Fix: skip a point whose bound cannot reach the cut, or state the cost.
- **m4. The confounded law of plan section 4 has no unit test** ("one draw at 4,000 rows: shown for both coefficients"). Only the study's loss cell holds it, and that has not run. Fix: one draw of `loss_confounded` in the design module.

## Remediation, at `440a2eeb`

| finding | done |
| --- | --- |
| B1 | `full_matrices=False`; a test on arms of 4, 8 and 20 rows with 6, 10 and 25 modifiers |
| M1 | the part of a silent cell in a saturated model equals its whole loading on nine routes, with weights and with events at node 1. A log-ratio score without variation stops before the rule; the scale is the weight over the chance of the path; the share of a cost does not change with its unit. Fifteen of the sixteen mutations tried now fail. The sixteenth, the factor of a log-ratio projection with the other sign, changes no number: the inverse weight is formed from the same factor, so the sign cancels |
| M2 | cells of projection weight 0 are left out; a test with two such regimens |
| M3 | the bullet on a product is gone; the joint direction has a test |
| M4 | the exceptions of plan 2.5 are listed |
| M5, M6 | both pages changed, both waivers dropped |
| m1 | row renamed |
| m2 | a test of the forest plot of a withheld estimate and of the sentences of a labelled one. No bound was added for the omitted-variable read, which refuses a withheld estimate by its status |
| m3 | a point whose largest loadings vary on both sides is skipped before the sort |
| m4 | one confounded draw in the design module |
