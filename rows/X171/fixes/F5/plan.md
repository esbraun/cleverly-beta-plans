# X171-F5 and F6 fix plan: state the continuous-time cost before the fit, cap the default cache

Rev 2, 2026-12-10 (findings review 1, which also reviewed this plan:
[findings-review-1.md](../../findings-review-1.md), plan findings R1 to R10). Findings:
[X171-F5](../../../../external-review/library-audit-2026-12-06/findings/X171-F5.md) (major, time) and
[X171-F6](../../../../external-review/library-audit-2026-12-06/findings/X171-F6.md) (major, memory).
Code at cleverly-tmle 4b50873d: `src/cleverly/survival/longitudinal.py` (`_Fit.plan`, line 1759;
the memory step and INFO log, lines 1891 to 1947), `src/cleverly/survival/_memory.py`
(`LongitudinalMemory.resident`, line 877; `resident_count`, line 1108), `survival/_chunked.py`
(`RESIDENT_SHARE`, line 60), `survival/_longitudinal_data.py` (tie order), `_planned_fits.py`.

The quadratic cost of an exact walk on continuous times is the algorithm's, not a fix target.
The fix makes the default usable in the README section 4 sense: it states the cost from
`planned_fits` before running, names a cheaper option that runs, and keeps the default cache
under the 3 GB line. The nuisance-phase floor at p = 100 (review gap G1) is measured by probe p14
and filed separately if it breaks a line; this plan does not claim to lower it.

## 1. Default cache ceiling (F6)

- **Change (R1).** With `max_memory_bytes=None` the walk's cache budget becomes
  `max(streamed, min(RESIDENT_SHARE * available, DEFAULT_RESIDENT_CEILING))` with
  `DEFAULT_RESIDENT_CEILING = 2 GiB` in `survival/_chunked.py`, before the `ALLOCATOR_MARGIN`
  division as today. The ceiling bounds the cache only: it never refuses a fit and never goes
  below the streamed peak (zero kept blocks). The streamed refusal stays as is
  (`check_longitudinal_memory`, against available memory). An explicit `max_memory_bytes` keeps
  today's meaning.
- **Where the platform reports no memory,** the budget is the ceiling (today every node is walked
  whole, `_memory.py:899`, an unbounded peak).
- **One helper, two engines.** A shared `default_budget(max_memory_bytes, streamed)` in
  `_memory.py` replaces the two copies in `resident` and `resident_count`, so the cap also reaches
  `ContinuousSurvivalTMLE` (`survival/engine.py:2633`). That route is X170's (R9): the PR carries a
  bit-equality test and a timed n = 2,000 cell for it, and the coordinator tells the X170 thread,
  which owns `_memory.py` and `_chunked.py` for its audit, before the PR opens.
- **What it buys.** Below about n = 2,000 nothing changes (the whole walk is under the ceiling).
  Above it the cache is 2 GiB instead of about 0.65 of free memory (9.8 GB on the reference
  machine at R0). At R0 the blocks are single rows and the default cache already keeps under 1% of
  them (review guard table), so the ceiling costs little time there; at n = 2,000 to 4,000 the
  cost is measured (A2; 1.43x at a 400 MB budget, n = 2,000).
- The `check_longitudinal_memory` refusal text names "the default ceiling of 2 GiB" among its
  budget sources where it applies.

## 2. A cost statement from `plan()` (F5)

- **One preflight (R7).** The grid, the node rows and the memory step that `run()` builds
  (lines 1891 to 1934) move into one method that `plan()` and `run()` both call, so `plan()`
  sees the same grid, cells, budget and kept blocks the fit will use, before any learner.
- **Cells, counted exactly.** Per regime and node: grid size `M` and walked cells (the sum the
  technical reference's 1.65 n M approximates), and the passes: the fit's pass count is
  data-dependent (convergence), so the statement uses the initial pass, the targeted passes up to
  the iteration cap, and states which bound it prints.
- **Seconds (R3).** Walk core-seconds = `cells x passes x (a + b x (1 - kept_share))`, with `a`
  the per-cell cost of a kept block and `b` the extra cost of rebuilding a streamed one.
  `kept_share` comes from the budget step. The printed figure is a range from the lowest to the
  highest pass count, marked "extrapolated" where the cells exceed the calibration ladder's.
  The INFO log's fixed 5 µs (`longitudinal.py:1937`) is replaced by the same model.
- **Parallelism (R2).** The walk runs on `est.n_jobs` (default 1), not on every core: wall time is
  core-seconds divided by the measured walk speedup at the fit's `n_jobs` (1.0 at 1; the
  calibration measures 2 and 4, 1.2x at 4 today). Learner rows use X138's rule.
- **Record (R8).** `PlannedFits` gains a separate `walk` field (regime, node, M, cells, passes,
  kept share, core-seconds) and `predicted_peak_bytes`; walk rows are never counted as fits.
  `to_frame()` gains X138's `core_seconds` column; `walk_frame()` returns the walk rows.
  `_planned_fits.py` was last changed by X147: the PR checks for open X147 or X138 branches that
  touch it and builds on them.
- **Accuracy line.** README section 4 makes `planned_fits` off by more than 2x a major: accepted
  only if every acceptance cell's measured wall lies inside the printed range widened by 2x on
  each side, and the midpoint is within [0.5, 2] of it (A1).

## 3. A warning before the learners (F5)

- After the shared preflight, before any learner, for any learner choice (not only the default
  library, R8), `fit` sums the walk and X138's priced learner rows into one best-case wall time.
  Past 1 h, X138's line, it emits one `CostWarning` covering both (X138 adds the class,
  `_cost.py`, `_warnings.warn(..., record=False)` and the outermost-fit `ContextVar`; whichever PR
  lands first adds them in X138's specified shape and the other builds on it).
- **Text.** M, the walked cells per regime, the predicted wall range and peak, then the cheaper
  options in order: (1) coarsen to a resolution h with section 4's helper, priced for one stated h
  (R10: M recomputed from the unique `ceil(t / h)` of the data's times, cells and seconds from the
  same model), with its estimand change stated; (2) fewer or earlier target times where they
  shorten the walk; (3) `n_jobs`, with its measured speedup stated, not promised. It names
  `planned_fits` as the way to price a choice. The h offered is the finest of 0.25, 0.5 and 1 time
  unit whose priced time falls under the 1 h line, or 1 if none does.
- Only the outermost fit checks, so a bootstrap or a refutation warns once (X138's tests).

## 4. A coarsening helper (the cheaper option must run)

The cheaper option is not reachable today: rounding the probe law's times to whole days is
refused with `DataError` "only a unit's last row may have zero length" (p08). The library ships the
coarsening, because done by hand it either hits that refusal or reorders deaths, visits and
censoring.

- **Estimand (R5).** Coarsening to width h replaces the continuous-time processes by their
  values on the grid h, 2h, .... It is an O(h) approximation of the continuous-time risk: within a
  cell, censoring is read after an event (the engine's tie order) and a treatment decided inside a
  cell acts from the cell's end (a lag of up to h). The docs and the result state that the
  estimand is the coarsened one. Horizons (`times=`) must lie on the grid: an off-grid horizon is
  refused with the nearest grid times named, never silently moved. The label's limits gain one
  line: "coarsened times: the risk of the process on the grid of width h".
- **The gap, measured (R5).** One probe on `sample_ct` at n = 4,000: the coarsened estimate at
  h = 1 and h = 0.5 against `TRUTHS["ct"]` (the continuous-time truth) and against the uncoarsened
  fit, recorded in the TR so users see the size of the approximation on the registered law. It
  is a doc number, not a gate, and not a registered study.
- **Algorithm (R4), one unit at a time, in row order:**
  1. Map each `start` and `stop` to the grid by `ceil(t / h - tol) * h`, `tol = 1e-9`.
  2. Rows whose mapped interval has zero length are visits inside one cell: they collapse into the
     next row with positive length, which takes the last collapsed row's covariates and treatment
     (the state at the end of the cell, before the next interval), as the engine's within-time
     order (visit L, then A) reads it.
  3. If the unit's event (death or a cause) falls in a cell, the engine reads death before any
     visit at that time: the last row ends at the cell's end with the event code and carries the
     state from the start of the cell; visits inside the event's cell are dropped and counted
     (`dropped_visits`, the existing field and warning).
  4. Censoring in a cell: the visit is recorded, then censoring (a zero-length last row with code
     0 stays, as the container already accepts).
  5. Treatment within a merged cell (R6): the last decision's value; the count of units whose
     treatment changed inside a cell is recorded and warned. `strict=True` refuses instead,
     naming the first units. A `decision=` column merges with "any decision in the cell"
     (a decision time is kept if one collapsed row was one).
- **API.** `ContinuousLongitudinalData.coarsen(resolution, strict=False)` and the same keywords
  on `from_frame`. The container records `resolution` and the counts; the summary and `to_frame`
  print them.
- **Label.** The estimator's labels are unchanged: the coarsened data is a discrete-grid input the
  registered day-recorded law covers, with the label-limit line above.

## 5. Witnesses and tests (targeted)

- Ceiling: `default_budget` with `available_memory` monkeypatched to 64 GB, 1 GB and `None`, and
  a streamed peak above the ceiling: 2 GiB, 0.75 GB, 2 GiB, the streamed peak. Mutation controls:
  without the `min` the 64 GB case gives 48 GB; without the `max` the last case keeps a negative
  block count. Both engines read the helper.
- Bit equality: at n = 300 on law CT, default, 1 GB and zero-kept budgets give `repr`-equal
  estimates and variances (24 keys); the same for `ContinuousSurvivalTMLE`.
- `plan()`: walk cells equal a brute-force risk-set count on a hand-built three-unit design;
  `predicted_peak_bytes` and kept blocks equal what `run()` uses (the shared method); walk rows
  are absent from the fit counts.
- Warning: line monkeypatched to 0 s gives one `CostWarning` before any learner (a learner stub
  that raises if called first), with a user learner too; none in a nested fit; none under the line.
  The priced h's M equals the unique `ceil(t / h)` count.
- Coarsening, each with a pinned witness and a mutation control: idempotent on whole-day data (bit
  for bit); p08's whole-day case fits; collapsing takes the last visit's L and A (control: the
  first); a visit in the event's cell is dropped and counted, and the event row carries the
  start-of-cell state (control: the visit's L written onto the event row); censoring keeps the
  visit (control: dropped); treatment change inside a cell counted, refused under `strict`; an
  off-grid horizon refused.

## 6. Docs

- `docs/technical-reference/continuous-time-longitudinal.md` cost and memory section: ceiling,
  cost model and its range, the warning, the helper with its estimand, conventions and the
  measured gap; the label-limit line.
- `docs/user-guide/run-time-and-memory.md` (line 79): the helper, the warning and a
  `planned_fits` example in place of the implied day rounding.
- Docstrings: `max_memory_bytes`, `plan`, `PlannedFits`, `ContinuousLongitudinalData`.
- `python -m tests.docs_impact` before the PR.

## 7. Calibration brief (run-only, before the acceptance run)

`rows/X171/probes/p09_scale_cell.py` at the fix branch's commit, law CT, default configuration,
one BLAS thread:

- `a`: n = 500, 1,000, 2,000 at the default (whole walk, kept share 1).
- `b`: n = 1,000 and 2,000 under a forced zero-kept budget (kept share 0).
- Speedup: n = 2,000 at `n_jobs` 2 and 4.
- Held out: n = 4,000 default (capped, part kept) and n = 3,000 zero-kept.
- Median of 3 warm runs per cell (review G4). One JSON per cell, pushed to the brief's branch
  after each cell; resume skips cells with a JSON. Scratch: `/tmp/x171-cal/`.

## 8. Acceptance (closes F5 and F6)

- **A1.** At the held-out cells and at n = 1,000 and 2,000, measured wall inside the printed range
  widened by 2x, midpoint within [0.5, 2].
- **A2.** Default peak under 3 GB at n = 2,000 and 4,000 (7.7 GB at 4,000 today), with the wall-time
  cost of the ceiling against the uncapped run recorded.
- **A3.** From `plan()` only at R0 (n = 100,000, p = 100, law CT): the walk's predicted cache at or
  under the ceiling, every phase term printed (the nuisance floor goes to the p14 finding, if
  any), the walk cells and the predicted range printed; and `fit` raises the `CostWarning` before
  any learner (the probe stops at the warning).
- **A4.** Targeted tests green, CI green, docs build.

Study moved: none. The estimates do not depend on the budget (bit-equal at n = 500 and 2,000), and
neither the warning nor the helper changes a registered result. The coarsening-gap probe is a doc
number. R0 and R1 full fits are not run: the default stays unusable at R0 by design, and the README
rule is met by the cost statement and a named cheaper option that runs.

## 9. Implementation deviations (2026-12-11, tmle `claude/x171-f5`)

Declared for the implementation review; none changes an estimate (the price, the warning and the
helper are outside the estimator's arithmetic, and an uncoarsened fit is bit-equal to the base).

1. **Per-cell constants.** The walk is priced per walked cell (`sum over nodes of rows x M`, per
   regime) as `KEPT_SECONDS` over the whole fit plus `STREAMED_SECONDS` for each cell whose block
   is rebuilt between passes, rather than per pass. The targeted step count varies little, so the
   whole fit is calibrated per cell. The constants in `_walk_cost.py` are provisional until the
   section 7 cells ([calibration-brief.md](calibration-brief.md), probe `p20_walk_calibrate.py`)
   are fitted.
2. **Serial work with a speedup.** The walk enters X138's check as a `SerialWork` item with a
   measured `speedup` by `n_jobs` (`PlannedFits.serial_wall_hours`), not as undivided serial work.
3. **Per-node kept share.** A node keeps its first `resident` blocks, so smaller nodes keep a larger
   share; the price uses each node's own share.
4. **The offer rule.** The warning offers the finest of 0.25, 0.5 and 1.0 whose walk is under one
   hour, else the coarsest, and only resolutions on which every horizon lies.
5. **`planned_fits` runs the memory check**, so a plan refuses what the fit would refuse.
6. **The resolution goes to `summary()` and `to_dict()["record"]`**, not `to_frame`, whose rows are
   per estimand.
7. **`resolution=` and `strict=` are keywords of `fit` and `planned_fits`**, not estimator settings:
   they change the data, not the method.
8. **A public `ContinuousLongitudinalTMLE.planned_fits`.** The plan assumed a study route; the
   study does not route this estimator, so the estimator gets its own method with `fit`'s
   arguments.
9. **The memory refusal names the 2 GiB ceiling** and that it bounds only the kept blocks.
