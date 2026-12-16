# X136 plan: parallel nuisance fits memory, covariate copies, preflight and saved size

Rev 7, 2026-12-15 (section 12, Part B2, base main `5535a74b`). Rev 6, 2026-12-07 (section 11, Part B1, base main `6afcef0f`; merged as #1086). Base of rev 5: cleverly-tmle main `b6eec15a`. Harness: plans `3a6d3ab`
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

Change (rev 5, after plan reviews 3 and 4). Review 3: the blocker, the five majors and minors 7,
9 (partly), 11 and 12 taken; 10, 13 and 14 taken in rev 5. Review 4: three majors and six minors,
all taken.

- A2.1 Setting. `threads_per_fit: int | None`, default `None` (no limit). Resolution: a
  `ContextVar` set by a `thread_limit(k)` block if one is open, else the process default that
  `set_thread_limit` writes, which starts from the environment variable `CLEVERLY_THREAD_LIMIT`
  (a positive int; unset means `None`). Per-fit blocks (`thread_limit()` with no argument) read
  the resolved value, so an outer block is honoured. An int caps each fit's BLAS, OpenMP and
  torch pools at that count; `None` applies nothing. The `-1` sentinel of `thread_limit` becomes
  a private `_RESOLVED` marker.
- A2.2 Tasks. `map_parallel` reads the resolved value once per call and each task *enters*
  `thread_limit(handed)` in a worker process or a thread. `None` (working assumption on Eric's
  card, 2026-12-07): the library adds nothing of its own beyond joblib's per-worker cap. A loky
  worker keeps joblib's cap (`cpu // n_jobs`), a user's `inner_max_num_threads` and environment
  variables. A thread-backend task gets the same cap from the library (`available_cpus() //
  jobs`, at least 1), since joblib caps only processes (review 4 N3: 1.6 to 3.1 times slower
  without it). The continuous-time walk's blocks already run in a copy of the caller's context
  and keep the caller's settings (`map_parallel(..., hand_threads=False)`). Bitwise invariance
  across `n_jobs` is promised at an explicit int only, and the docs say so. No option copies the
  parent's pool sizes into workers (review 3 finding 1).
- A2.3 Carrying. `threads_per_fit` is a constructor keyword next to `n_jobs` on the seven owners
  (`TMLE` `estimators/tmle.py:1731`, `DoseResponseTMLE` `dose_response.py:1383`, the
  longitudinal base `longitudinal/estimator.py:6115`, `ContinuousSurvivalTMLE`
  `survival/engine.py:710`, `ContinuousLongitudinalTMLE` `survival/longitudinal.py:734`,
  `longitudinal/structural.py:1181`, `longitudinal/blip.py:967`) and on `MediationTMLE`
  (`estimators/mediation.py:678`); the ATMLE result stores it and `refit_trial_effect` enters it
  (review 4 N4). An estimator's `None` means *inherit*: it enters a block only for an int, around
  `fit` and every refit path (review 4 N1). `Runtime` gains the field; every route's read set
  (`DOSE_RESPONSE_FIELDS`, `MEDIATION_FIELDS`, `ATMLE_FIELDS`, the continuous-time set,
  `SHORTCUTS`, `EPMethod`, `RieszTMLEMethod`) reads it; a parametrized test checks every method
  class fits or names a refusal with `threads_per_fit=2`. `Provenance` records the resolved
  setting (review 3 finding 10, review 4 N6).
- A2.4 Forests and CV fan-out. `SuperLearner` passes a private `fit_learner` keyword
  (`follow_threads=True`) for its candidates when `self.library is None` (the existing definition
  in `_support.default_library_learner`), in `_cross_validate`, the final refit and
  `_fit_one_vs_rest`; `ratio_library`'s `SuperLearner` gets the same marker as private state set
  after `clone`. When the resolved setting is an int k, a followed learner's forest (or the
  `LassoCV` / `LogisticRegressionCV` final step of its `Pipeline`, through any wrapper) is fitted
  at `n_jobs=k` and set back to the template's own value in a `finally` before any predict
  (forest predict at `n_jobs>1` is not deterministic; review 4 probe: fit at 4 and predict at 1
  is bitwise equal to 1 throughout). A learner the user configured, even one equal to a default,
  keeps its own `n_jobs`. Templates do not change, so fingerprints do not move.
- A2.5 Harness pinning. `tests/__init__.py` sets `CLEVERLY_THREAD_LIMIT=1` (and the process
  default if `_threads` is already imported), so the fast suite, subprocesses, regenerate modules
  and notebook kernels started from tests keep one thread; `scripts/execute_notebook.py`'s
  single-thread environment carries it too.
- A2.6 Docs and notebooks. "Use more cores" rewritten around the two settings (one fit on all
  cores first; the oversubscription cost), `settings.md` row (including the environment
  variable), "used on" every route, `docs/api/learners.md`, `run-time-and-memory.md:103-109`,
  `adaptive-tmle.md:354`, `continuous-time-survival.md` 819 and 931, `capabilities.md:143`,
  `architecture-invariants.md` "Parallelism and performance", `example-notebooks.md:267`, the
  `_threads.py`, `survival/engine.py` and `torch/_core.py` docstrings, and
  `test_parallel_budget.py`'s premise. A line says `threads_per_fit` does not reach a user
  learner's own thread argument (CatBoost `thread_count`, a forest's `n_jobs`). The five notebooks
  that wrap fits in `with thread_limit():` call `thread_limit(1)` and are re-executed (with their
  `-m slow` refit cells).
- A2.7 torch: `fit_threads` reads the resolved value; with `None` it leaves torch's own setting.
  Its save and restore of the process-wide torch count can race between overlapping
  thread-backend fits at an int; it goes through the same refcount `_threads.py` uses (review 4
  N8).

Results: with the harness pinned at 1 (A2.5) and studies run at 1, no test, table, notebook or
study moves. A user's default fit at `n_jobs=1` now uses each library's own thread default.

Tests: a spy learner records the OpenMP count (and torch's where installed) in `fit` and
`predict` and returns it through the fit; with the parent at a count other than `os.cpu_count()`
and `cpu // 2`, it reads that count at `n_jobs=1`, loky 2, threading 2, the survival block
threads, the continuous-time walk, bootstrap workers, a refit, a mediation refit and an ATMLE
refit; with `None` the parent applies nothing, a loky worker keeps joblib's cap and a thread task
gets the same cap. Witnesses: `set_thread_limit(2)` plus a default `TMLE(n_jobs=2)` reads 2 in
every worker (N1); an explicit library holding a forest with the default's exact parameters keeps
`n_jobs=1` at `threads_per_fit=3` (N2); a thread-sensitive learner gives bitwise-equal results at
`threads_per_fit=2` across `n_jobs` 1, loky 2 and threading 2 (N5); repeat equality for the CV
fan-out at `n_jobs=k` (N5). Mutation controls that must fail: an inner block re-reading the
global; a worker ignoring the handed value; a thread task applying pools without setting the
`ContextVar`; the token not reset; `set_thread_limit` as `ContextVar.set`; torch reading the
global; a refit outside the setting; forest predict at the fit's `n_jobs`; an estimator entering
`None` as a block.

## 11. Part B1: the two copies every point fit makes (rev 6; base main `6afcef0f`)

Part B is split. B1 (this section) is the two exact fixes the assessment found to set the peak of
an ordinary point fit; B2 (memory preflight A4, mediation's per-fold full predictions, exposure
ranking's kept data, `to_frame` per tuned-policy fit, and the LTMLE `n_jobs` part of X163-F9) is
assessed and planned after B1 merges.

### 11.1 What was measured

Probe `/tmp/x136b/probe.py` (scratch): X145 harness data, point law, binary outcome, n = 100,000,
p = 100 (355 encoded columns, one design = 284.8 MB, frame 59 MB), L0 learners, `n_jobs=1`,
cross-fitted ATE, tracemalloc per stage; a watcher thread snapshots the traced heap at the fit's
peak.

| stage | peak (designs) | kept after (designs) | what sets the peak |
| --- | ---: | ---: | --- |
| `CausalStudy(frame, design)` | 2.13 | 1.01 | `_encode_covariates`' `np.hstack` (1) and `check_covariates`' `matrix[:, keep]` (1), held at once |
| `effect.estimate(method)` (cold, warm) | 2.04, 2.03 | 0.05 | `provenance.data_fingerprint`: `fingerprint_array` makes `np.ascontiguousarray(covariates)` (1) and then `.tobytes()` of it (1) |

Why each copy exists:

1. **Fingerprint (the whole peak of the fit).** `CausalData.covariates` is Fortran-ordered: it is
   the result of `matrix[:, keep]`, and numpy returns a boolean column selection in Fortran order
   (checked for C and F inputs, with and without a dropped column). `fingerprint_array`
   (`provenance.py:55-71`) makes it C-contiguous, a full copy, then `.tobytes()`, a second one.
   The point fit's own working set at `n_jobs=1` is one training gather (0.93 designs, section 1),
   so the digest sets the fit's peak at twice that. It runs once per fit
   (`provenance.record`, `provenance.py:494`) and per checkpoint.
2. **Covariates at construction.** `_encode_covariates` (`causal_data.py:3140`) builds the
   numeric block with `np.column_stack` (`utils/frames.py:234`), the indicator blocks, then
   `np.hstack` of all of them; `check_covariates` (`validate.py:725`) then copies the whole
   matrix with `matrix[:, keep]` even when nothing is dropped. This is a construction transient
   (the data hold one design afterwards), but it is the largest allocation of a study's life when
   the fit's own peak is lower.

### 11.2 Code

- **B1.1 `fingerprint_array` streams.** Same digest, byte for byte (review 5, finding 1): start
  from `np.asarray`; shape and dtype strings as now; a 0-d array or a non-numeric kind (strings,
  objects; only small label arrays reach here) keeps the old `ascontiguousarray(...).tobytes()`
  path (0-d becomes shape `(1,)` there, which is in the digest). Otherwise a C-contiguous array is
  hashed as `values.reshape(-1).view(np.uint8)` (no copy; this also takes datetime and timedelta,
  which `memoryview` refuses), and any other layout in blocks of `_DIGEST_BLOCK_BYTES` (8 MB) of
  rows, each `np.ascontiguousarray(values[i:i + b]).reshape(-1).view(np.uint8)`. The block bytes
  concatenate to exactly the C-order bytes, so every cache key, study provenance hash and saved
  fingerprint is unchanged. Both `fingerprint_array` and `data_fingerprint` docstrings state the
  C-order-bytes invariant. Callers gaining: `provenance.record` (covariates digested twice, by
  `data_fingerprint` and `design_fingerprint`), `study.py:7344`, `_simulated_confounding_fixed.py`.
- **B1.2 Covariates built once, in their final layout.** `_encode_covariates` gains
  `order: Literal["C", "F"] = "C"`; only `CausalData.from_frame` passes `"F"` (review 5, finding
  3: `mediation_data.py:130` and `two_phase.py:898` keep C, since C against F changes BLAS
  rounding in learners and those designs reach learners whole). It works in two passes (finding
  5): pass one reads every column's kind and levels, raises the refusals and the name-collision
  error in main's order and fixes the output width; pass two allocates once, through a helper
  `_allocate(n, width, order)` that tests patch to return a NaN-filled buffer (finding 4, the
  witness that every cell is written), and writes each numeric column (one `column_array` at a
  time) and each indicator block in place. `check_covariates` gains `owned: bool = False`, passed
  through `CausalData._build` (`causal_data.py:1018`) only from `from_frame`, never from
  `from_arrays` (finding 6). When `owned` is true, nothing is dropped and the matrix is
  Fortran-contiguous float, it returns the matrix itself; otherwise `matrix[:, keep]` as today. A
  user's array is still copied. The finiteness check reuses the constant check's column min and
  max (a column with a NaN or infinity has a non-finite min or max), so `~np.isfinite(matrix)`'s
  n x p boolean goes (finding 7), with the same error text and column order; the constant check
  then runs on the finite matrix as today. The result is the same values in the same Fortran
  layout as today on the frame route, and the same C layout on the other two callers.

Expected: the study's construction peak from 2.13 to about 1.0 designs (main has two 2-design moments, the `hstack` and `matrix[:, keep]`), and the fit's peak at
`n_jobs=1` from 2.03 to about 0.95 (the training gather), on this cell. Every route that builds
`CausalData` from a frame gains the first; every fit that records provenance gains the second
(longitudinal and survival fingerprints go through the same function).

### 11.3 Tests (new `tests/unit/test_copy_free_construction.py`, library tier)

- Digest equality: `fingerprint_array` against a reference copy of the old implementation (kept
  in the test) on C, F, sliced, 1-D, 0-d, empty, boolean, int, big-endian, datetime, timedelta and
  string arrays, several arrays and `None` in one call, at the real block size and with
  `_DIGEST_BLOCK_BYTES` patched small so blocks fall mid-array. Golden hex digests computed on
  main for an F array, a strided view, a big-endian array, a datetime array and a multi-block
  array, hard-coded (finding 8), so a layout or byte-order slip fails without the reference.
- Copy bound: tracemalloc peak of `fingerprint_array` on a 20,000 x 300 Fortran array stays below
  `_DIGEST_BLOCK_BYTES + 1 MB` (main reads 2 x 48 MB) (finding 2).
- Construction: on a frame with numeric, boolean and categorical columns (one constant, one
  duplicated, a constant categorical, and a version with none of them), `CausalData`'s
  covariates, names, encodings, dropped names and twins equal main's (bytes compared, so signed
  zeros count) with `flags.f_contiguous` true; the same run with `_allocate` patched to a
  NaN-filled buffer gives the same bytes; `_encode_covariates`' other two callers still get C
  order; non-finite refusals give main's message and column list; the construction peak stays
  under 1.3 designs on a 20,000 x 300 frame with nothing dropped (main reads about 2.1).
- No aliasing: extend `test_stored_covariates_do_not_follow_the_callers_array` to C and F float
  input through `from_arrays`.
- The existing provenance and serialization tests, `test_causal_data*.py` and
  `test_validate*.py` run unchanged. The new module is library tier (`every`).

### 11.4 Studies, docs

No study moves: every digest and every covariate byte is unchanged, so results, cache keys and
recorded provenance are bit for bit main's ("Study moved: none"); only Python changes, so no
`provenance-revisions.md` row. Docs: `run-time-and-memory.md` states no per-fit peak, so it is
waived with that reason; the C-order-bytes invariant lives in the two docstrings. The PR body
gives traced numpy memory (not RSS) before and after. The harness reading on section 1's R0 cell (L0, `n_jobs=1`) before and after goes in
the PR body.

### 11.5 Carried to B2: LTMLE fold jobs (X163-F9), first reading

X163's route (`rows/X163/probes/ltmle_route.py:build`), R0 (L0), n = 100,000, p = 100, one warm
repeat, main `6afcef0f`, harness PSS: `n_jobs=1` peaks 0.73 GB above the data (5.8 designs of
124.8 MB), wall 30 s; `n_jobs=4` peaks 1.94 GB (15.6 designs), 0.50 GB of it in `/dev/shm`
(4.0 designs), wall 21 s. So with a near-free learner the process pool adds the panel arrays that
`run_fold` (`longitudinal/sequential.py:5934-5962`) closes over, memory-mapped once, plus about
1.9 designs per extra worker (its own per-fold history designs, X137's chokepoint 1). B2 finds
which arrays make the 4 designs and whether the workers can be sent only what a fold reads.

## 12. Part B2: mediation's designs and the `n_jobs` copies of fold jobs (rev 7; base main `5535a74b`)

B1 merged (#1086). B2 takes the audit majors this row owns in the fix table: 9l (X162-F2,
mediation memory), 9e (X163-F9, LTMLE `n_jobs`) and 9m (X164-F6, SDR `n_jobs`). The point memory
preflight (A4) follows them; it is no audit finding.

### 12.1 B2a: mediation builds one design buffer per block set (X162-F2)

**Measured** (main `5535a74b`, X162's route `rows/X136/X162-scale/mediation_route.py`, natural
effects, five continuous mediators, 10 folds, n = 100,000, p = 100, L0): harness peak 1.54 GB,
3.6 designs above the data (unchanged from X162's 3.63). A tracemalloc probe
(`/tmp/x136c/medprobe.py`, scratch) puts the peak in the static targeting
(`_mediation_targeting.py:549-576`): the observed design `[A | W]` (1 design) and two
`at_control` designs `[A* | W]` at once (line 555: the previous block's design is still bound
while the next is built), 3.0 designs from `arm_design`'s `np.column_stack`
(`_mediation_nuisance.py:180-182`), then each fold's training gather and the learner. The nuisance
fits (`fit_fold`, `_mediation_nuisance.py:218-312`) build a new `[A | blocks]` design per arm and
per role in the same way, and keep `mw` bound for the whole fold. Every one of these designs
differs from the others of its block set only in the treatment-indicator columns.

**Change (exact).** An `_ArmDesign` in `_mediation_nuisance.py` holds one buffer
`[treatment block | *blocks]`, built once by `arm_design` itself so its dtype and memory order
(Fortran, since B1's covariates are F-ordered) are main's; a C-ordered buffer with the same values
moved the fits' last bits (review 6, finding 1). With a confounder, `at(codes, lead=level)` also
writes the z-level column. `at(codes)` writes `data.treatment_block(codes)` into the leading columns and
returns the buffer, so its bytes equal `arm_design(data, codes, *blocks)` exactly. Each site
that builds several `arm_design`s over the same blocks takes one `_ArmDesign` instead:
`fit_fold` (q at `[A | W]`, r and b at `[A | (Z) | M | W]`, u at `[A | W]`), `predict_u`,
`fit_incremental_pseudo`, and the static targeting (observed and `at_control` from one buffer:
set observed, gather the training rows, set control, predict, set observed, predict).
`fit_learner` trains on `design[rows]`, a copy, so a later `at()` cannot reach a fitted model;
no prediction call keeps its input, and the observed targeting prediction is copied before the
buffer moves. The docstring states the contract: no learner keeps or writes its input, the buffer
is not thread-safe, and mediation refuses `n_jobs`. `mw` is released (`del`) after `h` is predicted. `arm_design`
stays for single uses (`_learner_families.py:770`).

Expected: the static fit's peak from 3.6 to about 2.6 designs (one buffer, one training gather,
the kept per-fold nuisances), so 1M x 100 extrapolates to about 7.35 GB against X162-F2's 8 GB
line (about 8% margin; review 6, finding 3). Measured on the branch: 2.58 designs at 100,000 x 100
with L0 (main 3.63). The next lever, if the ladder misses, is the kept views and out-of-fold
arrays (about 0.5 designs).

**Acceptance (PR body).** The X162-F2 n ladder (10,000 to 300,000) with its slope and the 1M x 100
extrapolation, R0, R1 (CatBoost, about 30 minutes) and the other three R0 cells, all rerun in the
cloud on the branch.

**Tests** (`tests/unit/test_mediation_design_buffer.py`, library tier): `_ArmDesign.at` equals
`arm_design` byte for byte on binary and three-arm treatments, with and without a confounder,
after any sequence of `at` calls; natural, interventional and incremental fits (with and
without a confounder, cross-fitted and in-sample) give `to_frame()` rows, influence curves and
per-fold views identical to main's, checked against an in-session reference that builds a fresh `arm_design` per
call (review 6, finding 4); main's point design is F-ordered; mutants (a C-ordered buffer, an
`at` that skips the level write) change the fit; a traced-peak bound on an 8,000 x 400 fit with
prior-only learners (under 2.85 designs and at least 0.75 below the fresh path; measured 2.39
against 3.28). At p = 100 the per-row nuisance vectors, not the design, set the peak, so the
test is wide. The existing mutation anchors in `test_mediation_crossfit.py` stay. The
existing mediation tests run unchanged. Study moved: none (every learner input is the same bytes).


### 12.2 B2b: `n_jobs` copies of fold jobs (9e, 9m): closed as a documented cost

Measured (main `5535a74b`, harness PSS, L0): LTMLE `n_jobs=1` 1.81 designs above the data,
`n_jobs=4` 11.24 at 100k (5.8 data-scaled designs from the 100k and 300k cells, the rest about
170 MB per worker); SDR repeated outcome 6.16 and 30.47. `map_parallel` hands the panel to
workers as read-only memmaps (`/dev/shm` growth 0.13 to 0.43 GB, one copy), and each concurrent
fold job holds its own working set, the same as a serial fit's. So `n_jobs=k` holds about k
serial working sets plus the workers, and no library copy is left to remove. Eric (card,
2026-12-15) accepted this as the documented cost of a user-chosen `n_jobs`, as for X150-F8; the
guide's `n_jobs` paragraph gains the per-worker cost (in #1161). 9e and 9m close when #1161
merges.

### 12.3 B3: a memory preflight on point-treatment fits (A4) (rev 9, per plan review 7)

**Gap.** A point-treatment fit refuses `max_memory_bytes=` outside a continuous-dose MSM
(`TMLE._resolve_estimands_for_data`, `tmle.py:5514`), and an oversize fit dies mid-run with no
statement of its cost. This is the scaling review's "no byte preflight" chokepoint; it is no
audit finding.

**Calibration so far** (main `85c8b395`, harness route `point_tmle`, binary treatment, 10 folds,
L0; records `rows/X136/A4-calibration/`; `n_jobs=1` cells are RSS, the `n_jobs=4` cell is PSS
over the process tree):

| cell | above data GB | designs (284.8 MB at 100k) |
| --- | --- | --- |
| n 30k / 100k (two records) / 300k, `n_jobs=1`, L0 | 0.08 / 0.30, 0.30 / 0.81 | 0.92 / 1.05-1.07 / 0.95 |
| 100k, `n_jobs=4`, L0 | 2.21 | 7.74: 4 gathers 3.6, `/dev/shm` 1.0, 4 workers at about 224 MB, 3.1 |
| 100k, `n_jobs=1`, L1 CatBoost | 0.54 | 1.90 |

**Where the guard runs (review 7, finding 1).** Once, from `TMLE._fit_prepared` (the single entry
of `fit` and `_fit_levels`), as the last step before `_nuisances`, after the configuration
refusals and the fold draw. `refit`, `_bootstrap_point_estimates`, the jackknife and replicate
refits, `two_phase`'s design passes, refuter and assessment refits, and
`_refit_configuration_refusal` never run it, so no nested refusal can be swallowed into a failed
refit or a dropped replicate, and replay and assessment stay machine-independent. The check
draws no random number. `planned_fits` shows the prediction as a preview line and never refuses.

**Prediction (findings 2, 3, 5).** A frozen counts record (n, train rows, widths, keys, repeats,
`delta`/intermediate, bootstrap B, cluster count, effective jobs, backend, band on or off) feeds
`point_fit_memory(counts)` in a shared module (`estimators/_memory.py`), which also takes
`band_bytes`, `training_rows` and `WORKER_BYTES` from the longitudinal guard (moved there, not
copied). The prediction is `MARGIN x max(nuisance phase, band phase)`:

- nuisance phase = `held + k x gather + shared + workers + c_vec x 8n + msm`:
  - `held`: one `[A | W]` design while a whole mechanism design is live (`delta=` or an
    intermediate);
  - `gather = 8 x train_rows x width`, `train_rows` the largest training fold (n in sample and
    with clusters), `width` the larger of the outcome and mechanism widths;
  - `k = min(effective jobs, folds)` (1 in sample);
  - `shared`: with a process backend and `k > 1`, the memmapped copies (1 design, 3 with `delta=`
    or an intermediate); zero under the threading backend, read from joblib's active backend;
  - `workers = k x WORKER_BYTES` on a process backend;
  - `c_vec x 8n`: the per-key fold predictions and the kept per-repeat estimates and nuisances;
  - `msm`: `continuous_msm_memory(...) x copies` on a continuous-dose MSM, summed here (the phases
    overlap), with one refusal naming both parts; `refuse_continuous_msm_memory` becomes the
    term's source, not a second check;
  - bootstrap: `min(j, B) x (data copy + min(j, F) x gather)` plus workers; cluster jackknife:
    `min(j, G) x (subset copy + gather)`.
- band phase = `band_bytes + c_vec x 8n`.

`MARGIN` and `FACTOR` are read off the records by a generator script (as
`tests/diagnostics/x106_j2d_memory/generate.py` does), and a test checks the literals.

**Calibration cells to add** (cloud, harness, L0 unless named): 300k `n_jobs=4`; 100k
`n_jobs=2`; `delta=` at `n_jobs=1` and 4; bootstrap B = 4 at `n_jobs=4`; an intermediate cell;
one default-library cell at 100k x 100 `n_jobs=1` (its ratio to the prediction is reported; an
allowance is added only above 2, finding 6b). A brief goes to a Sonnet runner if the cells pass
an hour.

**Scope (finding 4).** A class flag `_point_memory_guard` on `TMLE` (False on `CTMLE`,
`RieszTMLE`, `AdaptiveIPTW`). `_resolve_estimands_for_data` keeps refusing an explicit budget
when the flag is false or the composition is out of scope, naming it:

| route | after B3 |
| --- | --- |
| `TMLE`, scalar binary or categorical treatment; cross-fitted or in sample; repeats; fold targeting; strata; clusters; `delta=`; intermediate; bootstrap; jackknife | guarded |
| `TMLE` with a continuous-dose MSM | guarded, MSM term summed |
| `TMLE` with a continuous treatment (density) or a policy | guarded for the gathers; the binned-density check reads the budget (threaded into `_density_checks`) |
| `TMLE` with a vector treatment or `learned_rule=` | explicit budget refused by name; the always-on check skipped |
| `DRTMLE` without `evaluation=`, not foldwise | guarded if one measured cell agrees, otherwise refused |
| `CTMLE`, `RieszTMLE`, EP, `AdaptiveIPTW`, ATMLE | refuse as now (CTMLE text at `ctmle.py:875-878` updated) |
| `DoseResponseTMLE`, mediation | unchanged; the check is not put inside `fit_nuisances` |

**Defaults (finding 6).** Always on at the outermost fit (budget = memory available now), with
`max_memory_bytes=` as the escape hatch; the guide notes that some hosts under-report reclaimable
memory and that warm loky workers are counted again (conservative). No allowance for user
learners.

**Error (finding 7).** `PointMemoryError(MethodConfigurationError)` with `predicted` and
`budget`, `RefusalReason.INVALID_DECLARATION`, and a shared sentence for the refusal and the
preview: it counts the arrays the fit holds; a learner's own working memory, the default
library's included, is not counted, so a fit that passes can still run out of memory.

**Tests (finding 8).** Traced peak <= prediction <= `FACTOR` x traced peak on 20,000 x 400 cells
(binary, three arms, in sample, `delta=`, intermediate, `repeats=2`, strata, clusters) and one
20,000 x 10 cell where band and vectors set the peak; a counting learner (outcome, treatment and
missingness) sees zero fits one byte below the prediction and fits one byte above; hand-computed
golden predictions and mutants (no `held`, n/F rows, no `k`, no band, no shared copy) each break
a golden value or a bound; exactly one check per `fit`, zero from every nested path, and with
`available_memory` patched low after the outer check a jackknife and a bootstrap fit return the
unpatched intervals; budget threading into the density check and the MSM sum; each out-of-scope
engine and composition refuses by name; `available_memory` `None` checks nothing. Library tier;
the module joins `tests/docs_map.py`.

**Docs (finding 9).** `run-time-and-memory.md` "Set a memory limit" (the point fit, what it
counts, what it leaves out, the engines that still refuse); `settings.md` `max_memory_bytes` row;
`memory_budget_refusal`'s list; a "Memory" section in the point-TMLE technical reference with the
formula, constants and calibration records. Study moved: none (the check consumes no RNG and sits
outside `_preflight_fit_configuration`).

### 12.4 C: a saved result stores the data once (Eric 2026-12-16)

**Measured.** `CausalStudy.__init__` keeps the caller's whole input frame as `_source` beside the
prepared data. Its only reader is `IdentifiedEffect._external_score` (`assess_score` and
`targeting_curve` with `score_kind="external"`). `result.save()` pickles the identified effect
and so the study, so a 41 MB frame gives an 82 MB file: the data is stored twice.

**Decision (Eric).** The study keeps only the frame's columns that the design does not use, so
a saved result stores the data once and no feature is lost.

**Change (after implementation review 7).** `_source` holds the unused columns of a pandas or
polars input to a `PointTreatment` study (pandas: a copy of only those columns), or `None` when
every column is used, the input is already prepared, or the design is another one (nothing else
reads `_source`; trial and mediation studies cannot take an external score). The used columns are
the columns the design names in a role, replicate and case-control declarations included, except
`phase_one=` columns and known `treatment_probabilities=` columns, which stay usable as a score.
A score that names an adjustment column is read from the prepared covariates, bit-identical to
main (a duplicate reads its twin; a phase-two-only column asks the user to name it in
`phase_one=` if recorded on every row); the outcome, treatment, weights and other roles are
refused by name, since a score computed from adjustment columns cannot be one of them.

**Tests (library tier).** A saved point result on a 20,000 x 50 numeric frame is under 1.3x the
frame's bytes (main about 2x), with a deliberate-mutation control that keeps the whole frame and
fails the bound; the existing external-score tests stay green; polars input; a frame with no
unused column keeps none and names that in the error; adjustment columns (float, int, bool) as
the score; another role refused; a structural test classifies every `PointTreatment` field; the
phase-one, known-probability, trial and mediation cases.

## 9. Open questions

1. Answered (Eric 2026-12-06 8:41 PM PT): (a), documented cost of a user-chosen setting. Was: How X150-F8 closes (Eric). Its own cell reads 10.6-10.7 designs on the default process pool
   after A1 and 7.6-8.0 on threads; the floor is the four fits' own copies. Options: (a) accept
   the documented cost, amending the audit plan's reading for a user-chosen `n_jobs` with a
   learner that holds its own copy; (b) run fold jobs on threads by default when every learner
   of the fit is an exact CatBoost, LightGBM or XGBoost class (sits at the line, same wall time);
   (c) keep F8 open. Recommended: (a), with the docs change; the cheaper setting for these
   learners is their own threads at `n_jobs=1` (2 designs, same wall time).
2. Thread default for every learner: rejected (default library 2.7 to 3.4 times slower).
3. Answered by review 3 (finding 4): yes, inside A2 (A2.4). Was: should the default library's forests follow `threads_per_fit` instead of a fixed
   `n_jobs=1`? Recommended: yes, `n_jobs=None` unless `threads_per_fit` is set, since a fixed one
   is an assumed configuration; but it changes forest run time, not results (scikit-learn forests
   are thread-count invariant given `random_state`), so it can follow in Part B if the review
   prefers.
