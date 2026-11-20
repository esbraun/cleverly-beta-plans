# X106 G4 implementation review

Reviewer: independent Opus implementation review, 2026-11-20.
Diff: `git -C /home/user/cleverly-tmle diff origin/main..ed663efc` (branch
`claude/project-thread-wagbtn`, 3 commits on main `8eafe154`, which is also the merge base and the
`/home/user/g4-base` HEAD). Design: `comparison-plan.md` rev 2.1 and `design-review.md`.

## Verdict

**Merge after fixes.** G4a (tilt sweep) is correct and bitwise; I found nothing to block it. G4b
(parallel marginal sides) gives bitwise numbers on the default loky backend, but its warning
capture is not thread-safe. On a thread backend it corrupts the process's warning state (finding
1, major). It also does not honour module-scoped filters, which the declared contract says it does
(finding 2). Fix 1 before merge. Fixes 2 to 4 are small and belong in the same PR.

Counts: 0 blocker, 1 major, 3 minor, 5 nit.

## What I checked

- **`solve_tilt` (G4a.1).** `evaluate` computes the covariates, the received-arm rows, `total`
  and `relative` with the same expressions, in the same order, as the old `covariates` and `score`.
  The Newton step reads the arrays that the convergence test produced at the same iterate. In the
  old code those were recomputed from identical `(q, p)`, so they were the same values. Nothing
  after the loop reads `hq`, `hp` or `total`. The `while ... else` exit and the `n_iter` count are
  unchanged. Bitwise: yes. The witness keeps the pre-G4 loop verbatim and runs it at K = 2 and 3,
  J = 1 to 3, with `tol=0` running all 200 steps. The `expit` count guard (`1 + 3 n_iter`) is a
  deterministic work witness.
- **`TiltInputs` (G4a.2).** Every array is built by the expression the per-tilt code used.
  `received` uses a stable `argsort` plus `searchsorted` over the float arm codes. It returns the
  same column index as `column[float(code)]` for unique arm codes, its dtype is `int` (tested), and
  an unknown code still raises `KeyError`, with the message change declared in plan nit 12.
  Cached arm columns are keyed by `("arm", group)`, `("contrast", group, (arm, versus, on))` and
  `"natural_course"`. Each depends only on the group's bounded propensity, the column triple and
  the draw's folds, so the cache does not depend on gamma or direction. `build` binds `g`, `pair`
  and `on` through defaults, so late binding is not an issue. All stored arrays, including fold
  indices since `ed663efc`, are read-only views. The curve builders allocate their outputs, and
  `solve_tilt` copies through `np.clip` and `np.asarray`. The tests pass, so no write path exists
  on the covered constructions.
- **Sharing scope.** `_targeted_tilt` keys inputs by draw position. `_tilt_payload` creates one
  dict per call: the public `missingness_tilt` at `missingness.py:538` passes none, so sharing
  covers its grid. `tipping_gamma` shares one dict across the baseline row, the probe frame and the
  Brent evaluations. The direction and `arm_gamma` are fixed within a call, and `TiltInputs` reads
  neither. The `ConvergenceWarning` `stacklevel=4` in `_targeted_tilt` still points at the same
  frame, because the call depth did not change.
- **Other callers.** `targeted_tilt_estimates` and `solve_tilt` are called only from
  `missingness.py` and from tests (`test_missingness_tilt_targeted.py`). The new `inputs=None`
  default builds a fresh `TiltInputs`, so those calls behave as before. `_draw_sides` is called only
  from `marginal_sensitivity_bounds` (`marginal.py:1425`), which is also the route behind the
  `marginal_bounds` assessment.
- **Marginal sides (G4b).** Every payload is built before any side runs, and no payload reads
  another side's output. `fit_learner` clones each template (`learners/_fitting.py:244`), and
  sklearn's `clone` deep-copies a `RandomState` parameter. A shared user learner, or a learner
  seeded with a `RandomState`, therefore gives the same fits in workers as in the serial loop. The
  serial branch at `n_jobs=1`, and for every binary side, is the old loop with no recorder and no
  parallel mark.
- **Equivalence evidence.** `evidence/2026-11-20/eq2-*-2k.txt`: all nine tilt digests and the
  1,619-warning bound case are identical between `cleverly-tmle` and `g4-base`. The lines differ
  only in timings and paths. `marginal-timing.txt` shows identical marginal frame digests for
  base `n_jobs=1`, candidate `n_jobs=1` and candidate `n_jobs=3`.
- **Studies.** Registered studies evaluate these paths:
  - `missingness_tilt_{law,properties,inference,pilot}` call the tilt paths.
  - `marginal_bound_coverage{,_properties}` call `marginal_sensitivity_bounds`.

  The marginal study fits use the `TMLE` default `n_jobs=1` (`tests/studies/marginal_bound_coverage.py:150-171`;
  `estimators/tmle.py:1449`), so they take the unchanged serial loop. The tilt path is bitwise.
  No study result moves and none needs regenerating. The module hashes in the Python manifests are
  not gated (CLAUDE.md), so no declaration is needed in `provenance-revisions.md`.
- **Tooling.** `ruff check` and `ruff format --check` pass on `src/cleverly/sensitivity` and both
  new test files. `mypy` reports no issues on the three modules and two tests. The targeted tests
  were run with `OMP_NUM_THREADS=1 -n 2`: both new files, `test_missingness_tilt_targeted.py`,
  `test_missingness_tilt_part_g.py` and `tests/unit/*marginal*.py`. **237 passed** in 440 s.
  A separate check confirmed that the `tipping_gamma` count witness does go through root
  evaluations: the search found a crossing at 3.57, with 5 single-gamma frames and one probe frame.
- **Docs build.** `_tilt_targeting` is a private module and is not in the API pages. No public
  docstring changed. No page needs touching for `-W`, apart from finding 4.

## Findings

### 1. Major: worker warning capture corrupts process warning state on a thread backend

`src/cleverly/sensitivity/marginal.py:1104,1112-1121`. `_captured_side` wraps the side in
`warnings.catch_warnings(record=True)`. On Python 3.13 that context manager swaps module globals
(`warnings.filters`, `warnings.showwarning`, `warnings._showwarnmsg_impl`) and is not thread-safe.
`map_parallel` passes `prefer=None`, so the work runs on threads in two cases:

- under an ambient `joblib.parallel_config(backend="threading")`, which `learners/_threads.py`
  treats as a supported route;
- by joblib's default for nested calls, when `marginal_sensitivity_bounds` runs inside any loky
  worker. I checked this with joblib 1.6.0: a `map_parallel` nested in a `map_parallel` task ran
  on `Thread-1 (worker)` and `Thread-2 (worker)` in the worker's own process. A simulation or
  bootstrap harness over fits made with `n_jobs > 1` reaches this.

Reproduction: four sides, each sleeping and then warning, under the threading backend (scratch
script `race.py`).

- Per-task captured counts came back `[1, 0, 1, 0]`. One warning leaked straight to stderr and two
  were lost.
- After the call, `warnings.filters[0]` was `('always', None, Warning, None, 0)`, and
  `warnings._showwarnmsg_impl` was the `append` of a dead list.
- A plain `warnings.warn` later in the same process printed nothing. Every later warning in that
  process is silently swallowed, including the package's `PositivityWarning`s. The package's
  records still arrive, because they travel by `ContextVar`.
- While the race is open, package code that branches on `catch_warnings(record=True)`
  (`learners/_glmstar.py:167`, `estimators/ep.py:1455`) can miss a warning raised in its own
  thread. A user learner that reaches those paths could take another numerical branch, and which
  one would vary from run to run.

The design reviews did not consider the thread backend, and no witness covers it.

Fix: capture only when the side runs in another process. Put the caller's `os.getpid()` in each
payload. In `_captured_side`, when `os.getpid()` equals it, run the side without
`catch_warnings` and return `[]`. Its warnings then pass straight through the caller's filters
from the worker thread. Alternatively, take the serial loop whenever joblib's active backend is
thread-based. Add a witness under `joblib.parallel_config(backend="threading")`:

- the bounds frame is bitwise equal to the `n_jobs=1` frame;
- `warnings.filters`, `warnings.showwarning` and `warnings._showwarnmsg_impl` are identical
  before and after the call;
- the caller sees the serial warning multiset (order across threads is not deterministic, so
  declare multiset equality for that backend).

Make it fail on the current code as the mutation control, then declare the thread-backend
contract next to the `"once"` exception in `_replay`'s docstring and in the plan.

### 2. Minor: replayed warnings bypass module-scoped filters

`src/cleverly/sensitivity/marginal.py:1124-1136`. `warn_explicit(message, category, filename,
lineno, registry=None)` passes no `module`, so Python derives the module from the file path
(`/…/sklearn/linear_model/_quantile`). A filter such as
`warnings.filterwarnings("ignore", module="sklearn")` matches its regex against the start of that
string and fails. Reproduction (`modfilter.py`): with that filter active, the serial call showed
0 warnings and the replay showed 1. A module filter on sklearn is a common idiom, and the
docstring says "Each one passes through the caller's filters". The serial and parallel paths
differ under a filter that the declared contract does not exclude.

Fix: in the worker, also return each warning's module name. Map `w.filename` to a name through a
`{m.__file__: name for name, m in sys.modules.items() if getattr(m, "__file__", None)}` lookup,
falling back to `None`. Pass `module=` to `warn_explicit`. Add a witness: under
`filterwarnings("ignore", module="tests.unit.test_marginal_parallel_sides")`, the `_NoisyLinear`
warning list matches at `n_jobs=1` and `2`. That list is empty in both, so pair it with the
existing non-empty `"always"` case.

### 3. Minor: closed-form Gamma = 1 sides are sent to workers

`src/cleverly/sensitivity/marginal.py:1098`. At `gamma == 1.0`, `_continuous_side` returns the
AIPW summand with no learner (`marginal.py:731-734`), and the default grid starts at 1.0. For
every draw at Gamma = 1, a fit with `n_jobs > 1` still dispatches 2 to 4 tasks to the pool. Each
task carries `x`, `y`, `e`, `mu`, `assignment` and the weights, which joblib dumps to memory maps
above 1 MB, as at 100k with two covariates. The parallel branch also calls `note_parallel()`. A
call whose only work is closed form, such as `gamma=(1.0,)`, then records a `"parallel"` mark and
becomes pinned in a budgeted assessment cache (`_assessment_cache.py:157`), where the serial
answer could be evictable.

Fix: `n_jobs = 1 if binary or gamma == 1.0 else resolve_n_jobs(...)`, and update the comment
("the binary sides and Gamma = 1, which are closed forms"). The existing bitwise witnesses cover
this branch.

### 4. Minor: the roadmap X106 (g) row does not record the delivery

`docs/roadmap.md:605`. Each delivered X106 part records "delivered: …" in its row with the measured
gain and "identical results" (see rows (a), (c), (e), (k), (l)). Row (g) still lists "profiles of
`tipping_gamma()` and the continuous marginal sensitivity" as work to do.

Fix: once the acceptance cells pass, add one sentence in the same PR. The tilt sweep evaluates
each Newton iterate once and builds its fixed inputs once per draw. The continuous marginal sides
run on the fit's `n_jobs`. Both give identical results. Give the measured ratios, and say that the
guarded DR-TMLE truncation curve was profiled and left unchanged. Then follow the documentation
procedure: `python -m tests.prose`, judge the findings, `python -m tests.prose --update`, record
the reasons in `tests/prose-report.md`, and run `nox -s docs`.

### 5. Nit: the sides comment overstates the seeding and the warning equivalence

`src/cleverly/sensitivity/marginal.py:1092-1097`. "with seeds fixed per side" can be read as each
side having its own seed. In fact every side uses the draw's seed through `seed_unset` (`:768`,
`:788`). "so the caller sees what the serial loop shows" ignores the declared exceptions:
`"once"`, a worker error, and, until fixes 1 and 2, module filters and thread backends.

Fix: "each fits its own learners from the draw's seed and reads no other side's output", and
"…replays them in task order (`_replay` states where that differs from the serial loop)".

### 6. Nit: the read-only witness does not cover the fold indices

`tests/unit/test_tilt_sweep_reuse.py:266-282`. Plan R5 made `TiltInputs.folds` read-only
(`_tilt_targeting.py:482`), but the array list in `test_the_shared_inputs_are_read_only` comes
from a fit without `cv_evaluation`, so `folds` is `None` and is not checked.

Fix: build `TiltInputs` on the fold-evaluated fixture and add `*inputs.folds` to the list.

### 7. Nit: type hint and docstring gaps

- `_tilt_targeting.py:523`: `build: Any` should be `Callable[[], FloatArray]`.
- `missingness.py:806-819`: the `_targeted_tilt` docstring does not mention the new `inputs`
  argument or that it fills the dict in place. `_tilt_frame` and `_tilt_payload` do mention it.
- `_captured_side` and `_replay` import `warnings` inside the function body. A module-level import
  is clearer and is what the rest of the file does.

### 8. Nit: Warning instances are pickled back from workers

`marginal.py:1121`. A worker returns `w.message`, the Warning instance, and `w.category`. A
warning class that cannot be pickled by reference, such as one defined inside a function, or one
whose arguments do not pickle, makes the `n_jobs > 1` call fail in joblib where the serial call
only warns.

Fix: return `str(w.message)` with the category. If you want to be defensive, catch a
`PicklingError` path by falling back to `UserWarning` and adding the category's qualified name to
the text. Recording this as a declared limitation is also acceptable.

### 9. Nit: the equivalence digests predate the final commit

`evidence/2026-11-20/eq2-*-2k.txt` were written at 07:15. `ed663efc` (read-only fold indices) was
committed at 07:20. The change cannot move a result, and the plan already repeats the digest at
every timed cell. Make sure the acceptance packet cites digests produced at the final head,
including after fixes 1 to 3.

## Remediation (commit `797f8057`)

1. Major, thread backend: `_captured_side` receives the caller's pid and captures only in
   another process; in the caller's process (a thread backend, or a call nested in a worker) a
   side raises its warnings in place. Witness `test_thread_backend_sides_raise_their_warnings_in_place`
   (bitwise frame, warning globals unchanged, same warnings as serial, no `catch_warnings`
   entered); mutation control `test_capturing_on_threads_is_what_the_guard_prevents` defeats
   the pid check and sees `catch_warnings` entered.
2. Minor, module filters: `_replay` passes `module=` from `sys.modules` by file. An explicit
   `module=None` drops the warning on CPython 3.13, so an unknown file omits the argument.
   Witness `test_a_caller_module_filter_applies_to_worker_warnings` at `n_jobs` 1 and 2;
   mutation control `test_dropping_the_module_name_bypasses_a_module_filter`.
3. Minor, Gamma = 1: kept on the serial loop. Witness `test_gamma_one_sides_stay_in_the_caller`.
4. Minor, roadmap: the (g) row gains its delivered line with the acceptance numbers.
5. Nit: the comment now says each side uses the draw's seed and points to `_replay` for where
   the warning equivalence holds.
6. Nit: the clustered fold-evaluated test checks that `TiltInputs.folds` are read-only.
7. Nit: `columns(build: Callable[[], FloatArray])`, the `_targeted_tilt` docstring names
   `inputs`, and `warnings` is a module import.
8. Nit: `_portable` sends an unpicklable warning as its text, and an unpicklable category as
   `Warning`. Witness `test_a_warning_that_does_not_pickle_travels_as_text`.
9. Nit: digests at the final head are `evidence/2026-11-20/eq3-*` and `warn3-g4-cand.txt`, all
   equal to the baseline. The acceptance run was relaunched at the final head (NOTES.md).

Targeted tests: 179 passed (tilt reuse, marginal parallel, marginal sensitivity, compositions,
reference and default, missingness tilt). ruff and mypy clean.
