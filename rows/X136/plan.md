# X136 plan: parallel nuisance fits memory, covariate copies, preflight and saved size

Rev 1, 2026-12-07. Base: cleverly-tmle main `b6eec15a`. Harness: plans `3a6d3ab`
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
- A2. **`W` shared with the workers instead of copied.** When a fit's fold jobs go to a process
  backend (`n_jobs != 1` and joblib's active backend does not share memory), the point engine
  places the covariates the jobs read in one named shared-memory file for the duration of the
  fit and drops the heap copy, so joblib forwards the file by name (it does so for an
  `np.memmap`: measured, 0 bytes of `/dev/shm` growth for a 284 MB memmap closed over by four
  loky tasks) instead of dumping a second copy. Design detail in section 4; this is the most
  intricate part and the review should weigh it against stopping at A1 (open question 1).
- A3. **Docs.** `docs/user-guide/run-time-and-memory.md`, "Use more cores": each job holds its own
  copy of the training rows and the learner's working memory, so memory grows with `n_jobs`;
  with a learner that runs its own threads (CatBoost, LightGBM, XGBoost) set its threads instead
  of `n_jobs`; with a learner that releases the GIL, `joblib.parallel_config(backend="threading")`
  runs the jobs as threads with the same results and no per-process copies. The "Set a memory
  limit" section then names the point route (A4).
- A4. **Memory preflight on point estimators** (scope chokepoint "no byte preflight"):
  `Runtime(max_memory_bytes=)` is refused on a point fit today (`methods.py`,
  `memory_budget_refusal`). Accept it there and check, before any learner runs, the library's own
  bytes (the design blocks held, plus `min(n_jobs, folds)` training gathers) against it and
  against available memory (`utils/memory.py`), refusing with a `MemoryBudgetError` that names
  the parts and the settings that lower them (`n_jobs`, folds). The estimate excludes the
  learner's own working set, which the library does not know (nuisance-learner policy), and the
  message says so.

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

## 4. Code (A1, A2, A4)

- `data/causal_data.py:247-332` `RowDesign`: accept `level` as `float | ndarray | None`; `rows`
  appends `level[index]` for an array. Add `shape` and `dtype` properties (callers read
  `design.shape[1]`: `learner_for_rows(learner, rows, design.shape[1])` at `_nuisance.py:1425`).
  `__reduce__` keeps the broadcast-row shortcut and sends arrays as they are.
- `data/causal_data.py` new `observed_rows(...)`: the same validation as `treatment_design`
  (`:1480-1511`), returning `RowDesign(treatment_block(codes), covariates, intermediate)`; vector
  treatments use `component_design()` as the block.
- `estimators/_nuisance.py:1688` `fit_on_rows`: `_design_rows(design, rows)` instead of
  `design[rows]`; type `Design`. `cross_fit_predictions` (`:1201`) types `design: Design`.
  Every other caller of `cross_fit_predictions` keeps passing an ndarray, which `_design_rows`
  returns as `design[rows]` exactly as now.
- `_nuisance.py:3156`, `:3976`: `outcome_design = data.observed_rows(...)`. Read every later use
  of `outcome_design` in those functions (`:3276`, `:4060`, the companion and by-arm branches)
  and keep an ndarray where a consumer needs the whole matrix (built once there with
  `_design_rows(design, None)`, which is what exists today).
- A2, new `utils/shared.py`: `shared_copy(array, folder) -> ndarray`, which writes `array` into an
  `np.memmap` in a fit-scoped temporary folder (joblib's choice of folder: `JOBLIB_TEMP_FOLDER`,
  else `/dev/shm` when it has room, else the system temp folder) and returns a plain `ndarray`
  view whose base is the memmap (so results never carry an `np.memmap` type, and joblib's
  `has_shareable_memory` still forwards it by name); and `shared_fit(n_jobs)`, a context manager
  that is a no-op unless the jobs go to a process backend
  (`joblib.parallel.get_active_backend()`; a backend whose `supports_sharedmem` is true is
  threads), and otherwise owns the folder and removes it on exit (POSIX keeps the parent's mapping
  valid after the unlink; on Windows the removal is deferred to the last mapping's release, as
  joblib's own memmapping folder does). The point engine enters it around the nuisance fits and
  moves the study's encoded covariates into it for the fit: the engine writes `W` into the shared
  file, points the fit's `CausalData` at the shared view (a `dataclasses.replace`-style copy of the
  data object, never a mutation of the user's), and releases its own heap reference. The heap
  array is freed only when nothing else holds it; the study's `CausalData` does, so the move is
  done on the study's ingestion product, which the study then reads from the shared view too for
  the fit's duration and gets back as a heap array afterwards (open question 1 weighs this).
- A4: `methods.py` `memory_budget_refusal` stops refusing point routes; the point engine computes
  the estimate in a small `estimators/_point_memory.py` from `n`, design width, folds and
  `n_jobs`, using `utils.memory.available_memory` and the existing `MemoryBudgetError`.

## 5. Tests

- Equivalence witnesses (results byte-identical): a point TMLE at n = 600 with a deterministic
  learner, `to_frame()` and the fold predictions equal across `n_jobs = 1`, `n_jobs = 2` (loky)
  and `n_jobs = 2` under `parallel_config(backend="threading")`, for a binary treatment, a
  three-arm treatment with `missing_as` filled rows, a continuous outcome, and an intermediate
  (`include_intermediate=True`), plus the in-sample route.
- `RowDesign` unit tests: `observed_rows(...).rows(idx)` equals `treatment_design(...)[idx]` with
  `np.array_equal` on random index sets, the full index, an empty index, with and without the
  intermediate column and the `missing_as` fill. Mutation control: a `RowDesign` whose
  intermediate column is dropped or whose block order is swapped fails the test (the witness has
  a nonzero intermediate and a treatment column distinct from every covariate).
- Memory witnesses (A1, A2), in the fast tier with a small design, asserted on bytes, not RSS: the
  outcome step's `cross_fit_predictions` receives no `(n, p+1)` ndarray (a spy on its `design`
  argument), and under a process backend the closed-over covariates satisfy
  `joblib`'s `has_shareable_memory` (so they are forwarded, not dumped), and the shared folder is
  gone after the fit, including after a learner raises mid-fit.
- A4: a point fit with `max_memory_bytes` below the estimate refuses before any learner call (a
  counting learner records zero fits) and names `n_jobs`; one above it fits. The estimate's
  gather term scales with `min(n_jobs, folds)` (two values checked).
- Targeted runs only (project rule): the new tests, `tests/unit/test_counterfactual_row_designs.py`,
  the point TMLE unit modules that cover intermediate, missing-treatment and in-sample routes, and
  the memory-guard modules. CI runs the rest.

## 6. Studies, plots and assessment

No study: no result-determining change (the witnesses above check identity). Plots, refutations,
sensitivity and validation operations are unchanged: they read the same nuisance values. No new
result class, estimator, target, estimand or support key.

Before and after measurements with the harness, which are the comparison plan's improvement
reading, not a study: the table of section 1 at R0 and R1s, plus X150's own `R1-jobs4-ate.json`
and its `n_jobs=1` R1 cell (500 iterations) after the change. Improvement threshold: at R1 with
`n_jobs=4`, `/dev/shm` growth 0 (A1 + A2) or 1 design (A1 alone), the peak down by at least the
removed designs, wall time within noise of before; at `n_jobs=1`, the peak down by about 1
design.

## 7. Docs

`docs/user-guide/run-time-and-memory.md` ("Use more cores", "Set a memory limit"),
`docs/user-guide/settings.md` where it lists `max_memory_bytes` readers, the `Runtime` docstring.
Roadmap: X136 stays until Parts B and C land.

## 8. Order

A1, then A2 on top of it, A3 and A4 in the same PR; measurements after each of A1 and A2 so the
gain of each is recorded. Then the X150-F8 reading (open question 2). Parts B and C follow in
their own PRs with plan rev 2.

## 9. Open questions

1. A2's cost against its gain: it removes the last design from `/dev/shm` under a process
   backend, but needs a fit-scoped shared file and a `CausalData` whose `W` lives there. If the
   review judges the ownership rule unsafe (a caller's own reference to `W` keeps the heap copy
   alive, so the shared copy would then add a design rather than move one), the recommendation is
   to build the shared `W` only when the engine owns the only reference (the study's encoded
   covariates, which a user does not hold), and otherwise skip A2 for that fit. Recommended: ship
   A2 with that rule.
2. How X150-F8 closes. After A1 and A2, R1 at `n_jobs=4` is expected near the thread figure, about
   8.5-9 designs, of which about 4 designs are four CatBoost working sets: the learner's own
   memory, which the nuisance-learner policy leaves to the user. The library's own share (the L0
   cell) is expected near 4-5 designs. Recommended reading: F8 closes when the L0 cell at
   `n_jobs=4` is under 8 designs with no `/dev/shm` copy, the run-time page states the per-job
   cost and the thread option, and the A4 preflight counts the library's share; the R1 figure is
   recorded as the learner's working sets, not lowered by changing the threshold. This is Eric's
   call, because the audit plan reads a user-chosen setting with the learner included.
3. A thread default for fold fits: rejected (section 1 item 3), unless the review knows a reliable
   way to tell a GIL-releasing learner.
