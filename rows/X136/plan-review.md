# X136 plan review (rev 1)

**Verdict: amend then implement.** A1 is sound and equivalence-safe as specified. A2 should be dropped.
The F8 closure reading and one memory witness must be rewritten before implementation starts.

- Plans commit read: `a5eae35` (branch `claude/project-thread-8jhxx3`; plan rev 1 is `ef23cd4`).
  Code: cleverly-tmle `b6eec15a`. joblib 1.6.0, NumPy 2.5.4 (`.venv`).
- Counts: blocker 3, major 4, minor 7, nit 2.
- Scratch for the checks below: `/tmp/x136-review` (deleted after the review; outputs are quoted here).

## Verified plan claims

| claim | verdict |
| --- | --- |
| `fit_on_rows` at `_nuisance.py:1688-1717` gathers `design[rows]` | confirmed (`:1688`, gather at `:1716`) |
| `_design_rows` at `:1653-1661` | confirmed |
| `run_fold` at `:1494-1516` runs through `map_parallel` | confirmed (`map_parallel(run_fold, ...)` at `:1516`) |
| `map_parallel` at `utils/parallel.py:130` | confirmed (def at `:128`) |
| outcome design `data.treatment_design(...)` at `:3156`, `np.hstack` at `causal_data.py:1511` | confirmed |
| `RowDesign` at `causal_data.py:247-286`, `counterfactual_rows` at `:1606-1650` | confirmed |
| `learner_for_rows(learner, rows, design.shape[1])` at `:1425` | confirmed at `:1421` |
| "the in-sample route at `:3976`" | **wrong**: `:3976` is `fit_inner_designs` (DRTMLE foldwise reduced construction, def `:3915`); see finding 4 |
| "`cross_fit_predictions` ... the outcome step" | **wrong**: the outcome step calls `cross_fit_companion` (`:3274`); see finding 1 |
| RowDesign "gains `shape`" | already has `shape` (`causal_data.py:286-293`); finding 8 |
| "the existing `MemoryBudgetError`" | **does not exist** (`grep -rn MemoryBudgetError src/` → no hits); finding 5 |
| `Runtime(max_memory_bytes=)` refused on a point fit | confirmed: `methods.py:1860-1863` (`TMLEMethod.estimator_kwargs`), and Riesz at `:3990-3993` |
| R0 n_jobs=4 `/dev/shm` growth 0.57 GB = 2.0 designs | reproduced: `shm_peak_growth` 568,877,056 B, `design_bytes` 284,800,000 |
| R0 n_jobs=4 peak 6.9-7.8 designs | not reproduced in range: 7.99 (cold), 8.54, 7.64 (warm); see finding 6 |
| R0 n_jobs=1 peak 1.17 designs | not reproduced: 1.58, 1.59, 1.59 (X150 read 2.2 at the same cell); finding 6 |
| `design[rows]` and `hstack([A[rows], W[rows]])` agree byte for byte and in memory order | confirmed for C and F covariates (check below) |
| joblib forwards a memmap-backed plain-ndarray view by name | confirmed (`has_shareable_memory` True; `_memmapping_reducer.py:428-432`) |
| outcome-step consumers of `outcome_design`: only `designs["observed"]` (`:3187`) and the `cross_fit_companion` call (`:3274-3276`); by-arm (`_fit_outcome_by_arm`), companion (`companion.treatment_design()`), fold plug-in rules (counterfactual keys) and dose-response nodes (`_design_rows` inside `predict_all`) do not read it whole | confirmed. A1 breaks none of them. CTMLE (`ctmle.py:3934`, `:5293`), reduced, mediation and the other `treatment_design()` callers keep their own ndarrays |

Order and equivalence check (the gather the A1 change replaces):

```
$ .venv/bin/python -c "... W C or F, A (n,1); D=np.hstack([A,W]); g1=D[idx]; g2=np.hstack([A[idx],W[idx]]) ..."
2.5.4 1.6.0
C full True False gather True False blocks True False True
F full False True gather True False blocks True False True
```

Both gathers are C-contiguous and equal for either covariate order. With `None`, the full design
takes the covariates' order, as it does today.

## Findings

### 1. Blocker: the A1 memory witness spies on a function the outcome step does not call

Evidence: plan section 5 says "the outcome step's `cross_fit_predictions` receives no `(n, p+1)`
ndarray (a spy on its `design` argument)". The outcome step calls `cross_fit_companion`
(`_nuisance.py:3274`). `cross_fit_predictions` (`:1201`) is a wrapper that the propensity,
missingness and intermediate steps use. A spy on it never sees the outcome design, so the
assertion passes on main without the fix.

Remediation: spy on `cross_fit_companion`, and on `fit_on_rows`, which `fit` reaches at `:1422`.
Assert that the outcome call happened (call count ≥ 1, identified by `kept_as` role or by the
target), that its `design` is a `RowDesign`, and that no ndarray with `n` rows and `p+1` (or
`p+2` with the intermediate) columns reached either function during the outcome step. Run the
spy on main once and record that it fails there (deliberate-mutation control). Also add a byte
witness, as the plan promises "asserted on bytes": a `tracemalloc` peak bound on the outcome step
at `n_jobs=1` on a small design. The peak must stay below `[A,W]` plus one training gather, and on
main it exceeds that bound.

### 2. Blocker: the proposed F8 closure changes the cell, and the new gate passes without the fix

Evidence: X150-F8 is a breach on the R1 cell (CatBoost, `n_jobs=4`, 10.5 designs). Open question
2 would close it when "the L0 cell at `n_jobs=4` is under 8 designs". The plan measured that
cell before any fix at 6.9-7.8 designs (section 1 table). This review measured it at 7.99, 8.54
and 7.64:

```
$ python -m harness cell /tmp/x136-review/r0j4.json --out /tmp/x136-review/r0j4   # L0, n_jobs=4, repeats 2
x136rev-R0-j4: completed LOADED wall=4.9s learner=1.1s overhead=3.8s peak=2.80GB fits=20 planned=20
per fit (designs above data): 7.99 (cold), 8.54, 7.64; shm_peak_growth 568877056
```

The criterion therefore passes or fails on noise, whatever the code does. Audit README section 6
says "no threshold, floor, margin, law or cell changes to make a check pass", and section 4 says
"a later plan review may amend [thresholds], a row may not". Swapping R1 for L0 changes the cell.
Excluding the learner's working sets changes the threshold. A row may do neither. Calling it
"Eric's call" does not make it honest while the plan recommends that reading.

Remediation: F8 is re-read on its own cell, X150's `R1-jobs4-ate.json`, after the fix. If the
cell stays above 8 designs, F8 stays open and goes to Eric with three explicit choices:

1. An audit-plan amendment through a plan review of the audit plan. For example, read
   user-chosen `n_jobs` cells net of the learner's measured per-fit working set. The amendment
   applies to every row and is declared before the re-run.
2. A route that can actually get under 8 designs (open question 2 below).
3. Accept the breach as a documented cost.

State in the plan that the L0 figure is supporting evidence, not a closure gate.

### 3. Blocker: A2 is unsafe as designed and does not free the heap copy in ordinary use. Drop it

Evidence:

- **Workers can write the shared covariates, and the parent sees the write.** joblib rebuilds a
  forwarded memmap with the parent's mode and turns `w+` into `r+` (`_memmapping_reducer.py:253-255`,
  `_reduce_memmap_backed` passes `m.mode` at `:332`). Today's joblib dumps open read-only
  (`mmap_mode="r"`). Probe (`/tmp/x136-review/a2probe.py`, 200,000 x 10 memmap in `/dev/shm`,
  `np.asarray(m)` view, two loky tasks write `x[0, 0] = 99`):

  ```
  type ndarray shareable True
  worker write: ['wrote', 'wrote'] parent sees 99.0
  ```

  A learner or helper that writes into its input in place would then silently change the parent's
  data and later results. Today that cannot happen.
- **A view that outlives the folder breaks every later process-parallel call.** The same probe,
  after `shutil.rmtree` of the folder, closes over the view in a new `Parallel(n_jobs=2)`:

  ```
  after unlink: BrokenProcessPool A task has failed to un-serialize. ...
  ```

  The plan swaps a `dataclasses.replace` copy of `CausalData` into the fit. Anything the fit
  builds from that copy carries memmap-backed arrays past the context: `result.data`, a
  `CompanionEstimates.data`, kept RowDesigns, the study's `_data` during the fit. A later
  `n_jobs>1` refutation, sensitivity analysis, bootstrap or refit then breaks. The plan's
  "results never carry an `np.memmap` type" does not prevent this: the reducer walks `.base`.
- **The heap copy usually survives anyway.** `CausalStudy.data` is public (`study.py:6956`
  returns `self._data`). Every earlier result of the same study refers to the same `CausalData`.
  So the heap `W` usually has other owners, and A2 then adds a design rather than moving one.
  Open question 1 concedes this. A rule like "only when the engine owns the only reference"
  needs `sys.getrefcount`-style inspection, which is fragile and CPython-specific.
- Windows cleanup "as joblib's own memmapping folder does" relies on loky's private
  `resource_tracker`. A Docker `/dev/shm` (64 MB by default) sends the file to disk, which the plan
  does not measure.
- Gain: one design (285 MB at R0/R1) of `/dev/shm` under a process backend. That does not bring R1
  under 8 designs (open question 2 below), and the threading backend already removes it for
  users who choose it.

Remediation: drop A2 from Part A. Remove `utils/shared.py`, the A2 witnesses and the "0 (A1 + A2)"
improvement target. If it comes back later, it needs its own plan: W kept in a read-only (`r`)
mapping for the study's whole lifetime, owned by the study, never unlinked under a live
reference, and witnesses that no array reachable from a result is memmap-backed and that a
following `n_jobs=2` call on the result works.

### 4. Major: `:3976` is `fit_inner_designs` (DRTMLE foldwise), and no witness covers it

Evidence: `_nuisance.py:3915` `def fit_inner_designs`. `:3976` builds `outcome_design` for the
leave-two-out refits, with `companion_designs={name: _design_rows(matrix, own) ...}` (`:4066`)
and `only=later`. The plan calls this "the in-sample route". Its witness list covers the
single-fold path of `fit_nuisances` instead, which does not pass through `:3976`.

Remediation: name the site correctly. Add a witness: DRTMLE with `reduced_crossfit="foldwise"`
(≥ 3 folds), `to_frame()` and the inner slabs equal across `n_jobs=1`, loky `n_jobs=2` and
threading. Keep the in-sample `fit_nuisances` witness as well (`folds.is_single`, `predict_all(model,
None)` → `RowDesign.rows(None)`).

### 5. Major: A4's estimate is not "the library's own bytes", and its error class does not exist

Evidence:

- No `MemoryBudgetError` exists. The shared helper is `utils/memory.py:237`
  `check_memory_budget`, which raises `MethodConfigurationError`. The longitudinal guard raises
  `LongitudinalMemoryError`. The harness labels a refusal `memory_guarded` only for
  `LongitudinalMemoryError` and `ContinuousSurvivalMemoryError` (`harness/worker.py:60`), so a
  point refusal would read `rejected`.
- `check_memory_budget` predicts "what the guarded stage adds above the arrays already held"
  (`memory.py:244-246`). The plan counts "the design blocks held", which mixes the two
  conventions.
- Under a process backend the library also adds the `/dev/shm` dump of `W` (1 design after A1:
  measured 2.0 designs today) and one interpreter per worker. The longitudinal guard calibrates
  that cost as `WORKER_BYTES` = 240 MiB plus `HELPER_BYTES` (`_memory_guard.py:425-426`). Omitting
  both understates the library's share at exactly the setting F8 is about.
- `min(n_jobs, folds)` is wrong for `n_jobs=-1`. `_memory_guard.effective_jobs` (`:1617`) exists
  for this.
- The estimate is never checked against a measurement. The longitudinal guard states a bound
  factor and is calibrated against `tracemalloc`.

An estimate that leaves out the learner is consistent with the existing guards: both state that
they exclude it (`run-time-and-memory.md` "Each check counts the arrays the fit itself holds";
`_memory_guard.py` docstring). It is honest when it says so and is a true lower bound. Excluding
the shm copy and the workers makes it not a bound on the library's own share.

Remediation:

- Count the additions: `min(effective_jobs, folds)` training gathers, plus the held-out
  prediction arrays, plus, under a process backend, one `W` in shared memory and
  `effective_jobs * WORKER_BYTES + HELPER_BYTES`.
- Reuse `check_memory_budget` (or its message form) so the refusal reads like the curve's.
- Add one harness check that the estimate is at or below the measured L0 peak at R0 for
  `n_jobs` 1 and 4, and state the ratio.
- Either add a named error class and add it to the harness's `memory_guarded` list, or keep
  `MethodConfigurationError` and say so.

### 6. Major: before and after readings are not comparable across sessions, and the `n_jobs=1` target is implausible

Evidence: the same R0 `n_jobs=1` cell read 1.17 designs (plan), 2.2 (X150) and 1.58-1.59 (this
review):

```
$ python -m harness cell /tmp/x136-review/r0j1.json --out /tmp/x136-review/r0j1   # L0, n_jobs=1, repeats 2
x136rev-R0-j1: completed LOADED wall=7.1s learner=0.9s overhead=6.2s peak=1.16GB fits=20 planned=20
per fit: 1.58, 1.59, 1.59 designs above data (rss); load loaded=True (other processes 1.43 cores)
```

The spread between sessions (about 1 design) is as large as the improvement section 6 promises.
The plan's own `tracemalloc` reading is one training gather of 0.93 designs plus the persistent
`[A,W]`, so a peak of 1.17 cannot fall "by about 1 design".

Remediation: run each before/after pair in one session, interleaved (main, branch, main, branch),
with the load check quiet, and report the difference. State the expected `n_jobs=1` change from the
`tracemalloc` arithmetic, with the outcome step's traced peak before and after. Do not use the
RSS figure from another session.

### 7. Major: A4's scope across the point estimators is undefined

Evidence: the point refusal at `methods.py:1860-1863` sits in `TMLEMethod.estimator_kwargs`. It
therefore covers every point subclass: EP, CTMLE, DRTMLE, AdaptiveIPTW, AdaptiveTMLE and the
baselines (`methods.py:1924-3509`). Riesz refuses separately at `:3990`.
`memory_budget_refusal`'s text names the guarded fits (`:1435`) and is reused for
SurvivalCTMLE/DRTMLE (`:2269`, `:2432`, `collaborative.py:1813`, `drift.py:1721`). CTMLE builds
its own designs (`ctmle.py:3934`, `:5293`) and mediation has its own engine, so a preflight in
`fit_nuisances` does not run for them. Accepting the keyword there would make it a silent no-op,
which project rules forbid.

Remediation: list the estimators that run the point preflight (those whose nuisances go through
`fit_nuisances`). Accept `max_memory_bytes` only for them. Keep refusing the rest, and update
`memory_budget_refusal`'s list of guarded fits. Update `docs/technical-reference/scope-and-refusals.md:812`,
the expectation at `tests/unit/test_method_engine_options.py:459` ("runs no memory guard" for a
point fit), `docs/user-guide/settings.md:158` (its "over time, exact times" column) and the
`Runtime` docstring (`methods.py:1076-1083`).

### 8. Minor: `RowDesign.shape` already exists

`causal_data.py:286-293`. Only `dtype` and the array-valued `level` are new. With an array
level, `__reduce__`'s broadcast branch must pass the array through. Add a pickling round-trip
test for an array level.

### 9. Minor: other `[A,W]` copies stay alive through the outcome step

`missingness_design` (`:3081-3083`) and `intermediate_design` (`:3116`) are locals of
`fit_nuisances`. They stay alive through the outcome step on fits with missing outcomes or an
intermediate, so "the persistent `[A, W]` copy goes ... in every fit" is false there. Either
`del` them after their step (a free, result-neutral change), or limit the claim to fits without
them.

### 10. Minor: vector treatments

`observed_rows` must branch on `treatment_kind == "vector"`, as `treatment_design` does
(`causal_data.py:1497`), not on `is_vector_treatment`. Add a vector-treatment case to the
`RowDesign` equality test.

### 11. Minor: the A3 advice must agree with the existing thread-limit text

`run-time-and-memory.md:96-114` says the library limits each model fit to one thread, and that
jobs started as processes keep one thread. "Set its threads instead of `n_jobs`" must name how:
`set_thread_limit`, or the learner's own `thread_count`. X150's two R1 cells (191 s and 184 s)
support the advice.

### 12. Minor: the docs list is incomplete

Add `docs/technical-reference/scope-and-refusals.md` (`:812`, `:836`), the backend paragraph of
`docs/technical-reference/nuisance-learners.md` (`:256`, `:304-307`), the "Set a memory limit"
table in `run-time-and-memory.md` (a new point row), and the point method's technical-reference
page (a "Memory" section like `longitudinal-tmle.md#memory`). `grep -rln max_memory_bytes docs/`
lists 20 pages; the rest are longitudinal, survival or release notes and need no change.

### 13. Minor: tooling

New modules (`estimators/_point_memory.py`, new test modules) join `tests/docs_map.py` and
`tests/tiers.py`. Loky `n_jobs=2` witnesses cost process start-up in the fast tier, so check
`tests/ci-budget.json`.

### 14. Minor: process

Plan rev 1 (`ef23cd4`) is on the row branch only, while `guide/process.md` "Revising a plan"
lands each revision on plans main before its review. Land rev 2 on main and pin it in the next
review.

### 15. Nit

"`methods.py` `memory_budget_refusal` stops refusing point routes": the refusal is raised at
`methods.py:1860-1863`, and `memory_budget_refusal` only builds the text.

### 16. Nit

Section 4 types `cross_fit_predictions` (`:1201`). The loop that reads `design.shape[0]` and
calls `fit` is `cross_fit_companion` (`:1303`, `:1382`), so type `design: Design` there too.

## Answers to the open questions

1. **A2: drop** (finding 3). The ownership rule cannot be made reliable: `study.data` is public,
   earlier results share the `CausalData`, and refcount inspection is fragile. Two unsafe
   behaviours were reproduced: workers get write access, and later process-parallel calls break
   after the folder is removed. The gain is one design, which closes nothing. Ship A1, A3 and A4.
2. **F8 closure: the recommended reading is not acceptable under the audit rules** (finding 2).
   What could actually put R1 `n_jobs=4` under 8 designs, by this review's arithmetic from the
   section 1 table (each needs a measurement before it is claimed):
   - With loky, A1 removes about 2 designs (the `[A,W]` in `/dev/shm` and the parent's `[A,W]`):
     R1s 11.2 → about 9.2. This is still above 8, because each of the four jobs holds a gather
     (0.93) and a CatBoost pool (about 1), and 4 x 1.9 ≈ 7.7 before the base.
   - Under threads, A1 removes the parent's `[A,W]`: 8.5-9.1 → about 7.5-8.1. This is the only
     candidate near the line. A probe at R1s and R1 with A1 under
     `parallel_config(backend="threading")` would settle it. It is a user setting today, so even a
     pass closes F8 only with the documented recommendation, or with an exact-class allowlist
     (open question 3).
   - Otherwise F8 goes to Eric as an audit-plan amendment or an accepted documented cost, and it
     stays open until he decides.
3. **Thread default: agree to reject it.** There is no reliable way to tell at runtime whether a
   learner releases the GIL. An exact-class allowlist (CatBoost, LightGBM, XGBoost), matching
   how the library already classifies learners by exact class, is possible as an opt-in, or as a
   default for those classes only. Choosing that is a behaviour decision for Eric, not part of
   this row.
