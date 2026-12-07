# X136 plan rev 3: review of section 10 (Part A2) and open question 3

Scope: section 10 and question 3 of section 9 of `rows/X136/plan.md` at plans commit `1b3edcd3`.
Code: `/home/user/x136-wt` at `e4363751` (A1 on `b6eec15a`). Environment: Python 3.13.14,
joblib 1.6.0, threadpoolctl 3.8.0, scikit-learn 1.9.1, numpy 2.5.4, 4 vCPU. torch and LightGBM
are not installed here, so the torch points are from reading the code and were not probed.
Scratch probes were under `/tmp/x136-a2r` and have been deleted.

## Verdict

**Amend, then implement.** The diagnosis is right, and so is the main move: a current value that
inner per-fit blocks read and that `map_parallel` hands to every task. The plan cannot go ahead
as written for three reasons:

- With the default `None`, the rule "apply the parent's sizes in workers" oversubscribes the
  machine badly. That breaks the fast suite under xdist and gives any user who sets
  `n_jobs > 1` a very slow default.
- The setting does not survive refits.
- Without question 3, the default library gets almost no speedup in Eric's main case.

| severity | count |
| --- | --- |
| blocker | 1 |
| major | 5 |
| minor | 6 |
| nit | 2 |

## Verified claims

| claim (section 10) | checked at | result |
| --- | --- | --- |
| `_LIMIT = 1` is a module global, and every fit and predict enters `thread_limit()` | `learners/_threads.py:127`, `learners/_fitting.py:553,583,587,602,606,662` | true |
| an inner `thread_limit()` re-applies `_LIMIT` and overrides an outer user block | `_threads.py:351`. Probe: `with thread_limit(3): fit_learner(spy)` read openblas 1 and openmp 1 inside the fit | true |
| loky workers never see `set_thread_limit` | Probe: parent `set_thread_limit(3)`, then `Parallel(n_jobs=2)`. Each worker read `get_thread_limit() == 1` and pools of 1 | true |
| the run-time page says worker processes keep one thread | `docs/user-guide/run-time-and-memory.md:112` | true |
| torch is held to the limit | `learners/torch/_core.py:190-213` (`fit_threads` reads the global `get_thread_limit()`, then does a plain save and restore) | true; the per-call ContextVar is not read |
| the joblib threading backend does not copy contextvars | Probe: a ContextVar set in the parent read `DEFAULT` in `Parallel(prefer="threads")` tasks and in a plain `threading.Thread` | true; the explicit handoff is required |
| OpenMP's count is per thread and OpenBLAS's is per process | Probe: after the main thread applied 2, a fresh thread read openblas 2 and openmp 4 | true |
| loky caps worker pools at `cpu // n_jobs` | Probe: a worker at `n_jobs=2` read openblas 2 and openmp 2. The parent read 4 | true |
| "apply the parent's pool sizes" works in a worker | Probe: `controller.limit(limits={prefix: n})` in a worker moved 2 to 4 | works, but it overrides the loky cap (finding 1) |
| `map_parallel` is the only joblib dispatch in `src` | grep for `Parallel(`, executors and `threading.Thread(` | true (`utils/parallel.py:163,201`). The survival `for_blocks` goes through it and already runs each block in `contextvars.copy_context()` (`survival/_chunked.py:120,136`) |
| the default library builds its forests with `n_jobs=1` | `learners/library.py:73` | true. The default `SuperLearner` is also built with `n_jobs=1` (`learners/super_learner.py:916`) |
| "Studies run with the BLAS and OpenMP variables at 1 (guide/studies.md)" | `guide/studies.md:38` is in the plans repo and is a runner-brief rule. In code, only declared runs enforce it (`tests/canonical/declared_run.py:69`). Many `tests/canonical/*/regenerate.py` files do not (finding 11) | process rule only |
| CI sets no thread variables | `.github/workflows/ci.yml`, `tests/conftest.py`, `noxfile.py`: none. The notebook executor and the docs-runtime harness pin 1 (`scripts/execute_notebook.py:56-58`, `tests/unit/test_documentation_runtime.py:942-963`) | true |
| scikit-learn forests are thread-count invariant | Probe: fit at `n_jobs` 4 equals fit at 1. **Predict at `n_jobs=4` differs from 1** (up to 7.1e-15 for a regressor and 2.8e-16 for a classifier) and gives **8 distinct outputs in 8 repeats** | false for predict (finding 4) |
| "58 estimator constructors" take `n_jobs` | not counted | not verified; nothing depends on it |

Thread invariance of the other default-library members (1 against 4 threads, bitwise):
HistGradientBoosting classifier and regressor, LassoCV and LogisticRegression were equal at
n = 500 and 5,000. At n = 40,000, LassoCV differed by 3.6e-15 (threaded OpenBLAS `ddot`).

## Findings

### 1. Blocker: the default `None`, together with A2.2, oversubscribes every parallel run, the fast suite included

**Evidence.**
- A2.2 makes each worker apply the parent's pool sizes. On a 4-core machine with no thread
  variables, those sizes are 4. So `n_jobs=4` runs 4 workers × 4 OpenMP and BLAS threads on 4
  cores. A2.2 overrides joblib's `cpu // n_jobs` cap, and it would also override a user's
  `joblib.parallel_config(backend="loky", inner_max_num_threads=k)`.
- The fast suite runs `pytest -n auto` (4 xdist processes on a 4-core runner). With no library
  cap, each process's fits would also take every core.
- Measured: a 15-fit loop of the default library's `HistGradientBoostingClassifier` at
  n = 600.

| setting | wall time per process |
| --- | --- |
| one process, 1 thread | 1.38 s |
| one process, 4 threads | 2.70 s |
| two processes together, 1 thread each | 1.46 s and 1.50 s |
| two processes together, 4 threads each | **still running at 121 s, then killed (> 80× slower)** |

This is libgomp spin-waiting under oversubscription. The module docstring
(`_threads.py:9-16`) and `docs/architecture-invariants.md` "Parallelism and performance" record
the same hazard.

**Consequences.**
- The plan names "the fast suite on CI" as the check. It would instead blow the per-group budget
  in `tests/ci-budget.json` and the job timeouts, before any rounding question comes up.
- A user who only sets `n_jobs=4` would get the pathological case by default. The plan calls
  that "the user's choice", but the user chose `n_jobs`. `None` is the library's default, not a
  choice the user made.

**Remediation.** Put the default to Eric as a decision. Both options keep "no assumed config":

1. **`None` = "the library sets nothing anywhere".** Workers keep joblib's cap (and the user's
   `inner_max_num_threads` and environment variables), and the parent keeps its own pools. Bitwise
   `n_jobs` invariance is then promised only at an explicit int `threads_per_fit`. At `None`,
   results can differ across `n_jobs` in the last bits, through thread-variant reductions
   (threaded `ddot` and the like). State that in the docs.
2. **`None` = "auto": `available_cpus() // n_jobs` threads per fit, applied the same way in the
   parent and in workers.** At `n_jobs=1` that is one fit over all cores, which is Eric's
   common case. The machine is never oversubscribed. Bits then vary with `n_jobs` at `None`, so
   the invariance claim moves to explicit ints here too.

In both cases:
- Pin the test and study harnesses in code, not by convention. Set `set_thread_limit(1)`, or
  the environment variables, in `tests/conftest.py` for every xdist worker, and in the study and
  regenerate entry points (`tests/canonical/regenerate.py` `main`, `tests/studies` runners).
  Run explicit-`None` tests in isolated tests.
- Update `tests/unit/test_parallel_budget.py`'s premise ("the third is pinned to one") and the
  architecture invariant together.
- Put the measured cost table above into "Use more cores".

### 2. Major: refits do not carry `threads_per_fit`

**Evidence.** A2.3 enters `thread_limit(k)` "around the whole fit" on the method route, and the
direct estimator classes are left to the user's own block. Refits are made later, outside that
block, from a copy of the stored estimator: `survival/engine.py:878-926` (`refit` →
`self._copy`), `refute()`, sensitivity, `targeting_curve`, and lazy result methods. Every other
`Runtime` field reaches the estimator as a kwarg (`methods.py:1777-1782,3000-3003,4089-4093`;
`survival/data.py:329-336`), so `n_jobs` and `max_memory_bytes` survive refits. For
`max_memory_bytes` the engine says so explicitly (`survival/engine.py:576`: "Every refit of a
result ... uses the value of the fit"). `threads_per_fit` would be the only runtime setting
that a `result.refute()` silently drops.

**Remediation.** Carry the setting on the estimator, so the copies used for refits and their
`get_params` carry it. Either add a constructor keyword next to `n_jobs`, or give the shared
base an attribute that each `fit` and `refit` enters. Alternatively, store it on the result and
wrap every refit entry point. Add a witness: `Runtime(threads_per_fit=3)`, then
`result.refute(...)`, with a spy learner recording the OpenMP count in every refit fit.

### 3. Major: a new `Runtime` field has to join every route's read set, or those routes refuse it

**Evidence.** Each route lists the `Runtime` fields it reads, and refuses an unread field with a
non-default value:
- `DOSE_RESPONSE_FIELDS` (`methods.py:2838-2857`)
- `MEDIATION_FIELDS` (`methods.py:3008`)
- `ATMLE_FIELDS` (`methods.py:2579`)
- the continuous-time set (`survival/data.py:200-215`)
- the `with_overrides` shortcut tables (`methods.py:1683-1720`, `SHORTCUTS`; also `EPMethod`
  at 2057 and `RieszTMLEMethod` at 3995)

Related tables that would change:
- `docs/user-guide/settings.md:157` has a "used on" column. `n_jobs` lists only some routes.
- `docs/technical-reference/adaptive-tmle.md:354` refuses `n_jobs` by name.
- `docs/technical-reference/continuous-time-survival.md:931` is a settings table.

The plan says only "settings.md gains the row".

**Remediation.**
- A2.3 should say which routes read `threads_per_fit`. All of them, if it is applied as a block
  or carried by the estimator.
- Add it to every read set and to every `with_overrides` shortcut table.
- Fill the settings row's "used on" as every route.
- Make sure the adaptive route accepts it, even though it refuses `n_jobs`.
- Add a parametrized test: every method class's `with_overrides(threads_per_fit=2)` either fits
  or names a refusal.

### 4. Major: answer to open question 3. Yes, inside A2, but not as proposed

**Evidence.**
- The forest is most of the default library's time, and native threads do nothing for it.
  n = 4,000, 8 covariates, classification, seconds:

  | member | 1 thread | 4 threads |
  | --- | --- | --- |
  | HistGradientBoosting | 0.19 | 0.21 |
  | random forest | 1.42 | 1.42 |
  | lasso | 0.16 | 0.18 |

  `RandomForestClassifier(n_jobs=4)` took 0.63 s.
- So with the default library, A2 without question 3 gives Eric's main case ("one nuisance at a
  time over all available cpus") roughly no speedup. Question 3 cannot wait for Part B.
- The proposed `n_jobs=None` does nothing: in scikit-learn, `None` means 1 unless the code runs
  inside a joblib `parallel_config`. So it neither follows `threads_per_fit` nor uses all cores.
- The proposal says the change moves run time and not results. That is false. Forest **fit** is
  invariant (fit at 4 equals fit at 1). Forest **predict** at `n_jobs > 1` adds the trees up in
  completion order: it differs from `n_jobs=1` by up to 7e-15 and is non-deterministic from run
  to run (8 distinct outputs in 8 repeats). That breaks the bit-for-bit claims:
  - `survival/engine.py:584-586`, "bit for bit the same at any value"
  - `refit` reproducing a fit bit for bit (`survival/engine.py:888-891`)
  - the plan's own bitwise test at `threads_per_fit=2`, which would become flaky

**Remediation.**
- When `threads_per_fit` is an int, fit forests at `n_jobs=threads_per_fit` and predict at
  `n_jobs=1`. Set this at fit time in `fit_learner` or in a thin wrapper, not in the constructor
  defaults, so the learner fingerprint (`validation/_interpretation.py:104-117`) does not change.
  With finding 1's option 2, the "auto" count gives the int.
- Do the same for the CV fan-out of `LassoCV` and `LogisticRegressionCV` (`n_jobs=None` today).
  Their fold paths are independent and are averaged in order, so they are deterministic.
  Confirm that with a witness.
- Add a mutation control: predict at the fit's `n_jobs` must make a bitwise repeat test fail.

### 5. Major: as written, the proposed witnesses cannot fail

**Evidence.**
- *Bitwise equality across `n_jobs`, `None` and 2, with the default library.* At test sizes the
  default library's output does not depend on the thread count (HistGradientBoosting, Lasso and
  logistic were equal at 1 and 4 threads for n ≤ 5,000). So the test passes even if the A2.2
  handoff is deleted.
- *A thread task applies the parent's setting, read back from `threadpool_info`.* OpenBLAS is
  process-global, so a thread that applies nothing still reads the parent's BLAS value. Only the
  thread-local OpenMP entry can tell the difference.
- *`None` applies the parent's sizes.* On a 4-core runner, the parent's sizes (4) equal a fresh
  thread's default OpenMP count (4), so the check cannot fail. In a loky worker at `n_jobs=2` it
  can, but only on machines with at least 2 cores.

**Remediation.**
- Use a spy learner that records `threadpool_info()`'s **OpenMP** count (and torch's, where
  installed) in `fit` and `predict`, and returns it, through the keeping frame or the value.
- Set the parent to a count that is neither the machine default nor joblib's cap (for example
  `threadpool_limits(3)` outside, or `threads_per_fit=3`). Assert the count on `n_jobs=1`, loky
  2, threading 2, the survival `for_blocks` threads, the continuous-time walk, bootstrap
  workers, and a refit.
- Mutation controls that must fail:
  1. an inner block re-reads a module global (in the plan);
  2. a worker ignores the handed value (in the plan);
  3. a thread task applies the pools but does not set the ContextVar, so the per-fit block
     re-applies the process default;
  4. the ContextVar token is not reset on exit (the value leaks after the block);
  5. `set_thread_limit` is implemented as `ContextVar.set`, so a fresh thread does not see it;
  6. torch's `fit_threads` reads the global rather than the current value;
  7. a refit made outside the block (finding 2);
  8. forest predict at the fit's `n_jobs` (finding 4).

### 6. Major: the docs, notebooks and invariant that state the opposite are not in A2.5

**Evidence.** After A2, `thread_limit()` with no argument means "the current setting", which
is no limit by default. These places say it holds work to one thread:

- `docs/development/example-notebooks.md:267` (rule: "`thread_limit()`, which holds OpenMP and
  BLAS to one thread by default")
- five notebooks wrap plain scikit-learn fits in `with thread_limit():`, with comments such as
  "One CPU thread for this plain scikit-learn fit, as cleverly uses for its own fits":
  `sequential-pricing`, `randomized-pilot`, `point-treatment-tmle`, `treatment-rules`
  ("so reruns match") and `schedules-and-intensity`
- `docs/architecture-invariants.md` "Parallelism and performance" ("single-threaded by
  default", "the third factor is pinned to one")
- `tests/unit/test_parallel_budget.py:1-26`
- `docs/technical-reference/continuous-time-survival.md:819`
- `survival/engine.py:582` (docstring) and 1657 (comment)
- the module docstring of `learners/torch/_core.py:17-23`
- `docs/user-guide/capabilities.md:143`

The notebook executor pins the environment at 1, so the stored outputs do not move. But editing
a code cell's comment or call means re-executing that notebook, under the execution-stamp test
(`tests/unit/test_documentation_runtime.py:561`). The plan has no budget for that.

**Remediation.**
- Add these files to A2.5.
- Decide what a notebook should call: `thread_limit(1)` explicitly, or no wrapper at all (the
  kernel is already pinned).
- Re-execute the affected notebooks, and run their `-m slow` refit cells, as CLAUDE.md requires.
- Rewrite the architecture invariant around the new rule. It is a cross-module constraint, so it
  belongs to this change.

### 7. Minor: the semantics of `set_thread_limit` with a ContextVar need to be pinned down

**Evidence.** `ContextVar.set` in the main thread is invisible to threads started later (probe:
a plain `threading.Thread` read the default). A value set inside an `await` cell in IPython does
not carry to the next cell (probe).

**Remediation.**
- Store the process default in a module global, which `set_thread_limit` writes.
- Let blocks set the ContextVar, and resolve as "the ContextVar if set, else the global".
- A2.2's task should **enter** `thread_limit(handed)`, which sets the ContextVar and applies the
  pools, rather than only applying the pools. That is mutation control 3 in finding 5.

### 8. Minor: "the parent's pool sizes" is per library, so the data structures change

**Evidence.** The probe's `info()` lists two `libscipy_openblas` entries (numpy's and scipy's).
torch ships its own `libgomp` beside scikit-learn's, under the same prefix. `_Entry.limit` is an
`int` (`_threads.py:148-156`), and `_release` re-applies `_STACK[-1].limit` (line 323).

**Remediation.**
- Hand a mapping keyed by `filepath` (or the full library tuple), not by prefix.
- Let `_Entry` hold either an int or a mapping.
- Say that pools loaded after the cached controller was built are neither read nor handed
  (`refresh_thread_pools`).

### 9. Minor: torch is not covered by "the pool sizes from the controller"

**Evidence.**
- `fit_threads` reads the global (`torch/_core.py:204`).
- With `None` in a loky worker, torch starts from the `OMP_NUM_THREADS = cpu // n_jobs` that
  joblib sets, unless the handoff carries `torch.get_num_threads()`.
- The plain save and restore in `fit_threads` races between overlapping thread-backend fits, the
  same race `_threads.py:43-96` solved for threadpoolctl.

Not probed: there is no torch here.

**Remediation.**
- Have `fit_threads` read the current value.
- When torch is in the parent's `sys.modules`, include torch's count in the handed sizes.
- Check on the `torch-tests` CI job (`ci.yml:185-196`), which also runs under `-n auto`, so
  finding 1 applies to it too.

### 10. Minor: provenance does not record the thread setting

**Evidence.** Once the default is no longer one thread, a result's last bits can depend on the
machine's core count (LassoCV at n = 40,000: 3.6e-15 between 1 and 4 threads). `Provenance`
records versions and the platform, not threads (`provenance.py:272-286`).

**Remediation.** Record `threads_per_fit`. Recording the counts applied at the start of the fit
is better.

### 11. Minor: "no study moves" rests on a process rule

**Evidence.**
- `guide/studies.md:38` (plans repo) puts the variables at 1 in runner briefs.
- In code, only declared runs refuse otherwise (`tests/canonical/declared_run.py:69`, rule R6).
- Many regenerate scripts carry no guard, for example `tests/canonical/drtmle/regenerate.py` and
  the CTMLE and LTMLE regenerates.
- `tests/canonical/regenerate.py:255-264` caps only the R container.
- Until now, `_LIMIT = 1` guaranteed one thread per fit in code.
- Committed artifacts do not move. Future regenerations and the A/B replay (which sets the
  variables, `architecture-invariants.md:92`) are what is exposed.

**Remediation.** Pin it in code (finding 1). Name `guide/studies.md` as the plans-repo file.

### 12. Minor: the survival engine's bit-for-bit promise must be restated

**Evidence.** `survival/engine.py:584-586` and the comment at 1655-1661 rest on "one thread by
default, at every `n_jobs`". After A2, the promise holds only when every block's thread applies
the same counts. With finding 1's option 1, it holds only at an explicit int.

**Remediation.** Restate the promise under the chosen default, and cover it with the finding 5
witness on the `for_blocks` threads.

### 13. Nit

`thread_limit`'s `-1` sentinel ("use the configured default", `_threads.py:331-351`) becomes
"the current value". Rename it, or drop the sentinel, under the no-compatibility rule, and
update `docs/api/learners.md` and the run-time page's example (`run-time-and-memory.md:103-109`,
which shows `get_thread_limit()  # 1`).

### 14. Nit

The section says "Learners with their own thread argument ... are the user's already". Add one
line for the docs: `threads_per_fit` does not reach CatBoost's own pool or a learner's own
`n_jobs`. Only the default library's forests and CV members follow it (finding 4).

## Open question 3, answered

Yes. Move it into A2, because the forests are about 80% of the default library's fit time.
Do not use `n_jobs=None`, which is 1 in scikit-learn. Fit forests and the CV members at
`n_jobs = threads_per_fit` (or the "auto" count), and **predict forests at `n_jobs=1`**, because
forest prediction at `n_jobs > 1` is non-deterministic in the last bits (finding 4).
