# X136 plan rev 4: review of section 10 (Part A2), repeat after review 3

Scope: the section 10 text that changed between plans `b80db092` and `673f613f` (rev 4), and the
answer to question 3 in section 9. Unchanged text was not reviewed again.
Code: `/home/user/x136-wt` at `e4363751` for the anchors. The worktree also holds uncommitted A2
work in `learners/_threads.py`, `utils/parallel.py` and `tests/__init__.py`. It follows A2.1 and
A2.2 as written, so probe 1 below runs against it. That work was committed during this review as
`cc125664` and `3eb2d75d`, which were not reviewed.
Environment: Python 3.13, scikit-learn 1.9.1, threadpoolctl 3.8, 4 vCPU. torch is not installed.
The probes ran in `/tmp/x136-a2r2`, which has been deleted.

## Verdict

**Amend, then implement.** Rev 4 takes the blocker and the five majors in substance. All the cited
anchors are correct. Three gaps remain, and each needs a sentence or two before the code is
written:

- A2.3's estimator keyword with a `None` default, entered as a block, would wipe out the user's
  process default and any outer block.
- A2.4 cannot be built inside `fit_learner` as written. Nothing there separates a default-library
  forest from a user's forest with the same parameters.
- Under the working assumption, routes that run on the thread backend still oversubscribe the
  machine at the default setting.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 3 |
| minor | 5 |
| nit | 1 |

## Anchors checked

| plan cites | checked | result |
| --- | --- | --- |
| the seven `n_jobs` owners | `estimators/tmle.py:1731`, `estimators/dose_response.py:1383`, `longitudinal/estimator.py:6115`, `survival/engine.py:710`, `survival/longitudinal.py:734`, `longitudinal/structural.py:1181`, `longitudinal/blip.py:967` | all `self.n_jobs = ...`. An AST walk finds no other estimator class whose `__init__` names `n_jobs`. The others are `SuperLearner` and `CoverageStudy`. The TMLE subclasses (CTMLE, DRTMLE, AdaptiveIPTW, RieszTMLE) and the LTMLE, SDR and IPSI subclasses inherit the attribute. `EPEstimator` carries it through `tmle_kwargs` |
| route read sets | `ATMLE_FIELDS` `methods.py:2579`, `DOSE_RESPONSE_FIELDS` 2838, `MEDIATION_FIELDS` 3008, `SHORTCUTS` 1188 (runtime at 1257), EP's unread check around 2020, Riesz at 3988, continuous time `survival/data.py:200-215` with kwargs at 326-338 | correct and complete for the read sets |
| `fit_learner` | `learners/_fitting.py:488-570`. It clones (`copy=True`) and fits inside `thread_limit()` | as described |
| the default library's construction | `learners/library.py:45-111`, forests at `n_jobs=1` (73). It is resolved when `SuperLearner.library is None` (`_resolve_library`, 374 and `library.py:463`). The default `SuperLearner` is built at `super_learner.py:916` | as described. There is a second materialization in `ratio_library` (`library.py:340-352`). See finding N2 |
| learner fingerprint | `validation/_interpretation.py:95-125` reads the template's `get_params(deep=False)` and its class name | an unchanged template keeps the fingerprint |

## Review 3 findings

| # | severity | status | where in rev 4 / remainder |
| --- | --- | --- | --- |
| 1 | blocker | **addressed for loky workers; open for the thread backend** | A2.2 working assumption, A2.5 pinning, A2.6 cost table. Thread-backend tasks get no joblib cap (N3) |
| 2 | major | **addressed for the seven owners; open for mediation and ATMLE** | A2.3. Estimator-level `None` semantics are wrong as written (N1). MediationTMLE and ATMLE refits drop it (N4) |
| 3 | major | addressed | A2.3 read sets, the parametrized test, A2.6 docs (`settings.md`, `adaptive-tmle.md:354`) |
| 4 | major | **addressed in substance; not implementable as written** | A2.4. Nothing identifies the default forests (N2). The CV fan-out witness was asked for but is missing (N5) |
| 5 | major | addressed | test paragraph: an OpenMP spy, a parent at 3, and all eight mutation controls. One witness is missing (N5) |
| 6 | major | addressed | A2.6 lists every file and the five notebooks with re-execution. `docs/api/learners.md` is still missing (N9) |
| 7 | minor | addressed | A2.1 resolution order; A2.2 tasks *enter* `thread_limit(handed)` |
| 8 | minor | moot | no option copies per-library pool sizes any more. An int or `None` is handed |
| 9 | minor | partly | A2.7 reads the resolved value. The save and restore race between overlapping thread-backend fits is not mentioned (N8) |
| 10 | minor | **open** | provenance still does not record the setting (N6) |
| 11 | minor | addressed | A2.5 pins it in code |
| 12 | minor | addressed | A2.6 restates the `survival/engine.py` promise. The test covers the block threads |
| 13 | nit | **open** | the `-1` sentinel stays, and so does the uncommitted code (N9) |
| 14 | nit | **open** | no docs line saying `threads_per_fit` does not reach CatBoost's pool or a user learner's own `n_jobs` (N9) |

The header line "1 blocker, 5 majors, all taken" is accurate for the blocker and the majors.
Findings 10, 13 and 14 were not taken, and the text should say so.

## New findings

### N1. Major: an estimator's `threads_per_fit=None`, entered as a block, overrides the process default and an outer block

**Evidence.** A2.3 enters the setting "around `fit` and every refit path". A2.1 says the block
sets the `ContextVar`. If the constructor default `None` is entered as `thread_limit(None)`, then
every default-constructed estimator clears the resolved value. Probe on the worktree's
`_threads.py` (A2.1 as written):

| case | resolved | parent OpenMP |
| --- | --- | --- |
| `set_thread_limit(2)`, per-fit block | 2 | 2 |
| `set_thread_limit(2)`, then `thread_limit(None)` (what an estimator would enter), then a per-fit block | **None** | **4** |
| `thread_limit(3)`, then `thread_limit(None)`, then a per-fit block | **None** | **3** |

In the third case the parent fits at 3 while `map_parallel` hands `None` to its workers. So one
fit runs two different settings, and the user's outer block (the rev 3 instruction for direct
classes) stops reaching the workers.

**Remediation.** Say that the estimator's `None` means "inherit": the estimator enters a block
only for an int. `Runtime(threads_per_fit=None)` passes `None`, so it inherits too. A literal
"no limit, even inside an outer block" would need its own sentinel. Leave that out unless someone
asks for it. Add a mutation control: `set_thread_limit(2)` plus a default `TMLE(n_jobs=2)` must
show 2 in the spy in every worker.

### N2. Major: A2.4 names no signal that tells `fit_learner` a forest is from the default library

**Evidence.**
- The default forest is `RandomForestClassifier(n_estimators=300, min_samples_leaf=10,
  n_jobs=1, random_state=s)`. A user who writes the same forest is indistinguishable by
  parameters.
- An instance attribute does not survive `clone`, and both `fit_learner` and `seed_unset` clone.
- A private subclass changes the class name, which changes the fingerprint (`_interpretation.py:103`)
  and the summary vocabulary (`_summary/vocabulary.py:261`).
- `ratio_library` (`library.py:340-352`) turns the default library into an explicit
  `SuperLearner(library=[...])` and wraps the lasso in `UnitGroupedLogisticCV`. After that, even
  `library is None` no longer marks it.
- The CV members sit inside a `Pipeline` (and, in the ratio route, inside a wrapper), so
  "`LassoCV` / `LogisticRegressionCV`" must be reached through `steps[-1]` and the wrapper.

The mechanics themselves work (probe at n = 1,500). Fitting a default forest or a CV member at
`n_jobs=4`, calling `set_params(n_jobs=1)` on the fitted clone and then predicting was bitwise
equal to fitting and predicting at 1, in 3 of 3 repeats, for both tasks and for the forest, LassoCV
and LogisticRegressionCV (saga). Predicting at 4 gave 5 distinct outputs in 5 repeats, up to
1.1e-15 away. The fingerprint reads the template, so a reset on the fitted clone leaves it
unchanged.

**Remediation.** State the signal and its scope:
- `SuperLearner` passes a private `fit_learner` keyword (for example `follow_threads=True`) for
  its candidates when `self.library is None`. That is the existing definition in
  `_support.default_library_learner`.
- The keyword is passed in `_cross_validate`, in the final refit and in `_fit_one_vs_rest`.
- It is not a constructor parameter, so `get_params` and the fingerprint do not move.
- Decide `ratio_library`: either give it the same keyword through the `SuperLearner` it builds
  (private state set after `clone`, or a library-entry marker that `_resolve_library` reads), or
  write down that the dose-response ratio route keeps `n_jobs=1`.
- Restore the template's own value rather than a literal 1, inside a `finally`, because
  `copy=False` fits the caller's object.
- Add a witness: an explicit library holding a forest with the default's exact parameters keeps
  `n_jobs=1` under `threads_per_fit=3`, recorded by a spy on `n_jobs` at fit.

### N3. Major: under the working assumption, the thread backend still oversubscribes at the default

**Evidence.** A2.2 says workers "keep joblib's per-worker cap". That cap exists only for loky
processes. Two kinds of dispatch run on threads with no cap:
- The continuous-time walk and its nuisance blocks (`survival/_chunked.py:120-147`,
  `require="sharedmem"`). On `ContinuousSurvivalTMLE`, `n_jobs` *is* the walk's thread count
  (`survival/engine.py:1001-1003`).
- Any `map_parallel` under a user's `joblib.parallel_config(backend="threading")`.

A fresh thread's OpenMP pool starts at every core (review 3, verified claim 7). Measured here:
4 Python threads, each running 8 HistGradientBoosting fits (n = 600), two runs each:

| threads per fit | wall time (s), two runs |
| --- | --- |
| 1 | 9.3 and 10.8 |
| library default | 28.9 and 17.4 |

That is 1.6 to 3.1 times slower. This is in-process, so it is milder than the 80-times
two-process case. It is still the default for a user who only raises `n_jobs` on the continuous
route.

**Remediation.** Add this to Eric's decision card. Under option 1, either:
- have `map_parallel` hand `available_cpus() // jobs` to thread-backend tasks when the resolved
  value is `None`, which mirrors joblib's loky cap, and say so; or
- keep `None` literal there, and document the cost on the continuous route with the table above.

Under the "auto" alternative the problem goes away.

### N4. Minor: MediationTMLE and ATMLE carry the setting only as a block, so their refits drop it

**Evidence.**
- `MediationTMLE` (`estimators/mediation.py:678`) and the ATMLE fit own no `n_jobs`, so A2.3's
  "as a kwarg" has nothing to land on.
- Their refits run later, outside the method route's block:
  - `MediationTMLE.refit` (1272) through refute, sensitivity and the learner tools;
  - ATMLE's `refit_trial_effect` (`atmle_result.py:1116`) through
    `validation/_learner_families.py:1737`.

This is review 3 finding 2 for those two routes.

**Remediation.** Give `MediationTMLE` the constructor keyword. Store the value on
`AdaptiveTMLEResult` and enter it in `refit_trial_effect`. Extend the refit witness to one
mediation refit and one ATMLE refit.

### N5. Minor: two witnesses are missing

**Evidence.**
- A2.2 promises bitwise invariance across `n_jobs` "at an explicit int". Rev 4 dropped rev 3's
  equality test, which could not fail, and added nothing that can. CLAUDE.md asks for a nonzero
  witness here.
- Review 3 finding 4 asked for a determinism witness for the `LassoCV` and `LogisticRegressionCV`
  fan-out. The plan lists only the forest predict control.

**Remediation.**
- Add a learner whose output depends on its thread count, for example a BLAS-reduction spy, or
  LassoCV at large n (review 3: 3.6e-15 at n = 40,000). Assert bitwise equality at
  `threads_per_fit=2` across `n_jobs` 1, loky 2 and threading 2. The same check at `None` must be
  allowed to differ, so it does not assert equality there.
- Add a repeat-equality test for the CV fan-out at `n_jobs=k`.

### N6. Minor: provenance still does not record the setting (review 3 finding 10)

With the default no longer one thread, the last bits of a result depend on the setting and, at
`None`, on the machine. Record the resolved `threads_per_fit` in `Provenance`
(`provenance.py:272-286`).

### N7. Minor: A2.5's mechanism does not reach child Python processes

**Evidence.**
- A process default set in `tests/conftest.py` lives in one interpreter.
- Loky children get the handed int.
- A test that starts `python` in a subprocess, a regenerate run as a module, or a notebook kernel
  does not get it.
- The uncommitted worktree code instead adds a `CLEVERLY_THREAD_LIMIT` environment variable that
  `tests/__init__.py` sets. That is inherited, but it is a new public surface the plan does not
  mention.

**Remediation.** Name the mechanism in the plan. If it is the environment variable, add it to
`settings.md`, the run-time page and the `_threads.py` docstring. Then `tests/__init__.py` covers
the regenerate entry points in one place, instead of one edit per script.

### N8. Minor: torch's save and restore race (rest of review 3 finding 9)

`fit_threads` (`torch/_core.py:189-213`) saves and restores `torch.set_num_threads`, which is
process-wide. Two overlapping thread-backend fits at an int k can restore each other's "previous"
value in the middle of a fit. Say this is out of scope, or route it through the same refcount
`_threads.py` uses. Not probed: there is no torch here.

### N9. Nit

- Findings 13 and 14 are still open. Rename or drop the `-1` sentinel. Add `docs/api/learners.md`
  and `run-time-and-memory.md:103-109` (`get_thread_limit()  # 1`) to A2.6. Add the line saying
  `threads_per_fit` reaches only the default library's forests and CV members.
- Say in the header which review 3 findings were not taken.
- In the spy test, choose the parent count at run time as a value other than `os.cpu_count()`
  and `cpu // 2`, rather than a fixed 3. CI runs on 4-core ubuntu only today, so 3 is safe there.

## If Eric picks "auto" instead

These would change:

- **Forests (A2.4).** They would follow by default, because "auto" always resolves to an int. The
  default library's forests would then use `cpu // n_jobs` threads with no setting. That is
  Eric's main case. Under the working assumption, a default fit at `n_jobs=1` still fits its
  forests on one thread, and he must set `threads_per_fit` to change that. The docs must say
  which.
- **Resolution.** This is more than "a small change in the resolution step". `map_parallel` must
  resolve "auto" to an int in the caller and hand that int down. Otherwise a nested
  `map_parallel` at `n_jobs=1` inside a worker, such as a `SuperLearner` inside a cross-fit task,
  recomputes `cpu // 1` and oversubscribes the machine again.
- **N3.** It goes away.
- **Bitwise invariance.** At the default, results would vary with both `n_jobs` and the core
  count. That makes N6 (provenance) more pressing.

These stay the same: A2.5's pinning, N1 (an estimator's `None` means "inherit"), N2's default
signal, N4, N5's int witness and A2.6's file list.
