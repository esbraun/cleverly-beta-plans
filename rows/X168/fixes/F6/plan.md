# X168-F6 fix plan, rev 1: the memory guard counts pooled stacks

Finding: [X168-F6](../../../../external-review/library-audit-2026-12-06/findings/X168-F6.md)
(major). Pinned cleverly-tmle `main` 7fec4e78 (rebase on current main before coding). Owner: X168's
fix thread; module owner of `longitudinal/_memory_guard.py` is X163 (no active fix there).

## Problem

`hazard_pooling="pooled"` makes the fit hold R+1 stacked designs of n x T_pool rows and
`width + 1` columns (one per plan plus the observed one, `pooled_hazards.py:260-261` for censoring,
`hazard.py:1702-1704` for the cause hazards), built by `stacked_design` with a per-node `blocks`
list then `np.vstack`, and `cross_fit_predictions` gathers each fold's training rows from the
observed stack. The guard's `FitCounts` has no pooling count and `fit_counts` never reads
`hazard_pooling`, so a pooled call gets the node-wise prediction. Measured peak above baseline
over prediction: 2.62 (hazard one step, 8 intervals, inside the calibrated range), 3.02 and 4.75
(20 intervals).

## Design

Keep every existing constant. Add one additive term, a function of new counts, so the prediction of
every node-wise call stays byte-identical (no recalibration of other families, no doc table changes
beyond a new row):

    pooled = c_stack * 8 n * S + c_gather * 8 n * G

- `S` = the largest pooled phase's stacked cells per unit: for each pooled phase
  (censoring; each cause's hazard on `survival_model="hazard"`) `(stacks) x T_pool x (width + 2)`,
  where `stacks` is the number of designs that phase builds (plans + 1 for censoring; treatment
  levels + 1 for hazards) and `T_pool` the nodes it pools. Phases run one after another and free
  their stacks (to verify by `tracemalloc` snapshots; if the censoring stacks outlive the hazard
  fit, `S` is the sum).
- `G` = the observed stack's training gather, `T_pool x (width + 2) x (F - 1) / F` (0 in sample).
- The term enters `draw` (so `repeats`, workers and the margin act on it as on the rest).
- `FitCounts` gains `pooled_cells: float` and `pooled_gather: float`; `fit_counts` reads
  `estimator.hazard_pooling` and the plan, level, node and width counts it already resolves. Routes
  that pool: `LTMLE` iterated mean (censoring), `LTMLE` hazard (censoring and cause hazards),
  `SDR` (censoring), and any guarded route that builds them. `IPSI` and the other `_SequentialEstimator` subclasses: the implementation step lists which accept the keyword (`estimator.py:6081`) and covers each that pools.
- `outside_range`: a pooled fit is in range only inside the pooled calibration box (below);
  outside it, the refusal and preview say so as they do for other fields.

## Calibration

Same instrument as X106 J2d (`tracemalloc` peak of one draw, the `rev9/cases.py` harness at
plans `b0e199f`), copied into `tests/diagnostics/x168_f6_pooled_memory/` with its records:

- fitted cells: families `ltmle` and `hazard_one_node` (pooled), and `sdr` (pooled censoring);
  n 2,000, 20,000, 100,000; T 4, 8, 20; p 4, 20, 100; plans 2 and 3; causes 1 and 2 (hazard);
  folds 1 and 10; GLM and logistic learners as in J2d. About 60 cells, each under 5 minutes; the
  100k x 20-node cells run in this thread's cloud machine, one at a time with nothing else running.
- held-out check cells: `hazard_backward` with pooling (T 4, two treatment nodes with a later
  covariate), and the two 100k R0 cells of the finding (20 intervals, p 100).
- fit: each constant is the smallest value that makes the margined prediction cover every fitted
  cell's traced peak, under J2d's 3.5 over-prediction ceiling (linear program, as `fit.py`). Report
  the ratio prediction over peak on fitted and check cells; pass when every check cell is covered
  and none is over 3.5.
- `generate.py` reads the new constants file, so `test_longitudinal_memory_guard.py`'s literal
  check covers them.

## Tests

- Unit (`tests/unit/test_longitudinal_memory_guard.py`): a pooled call's prediction exceeds the
  node-wise one by the term; a node-wise call's prediction is unchanged (pinned to the bytes at
  7fec4e78 for three fixtures); `planned_fits` and the preview report the pooled prediction.
- Witness (deliberate mutation): a fast fixture at 2,000 units, 8 nodes, pooled hazard, measures
  the traced peak and asserts prediction >= peak / margin. Dropping the term (setting
  `pooled_cells` to 0) fails it; the same fixture node-wise passes with or without the term
  (nonzero witness that the term is what covers the stacks).
- Rerun the harness cells of the finding: the 8-interval pooled hazard call must be refused at a
  budget of its measured peak minus 10%, and admitted at the new prediction.

## Docs

`docs/technical-reference/longitudinal-tmle.md` "Memory": the pooled term, its counts, its range,
its evidence. The user guide needs no change (it already says the check counts the fit's arrays).
Run `python -m tests.docs_impact`, `python -m tests.prose`, `nox -s docs`.

## Out of scope

Shrinking the stacks (index stacking, blocked fits) is X137's (X168-F5). When X137 lands, its PR
recalibrates this term on the same cells.

## Studies

None move: the guard changes no estimate (`longitudinal-tmle.md` "Memory": "changes no value").
