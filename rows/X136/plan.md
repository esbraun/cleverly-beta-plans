# X136 plan: parallel nuisance fits memory, covariate copies, preflight and saved size

Rev 3, 2026-12-07. Base: cleverly-tmle main `b6eec15a`. Harness: plans `3a6d3ab`
(`external-review/library-audit-2026-12-06/harness`).

This row is a scaling row. It changes no estimand, influence curve or remainder; every fix in
Part A and Part B is analysis-preserving (results equal bit for bit to main at every `n_jobs` and
backend), and Part C changes what a saved file holds, which is Eric's call. The plan is a
comparison plan in the sense of the
[review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md):
baseline, fixtures, equivalence witnesses, improvement threshold, affected studies.

## 0. Sources

No paper. Sources are code at `b6eec15a`, joblib 1.6.0 (the locked version) behaviour measured
here, and the audit records: [X150-F8](../../external-review/library-audit-2026-12-06/findings/X150-F8.md),
[X150 evidence](audit-evidence-X150.md), [X147 evidence](audit-evidence-X147.md),
[X148 evidence](audit-evidence-X148.md).

## 1. What was measured (assessment step 1 for the `n_jobs` chokepoint)

All cells: X145 harness, point law, binary outcome, ATE, n = 100,000, p = 100 (355 design
columns, a 285 MB design), 4 cloud cores, warm fits; "designs" is the harness's
`peak_above_data_in_designs` (tree PSS when `n_jobs > 1`). Scratch: `/tmp/x136` (not kept);
specs below are reproducible from the X150 specs with the changes named.

| cell | learner | `n_jobs` | backend | peak above data (designs) | `/dev/shm` growth | wall s |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| R0 | L0 | 1 | | 1.17 | 0 | 5.6-6.3 |
| R0 | L0 | 4 | loky (default) | 6.9-7.8 | 0.57 GB (2.0 designs) | 3.0-5.2 |
| R0 | L0 | 4 | threads (prototype) | 3.9-5.6 | 0 | 2.5-2.8 |
| R1s | CatBoost 60 iterations | 1 (CatBoost 4 threads) | | 2.0-2.1 | 0 | 32-34 |
| R1s | CatBoost 60 iterations | 4 (CatBoost 1 thread) | loky (default) | 11.2-11.3 | 0.57 GB | 31-33 |
| R1s | CatBoost 60 iterations | 4 (CatBoost 1 thread) | threads (prototype) | 8.5-9.1 | 0 | 32 |
| default library, n = 5,000, p = 20 | `None` | 4 | loky (default) | | | 117-150 |
| default library, n = 5,000, p = 20 | `None` | 4 | threads (prototype) | | | 395-405 |

R1s is X150's R1 with `catboost_iterations=60` (a declared probe, not a verdict cell), to keep
each cell under a minute; X150's own R1 cell (500 iterations) read 2.0 designs at `n_jobs=1` and
10.5 at `n_jobs=4`.

What the numbers say, with the code that causes each part:

1. **Per concurrent fold fit, the library's own cost is one training gather.** A tracemalloc
   probe around `fit_on_rows` (`estimators/_nuisance.py:1688-1717`) reads 0.93 designs per fit
   at 10 folds: `design[rows]` for the 90% training rows. Nothing else in a fold fit is large;
   held-out predictions gather one test fold at a time (`_design_rows`,
   `_nuisance.py:1653-1661`) and free it after each call. The learner then builds its own
   working copy (CatBoost's pool: about 1 design at R1s). With `n_jobs = k`, k fits hold their
   gather and their learner's working set at once. This part is intrinsic to running k fits at
   the same time with an arbitrary learner: a learner needs its training rows as one array, and
   their order is part of its result.
2. **The process backend adds the designs twice.** `map_parallel` (`utils/parallel.py:130`)
   runs `run_fold` (`_nuisance.py:1494-1516`) on loky. joblib dumps every array over 1 MB that
   the task closes over into `/dev/shm` for the duration of the call, beside the parent's own
   copy. The outcome step closes over the observed design `[A, W]`
   (`data.treatment_design()`, `_nuisance.py:3156`, an `np.hstack` at
   `data/causal_data.py:1511`) and over `W` again inside each counterfactual
   `RowDesign` (`causal_data.py:247-286`, `1606-1650`): 2.0 designs in `/dev/shm`, which is
   exactly the measured growth. The workers then read those pages, so the tree's PSS counts
   them. That is the gap between loky and threads (about 2.3 designs at R1s).
3. **Threads are not a default.** A thread backend removes item 2 and gives the same numbers
   bit for bit (checked: serial, loky and `joblib.parallel_config(backend="threading")` give
   identical `to_frame()` rows on a 3,000-row CatBoost fit). But the default learner library
   holds the GIL for much of its work and ran 2.7 to 3.4 times slower on threads. A thread
   default would trade a memory gain for a large time loss on the default path, so it stays a
   user choice.
4. **`n_jobs` with a multithreaded learner gains nothing.** CatBoost on 4 threads at
   `n_jobs=1` and on 1 thread at `n_jobs=4` take the same wall time (X150: 191 s and 184 s).

Rev 2 reading on X150-F8's own cell (`R1-jobs4-ate.json` with one warm repeat, CatBoost 500
iterations on one thread, run back to back in one session: main, then the branch on loky, then
the branch with `parallel_config(backend="threading")` forced inside the fold loop for the probe):

| build | backend | cold, warm (designs above data, harness) | `/dev/shm` | wall s (cold, warm) |
| --- | --- | --- | ---: | --- |
| main `b6eec15a` | loky | 11.13, 11.33 | 2.0 designs | 152, 157 |
| branch (A1) | loky | 10.58, 10.73 | 1.0 | 146, 150 |
| branch (A1) | threads | 7.56, 8.04 | 0 | 152, 146 |

A1 removes about 0.6 designs on loky (the `[A, W]` dump and the parent's `[A, W]`); the second
`/dev/shm` design is `W`, which only A2 (dropped) would remove. On threads the cell sits at the
8-design line. The remainder is the four concurrent fits' own training gathers (0.93 designs
each) and CatBoost pools, plus the encoded `W` (1 design above a categorical frame).

So at R1 the reachable floor with any backend is about base + 4 x (gather + learner working
set), near 8.5-9 designs with CatBoost; the library-added excess is the 2 designs of item 2 and
the persistent `[A, W]` copy in the base (item 2 of Part B).

## 2. Scope

Part A (this PR, X150-F8):

- A1. **The observed outcome design is built by rows, not held whole.** A new
  `CausalData.observed_rows(include_intermediate=..., missing_as=...)` returns a `RowDesign`
  whose `rows(index)` equals `treatment_design(...)[index]` byte for byte. `RowDesign` gains an
  observed intermediate column (an `(n,)` array as `level`, beside the scalar level it takes
  today). The point outcome step (`_nuisance.py:3156` and the in-sample route at `:3976`) passes
  it as `design` and as the `"observed"` predict design. `cross_fit_predictions` and
  `fit_on_rows` read the design through `_design_rows` (as the predict designs already do), so a
  fold builds its training rows straight from the blocks. Effect: the persistent `[A, W]` copy
  goes (about 1 design in every fit, serial included), and a process pool is sent `W` once
  instead of `[A, W]` plus `W` (`/dev/shm` 2 designs to 1).
- A2. Dropped after the plan review (finding 3): a forwarded `w+` memmap is writable from the
  workers, a view that outlives the folder breaks later process-parallel calls, and the heap
  copy usually survives through `study.data`. If it returns it needs its own plan.
- A1 also builds a `RowDesign`'s rows into one preallocated C-ordered array (copying the
  covariates in 8 MB row chunks) instead of `np.hstack` of gathered blocks, which would hold the
  gathered covariates and the stacked result at once (a design's transient per concurrent fit,
  measured: A1 without it read worse than main at R0 `n_jobs=4`). It also releases the
  missingness and intermediate `[A, W]` designs before the outcome step (review finding 9).
- A3. **Docs.** `docs/user-guide/run-time-and-memory.md`, "Use more cores": each job holds its own
  copy of the training rows and the learner's working memory, so memory grows with `n_jobs`;
  with a learner that runs its own threads (CatBoost, LightGBM, XGBoost) set its threads instead
  of `n_jobs`; with a learner that releases the GIL, `joblib.parallel_config(backend="threading")`
  runs the jobs as threads with the same results and no per-process copies. The "Set a memory
  limit" section then names the point route (A4).
- A4 (point memory preflight) moves to Part B (review findings 5 and 7: it needs its own error
  class, the worker and `/dev/shm` terms, `effective_jobs`, a per-method scope and a calibration
  against measurements; it is the separate "no byte preflight" chokepoint).

Part B (second PR, the copies on every fit; assessment first): `check_covariates` copying when
nothing is dropped, `_encode_covariates` copying twice, `fingerprint_array`'s `.tobytes()`
copies (digest via `memoryview`, byte-identical), mediation's per-fold full predictions,
exposure ranking's kept per-candidate data, `to_frame` per tuned-policy fit. Each is assessed
against `b6eec15a` with the harness at 100k x 100 and an allocation bound at 1M x 500 before its
plan section is written (plan rev 2).

Part C (third PR, Eric's call): `result.save()` stores the input twice (`result.data` and the
study's `_source` frame; X148: file = 2.07 frames). Options for Eric once A lands.

Out of scope: a thread default (item 3 above); chunked prediction of held-out rows (one test fold
at a time is already bounded); longitudinal designs (X137).

## 3. Theory

No estimator changes. Every change is to where bytes live; the values each learner receives and
predicts on are byte-identical to main. The linear-remainder question does not arise.

## 4. Code (A1), as implemented on cleverly-tmle `claude/project-thread-8jhxx3`

- `data/causal_data.py` `RowDesign`: `level` is `float | ndarray | None` (an array is the observed
  intermediate column); `rows(index)` writes into one preallocated array (`_gather`, row chunks
  of `_GATHER_BYTES` = 8 MB of covariates); `rows(None)` keeps `np.hstack`, so the whole design's
  memory order follows the covariates' as before. `shape` already existed.
- `CausalData.observed_rows(include_intermediate=, missing_as=)`: the validation of
  `treatment_design` (`:1480-1511`), returning a `RowDesign`; a vector treatment
  (`treatment_kind == "vector"`) gets `treatment_design(...)` itself.
- `estimators/_nuisance.py`: `fit_on_rows` gathers with `_design_rows`; `cross_fit_predictions`
  and `cross_fit_companion` type `design: Design`; the outcome step of `fit_nuisances` (`:3156`)
  and `fit_inner_designs` (DR-TMLE foldwise, `:3976`) pass `observed_rows(...)`; the
  missingness and intermediate designs are deleted after their step. CTMLE, reduced, mediation,
  two-phase and the by-arm fits keep their own ndarrays.

## 5. Tests (`tests/unit/test_counterfactual_row_designs.py`)

- `observed_rows(...).rows(idx)` equals `treatment_design(...)[idx]` byte for byte, dtype and
  memory order, for binary, three arms, an unrecorded treatment filled and left `NaN`, an
  intermediate asked and not asked; plus a pickle round trip (array level). Refusals match.
- Whole fits: the existing 14-fit comparison against the materialized route now also
  materializes the observed design (`_materialized` routes `observed_rows` to
  `treatment_design`).
- Backends: binary, intermediate and DR-TMLE foldwise fits give identical fingerprints at
  `n_jobs=1`, loky `n_jobs=2` and threading `n_jobs=2`.
- Memory and routing witnesses: the outcome's `cross_fit_companion` gets a `RowDesign` as both
  training and observed design; every outcome `fit_on_rows` call gets the `RowDesign` and no
  `RowDesign.rows` call builds all `n` rows; a tracemalloc bound (`full - lazy >= 0.6` of one
  `(n, 1+p)` design at n = 20,000, p = 50) with only the observed design materialized. Mutation
  controls, run once: with `observed_rows` returning `treatment_design`, all three witnesses
  fail; a `RowDesign` that zeroes the observed intermediate column moves the intermediate fit.
- Targeted runs only: this module, the prose and link tests for the docs page; CI runs the rest.

## 6. Studies, plots and assessment

No study: no result-determining change (the witnesses check identity). Plots, refutations,
sensitivity and validation operations are unchanged: they read the same nuisance values. No new
result class, estimator, target, estimand or support key.

Before and after measurements are run back to back in one session (review finding 6), as in the
rev 2 table of section 1; cross-session figures are not compared.

## 7. Docs

`docs/user-guide/run-time-and-memory.md`, "Use more cores": each job's own training copy and
learner, the shared covariate copy of the process pool, the learner's own threads instead of
`n_jobs` (X150's 191 s and 184 s), and `joblib.parallel_config(backend="threading")` for learners
that release the GIL (with the default library's slowdown). `settings.md` needs no change in Part
A (`max_memory_bytes` stays refused on point fits until Part B).

## 8. Order

Part A: A1 and A3 in one cleverly-tmle PR after the implementation review. X150-F8's disposition
follows Eric's decision (section 9, question 1). Part B (A4 preflight, the copies on every fit)
and Part C (saved size) follow in their own PRs with plan rev 3.

## 10. Part A2: the user sets parallel fits and threads per fit (Eric 2026-12-06 8:41 PM PT)

Eric: "let the user decide how many nuisances to train at once and how many cpus each nuisance
should be trained on. in many cases, the user will want to train one nuisance at a time over all
available cpus. dont assume any particular config." His answer also closes plan question 1 as
option (a): X150-F8 closes as a documented cost of a user-chosen setting.

What the code does at `b6eec15a`:

- `n_jobs` (Runtime and 58 estimator constructors) sets how many fits run at once; default 1.
- Threads per fit are not the user's: `learners/_threads.py` keeps a module global `_LIMIT = 1`,
  and every fit and predict enters `thread_limit()` (`learners/_fitting.py:553-662`), which
  applies `_LIMIT` to the BLAS and OpenMP pools (and torch, `learners/torch/_core.py`). So one fit
  never uses more than one native thread unless the user calls `set_thread_limit`.
- A user's `with thread_limit(8):` around a fit does not reach the fit: each inner
  `thread_limit()` re-applies the global `_LIMIT` (`_threads.py:351`), so the block is overridden
  to 1 (the run-time page promises the opposite).
- Worker processes never see `set_thread_limit`: each loky worker imports `_threads` with
  `_LIMIT = 1`. The page says so ("Jobs that `n_jobs` starts as separate processes keep one
  thread per model").
- Learners with their own thread argument (CatBoost `thread_count`, LightGBM and XGBoost
  `n_jobs`, scikit-learn forests `n_jobs`) are the user's already; the default library builds its
  forests with `n_jobs=1`.

Change:

- A2.1 One setting, `threads_per_fit: int | None`, default `None`: the library sets no limit and
  every library keeps its own thread setting. An int caps each fit's BLAS, OpenMP and torch pools
  at that many threads. It lives in a `ContextVar` (process default via `set_thread_limit`, a
  block via `thread_limit(k)`), and the per-fit blocks read the current value, so an outer block
  is honoured instead of overridden.
- A2.2 `map_parallel` hands each task the current setting with its payload, as it hands the
  keeping frame, and the task applies it, in a worker process or a thread. With `None`, the task
  applies the parent's current pool sizes (read once per call from the cached controller), so a
  fit uses the same thread counts at any `n_jobs` and the user's environment variables, not
  joblib's per-worker cap (`cpu_count // n_jobs`), decide them. Oversubscription is then the
  user's choice, which the docs say.
- A2.3 `Runtime(threads_per_fit=...)` and the `estimate(threads_per_fit=...)` keyword on the
  method route enter `thread_limit(threads_per_fit)` around the whole fit; direct estimator classes
  take the same `with thread_limit(k):` block (no new keyword on 58 constructors).
- A2.4 The default library keeps `n_jobs=1` in its forests? Recommended: build them with
  `n_jobs=threads_per_fit or None`... deferred to the review (question 3 below), since that is a
  learner's own configuration.
- A2.5 Docs: "Use more cores" rewritten around the two settings, with the one-fit-on-all-cores
  case first; `settings.md` gains the row; the Runtime docstring; `_threads.py`'s module
  docstring (its single-thread default rationale goes).

Results: the default moves from one thread per fit to the libraries' own settings, so BLAS or
OpenMP reductions may change last digits where a test or a published table relied on one thread.
Studies run with the BLAS and OpenMP variables at 1 (guide/studies.md), so no study moves. The
fast suite on CI (4-core runners, no thread variables) is the check; any printed number that
moves is judged under the rounding policy (tolerate last-digit changes, fail on real changes),
not by pinning the threads back. Tests that assert equality across `n_jobs` keep holding because
of A2.2.

Tests: the setting reaches a fit inside an outer block (a spy on the controller's applied
limits); a worker process and a thread task apply the parent's setting (read back from
`threadpool_info` inside the task); `None` applies no cap in the parent and the parent's sizes in
workers; `Runtime(threads_per_fit=2)` reaches every fit; bitwise equality across `n_jobs=1`, loky
2 and threading 2 with `threads_per_fit` `None` and 2; mutation controls (an inner block that
re-reads a global; a worker that ignores the handed setting) fail.

## 9. Open questions

1. Answered (Eric 2026-12-06 8:41 PM PT): (a), documented cost of a user-chosen setting. Was: How X150-F8 closes (Eric). Its own cell reads 10.6-10.7 designs on the default process pool
   after A1 and 7.6-8.0 on threads; the floor is the four fits' own copies. Options: (a) accept
   the documented cost, amending the audit plan's reading for a user-chosen `n_jobs` with a
   learner that holds its own copy; (b) run fold jobs on threads by default when every learner
   of the fit is an exact CatBoost, LightGBM or XGBoost class (sits at the line, same wall time);
   (c) keep F8 open. Recommended: (a), with the docs change; the cheaper setting for these
   learners is their own threads at `n_jobs=1` (2 designs, same wall time).
2. Thread default for every learner: rejected (default library 2.7 to 3.4 times slower).
3. A2.4: should the default library's forests follow `threads_per_fit` instead of a fixed
   `n_jobs=1`? Recommended: yes, `n_jobs=None` unless `threads_per_fit` is set, since a fixed one
   is an assumed configuration; but it changes forest run time, not results (scikit-learn forests
   are thread-count invariant given `random_state`), so it can follow in Part B if the review
   prefers.
