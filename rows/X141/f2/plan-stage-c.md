# Plan: X141 F2 stage C, parallel work in the adaptive TMLE fit, and documented times

Status: rev 2 (2026-12-17), after plan review 1 (2 blockers, 7 majors, all taken). Eric chose "Speed up all stages, document times"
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
`threads_per_fit > 1` gets. The screen's two pivoted QRs (about 36 s a selection, 180 s a
fit) are sequential within a selection (the bias screen reads the effect screen's columns),
so only whole selections in parallel speed them up. The default fit (`n_jobs=1`) is unchanged; its times are
documented.

## 2. Changes

1. **Accept `Runtime.n_jobs` on `AdaptiveTMLEMethod`.** Today it is refused as unread
   (`ATMLE_FIELDS`, `_ATMLE_UNREAD_REASONS` in `methods.py`). Add `("runtime", "n_jobs")`,
   pass it through `estimator_kwargs` to `fit_adaptive_tmle(n_jobs=...)`, `_fit_kept`,
   `refit_trial_effect` and the `working_models` entry of the learner tools, and record it on
   the fit's settings. `n_jobs` is resolved (`resolve_n_jobs`, `-1` and `None` through
   `available_cpus`) before any worker count is computed.
2. **Nuisance fits in one map.** All `_nuisances_on` calls of a fit (in cv form at `K = 5`:
   5 fold fits and 10 pair fits) go through one `map_parallel` with `n_jobs`, in today's
   order. Each task enters `held_out(...)` and `kept_as(...)` itself, as
   `_nuisance.run_fold` does, so `keep_learners=True` keeps the same learners. `fit_learner`
   fits a clone with the same seed, so each fit is today's.
3. **Selections in processes (the main gain, cv form).** Once the nuisances are fitted, the
   `K` outer selections (dictionary, effect selection, bias selection) are independent.
   With `w > 1` workers they go through `map_parallel` with a small payload: the selection's
   rows, its `Nuisances`, its inner split, its fitted basis (`budget.bases`), `W, A, S, Y`
   on its rows, and the settings. A worker runs today's `_select` unchanged, so the screen,
   the TSQR, the moments, the paths and the held-out loss all run `w` at a time (about
   2.5 times at `K = 5, w = 4`: `ceil(5 / 4) = 2` rounds). Results come back in selection
   order; a refusal is held as a value and the first in selection order is raised. The
   pooled-form selection on every row and the final steps stay in the parent.
4. **Inner fold paths in processes (pooled form, or when memory allows only one selection
   at a time).** Inside `select_working_model`, when the fit runs one selection at a time,
   `n_jobs > 1` and `q >= 1,000`: the parent assembles up to `w` fold problems in its main
   thread (`_RLoss.from_moments`, errors held as values), runs an ordinary `map_parallel`
   over slim payloads, and repeats until the `K` folds are done (`ceil(K / w)` rounds). The
   slim payload carries only what `_RLoss.path` and `_accept` read (`gram, linear, usable,
   scale, k, factor, ku, fixed_response, lambda_max`); the worker calls the same
   `_RLoss.path` on a slim `_RLoss` and returns solutions, counts, `inexact` and `worst`,
   which the parent adds to its own. The call passes `max_nbytes=None`, so each Gram goes by
   pickle to a private, writable copy and no memory map or `/dev/shm` is involved. The first
   error in fold order is raised, whether from assembly or a worker. The C1 hook, which
   patches `_RLoss.path` in the parent, refuses when this route is taken.
5. **Worker count from the memory budget.** The refusal check stays at one worker. The worker
   count is the largest `w <= min(n_jobs, K)` with `1.5 * peak(w) <= budget`, where for
   selections `peak(w)` is the held data plus `w` times the per-selection peak that
   `selection_budget` already computes, and for inner paths it is the packed moments plus
   `(w + 3.5) q^2` in the parent and `5 w q^2` in the workers. Selection level is tried first;
   if it gives `w = 1`, inner paths are tried. The chosen route and `w` are computed in the
   pre-learner check, carried into the fit, recorded on the fit's settings, and used by
   `planned_fits.peak_bytes` and `plan_trial_effect`.
6. **BLAS threads on the streamed parts.** The moments, the tpqrt screen, the transform and
   the held-out loss already run under `threads_per_fit`; only the homotopy solves are held
   to one thread (X154-F3). No code change; C2 measures it.

**Determinism.** As everywhere in the library, results are bitwise equal across `n_jobs` at
an integer `threads_per_fit` (the Runtime docstring, `docs/architecture-invariants.md`
"Parallelism and performance"). With `threads_per_fit=None` a worker keeps joblib's
per-worker cap while the parent does not, so a screen's pivots can flip on a near-tie; the
inner fold paths alone are unconditional, since they always run on one thread. The docs say
this.

Not done, with reasons (`plan-fable.md` section 5): the two screens of a selection in
parallel (the bias screen needs the effect screen's result), blocked or semismooth path
solvers, screening rules, solving fewer penalties (a change of the estimator), threads for
the fold paths (the GIL), a compiled rotation loop (at most 25% of path time, and a compiled
extension the package does not otherwise need). Inside a study worker joblib may fall back to
threads for nested pools; that costs time, not correctness, and is documented.

## 3. Tests

All bitwise tests run at `threads_per_fit=1`.

- A cv fit at `n_jobs=1` and `n_jobs=2`, bit for bit: estimate, selections, risks, counts,
  the kept learners (`keep_learners=True`) and the merged warnings.
- A pooled fit with the inner-path width gate lowered by a test-only module constant (read in
  the parent), bit for bit across `n_jobs`; and the gate boundary (`q` one below and at it).
- Refusal order: two refusing selections (or folds) where the later finishes first; an
  assembly refusal in a later fold beside a path refusal in an earlier one.
- Worker count: `w` falls as `max_memory_bytes` shrinks, moves from selections to inner
  paths, and reaches 1 before the fit refuses; a pinned witness that the inner-path term is
  not below the measured peak of a two-worker solve at `q = 1,200`.
- The `ATMLE_FIELDS` route test and the unread-field refusal tests gain `runtime.n_jobs`;
  `test_threads_per_fit` gains adaptive TMLE cases; cost-preview tests updated for the
  nuisance price divided by `n_jobs`.
- The new tests join a tier in `tests/tiers.py` within `tests/ci-budget.json` (pool start-up
  plus small fits).

## 4. Evidence

- **Default fit identity.** The `n_jobs=1` route changes shape (nuisances through
  `map_parallel`, a restructured selection loop), so the PR's head runs a 1-in-50 shard of
  both C1 studies and compares every key **bitwise** with stage B's C1 records of the same
  keys. With that, and no study artifact recording warning order (checked), the registered
  studies need no rerun.
- **C2** (row thread, 4-core cloud, peak RSS with each): 10,000 x 20 and 100,000 x 20 in cv
  form at `n_jobs` 1, 4 and 5 (to show the `ceil(K / w)` rounds), `threads_per_fit=1`; one
  pooled-form 10,000 x 20 cell at `n_jobs` 1 and 4; 100,000 x 20 at `n_jobs=1,
  threads_per_fit=4`.

## 5. Docs and contracts

- `docs/technical-reference/adaptive-tmle.md`: a "Time" paragraph and table of the measured
  C2 times by `n_jobs`, the machine, what grows with `n` (moments, TSQR, held-out loss) and
  what with the dictionary width (paths, pivoted QRs), the determinism condition and the
  nested-pool note. X141's 10,000 and 100,000 bars are reported as measured, not passed,
  and the TRACKER row says so.
- The `Runtime.n_jobs` docstring (it says "nuisance-model fits") and the
  `architecture-invariants.md` parallelism paragraph name the adaptive TMLE selections and
  fold paths. The `AdaptiveTMLEMethod` docstring's list of Runtime fields it reads is brought
  up to date (`n_jobs`, `threads_per_fit`, `keep_learners`, `max_memory_bytes`).
- The user-guide page on adaptive TMLE says `Runtime(n_jobs=...)` now applies.

## 6. Order

1. Wait for stage B's C1, open and merge the stage B PR.
2. Implement stage C on a branch from it; reviews until no blocker or major; the bitwise
   shard; C2; docs.
3. Stage C PR; then parts 2-4 of X141 (Riesz, blip, X159-F5 projection basis copies).
