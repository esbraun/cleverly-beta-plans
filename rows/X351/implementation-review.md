# X351 implementation review

**Verdict: merge after fixes.** Range `56342e9b77fa..52d55c52100a`, against plan rev 5.

Counts: blocker 0, major 2, minor 6, nit 2. No wrong estimate, standard error or verdict was found in the library code. Both majors are in the tests.

## Verified, no finding

- *Unchanged paths (9a).* Base and head compared bit for bit (estimate, error, interval, label, `epsilon`, score, `n_iter`, failure, rule ratio, warnings): ATE and ATT, pooled, fold and stratified,
  `DRTMLE` arm means and `DRTMLE` projections on the difference scale, each under the default, `one_step`, `step_bound=` with and without the search, `scaled_var` and `iterate="best"` where the
  combination is not refused; default-solver projections on four scales, pooled, fold and stratified. No difference. The default hazard walk with `msm=`, one and two causes, weights, clusters, two codings: 18 of 18 settings equal byte for byte.
  Reading the bounded and ruled loops: the order of evaluation and the loop condition are the old ones when `free_basis` is false. `score_assessment` and targeting curves were read, not rerun: `_pooled_targeting` builds its own submodel and the flag is not set.
- *Flag (9b).* Every `Submodel(` and `replace(` call was read. Also run at three codings: strata with a log ratio (pooled and in sample, five options), a continuous dose with strata (three options), and the truncation curve
  (pooled and fold). All equal. Strata with fold targeting stays refused. `DRTMLE` clears the flag; it refuses a projection with missing outcomes, so the flag there has no reachable fit.
- *Coding (9c).* 2,304 array settings (8 laws, `n` 30, 120, 400, 4 codings, clusters, uneven weights, a 1% feature, predictions at 1e-6, near-collinear terms; 4 solvers, 6 option sets): no verdict differed and one fit moved by more than 1e-6 (finding 5).
- *Solved is met (9e).* In those fits `converged` equalled `rule_ratio <= 1`, every converged fit had each column within its threshold, and each default-tested fit had each relative score within `tol`.
  Over 7 laws, `n` 30 to 400 and 30 seeds, no fit that the default test solves was missed by a declared rule.
- *Reports (7).* `score_check`, `score_equations()` and `summary()` render on pooled, fold and stratified projections under both rules. Fold rows report the largest ratio against 1. `rule_bound_se` and `coverage_floor` are `nan`, as they should be for a projection.
- *Docs impact.* The command passes, and the reasons of the four page waivers are true.
- The two new test modules pass (122 tests).

## Findings

### 1. Major: an edited test compares two different ratios and now fails at random

`tests/unit/test_stopping_rule_longitudinal.py:445`, `TestWorkingModel::test_each_stacked_node_counts_a_subject_once`, `n_folds=3`.

`hand_stacked_node` (`:425`) still returns the largest ratio over the raw columns, and the node reports the joint ratio. They agree within the `abs=1e-9` only when Newton happens to end with both near 0. `working_model` sets no `random_state`, so the folds change from run to run.
Run 60 times for each rule: head failed 6 of 60 (`scaled_var`) and 5 of 60 (`sample_size`); base failed 0 of 120. Example: reported 0.0021735, hand 0.0009763. With two parametrized cases, about one CI run in six goes red.
It also means that no test checks the joint ratio at an `LTMLE(msm=)` node: the cases that pass do so because both numbers are 0.

*Fix:* compute the joint ratio in `hand_stacked_node` (with the subjects summed over their cells), set `random_state`, and add one node that stops with a ratio well above 0. The same helper pattern was searched for in the
other rule tests (`test_stopping_rule_engines.py:407, 620, 774`, `test_stopping_rule_longitudinal.py:128, 546`, `test_step_bound.py:1449`, `test_best_iterate.py:287`): those lines read arm means, single columns or submodels without the flag. This is the only instance.

### 2. Major: the hazard rule's weights, causes and solved branch have no test

`src/cleverly/longitudinal/hazard.py:4407` (`_TermRule`). `test_projection_basis_longitudinal.py` uses one cause and unit weights only. Each mutation below left these four modules green (167 tests): that one, `test_hazard_targeting_rules.py`, `test_hazard_msm.py` and `test_stopping_rule_longitudinal.py`, apart from the random failure of finding 1:

| mutation | what it breaks |
| --- | --- |
| `combine(terms * weights)` to `combine(terms)` | `scaled_var` under weights |
| the unit-weight branch taken always | the declared split between reported curve and score part |
| `G` built with unit weights | `sample_size` and the metric under weights |
| cause 0's contributions used for every cause | the stack of causes in `scaled_var` |
| the solved-is-met branch removed | a direction without spread |
| `min(tol, 1e-10)` to `tol` | a loose `tol` ends the walk |
| the floor on `thresholds` removed | thresholds that agree with `converged` |

The code itself is right as far as it was run: two causes, weights and clusters gave one ratio, step count and fit at four codings, except as in finding 3.

*Fix:* run `check_covariate` and a hand `scaled_var` ratio on a frame with two causes and uneven weights, one of them clustered; add a loose-`tol` fit and a solved fit on the hazard walk.

### 3. Minor: with a cause that has few events, the ruled hazard walk moves by more than the stated 1e-6

`docs/technical-reference/longitudinal-tmle.md`, "ridge of the metric" row ("a walk that stops short of the root stops at the same hazards") and the PR body's first paragraph.

Smallest input found: 300 rows, two causes, the second with 1 event (22 of the first), logit link, `sample_size`, the default `step_size=0.001`, `W` against `50 + 10 W`. A coefficient of the second cause moves by 2.4e-3 standard errors, and its error by 0.1%. Other draws with 1 to 4 events of the second cause gave 1e-6 to 5e-4.
Reordering the rows at one coding moves the fit as much (5e-3), and the whitened covariance has a condition number of 3e12, so this is rounding on a nearly singular `C`, not a term that reads the coding. It is harmless in size, but it is past the 1e-6 of plan section 2a.4.
With one cause, 17 draws with 22 or more events agreed to 1e-14.

*Fix:* state the limit in that table row, and qualify the PR body ("up to rounding").

### 4. Minor: the stated limit for a row of tiny weight is too favourable

`docs/technical-reference/point-treatment-tmle.md`, "a direction that rests on one row": "this began at a weight between 1e-6 and 1e-7". `progress.md` itself records 37 of 40 solved at 1e-6.
With the test module's own `law("lone", seed, 500)`, 40 seeds, walk solved at the plain coding, at `50 + 10 V`, and at `MIXED`: 40, 40, **36** at weight 1e-5 and 40, 40, **4** at 1e-6. The bounded walk gives the same picture. So the verdict there reads the coding. The other rows' predictions agree to 5e-14, and the fit warns.

*Fix:* say that it began at 1e-5 of the mean, for a coding that also shifts the lone feature, and that the verdict can then differ by coding.

### 5. Minor: a one-step walk that stops early can amplify rounding

`src/cleverly/fluctuation/one_step.py`, `_solve_one_step_free`. Fixed-length steps can zigzag, so a walk that ends early (loose `tol` or a declared rule) carries rounding forward. Of 2,400 such fits at the default step, 35 moved by more than 1e-6 standard errors between codings.
The largest among converged fits was 8e-4 (120 rows, 2 with the feature, `tol=1e-3`, seed 0). Reordering the rows at one coding does the same. No verdict differed. At the default `tol` nothing moved.

*Fix:* one sentence in "Columns the user codes": equal up to rounding, which an early stop can enlarge to about 1e-3 standard errors on small samples.

### 6. Minor: parts of the point change that no new test holds

Each mutation left `test_projection_basis.py` green:

- `estimators/tmle.py:11119`, the pooled `converged` of a fold-targeted free-basis walk put back to the raw relative score. This is a recorded deviation from the plan, so it needs a witness: a fold fit where one fold misses its test and the pooled relative score passes.
- `_basis.py`, `rule`: the floor on `thresholds` removed. The solved branch with a one-row feature is the witness, with `abs(score) * span <= thresholds` asserted.
- `submodel.py`, `walk_form`: `scored = weights`, without the mask. A `target_weights` fit with missing outcomes is the witness.
- `submodel.py`, `stratify`, lazy branch: `free_basis` dropped. A dose model with `strata=` is the witness; it passes today when run by hand.
- `iterative.py`, `_reach` returning the raw coefficient, and the raw norm in the ranking of the ruled Newton loop. A search of 200 small fits found no input where the second changes a fit, so a direct check of the ranked value is enough.

### 7. Minor: a declared rule makes the hazard walk with `msm=` about twice as slow

`hazard.py`, `_TermRule.judge` solves the working-model projection of every cause at every step under unit weights. 3,000 rows, two causes, two nodes, about 515 steps: 7.9 s on base and 17.3 s on head. The plan counted extra steps, not time per step.

*Fix:* start each projection from the last `beta`, or state the cost in the PR body.

### 8. Minor: the PR body claims more than the evidence

"The estimate, standard error, interval and verdict are the same at every coding" has no condition. Findings 3 to 5 give the exceptions. The body also calls the mutation controls ones that "break each part", which findings 2 and 6 contradict.

### 9. Nit: `step_bound` in the settings table

`docs/user-guide/settings.md:112` says the bound is "measured as `step_size` is", and the `step_size` row speaks of a point treatment only. The nodes of `LTMLE(msm=)` also measure `step_bound` in the design's scale. The docstring of `Targeting.step_bound` has the same gap.

### 10. Nit: names

`_solve_fluctuation_ruled` handles `basis is None or state is None` where the second cannot differ from the first. One guard is enough.

# Repeat of the implementation review

**Verdict: merge after fixes**, at `09eeead53f68`. It read what came after `52d55c52100a`: the repair of the independent review (`6fde924b`) and the fixes of both reviews (`09eeead5`). 0 blockers, 1 major, 2 minors, 3 nits. No wrong estimate, error or verdict.

| # | severity | finding | answer at `d8f23eef187a` |
| --- | --- | --- | --- |
| 1 | major | the repair's whitened Newton solve recorded `epsilon_std_error` and `hessian_condition` of the rotated coefficients, beside an `epsilon` in the user's columns. No estimate, interval or verdict reads them | the record is filled at the reported fit from the user's columns, as the bounded solver does; test and mutation, with a singular design |
| 2 | minor | with `target_weights=True` the solve used weights that still read the unit of a column: at a unit of 1e-6, 40 of 90 array fits under `iterate="best"` read unsolved | the solve uses the metric's own weights; test and mutation |
| 3 | minor | the docs said the default Newton solver does not read the coding beyond rounding | the row and the PR body now state its limit in very small units |
| 4 | nit | two sentences on the inner tolerance | corrected |
| 5 | nit | a redundant guard in `iterative.py` | kept: the type checker needs it |
| 6 | nit | ticks in the PR body | set when the checks end |

Findings 1 to 9 of the first review are closed. The solved test of the hazard walk matched an independent computation to 1e-14, and its screen cannot skip a solved state.
