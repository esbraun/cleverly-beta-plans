# X168-F6 fix plan, rev 3: the memory guard counts pooled stacks

Finding: [X168-F6](../../../../external-review/library-audit-2026-12-06/findings/X168-F6.md)
(major). Pinned cleverly-tmle `main` 7fec4e78 (rebase on current main before coding). Owner: X168's
fix thread; module owner of `longitudinal/_memory_guard.py` is X163 (no active fix there). X137
(X168-F5) will shrink the stacks to about one training stack and build on this branch: the stack
count lives in one helper so its PR changes the count and refits the constants. Plan review 1
(Opus, medium) and its re-review are folded in below; the re-review approved with changes,
all applied in rev 3.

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
| competing factor under `eliminate=` (`sequential.py:2232`) | plans + 1; plans + levels + 1 on the hazard route | T |

For a phase with `k` stacks the build peak (the last build holds `blocks` and the vstack, k + 1
stacks) and the fit peak (k stacks and the fold training rows, `fit_on_rows`, also in sample) do not
coexist and both are about k + 1 stacks, so one stack term covers them:

    c_stack * 8 * T_pool * (width + 1) * (k + 1)
    + c_rows * 8 * T_pool * (k + 6)          (target, mask, tiled weights, folds, units, predictions)

and the pooled prediction is `c0_pool + n * max over phases`. The X168 R0 cells check the dominant
term: 5 censoring stacks on the hazard route are 3.3 GB at 8 intervals (4.15 measured) and 8.2 GB
at 20 (9.86 measured).

## How the term enters the prediction

The pooled phases end before the recursion, so the true peak is about the larger of the two, not
their sum. Repeats keep their draws (the result holds them) but rebuild and free the stacks one
after another, so the stacks are transient: the call's draw part becomes
`max(r * draw, (r - 1) * draw + pooled)` in place of `r * draw`, with `pooled` the largest phase
above. A bootstrap replicate and a worker rebuild the stacks too, so the bootstrap and workers
terms use `max(draw, pooled)` in place of `draw`. An additive form is rejected because it would
break J2d's 3.5 over-prediction ceiling where both are comparable. `MARGIN` and `FACTOR` stay as
they are. `path_peak` is unaffected: path fits (`hazard_paths`) refuse pooling.

Workers: pooled `cross_fit_predictions` fans folds out to loky, and each worker gathers its own
training rows. Rev 3 calibrates pooled cells at one worker only. A pooled fit with `jobs > 1` still gets the
term, through `max(draw, pooled)` in the workers term, which stays conservative; its preview and
refusal carry the out-of-range note, since being out of range admits the call with a note and does
not refuse it.

## Routes

Pooling reaches the guard on `LTMLE` iterated mean (`ltmle`, and the continuous families with a held
continuous treatment), `LTMLE` hazard (`hazard_one_node`, `hazard_separable`), `SDR` and `IPSI`
(`estimator.py:11746`; `SDR` and `IPSI` also run F in-sample fold mechanism fits one after another,
`estimator.py:8905`, which do not change the max). `hazard_backward` and `hazard_paths` refuse
pooling (`refuse_pooled_designs`, `pooled_hazards.py:69`); the sequential baselines refuse the
keyword (`:12006`); drift and collaborative fits are unguarded by design. Continuous families get the term with the `ltmle`
pooled constants and are outside the pooled range (not calibrated pooled), so they carry the note.

## Calibration

Same instrument as X106 J2d (`tracemalloc` peak of one draw, `rev9/cases.py` at plans `b0e199f`).
Records and scripts go under `tests/diagnostics/x106_j2d_memory/pooled/`, as `part_d/` is, so the
one `generate.py` emits the pooled constants, the pooled range and the doc table, and
`test_the_reference_carries_the_generated_tables` and `accuracy_phrases` cover them.

- Fitted design (one worker), 60 cells, every fixture censored: families `ltmle`,
  `hazard_one_node`, `sdr`, `ipsi`. For each family, the full T x width grid (T 4, 8, 20; width 5,
  21, 101) at n 20,000 and folds 10 (9 cells), plus n 5,000 at T 8, width 21, folds 1 and 10
  (2 cells), plus n 100,000 at the corners T 4 width 5 and T 20 width 101, folds 10 (2 cells):
  13 per family, 52. Then `hazard_one_node` at T 8, width 21, n 20,000 with plans 3, causes 2,
  folds 1, and both together (4 cells), and `ltmle` and `sdr` with plans 3 (2 cells), and two
  in-sample `ipsi` cells (folds 1, T 8 and T 20 at width 21). The pooled box's n then runs 5,000 to
  100,000, like the families' `FITTED` boxes.
- Held-out check cells: `hazard_separable` (T 8, width 21), a two-cause `eliminate=` fixture
  (T 8), `IPSI` at T 20 width 101, and the two 100k R0 cells of the finding at 8 and 20 intervals.
  The 100k x 20 x 101 hazard cell peaks near 10 GB plus `tracemalloc` overhead: it runs alone on a
  machine with 16 GB checked free first, else on the laptop queue.
- Fit: node-wise constants stay fixed. Each cell's `tracemalloc` record splits the peak by phase
  (a marker before and after each pooled phase, as J2d's `breakdown.py`); the cells whose traced
  peak falls in a pooled phase constrain the pooled constants, by requiring the margined pooled
  part alone to cover that peak, a linear program in `c0_pool`, `c_stack` and `c_rows` with J2d's
  3.5 over-prediction ceiling (as `fit.py`). Cells whose peak falls in the recursion check that the
  max form leaves them covered and under 3.5. Pass: every check cell covered and none above 3.5.
  Also confirm on the check cells that the margined prediction is at least the cold RSS rise (the
  finding's measure), since `MARGIN` was set on node-wise fits.
- The pooled range box: the fitted bounds of T_pool, width, n, folds, stack count, ANDed with the
  family's `FITTED` and `EXTENSIONS` boxes in `outside_range`.

## Tests

- Arithmetic witnesses (unit, fast): stack count on the hazard route is plans + levels + 1; censoring
  nodes declared known leave T_pool; the competing phase is counted under `eliminate=` (plans + levels + 1 on
  the hazard route); an in-sample pooled fit still counts k + 1 stacks; a node-wise call's prediction equals the same call with pooled counts zeroed.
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

## As run (2026-12-07)

- `IPSI` cannot pool: it refuses a design with one baseline decision, and pooling refuses
  several decisions, so no `ipsi` cell exists. The fitted design is the 13 cells per family above
  for `ltmle`, `hazard_one_node` and `sdr`, plus 10 extra cells (plans 3, causes 2, in-sample, and
  wide in-sample): 49 fitted cells. Six check cells (separable arms, eliminated causes on both
  models, 50,000 units at 12 nodes and 51 columns on each family).
- Constants: `c0` 0, `c_stack` 1.068, `c_rows` 7.79. Every fitted cell reads 1.35 to 2.95 times its
  traced peak with the margin, every check cell 1.45 to 2.09 (`cal/fit.out`).
- Code: cleverly-tmle branch `claude/project-thread-xf4rn5` (4b03d2a7). Records copied into
  `tests/diagnostics/x106_j2d_memory/pooled/` (scripts stay here).
- Implementation review 1 (Opus, medium): changes needed, all applied in 2nd commit: separable
  plans left out of the censoring count (a build-site witness that counts `stacked_design` calls
  catches the old count), stacks named only when they set the peak, generated reference readings,
  the user-guide figure, docstrings.
- Harness check on the finding's cells with the new guard (prediction from the refusal at
  `max_memory_bytes=1`, against the measured RSS rise above the plan-stage baseline): 8-interval
  pooled hazard 6.47 GB against 4.15 (1.56), 20-interval pooled iterated mean 11.01 against 7.11
  (1.55), 20-interval pooled hazard 16.05 against 9.86 (1.63). Each call is now refused at a budget
  of its measured rise minus 10%.
- The 100k x 20 x 101 cells are fitted cells (one per family), so the held-out cells sit at 50,000
  units, between fitted sizes.
