# X136 Part A2: implementation review 3

Scope: `git -C /home/user/x136-wt diff x136-a..x136-a2` (7 WIP commits, 37 files). Reviewed at
medium effort against plan.md section 10 (rev 5). Probes ran with
`PYTHONPATH=/home/user/x136-wt/src`, the spy learners of `tests/unit/test_threads_per_fit.py`, a
4-CPU machine, `CLEVERLY_THREAD_LIMIT=1` as the process default and `threads_per_fit=3` on the
estimator unless stated. Probe scripts are in the session scratchpad (`probe1.py` to `probe5.py`).

## Verdict

**Fix then ready.** The core works: the ContextVar resolution, the decorator, the hand-off in
`map_parallel`, the Runtime plumbing and A2.4 all behave as the plan says on every route I probed.
Two majors remain. The continuous-time thread jobs oversubscribe at the default `None`, against
three doc claims. One study path fits outside the carried block. Neither moves a committed result
under the harness pin.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 2 |
| minor | 5 |
| nit | 3 |

## What I verified and found sound

- Targeted tests pass: `test_threads_per_fit.py` (46 passed), `test_thread_limit.py`,
  `test_parallel_budget.py`, `test_documentation_settings.py`, `test_torch_core.py` (torch is not
  installed, so that one skipped), and `test_documentation_prose.py`.
- Spy probes at `threads_per_fit=3` under a process default of 1. Every one read 3: TMLE fit and
  refit (loky and threading), DRTMLE fit and refit at `n_jobs=2`, CTMLE fit and refit at
  `n_jobs=2`, `ContinuousSurvivalTMLE` fit at `n_jobs=2` (two block threads), its bootstrap
  (`n_bootstrap=4`: 3 pids, 4 threads), its refit, `benchmark()`, and `learner_assessment(result)`
  with the default checks and with `"all"`.
- `Provenance.threads_per_fit` is read inside the decorated fit, so it records the estimator's
  setting (3 in the probe, `None` at the default).
- A2.4. On this install, the default library's only `n_jobs` parameters are
  `RandomForest*.n_jobs` (1) and the lasso pipeline's `model__n_jobs` (None). Nothing else
  follows. `learner_fingerprint` is equal for a `DefaultLibrary` and for a plain list with the
  same entries. Pickle and `clone` keep the `DefaultLibrary` type. The restore runs in a
  `finally` on the object that was fitted: a clone, or the template itself when `copy=False`.
- Under the harness pin, every task gets 1 handed to it, which is what it got before A2. The
  lasso's `n_jobs` changes from None to 1, which is the same number of jobs. The shared-test
  edits are needed and game nothing: the settings sample gains a key the settings page now
  documents, and `test_parallel_budget.py` changes only its docstring.
- Thread safety. Each `thread_limit` resets its token in the same context it set it. The
  `map_parallel` hand-off is an explicit argument, not context propagation. The walk's
  `base.copy().run` gives each block its own context.

## Findings

### 1. Major: at `None`, the continuous-time thread jobs run at the full core count each

`survival/_chunked.py:149` passes `hand_threads=False`, so each block thread runs at the caller's
setting. At `None` that setting applies nothing, and a new thread's OpenMP count is every core.
The nuisance-fit jobs (`survival/engine.py:1685`) and the walk blocks (`_chunked.py`, and
`_longitudinal_stream.py` for `ContinuousLongitudinalTMLE`) run this way.

Probe (`probe2.py`, `ContinuousSurvivalTMLE(n_jobs=2)` with a spy treatment learner):

```
int          tpf 3    default 1    jobs 2  counts [3]  threads 2
none_threads tpf None default None jobs 2  counts [4]  threads 2
```

Two threads at 4 OpenMP threads each on 4 cores is the oversubscription that the module
docstring measures as more than 80 times slower. Three claims are false at `None`:

- `survival/engine.py:578` and `continuous-time-survival.md:819-821`: "a job on one of several
  threads gets the CPUs divided by `n_jobs`".
- `architecture-invariants.md:984`: "the default never oversubscribes the machine".
- `run-time-and-memory.md`: "With `threads_per_fit=None` and several jobs, each job gets the
  cores divided by `n_jobs`".

`test_with_no_setting_a_task_keeps_joblibs_share` tests `map_parallel` only, so it cannot see
this.

Remediation: in `for_blocks`, when `get_thread_limit()` is `None` and `n_jobs > 1`, run each
block under `thread_limit(max(1, available_cpus() // n_jobs))` inside `base.copy().run`. Reuse the
helper behind `_with_threads`. Add a spy witness on the survival block threads at `None`, as plan
rev 5's test paragraph asks: the count must be `cpu // 2` at `n_jobs=2`, and the witness must
fail with the current code. The integer path needs no change.

### 2. Major: the study's intermediate route fits outside the carried block

`study.py:8935` calls `estimator._fit_levels(...)` directly. `TMLE._fit_levels`
(`estimators/tmle.py:2390`) has no `@carries_threads`; only `fit` (2192) has one. A `CausalStudy`
estimand at one level of the intermediate, with `Runtime(threads_per_fit=k)`, fits every nuisance
at the process default instead of k. This is the defect class the plan names: "a refit outside
the setting".

Remediation: decorate `_fit_levels`. Add `_fit_levels`, `_bootstrap`, `_attach_bootstrap`,
`_refit_split` and `_refit_folds` to the name list in `test_every_fit_and_refit_runs_under_the_count`
so the list covers every entry that callers outside the class use. A cheap guard: grep `src/`
for `estimator\._(fit|refit)\w*\(` called from outside the estimator's module, and require each
target to be carried.

### 3. Minor: analyses that fit new learners outside the estimator's methods ignore its setting

These call sites fit learners at the process default, not at
`result.estimator.threads_per_fit`:

- `sensitivity/omitted_variable.py:1270-1310`, `_full_mechanism`: the CTMLE consistent-mechanism
  bound refits a propensity with `cross_fit_predictions(..., n_jobs=estimator.n_jobs)`.
- `omitted_variable.py:4731`, `_uniform_benchmark`.
- `sensitivity/_outcome_moments.py:59`: the second-moment regression of `missing_at_random_sd`.
- `estimators/ep.py:1704`: `EPEstimator.fit` carries the nuisance TMLE through `tmle_kwargs`, but
  the size-selection and final-stage curve fits run after that block closes.

The `benchmark()` and `learner_assessment()` probes read 3, so they go through carried refits. The
ones above do not.

Remediation: wrap each in `carried_threads(getattr(result.estimator, "threads_per_fit", None))`,
and decorate `EPEstimator.fit` with `@carries_threads`, reading `tmle_kwargs["threads_per_fit"]`.
Alternatively, document that diagnostics and sensitivity fits use the process default. The user's
request ("how many cpus each nuisance should be trained on") argues for wrapping them.

### 4. Minor: A2.7's torch refcount is not implemented

Plan rev 5 A2.7 says the save and restore in `fit_threads` goes through the `_threads` refcount.
`learners/torch/_core.py:204-213` still saves `previous` and restores it per call; only its
docstring changed. Two overlapping thread jobs at an integer k: A saves 4 and sets k, B saves k,
A restores 4 while B is still fitting, and B restores k. B then fits at 4, and the process is left
at k. This is reachable through the survival thread jobs (finding 1) with a torch treatment
learner, and through `parallel_config(backend="threading")`.

Remediation: refcount torch's count the way `_STACK`/`_ROOT` refcount the pools. Put it in the
same entry, or in a small lock-guarded counter whose outermost entry snapshots and whose last exit
restores. Add the torch spy from the plan, skipped without torch.

### 5. Minor: witnesses from plan rev 5's test paragraph are missing

The new file covers TMLE, the map_parallel tasks, the AST and decorator coverage, and A2.4. It
has no spy test for these items the paragraph lists: the survival block threads, the
continuous-time walk, bootstrap workers, a mediation refit, an ATMLE refit (`refit_trial_effect`),
and torch. `test_every_methods_runtime_hands_on_the_count` checks only that the kwargs dict holds
the value. It does not check that each method "fits or names a refusal", so a route whose
estimator dropped the keyword would pass. My probes show the survival, bootstrap and refit paths
work at an integer today. The tests are what keeps them working.

Remediation: add one spy test per item, each small (`n=200`, two folds). Parametrize the method
test to run `effect.estimate(method.with_overrides(threads_per_fit=_count()))` on the smallest
design each method accepts, and assert the spy count or a named refusal.

### 6. Minor: a nested thread task inside a worker process takes the machine's share

In `_with_threads` (`utils/parallel.py:188-203`), at `None` with the pid equal to the caller's,
the limit is `available_cpus() // jobs`. Inside a loky worker, joblib runs a nested `Parallel` on
threads, and the pid there is the worker's, which equals the caller's. Each nested thread then
gets `cpu // inner` threads and ignores the worker's own cap of `cpu // outer`. At 4 CPUs with
outer=2 and inner=2, that is 2 × 2 × 2 = 8 threads. The package avoids this nesting today (for
example, `tmle.py:4641` sets `refitter.n_jobs = 1`), but a user's `SuperLearner(n_jobs=2)` inside
`TMLE(n_jobs=2)` reaches it.

Remediation: take the base from the calling thread's current OpenMP or BLAS count
(`threadpoolctl`), not from `available_cpus()`. Or record the enclosing share in the ContextVar
handed to a worker.

### 7. Minor: some doc claims are stale or too broad

- `docs/user-guide/survival-exact-times.md:67`: "the models and the groups run on that many
  threads, and the result is the same". That now holds only at an integer `threads_per_fit`. Add
  the condition and link "Use more cores".
- `Runtime` docstring (`methods.py:1081-1083`): "A learner's own thread argument (CatBoost
  `thread_count`, a forest's `n_jobs`) is not changed". This contradicts A2.4 for the default
  library's forests. Say "a learner you configure".
- `run-time-and-memory.md` and the `Runtime` docstring say the results are bitwise equal across
  `n_jobs` at an integer setting. Qualify this to learners that do not set their own thread count.
  A user learner at `n_jobs=-1` or `thread_count=-1` is outside the claim, and the page already
  says such learners keep their own setting.

## Nits

8. `thread_limit(True)` and `thread_limit(2.5)` pass validation (`_threads.py:392`), and
   `set_thread_limit` does not check the type. Route both through the integer check of
   `check_threads_per_fit`. The `check_threads_per_fit` docstring says it returns "the value,
   unchanged", but it returns `int(value)`.
9. `_from_environment` raises a bare `int()` ValueError at import for a value that is not a
   number. Give it the same named message as the `< 1` case.
10. At an integer k, the lasso pipeline fits `LassoCV(n_jobs=k)` on k joblib threads while BLAS
    is capped at k process-wide. Each thread's BLAS calls can then use up to k threads, so up to
    k² in total. The A2.4 docstring and the page say the fit uses "that count". Either note this
    or keep the lasso's `n_jobs` at 1 and let BLAS take the k.

## Remediation (2026-12-07, branch `claude/project-thread-8jhxx3-a2`)

| finding | action |
| --- | --- |
| 1 (major) | `for_blocks` gives each block thread `thread_share(n_jobs)` when no setting is in force; witnesses `test_a_block_thread_takes_a_share_when_nothing_is_set` and `test_with_no_count_the_continuous_time_jobs_take_a_share` (mutation control fails) |
| 2 (major) | `TMLE._fit_levels` carries the count; the coverage test lists `_fit_levels` and `_jackknife` (mutation control fails) |
| 3 | `_full_mechanism`, `_uniform_benchmark` and `_second_moment_regression` run under the result's estimator setting (`carries_result_threads`); `EPEstimator.fit` carries `threads_per_fit` from its TMLE kwargs (witness `test_the_ep_learners_final_stage_carries_the_count`, mutation control fails) |
| 4 | `fit_threads` shares one saved torch count under a lock and refcount; witness with a stand-in torch (mutation control fails) |
| 5 | added in-process witnesses (a hook at every learner fit) for the ATMLE fit and `refit_trial_effect`, the EP route, a mediation fit and refit, and spies for the continuous-time jobs and bootstrap workers |
| 6 | `thread_share` divides the process's `OMP_NUM_THREADS` where set (joblib sets it per worker), else the CPUs |
| 7 | `survival-exact-times.md`, the `Runtime` docstring and the run-time page state the integer condition and the learner exception |
| nits | bool and float counts refused by `thread_limit` and `set_thread_limit`; a malformed `CLEVERLY_THREAD_LIMIT` names the variable. `LassoCV(n_jobs=k)` under a BLAS cap of k kept for now: its coordinate descent mostly calls level-1 BLAS, which may or may not thread; not measured here, so Part B measures the default library at `threads_per_fit=4` on 100k rows before release |

A shared-test edit: `test_thread_limit.py::test_an_out_of_order_exit_still_restores_the_original` now opens its two blocks in two contexts, as two threads do, and checks no setting outlives them. In one context an out-of-order exit left the block `ContextVar` set and leaked a count into later tests.
