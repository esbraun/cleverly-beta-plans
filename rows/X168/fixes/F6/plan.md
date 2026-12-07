# X168-F6 fix plan, rev 2: the memory guard counts pooled stacks

Finding: [X168-F6](../../../../external-review/library-audit-2026-12-06/findings/X168-F6.md)
(major). Pinned cleverly-tmle `main` 7fec4e78 (rebase on current main before coding). Owner: X168's
fix thread; module owner of `longitudinal/_memory_guard.py` is X163 (no active fix there). X137
(X168-F5) will shrink the stacks to about one training stack and build on this branch: the stack
count lives in one helper so its PR changes the count and refits the constants. Plan review 1
(Opus, medium) findings are folded in below.

## Problem

`hazard_pooling="pooled"` builds stacked designs of n x T_pool rows and `width + 1` columns
(`stacked_design`, `pooled_hazards.py:180`, adds the grid time) for every plan or level plus the
observed one, and the guard's `FitCounts` has no pooling count (`fit_counts` never reads
`hazard_pooling`), so a pooled call gets the node-wise prediction. Measured peak above baseline
over prediction: 2.62 (hazard one step, 8 intervals, inside the calibrated range), 3.02 and 4.75
(20 intervals).

## Cost model

Pooled phases run one after another and free their stacks (the `designs` dict is local; only
per-node predictions survive). The pooled phases and their stack counts:

| phase | stacks | T_pool |
| --- | --- | --- |
| censoring, iterated mean, `SDR`, `IPSI` | plans + 1 | censoring nodes not declared known |
| censoring, hazard route (`_fit_mechanism(prepared, (*plans, *levels))`, `estimator.py:8838`, `:9172`) | plans + levels + 1 | as above |
| cause hazards (`hazard._fit_pooled_hazards`), held across causes | levels + 1 | T |
| competing factor under `eliminate=` (`sequential.py:2232`) | plans + 1 | T |

For a phase with `k` stacks, its peak per unit is about

    c_stack * 8 * T_pool * (width + 1) * (k + 1)     (the last build holds `blocks` and the vstack)
    + c_gather * 8 * T_pool * (width + 1) * a        (fold training rows, `fit_on_rows`, also in sample; a = training share, at most 1)
    + c_rows * 8 * T_pool * (k + 6)                  (target, mask, tiled weights, folds, units, predictions)

and the pooled prediction is `c0_pool + n * max over phases`. The X168 R0 cells check the dominant
term: 5 censoring stacks on the hazard route are 3.3 GB at 8 intervals (4.15 measured) and 8.2 GB
at 20 (9.86 measured).

## How the term enters the prediction

The pooled phases end before the recursion, so the true peak is about the larger of the two, not
their sum. Repeats keep their draws (the result holds them) but rebuild and free the stacks one
after another, so the stacks are transient: the call's draw part becomes
`max(r * draw, (r - 1) * draw + pooled)` in place of `r * draw`, with `pooled` the largest phase
above. An additive form is rejected because it would break J2d's 3.5 over-prediction ceiling where
both are comparable. `MARGIN` and `FACTOR` stay as they are. `path_peak` is unaffected: path fits
(`hazard_paths`) refuse pooling.

Workers: pooled `cross_fit_predictions` fans folds out to loky, and each worker gathers its own
training rows. Rev 2 calibrates pooled cells at one worker only and puts pooled fits with `jobs > 1`
outside the calibrated range (the refusal and preview say so); a later recalibration can extend it.

## Routes

Pooling reaches the guard on `LTMLE` iterated mean (`ltmle`, and the continuous families with a held
continuous treatment), `LTMLE` hazard (`hazard_one_node`, `hazard_separable`), `SDR` and `IPSI`
(`estimator.py:11746`; `SDR` and `IPSI` also run F in-sample fold mechanism fits one after another,
`estimator.py:8905`, which do not change the max). `hazard_backward` and `hazard_paths` refuse
pooling (`refuse_pooled_designs`, `pooled_hazards.py:69`); the sequential baselines refuse the
keyword (`:12006`); drift and collaborative fits are unguarded by design. Continuous families are
outside the pooled range in rev 2 (not calibrated pooled).

## Calibration

Same instrument as X106 J2d (`tracemalloc` peak of one draw, `rev9/cases.py` at plans `b0e199f`).
Records and scripts go under `tests/diagnostics/x106_j2d_memory/pooled/`, as `part_d/` is, so the
one `generate.py` emits the pooled constants, the pooled range and the doc table, and
`test_the_reference_carries_the_generated_tables` and `accuracy_phrases` cover them.

- Fitted design (one worker), 54 cells: families `ltmle`, `hazard_one_node`, `sdr`, `ipsi`;
  n 2,000 and 20,000; T 4, 8, 20; width 5, 21 and 101 (p 4, 20, 100); plans 2; folds 1 and 10;
  a Latin-square subset of the T x width x folds levels (9 per family and n, plus the full corner
  cells at T 20, width 101), with plans 3 and causes 2 on `hazard_one_node` at T 8, width 21.
- Held-out check cells: `hazard_separable` (T 8, width 21), a two-cause `eliminate=` fixture
  (T 8), `IPSI` at T 20 width 101, and the two 100k R0 cells of the finding at 8 and 20 intervals.
  The 100k x 20 x 101 hazard cell peaks near 10 GB plus `tracemalloc` overhead: it runs alone on a
  machine with 16 GB checked free first, else on the laptop queue.
- Fit: each constant the smallest that covers every fitted cell's traced peak under the margin,
  with J2d's 3.5 over-prediction ceiling (linear program, as `fit.py`). Pass: every check cell
  covered and none above 3.5. Also confirm on the check cells that the margined prediction is at
  least the cold RSS rise (the finding's measure), since `MARGIN` was set on node-wise fits.
- The pooled range box: the fitted bounds of T_pool, width, n, folds, stack count, ANDed with the
  family's `FITTED` and `EXTENSIONS` boxes in `outside_range`.

## Tests

- Arithmetic witnesses (unit, fast): stack count on the hazard route is plans + levels + 1; censoring
  nodes declared known leave T_pool; the competing phase is counted under `eliminate=`; the gather
  is above 0 in sample; a node-wise call's prediction equals the same call with pooled counts zeroed.
- Measured witness (deliberate mutation): a fixture at 2,000 units, 8 nodes, width at least 50,
  pooled hazard, folds 2, measures the traced peak and asserts prediction >= peak / margin. Its
  docstring records the pre-fix ratio (above 1). Zeroing every pooled count fails it; the same
  fixture node-wise passes either way. Check its group against `tests/ci-budget.json`.
- `planned_fits` and the preview carry the pooled prediction; the refusal's `_described` names
  `hazard_pooling='pooled'`, and an out-of-range clause names pooled `n_jobs > 1` and continuous
  families.
- Harness rerun of the finding's 8-interval pooled hazard cell: refused at a budget of its measured
  peak minus 10%.

## Docs

`docs/technical-reference/longitudinal-tmle.md` "Memory": the pooled phases, counts, range and
evidence (generated table). The user guide needs no change. Run `python -m tests.docs_impact`,
`python -m tests.prose`, `nox -s docs`.

## Studies

None move: the guard changes no estimate (`longitudinal-tmle.md` "Memory").
