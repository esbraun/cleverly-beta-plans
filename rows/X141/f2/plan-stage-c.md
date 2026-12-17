# Plan: X141 F2 stage C, parallel work in the adaptive TMLE fit, and documented times

Status: rev 1 (2026-12-17), for review. Eric chose "Speed up all stages, document times"
on the 10,000+ bars card (2026-12-17 17:33Z): every exact speed-up goes in, the default
dictionary and the grid stay as they are, and the docs state the times that remain.

Base: stage B (cleverly-tmle `claude/project-thread-dy0om6`, C1 running on bb54610e). Stage C
builds on that branch and opens its own PR after stage B merges.

## 1. Where the time is after stage B (4-core cloud, one BLAS thread, harness point law)

| cell | stage B fit | bar | largest parts |
| --- | --- | --- | --- |
| 1,000 x 20 | about 55 s | 120 s | met |
| 10,000 x 20 | about 650 s | 300 s | fold paths about 430 s (25 paths), screen's pivoted QRs about 180 s |
| 100,000 x 20 | 1,143 s | 900 s | paths about 410 s, screen TSQR (now tpqrt), transform, held-out loss, nuisances |

Section 5 of `plan-fable.md` shows the paths cannot get much faster on one thread with an
exact method (memory traffic floor about 25 s a path against 17 s now). So the remaining
exact gains are parallel ones, which only a fit with `Runtime.n_jobs > 1` or
`threads_per_fit > 1` gets. The default fit (`n_jobs=1`) is unchanged; its times are
documented.

## 2. Changes

1. **Accept `Runtime.n_jobs` on `AdaptiveTMLEMethod`.** Today it is refused as unread
   (`ATMLE_FIELDS` in `methods.py`). Add `("runtime", "n_jobs")`, pass it through
   `estimator_kwargs` to `fit_adaptive_tmle(n_jobs=...)` and `_fit_kept`, and record it on the
   fit's settings. Its meaning is the library's: how many fits or solves run at once. Results
   are bitwise equal across `n_jobs` (the Runtime docstring's promise), which the tests below
   check.
2. **Nuisance fits across folds** go through `cleverly.utils.parallel.map_parallel` with
   `n_jobs`, as the other TMLE estimators' fold fits do (same payload order, same warning
   merge, same `threads_per_fit` hand-over). Each fold's learner is cloned from the same
   seed as today, so the fits are unchanged.
3. **Fold paths in processes** (`plan-fable.md` section 6, as approved there): inside
   `select_working_model`, when `n_jobs > 1` and the problem width `q >= 1,000`, the `K`
   fold problems are built lazily and solved by `map_parallel(..., lazy=True)` with joblib
   `pre_dispatch="n_jobs"`; workers run `_RLoss.path` on one BLAS thread and return the
   solutions, counts, `inexact` and `worst`. Refusals are raised in fold order. The
   sequential path (`n_jobs = 1` or `q < 1,000`) is the current code, not a second copy, so
   C1's studies (widths below 1,000, `n_jobs = 1`) run the same arithmetic.
4. **The two arms' screens in parallel.** `WorkingDictionary.fit` runs the pivoted QR of the
   control and the treated factors one after the other (about 90 s each at 10,000 x 20). With
   `n_jobs > 1` and width `>= 1,000` they run as two `map_parallel` tasks. Same results bit
   for bit (each QR is deterministic on its input).
5. **Memory guard.** The lasso term for `w` path workers becomes `(7 w + 1) q^2`
   (`plan-fable.md` section 6) beside stage B's packed moments; `w` is the largest count up
   to `n_jobs` that keeps the term within the dictionary phase, never a refusal.
   `selection_budget` and `check_selection_budget` take `n_jobs`; `planned_fits` (or the
   fit's settings) notes the worker count used. The screen's two tasks add one factor
   (`8 q^2`) for the duration of the screen; budgeted the same way.
6. **BLAS threads on the streamed parts.** The moments (`dsyrk`), the tpqrt screen, the
   transform and the held-out loss already run under the fit's `threads_per_fit`; only the
   homotopy solves are held to one thread (X154-F3). Nothing changes in code. C2 measures
   `threads_per_fit=4` at 100,000 to give the docs a number.

Not done, with reasons (section 5 of `plan-fable.md` holds the measurements): blocked or
semismooth path solvers (2-3 times the flops, fragile), screening rules (the path ends with
every column active), solving fewer penalties (a change of the estimator), threads for the
fold paths (scipy's BLAS wrappers hold the GIL), a compiled rotation loop (about 25% of the
path time at most, and a compiled extension the package does not otherwise need).

## 3. Tests

- `n_jobs=1` against `n_jobs=2` bit for bit on a fit whose width is above a gate lowered by a
  test-only module constant (C1's widths never reach 1,000): estimate, selections, risks,
  counts.
- The fold-path workers' refusal order: a fold that refuses in a worker raises the same error
  as the sequential fit.
- `/dev/shm` usage returns to its start after the pool (joblib unlinks each mapped Gram).
- The guard: `w` falls as `max_memory_bytes` shrinks and reaches 1 (the sequential path)
  before it refuses; a pinned witness that the `(7 w + 1) q^2` term is not below the
  measured peak of a 2-worker solve at `q = 1,200`.
- The `ATMLE_FIELDS` route test and the unread-field refusal list gain `runtime.n_jobs`.

## 4. Evidence

- **C1**: not needed for the default fit, since the sequential path is unchanged and the
  bitwise test covers `n_jobs > 1`. A smoke shard (selective 1/1200) on the PR's head checks
  the hook still matches.
- **C2** (row thread, 4-core cloud): 10,000 x 20 and 100,000 x 20 at `n_jobs=1` and at
  `n_jobs=4` (both `threads_per_fit=1`), and 100,000 x 20 at `n_jobs=1, threads_per_fit=4`
  for the streamed parts alone. Peak RSS recorded with each.

## 5. Docs

`docs/technical-reference/adaptive-tmle.md` gains a "Time" paragraph and table: the measured
C2 times at 1,000, 10,000 and 100,000 rows by `n_jobs`, the machine, and what grows with `n`
(moments, screen TSQR, held-out loss) and what grows with the dictionary width (the paths and
pivoted QRs). The user-guide page for adaptive TMLE links it and says `Runtime(n_jobs=...)`
now applies. X141's bars are then read against the documented times: the 10,000 and 100,000
cells are reported as measured, not as passed, and the TRACKER row says so.

## 6. Order

1. Wait for stage B's C1, open and merge the stage B PR.
2. Implement stage C on a branch from it; reviews until no blocker or major; C2; docs.
3. Stage C PR; then parts 2-4 of X141 (Riesz, blip, X159-F5 projection basis copies).
