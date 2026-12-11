# X137 part 2a: one observed design per node, plan designs by row (X163-F9 serial)

Rev 3, 2026-12-09 (plan review 1 remediated, `plan-f9-review-1.md`; rev 3 records implementation review 1's amendments, `implementation-review-f9-1.md`). Owner: X137. Finding: X163-F9 (TRACKER fix table 9e), serial part. The
`n_jobs=4` part belongs to X136 and is not touched here.

## 0. Measured

X163's LTMLE route (`rows/X163/probes/ltmle_route.py`): 5 nodes, 100 baseline and 10
time-varying covariates per node, binary outcome, censoring, 10 folds, always vs never. One
design is the widest history design (156 columns, 124.8 MB at 100k). Same machine, X145 harness:

| cell | b8768726 (before part 1) | main after part 1 (#1026) |
| --- | --- | --- |
| R0, L0, 100k x 100 | 6.09 designs | 5.20 |
| R1, CatBoost 500, 100k x 100 | (running) | 8.15 (warm 8.12, 8.15, 8.10) |

Part 1's shared covariate history removed about 0.9 design. The rest of the library's copies,
traced at 30k with `tracemalloc` at the peak on main (`/tmp/x137/probe/peak_ltmle.py`):

| bytes | site | what |
| --- | --- | --- |
| 73.9 MB (2 designs) | `data.py:3807` (`history_design` hstack) <- `sequential.py:2779` | one design per plan for the treatment mechanism's predictions |
| 37.0 MB (1) | `history_design` <- `sequential.py:2781` | the observed design for the observed-arm prediction |
| 37.0 MB (1) | `history_design` <- `sequential.py:2799` | the observed design again, for the fit (equal to the one above) |
| 30.7 MB (0.8) | `_nuisance.py:1684` (`_design_rows`) | the fold's gathered training rows, the learner's input |

So the treatment mechanism holds R + 2 full designs (4 at R = 2) where it needs one; the
censoring mechanism (`sequential.py:2275-2289`) has the same R + 2 shape with
`include_current=True`. Binary nodes take the same `_categorical_node` path. The hazard
per-node fit (`hazard.py:1469`) already shares its observed design and holds 1 + R plan designs,
plus K current-level designs (`_current_level_designs`, `hazard.py:1654-1668`) on a
current-level fit and S slot designs on a slot fit.

## 1. Changes (all analysis-preserving: same values, dtype and memory order reach every learner)

- **D1. One observed design per node.** In `_categorical_node` and the censoring node fit, build
  `data.history_design(time[, include_current])` once, make it read-only, and pass the same
  array as the fit design and as the observed prediction design. Learners never see it whole:
  `cross_fit_predictions` gathers fold rows (`_design_rows`, a new writable array), and `owned()`
  copies a read-only input if one ever reaches a learner whole (single fold, `rows is None`).
- **D2. Plan designs by row.** `PlanRows(observed, arms, width)` is generic: the observed
  design with its trailing `width` arm columns replaced by `arms` (n x width). Converted sites:
  the treatment and censoring plan designs in `sequential.py`, and in `hazard.py` the per-node
  plan designs (`:1471`) and the current-level designs (`_current_level_designs`), all of which
  are `history_design(time, treatment=..., include_current=...)`. Not converted, and recorded as
  residuals: the slot designs of a mixed node (`slot_design`, `hazard.py:1991-1997`, not a
  `history_design` with a plan), pooled censoring and pooled hazards (R + 1 designs inside
  `StackedRows`, `pooled_hazards.py:272`, `hazard.py:1519-1521`), and a policy-node outcome
  regression's K arm designs (`sequential.py:3845-3871`). Detail: A plan's design differs from the observed one only in its arm
  blocks (`history_design` is `[window covariates, arm block per decision node]`). Split
  `history_design` into `window_covariates` (already its own method) and a new
  `arm_blocks(time, treatment, include_current)` that returns the hstack of the arm blocks;
  `history_design` becomes `np.hstack([window_covariates, arm_blocks])`, the same columns in the
  same order. `arm_blocks` returns `np.zeros((n, 0))` when the arm range is empty (t = 1 without
  `include_current`, or an all-held range), since `np.hstack([])` raises; `PlanRows` is then
  not built and the observed design serves the plan. A new `PlanRows` row source (`longitudinal/data.py`, `RowSource` protocol of
  `estimators/_nuisance.py`) holds the shared observed design and one plan's arm blocks
  (n x arms, a few columns) and builds `rows(index)` as `observed[index]` with the arm columns
  overwritten by `arms[index]` (C order, float64, as `history_design(...)[index]`).
  `rows(None)` (the single-fold `predict_all(model, None)`, `_nuisance.py:1510`) returns a copy:
  it never writes into the shared observed design, which is read-only besides (D1). `PlanRows`
  holds plain arrays, so it pickles to `n_jobs > 1` workers as `StackedRows` does. The
  treatment, censoring and hazard per-node sites pass `PlanRows` in `predict_designs` in place
  of full plan designs. Holds R small arm blocks instead of R designs. A node whose plan
  changes window covariates (none today: plans assign arms only) would not qualify; `PlanRows`
  checks at construction that the window width matches and the arm block width equals the
  observed one, and refuses otherwise.
- **D3. Widths without designs.** `sequential.py:2004` and `hazard.py:2325` build a full
  design to read its width; use `history_width` (already the guard's count).

## 2. Witnesses and controls (new `tests/unit/test_longitudinal_design_rows.py`)

- **Independent oracle.** A frozen copy of today's per-block `history_design` loop lives in the
  test module, and a hand-built design of a tiny panel (multi-level, held, mixed and dose-with-
  atoms nodes, `markov_order=1`, `include_current`) pins it. The new `history_design` and every
  `PlanRows(...).rows(index)` must equal the oracle byte for byte, flags included (C order,
  float64), for random integer rows, a bool mask and `None`, on every node of that panel,
  including an empty arm range.
- **Mutation controls**, with plan values that differ from the observed path inside the window:
  a `PlanRows` that skips the overwrite, one that writes the observed treatment, and one that
  writes at a column offset each fail the oracle test.
- **Shared design untouched.** On a writable observed design, `rows(None)` for plan A then
  `rows(test)` for plan B leaves the observed design byte-equal to a saved copy.
- **Estimates.** `LTMLE` (iterated mean and hazard one-step, current-level and plan fits) and
  `SDR` on a small panel with 3 plans and censoring return estimates and influence curves
  bit-identical to the values recorded on main 98d183c2 by `f9/pins/pin_fits.py` (rev 3: the
  test pins psi, variance and influence-curve sums of squares at rel 1e-9 rather than hashes,
  so library drift across CI interpreters does not fail it), at `n_jobs=1` and at `n_jobs=2` on the process
  backend. The before/after byte-equality of the X163 R0 and R1 cells is the end-to-end check.
- **Memory.** A traced `_categorical_node` call at 20k x 50 holds under 3.0 designs above its
  input (rev 3: the traced figure includes the fit's own data, about one design); the mutation that materialises every plan design exceeds R + 1.
- **Read-only observed design.** With `Folds.single`, a learner that writes to its input
  (part 1's `_Centring` stub) leaves the estimate unchanged and does not raise. On one fold the
  observed predict still makes one transient whole-design copy through `owned()`, one fewer than
  today.

## 3. Guard

Lower peaks only widen the guard's over-prediction. After the change, rerun the guard's
calibration check cells (X106 J2d grid, `tests/diagnostics/x106_j2d_memory`) for every family
D2 reaches: `ltmle`, `sdr`, `ipsi` (it fits through `fit_mechanism`) and the hazard families
`hazard_one_node`, `hazard_paths`, `hazard_backward`, `hazard_separable`, plus the part D
default-learner cells, which read against `LEARNER_FACTOR` (3.75). The `Rp` term
(`_memory_guard.py:263`) now over-counts. If every ratio stays at or below its factor the
constants stay and the band is recorded; otherwise that family's draw constants are refitted on
the records rerun on the new code and regenerated with `generate.py`. No cell under 15 GB may be refused at 15 GB.

## 4. Acceptance

- X163 R1 (100k x 100, CatBoost, `n_jobs=1`) under 8 designs above the input on the warm fits,
  same machine before and after; R0 and R1 estimates byte-equal before and after.
- R0 library copies reported (expected about 3 designs: one observed design, one fold's
  training rows, records). D3's two sites are transient and not credited here.
- Time: R0 warm wall before and after, three alternated pairs (the per-fold overwrite is
  n_fold x arms columns, negligible beside the gather it replaces).
- Implementation review (Opus 5.5 medium) before the PR; targeted tests only in the cloud.

## 5. Out of scope

`n_jobs > 1` worker copies (X136, X150-F8); their correctness is in scope (section 2).
The slot, pooled and policy-node sites listed under D2. The flat n x T records (part 2, residual (a)) and
the single-fold prediction stack (residual (c)) follow in their own steps.
