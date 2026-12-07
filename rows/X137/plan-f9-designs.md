# X137 part 2a: one observed design per node, plan designs by row (X163-F9 serial)

Rev 1, 2026-12-07. Owner: X137. Finding: X163-F9 (TRACKER fix table 9e), serial part. The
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

So the treatment mechanism holds R + 2 full designs (4 at R = 2) where it needs one. The
censoring mechanism (`sequential.py:2275-2289`) and the hazard per-node fit (`hazard.py:1469`)
have the same shape with `include_current=True`.

## 1. Changes (all analysis-preserving: same values, dtype and memory order reach every learner)

- **D1. One observed design per node.** In `_categorical_node` and the censoring node fit, build
  `data.history_design(time[, include_current])` once, make it read-only, and pass the same
  array as the fit design and as the observed prediction design. Learners never see it whole:
  `cross_fit_predictions` gathers fold rows (`_design_rows`, a new writable array), and `owned()`
  copies a read-only input if one ever reaches a learner whole (single fold, `rows is None`).
- **D2. Plan designs by row.** A plan's design differs from the observed one only in its arm
  blocks (`history_design` is `[window covariates, arm block per decision node]`). Split
  `history_design` into `window_covariates` (already its own method) and a new
  `arm_blocks(time, treatment, include_current)` that returns the hstack of the arm blocks;
  `history_design` becomes `np.hstack([window_covariates, arm_blocks])`, the same columns in the
  same order. A new `PlanRows` row source (`longitudinal/data.py`, `RowSource` protocol of
  `estimators/_nuisance.py`) holds the shared observed design and one plan's arm blocks
  (n x arms, a few columns) and builds `rows(index)` as `observed[index]` with the arm columns
  overwritten by `arms[index]` (C order, float64, as `history_design(...)[index]`). The
  treatment, censoring and hazard per-node sites pass `PlanRows` in `predict_designs` in place
  of full plan designs. Holds R small arm blocks instead of R designs. A node whose plan
  changes window covariates (none today: plans assign arms only) would not qualify; `PlanRows`
  checks at construction that the window width matches and the arm block width equals the
  observed one, and refuses otherwise.
- **D3. Widths without designs.** `sequential.py:2004` and `hazard.py:2325` build a full
  design to read its width; use `history_width` (already the guard's count).

## 2. Witnesses and controls (`tests/unit/test_survival_memory.py` or a new
`tests/unit/test_longitudinal_design_rows.py`)

- `PlanRows(...).rows(index)` equals `history_design(time, treatment=plan, ...)[index]` byte for
  byte, flags included (C-contiguous, float64), for random integer rows, a bool mask, `None`,
  with and without `include_current`, under `markov_order`, on held, mixed, continuous-dose and
  categorical nodes, and on a node whose arm range is empty. Mutation control: a `PlanRows` that
  skips the overwrite fails it.
- `history_design` equals `np.hstack([window_covariates, arm_blocks])` on the same grid (the
  split is a refactor).
- Estimates: LTMLE, SDR, IPSI-free sequential and hazard fits return byte-equal results with
  the change and with a monkeypatched materialising `PlanRows` (the old path), on a small
  panel with 3 plans and censoring.
- Memory: a traced `_categorical_node` call at 20k x 50 holds under 2.5 designs above its
  input; the mutation that materialises every plan design exceeds R + 1.
- The read-only observed design: a learner that writes to its input (the `_Centring` stub of
  part 1) leaves the estimate unchanged and does not raise.

## 3. Guard

Lower peaks only widen the guard's over-prediction. After the change, rerun the guard's
`ltmle` and `sdr` calibration check cells (X106 J2d grid, `tests/diagnostics/x106_j2d_memory`)
and record each ratio; if any fitted cell now reads above `FACTOR` (3.5), refit that family's
draw constants on the same records rerun on the new code (a constants change, regenerated with
`generate.py`), else record the band. No cell under 15 GB may be refused at 15 GB.

## 4. Acceptance

- X163 R1 (100k x 100, CatBoost, `n_jobs=1`) under 8 designs above the input on the warm fits,
  same machine before and after; R0 and R1 estimates byte-equal before and after.
- R0 library copies reported (expected about 3 designs: one observed design, one fold's
  training rows, records).
- Time: R0 warm wall before and after, three alternated pairs (the per-fold overwrite is
  n_fold x arms columns, negligible beside the gather it replaces).
- Implementation review (Opus 5.5 medium) before the PR; targeted tests only in the cloud.

## 5. Out of scope

`n_jobs > 1` worker copies (X136, X150-F8). The flat n x T records (part 2, residual (a)) and
the single-fold prediction stack (residual (c)) follow in their own steps.
