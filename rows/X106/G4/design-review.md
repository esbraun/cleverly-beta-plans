# X106 part G4 design review

Stage: **plan review** (procedure "Review the plan before implementation"). Reviewed:
`rows/X106/G4/comparison-plan.md` rev 1. Binding context: `rows/X106/plan.md` rev 3 sections 2
and 3.7 G4 (not reopened here), `external-review/scaling-assessment-2026-11-14/review-procedure.md`,
part A's harness and counting rules (`rows/X106/A/comparison-plan.md`, "Harness" and "Counts and
rules"). Evidence read: `rows/X106/G4/evidence/2026-11-20/` (profiles, timing and equivalence
outputs, scripts). Code: baseline worktree `/home/user/g4-base` (cleverly-tmle main `8eafe154`),
candidate prototype `/home/user/cleverly-tmle` branch `claude/project-thread-wagbtn` at `ac5063e3`
(`git diff origin/main`). Reviewer: Opus design review, 2026-11-20.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdicts

| component | verdict | gating findings |
| --- | --- | --- |
| G4a tilt sweep (E, bitwise) | READY (findings 7, 8, 9 and 10 before the witnesses are final; 11 before any run) | none |
| G4b marginal sides on `n_jobs` (E, bitwise) | REVISE | 1, 2 |
| G4c guarded DR-TMLE truncation curve ("assessed, no change") | REVISE | 3 |

Counts: **blocker 0, major 3, minor 8, nit 5.**

## How the checks were made

Small checks only, on this 4-core container, thread variables at 1 unless stated, Python 3.13,
scikit-learn 1.9.1, each arm imported through `PYTHONPATH=<worktree>/src` with `cleverly.__file__`
printed. No number here counts toward a pilot. Scripts were kept in the session scratchpad
(`/tmp/claude-0/-home-user/e6f93fc3-b6eb-58fc-b934-ccae87d71961/scratchpad/g4r/`).

- **Diff read in full** (`_tilt_targeting.py`, `missingness.py`, `marginal.py`, the new test).
  Every array `TiltInputs` stores was traced to its readers: `solve_tilt`
  (`_tilt_targeting.py:168-223`) copies through `np.clip`/`np.where` and never writes into an
  argument; `arm_columns`, `contrast_columns`, `arm_mean_curves`, `contrast_curves`,
  `natural_course_curve`, `tilted_regression` and `residual_block` (`:99-381`) allocate their
  outputs. `report(None)` passes views (`scaled[slice(None)]`, `g[slice(None)]`) of the cached
  arrays, read only. The contrast fold rescaling (`:720-731`) writes into the freshly built array
  before it is stored. The `solved` cache stays per call, the column cache keys are the same keys
  the solve cache already used, and `inputs` dicts are local to one `_tilt_payload` or one
  `tipping_gamma` call, so nothing leaks between calls or results. No other caller of
  `targeted_tilt_estimates`, `_targeted_tilt`, `_tilt_payload` or `_tilt_frame` exists
  (grep over `src/` and `tests/`). `tilt_missingness`, `bounded_propensity` and
  `_validation_weights` raise no warning, so building them once per draw instead of once per
  tilt removes no warning. The `missingness_bound` `DataWarning` in `solve` keeps its text, order
  and `stacklevel=2`.
- **Unit witnesses.** `tests/unit/test_tilt_sweep_reuse.py`: 12 passed in 6.7 s. The four
  `solve_tilt` reference cases end finite (n_iter 8, 22, 8, 200; the `tol=0` case runs all 200
  steps), so the byte comparison is not comparing NaNs. The tipping-search construction-count test
  does reach root evaluations: on its fixture `tipping_gamma` returns 3.57 after 2,056
  `targeted_tilt_estimates` calls (2 draws x 1,024 probes plus the Brent steps).
- **G4b warnings at `n_jobs > 1`.** A weighted continuous fit (n = 1,500, `cross_fit=False`) and
  `marginal_sensitivity_bounds(r, gamma=(1, 2), pseudo_outcome_learner=KNeighborsRegressor())`,
  which makes `fit_learner` warn that the learner ignores `sample_weight`. Captured under
  `warnings.catch_warnings(record=True)` and an enclosing `cleverly._warnings.recording()`:

  | arm, fit `n_jobs` | Python warnings in the caller | records | frame digest |
  | --- | ---: | ---: | --- |
  | baseline, 1 | 20 | 20 | a3d8f4df32c5 |
  | baseline, 2 | 20 | 20 | a3d8f4df32c5 |
  | candidate, 1 | 20 | 20 | a3d8f4df32c5 |
  | candidate, 2 | **0** (printed on a worker's stderr) | 20 | a3d8f4df32c5 |

- **G4b process-tree memory.** Continuous probe fit at n = 5,000, `marginal_sensitivity_bounds`
  with default arguments, parent polls the process tree every 20 ms: incremental tree RSS
  **8.3 MiB at `n_jobs=1`, 1,084.7 MiB at `n_jobs=4`** (six child processes alive at the end).
- **G4b assessment-cache marks.** `result.sensitivity.marginal_bounds()` on the binary probe fit
  (n = 2,000) files a pinned entry (`evictable=False`) in both arms, so the new
  `note_parallel()` mark on the binary path changes no observable cache state today.
- **HistGradientBoosting thread count.** Quantile and squared-error HGB (the marginal defaults) at
  n = 5,000 and 20,000 under `threadpool_limits(1, 2, 4)`: predictions bitwise identical.
- **G4c learner-fit reuse.** DR-TMLE fixture at n = 5,000 on the baseline, every `fit_learner`
  call in `truncation_curve` keyed by (learner type, `get_params()`, bytes of X, y and
  `sample_weight`): **2,190 fits, 562 distinct problems**; 262 problems are fitted exactly 7 times
  and 8 problems 8 times, 292 once. Learner fit time 3.4 s of a 6.2 s curve.
- **Exception pickling** for side failures under processes: `MethodConfigurationError`,
  `DataError` and `CapabilityError` (with a `RefusalReason`) round-trip through pickle with type,
  message and refusal intact.

## Findings

### 1. Major (G4b). Warnings from a side vanish from the caller at `n_jobs > 1`, and the planned warning witness cannot see it

The plan says `map_parallel` "replays each task's warnings in task order at every `n_jobs`". It
replays **records** only (`utils/parallel.py:175-180`, `_warnings.py:169-186`): a warning raised in
a loky worker never reaches the parent's `warnings` machinery, and `merge` is a no-op when no
recorder is active. `marginal_sensitivity_bounds` opens no recorder of its own (`marginal.py` has
no `recording`/`records_fit`), so on a direct call at `n_jobs > 1` the warning is gone except on a
worker's stderr. The check above reproduces it: 20 Python warnings at `n_jobs=1` and on the
baseline at any `n_jobs`, 0 on the candidate at `n_jobs=2`. The lost warning here is
scientifically material (a learner silently ignoring the sampling weights). scikit-learn's own
warnings (`ConvergenceWarning` from `QuantileRegressor`/HiGHS or a user learner) are not raised
through `cleverly._warnings.warn`, so they are never recorded and are lost at `n_jobs > 1` even
inside a recorder. A user filter `simplefilter("error")` no longer applies inside a worker. The
planned witness ("a learner that emits a `ConvergenceWarning` yields the same recorded
warnings at `n_jobs=1` and `2`") compares two empty record lists and passes on the defect.

Fix: before implementing, make G4b's parallel path deliver every warning to the caller as the
serial path does. One route: run each side under `warnings.catch_warnings(record=True)` with
`simplefilter("always")` in the task, return the `WarningMessage`s with the value, and in the
parent replay them in task order with `warnings.warn_explicit(message, category, filename, lineno,
module=..., registry=<that module's __warningregistry__>)`, so the parent's filters and
once-per-location registry decide visibility exactly as for a serial run. Keep the cleverly records
on the same path. Then replace the witness with one that compares, outside any recorder and inside
one, the list of (category, message, filename, lineno) seen by the caller under
`catch_warnings(record=True)` at `n_jobs=1` and `2`, using one cleverly warning (the weighted
`KNeighborsRegressor` case above) and one third-party warning (a `QuantileRegressor` or user
learner that raises `ConvergenceWarning`), with a mutation control that drops the replay and must
fail. If the owner prefers to declare a warning-delivery deviation instead, that is not mode E and
needs saying so in the plan before runs.

### 2. Major (G4b). The worker-memory nonregression limit cannot be met by construction

The plan's G4b memory line is "incremental stage RSS at `n_jobs=4`, 30k ... limit 1.5 of
baseline". Part A's incremental stage RSS is the polled process-tree peak minus the child's own
RSS at the start marker. At `n_jobs=4`, the tree gains four loky workers, each importing NumPy,
SciPy, scikit-learn and cleverly. At n = 5,000 the measured increment is 8.3 MiB serial against
1,084.7 MiB with four workers, a ratio over 100. At 30k the baseline increment is still tens of MiB,
so the cell fails whatever the change does. The limit measures worker start-up, not "each worker
holds its side's arrays".

Fix: declare before runs (a) whether the pool is cold or warm at the stage start marker (the
fit with `n_jobs=4` may already have started loky's reusable executor, and the procedure wants
cold and warm reported separately); (b) a measurement that separates worker baseline from work,
for example warm the pool with a no-op `map_parallel` before the start marker and record each
worker's RSS at that point, then judge the increment above it; and (c) a limit in those terms
with a predicted value, such as at most `n_jobs` x (the per-side arrays sent plus the learner's
working set) above the warmed baseline, with the 20 MiB floor of plan 2.2. Report the cold-pool
whole-tree peak beside it, labelled, as the user-facing cost.

### 3. Major (G4c). "No mode-E change" rests on an incomplete search: three quarters of the curve's learner fits repeat an identical problem

The plan rejects reuse across bounds because certifying inactive clipping needs all 55 bound
sites instrumented. That argument is sound for reusing a whole retarget. It does not cover a
cheaper exact saving one level down. A learner fit is a function of its learner, its training
arrays and its weights; it does not read the bound. On the baseline at n = 5,000, `truncation_curve`
makes 2,190 `fit_learner` calls for 562 distinct (learner, X, y, weights) problems; 262 problems
are solved exactly seven times, once per non-clipping bound. A per-call memo keyed on the
learner's parameters and the bytes of its inputs, applied where the learner is known to be a pure
function of them (seeded through `seed_unset`, no callback), would skip about 74% of the fits
bitwise without any clip certificate. Learner time was 3.4 s of the 6.2 s curve here and 13.3 of
26.8 s at 100k in the plan's profile. The reduced refits run in `map_parallel` workers, so the
memo would have to deduplicate payloads in the parent before dispatch, not cache inside a worker.
The counter-argument is real and should be weighed in the plan, not skipped: the package declines
to treat refits as deterministic (`assessment.py:6118-6124`, "a learner's nested splitter or a user
callback can read global state"), so a memo is exact only for an allow-listed set of learners, and
an unseeded stochastic learner would change its global RNG consumption. The plan's "960 learner
fits" at 100k also does not match the 2,190 counted here at 5k; state how fits were counted.

Fix: record this measurement in G4c and decide explicitly. Either propose it as a further mode-E
component (allow-list, key definition, memory bound for retained models, a witness that the curve
frame is bitwise unchanged on a fixture where one bound clips, a work guard on distinct-fit count,
and a mutation control in which a learner reading global state is wrongly admitted and the
witness fails), or keep "assessed, no change" with this reason and the numbers. Either outcome
satisfies G4; leaving the alternative out does not.

### 4. Minor (G4b). `n_jobs=1` does not take exactly the old path

The plan says "at the default `n_jobs=1` the code path is the serial loop it was". At `n_jobs=1`
`map_parallel` still wraps each side in `run_recorded` and `merge`s its records
(`utils/parallel.py:160-180`) and calls `note_parallel()` first, which adds a `"parallel"` mark to
any enclosing `recording_marks()` frame. The binary branch also goes through `map_parallel` with
`n_jobs=1`, so a closed-form binary call is now marked as having run a parallel section. The
records come out the same (counts are summed by the same `_combined` rule), and the binary
`marginal_bounds` cache entry is pinned in both arms, so nothing observable moves today. A
later row that made binary marginal bounds evictable would find it silently pinned.

Fix: keep the binary sides in a plain loop (only the continuous branch calls `map_parallel`), and
state precisely what the `n_jobs=1` path now does. Add to the witnesses a check that the recorded
warnings and the marks of one continuous and one binary call at `n_jobs=1` equal the baseline's.

### 5. Minor (G4b). The independence argument holds under conditions the evidence does not exercise

Learner independence holds: `fit_learner` clones (`learners/_fitting.py:244`), sklearn's clone
deep-copies a `RandomState` parameter, so every fit starts from the same generator state in either
mode, and `seed` is the draw's integer seed (`marginal.py:1035`). Two conditions remain. (a)
Threads: the evidence runs with thread variables at 1, so loky's per-worker inner thread limit
never differs from the serial run. HGB was bitwise across 1, 2 and 4 OpenMP threads in my check,
but that is a property of scikit-learn 1.9.1, not of the code. (b) Memmapping: joblib memmaps
arguments over 1 MB read-only. At n = 4,000 (`equiv_marg.py`) `x` is 64 KB and at 30k 480 KB, so
the read-only path is first reached at the 100k descriptive cell, outside any witness.

Fix: state both conditions in the plan. Add to the fast-suite witness one `n_jobs=2` call under
`joblib.parallel_config(max_nbytes="1K")` (forces read-only memmaps) and one with thread limits
left unset (or set unequal between parent and workers through `inner_max_num_threads`), each
bitwise against the serial reference. Add a lambda `quantile_learner` factory to one case, since
the factory now crosses a process boundary.

### 6. Minor (G4b). The ladder and the claim's configuration need stating before runs

Acceptance at 30k is a loosening of plan 2.2's 100k pilot cell, and 300k and 1m are omitted
without a word. The reasons exist (the baseline is about 350 s at 100k and, at the measured
n^1.8, about 2,500 s per call at 300k) and should be written down, with 300k and 1m recorded as
"not attempted (cost)" and the extrapolated baseline bound, in the procedure's vocabulary. The
acceptance also runs with thread variables at 1. With threads unpinned the baseline's HGB fits
use every core serially, so the gain would be smaller. Say that the claim covers only the pinned
configuration.

Fix: add the reasons and statuses to the G4b cells, and one sentence on the configuration the
claim covers.

### 7. Minor (G4a). The memory claim is not true with several draws

"Memory unchanged (the shared inputs are arrays every solve already held)" holds for one draw.
The `inputs` dict keeps every draw's `TiltInputs` alive for the whole sweep, because the sweep
loops gamma outside and draws inside (`missingness.py:824-832`). The baseline held one draw's
arrays at a time, transiently. Per draw, at K = 2 and the ATE alone, the retained set is about
`received` 8n, `observed` n, `scaled` 8n, mechanism 16n, regression 16n, propensity 16n and arm
columns 32n bytes, about 97n, plus 16n per extra group or contrast key and 8n of folds under
`cv_evaluation`. With `repeats=5` at 1m that is about 400 MB that did not coexist before.

Fix: replace the claim with the bound above. Add a descriptive incremental-RSS cell with
`repeats=3` at 100k (or a `tracemalloc` witness at small n that the retained bytes are at most the
declared multiple of n per draw), and keep the 10k nonregression as declared.

### 8. Minor (G4a). Enforce "nothing downstream writes" rather than argue it, and give the shared-vs-fresh witness a mutation control

The shared-vs-fresh test detects a write into an array `TiltInputs` owns, because the shared copy
persists across five gammas while the fresh one is rebuilt. It is blind to a write into an array
both paths share by reference. `self.weights` is `data.weights` itself, and outside the
fold-evaluated construction `self.solve_weights` is too (`estimators/tmle.py:6709-6710`). No
current code writes into them, but nothing stops a later edit to a curve builder from doing so,
and the sharing turns such a write from a per-tilt local bug into cross-tilt contamination.

Fix: in `TiltInputs`, store read-only views of every array (`a = a.view(); a.flags.writeable =
False`, which leaves the caller's base array writable) and the cached builders' outputs, so a
write raises at once. Add a unit test that writing into each stored array raises, and a mutation
control: monkeypatch `arm_mean_curves` to write into its `propensity` argument and show that the
shared-vs-fresh test fails (or raises) without the read-only views.

### 9. Minor (G4a). The warning path is never exercised by any witness

All six public digests record zero warnings (the last field of every line of
`eq-*-2k.txt` is 0), and every unit witness runs under `simplefilter("ignore")`. The one warning
on this path, the `missingness_bound` `DataWarning` in `solve` (`_tilt_targeting.py:584-593`),
fires per (key, gamma, draw). Sharing should not move it, but the plan claims the warning set
bitwise and has no case where it is non-empty.

Fix: add one equivalence fixture that triggers it (a high `missingness_bound` or an extreme tilt
on a fit with low response probabilities), and compare the ordered list of (category, message,
filename, lineno) across arms in the evidence digest. In the shared-vs-fresh unit test, record
warnings and compare them instead of ignoring them.

### 10. Minor (G4a). Equivalence fixtures miss weights with clusters and strata under fold evaluation

`TiltInputs` now builds `_validation_weights`, whose stratified branch
(`fold_evaluated_stratum_weights`, `tmle.py:6711-6714`) no fixture reaches, and `report` reads
`data.cluster`. The six fits cover cross-fitting, contrasts, three arms, fold evaluation and
repeats, but no sampling weights, clusters or baseline strata. The procedure's stress list for
sensitivity names cluster sizes and missingness.

Fix: add a weighted clustered fit and a stratified `cv_evaluation=True` fit to `equiv_tilt.py`,
and the weighted case to one shared-vs-fresh unit construction.

### 11. Minor (G4a). The 1m omission and the runner arithmetic are argued from the wrong rule

"1m is not run: the baseline extrapolates to over 30 minutes per call, past the 90-minute runner
rule for any paired count". At about 33 min (baseline) plus 22 min (candidate), one 1m pair is about
55 min, inside 90 min. The 90-minute rule decides where a run goes (part thread or runner
thread), not whether it runs, and plan 2.2 asks for 1m "where safe"; memory at 1m is not the issue
here. Separately, "about 10 pairs of 3 to 4 minutes for both arms" undercounts. One pair is about
196 s + 127 s plus two fixture fits, about 5.5 min. The pilot (5) plus n = 7 is about 67 min, and
n of 11 or more passes 90 min.

Fix: either run one descriptive 1m pair in a runner thread, or record 1m as "not attempted
(cost)" with the extrapolated baseline bound. State the runner rule numerically: the acceptance
cell moves to a runner thread when the pilot sets n at 11 or above.

### 12. Nit (G4a). The `KeyError` keeps its class, not its message

The old lookup raised `KeyError(3.0)` for an unknown code. The new code raises
`KeyError("a treatment value is not one of the fitted arms")` (`_tilt_targeting.py:461-462`). On a
valid fit `data.treatment` holds arm codes only, so the path is unreachable. Write "same class,
new message, unreachable on a fitted result" in place of "as before".

### 13. Nit (G4a). One more bitwise saving inside the iterate, and the remainder to record

`logit(q)` is computed in `covariates` and again in the update at the same `q`
(`_tilt_targeting.py:181, 222`). Returning it from `evaluate` saves one `logit` per iteration
(about 2,900 calls, about 0.2 s at 10k, about 1.5%). Optional. Under "what remains expensive",
record the candidate profile's remainder: `finish` 3.3 s of 13.6 s at 10k
(`curve_acceleration` 2.6 s over 4,096 estimates), the reason for the rejected psi-only path.

### 14. Nit (G4a). No work guard for the `missingness_tilt` grid

The counted-construction test covers `tipping_gamma`. `missingness_tilt` shares inputs through the
`inputs is None` branch of `_tilt_payload` (`missingness.py:720-721`) and is a descriptive cell,
with no guard. Add the same count (one `TiltInputs` per draw for a 9-point grid on a
`repeats=2` fit).

### 15. Nit (evidence). Reproducibility of stage 0

`equiv_marg.py` and `time_tip.py` put `/tmp/claude-0/g4` on `sys.path` rather than the evidence
directory. `environment.json` is not in `evidence/2026-11-20/`. The candidate `n_jobs=3` marginal
digests appear only as "identical digests", not as raw lines. The prototype is one commit, but
the rollback plan needs G4a and G4b as separate commits. Fix the paths, add the environment
record, keep raw outputs, and split the commit before the PR.

### 16. Nit (G4b). Pool over the whole grid instead of per gamma

`_draw_sides` is called once per (gamma, draw) (`marginal.py:1391-1394`), so each pool call gets
four tasks, and at gamma = 1 all four are trivial closed forms that still pay dispatch. One
`map_parallel` over every (gamma, draw, side) would give eight heavy tasks on four cores with
better balance across taus. It would compute later gammas before the ratio refusal at the first
undefined gamma (`:1400-1414`), so the refusal text and order would have to be preserved. Not
required; record it as considered.

## Scope against plan 3.7 G4

All three named paths were profiled and each has a declared outcome. The rule that quantile and
tail learners, the root search and the HiGHS LP are out of G is respected: G4a keeps the dense
grid and every Newton path, and G4b changes no fit. Nothing in scope is dropped, apart from the
G4c alternative in finding 3 and the stress dimensions in findings 6 and 10. The DR-TMLE fixture
choice (linear reduced learners, both guards) is justified in the plan.

## Summary

G4a is READY. The solve rewrite is bitwise in the code and in the unit witness. The shared inputs
are read-only in practice and local to one call, and every removed recomputation is tilt-invariant.
What remains is witness hardening (read-only views with a mutation control, a non-empty warning
case, weights, clusters and strata fixtures) and corrected memory and 1m statements. G4b is REVISE:
at `n_jobs > 1` the side warnings disappear from the caller, which breaks the mode-E claim and
which the planned witness cannot detect, and the worker-memory limit fails by construction. G4c is
REVISE: the curve repeats about 74% of its learner fits on identical inputs, which a parent-side
memo could skip bitwise for pure learners. The plan has to weigh that and record a decision before
"assessed, no change" stands.

## Re-review of rev 2

Stage: **plan review, round 2**. Reviewed: `rows/X106/G4/comparison-plan.md` rev 2. Candidate code:
`/home/user/cleverly-tmle` at `c0650c14` (`git diff origin/main`, and `git diff ac5063e3 c0650c14`
for the rev 2 changes). New evidence read: `eq2-*-2k.txt`, `warn-bound-warning-*.json`,
`equiv_tilt.py`. Reviewer: Opus design review, 2026-11-20. As before, small checks only, thread
variables at 1, scripts in the session scratchpad (`.../scratchpad/g4r/`).

### Verdicts (rev 2)

| component | verdict | gating findings |
| --- | --- | --- |
| G4a tilt sweep | READY | none (R5 nit) |
| G4b marginal sides on `n_jobs` | READY (R1 before acceptance runs) | none |
| G4c truncation curve, "assessed, no change" | READY as a decision record (R2 before the acceptance packet) | none |

New findings: **blocker 0, major 0, minor 2, nit 4.** Review 1's findings 1 to 16 are resolved or
answered as recorded below, except where R1 to R6 narrow them.

### What was checked

- **Tests.** `tests/unit/test_tilt_sweep_reuse.py` and `tests/unit/test_marginal_parallel_sides.py`:
  27 passed in 22 s. The warning witnesses assert a non-empty serial list. The replay mutation
  control fails without `_replay`. The caller `"error"` filter test raises from a worker's warning.
  The read-only mutation control raises on the first tilt.
- **Read-only views (8).** `_frozen` (`_tilt_targeting.py:431-435`) takes a view and clears its
  write flag, so `data.weights` and the other base arrays stay writable. It covers every stored
  array and every cached builder output except the `folds` index list (R5). The `eq2` digests are
  unchanged from rev 1 on the six original fits, so the flag changes no number.
- **Public equivalence (9, 10).** The nine `eq2-*-2k.txt` lines match across arms, apart from the
  arm's own path in one fit-time `PositivityWarning` echoed to stderr. The bound-warning fit gives
  1,619 `DataWarning`s, equal in order, category, message and file across arms
  (`warn-bound-warning-*.json`). Leaving out line numbers is justified: the same statement moved
  from line 542 to 631. A stratified `cv_evaluation=True` fit with missing outcomes is refused by
  the fit itself, so the stratified fold-weight branch cannot reach the tilt. I accept that
  reasoning in place of the fixture review 1 asked for.
- **G4b serial path (4).** At `n_jobs=1`, and for the binary sides, `_draw_sides` runs the plain
  loop (`marginal.py:1101-1105`): no `run_recorded` wrapper and no `note_parallel` mark. Finding 4
  is resolved.
- **G4b warnings under filters other than `"always"`.** One process per case, weighted fit,
  `gamma=(1, 2)`, 20 warnings when every one is shown:

  | caller filter | `n_jobs=1` shown | `n_jobs=2` shown (rev 2 replay) | `n_jobs=2`, replay with `registry=None` |
  | --- | ---: | ---: | ---: |
  | `"always"` (the witness) | 20 | 20 | 20 |
  | `"default"` (Python's normal action) | 20 | **1** | 20 |
  | `"module"` | 20 | **1** | 20 |
  | `"once"` | 20 | **1** | 1 |

  The same pattern holds for the third-party `ConvergenceWarning` (location `_fitting.py:265`), and
  a second call in the same process repeats it (20 against 1).
- **G4b memory with a warmed pool (2).** Continuous probe fit at n = 5,000. A no-op `map_parallel`
  at `n_jobs=4` runs before the start marker, then the incremental process-tree peak is measured
  above the tree RSS at the marker: **9.7 MiB at `n_jobs=1`, 37.5 MiB at `n_jobs=4`**. The
  increase of 28 MiB includes the workers' first real imports (HiGHS, boosted trees) and sits far
  below the declared 4 x 64 MiB allowance. The measurement now judges the work, not worker
  start-up, so finding 2 is resolved.

### R1. Minor (G4b). The replay shows fewer warnings than the serial loop under Python's default filters

Rev 2 says the replay lets "the caller's filters and the once-per-location registry decide
visibility as in the serial loop". The table above shows otherwise for every action except
`"always"` and `"ignore"`/`"error"`. In the serial loop, the filter list is changed between fits
(a `catch_warnings` block inside the per-fit path mutates the filters and so invalidates the
registries), so every warning is shown again, 20 of 20, even under `"once"`. The replay calls
`warn_explicit` back to back with the module's real registry, so the location's first warning
fills the registry and the other 19 are dropped. The set of distinct (category, message,
location) values is the same. Only the count differs, and it differs under Python's ordinary
default action. All the unit witnesses use `simplefilter("always")`, so none of them sees this.

Fix, before acceptance runs, either of:
- Match the serial count. Replaying with `registry=None` matches `"default"` and `"module"`, as
  the table shows. `"once"` still differs, because its registry is global; declare that
  difference.
- Declare the contract: the ordered list is identical under `"always"`, and the distinct set is
  identical under every other action.

In both cases add a witness under `simplefilter("default")` in a fresh registry that asserts the
chosen contract, and correct the sentence in the plan.

### R2. Minor (G4c). The decision record is adequate, but one premise is false and the question has no owner

The record now has the measurement, the exactness condition, the package decision it would
change (`assessment.py:6118-6124`), the risk from an unseeded learner, and an escalation. That is
enough to let "assessed, no mode-E change in G" stand. Two corrections remain:
- "For the listed linear and logistic learners the refits are the cheap part" is contradicted by
  the plan's own profile. On this fixture the reduced learners are `LinearRegression`, and the
  refits take 13.3 of 26.8 s at 100k (3.4 of 6.2 s at 5k in review 1). Replace it with the true
  statement: an allow-list of linear and logistic learners would save about half of the curve on
  the fixture, but would not cover the Super Learner and user learners that a real guarded fit
  uses, where purity cannot be assumed.
- "Put to the X106 lead and Eric as a question" needs an owner, a place it is tracked (an X106
  follow-up line or roadmap entry), and a trigger, as the procedure requires for every exception.

### R3. Nit (plan text)

G4b still says the learners are "seeded per side by `seed_unset`". The seed is the draw's
(`marginal.py:1035`), shared by every side, which is why the sides agree across modes. The rev 2
answer to nit 16 discusses the tilt inputs. Nit 16 was about putting the marginal sides of every
gamma and draw into one `map_parallel`. Reword both. Also state that the pool warm-up runs in
both arms, so the baseline's tree RSS at the start marker includes the same idle workers.

### R4. Nit (G4b). A failing side drops the earlier sides' warnings

If one side raises in a worker, `map_parallel` re-raises before `_replay` runs. The caller gets
the exception but none of the warnings that sides earlier in task order raised; the serial loop
would have shown them first. The records are lost too, since `map_parallel` merges only after
every task returns. This is rare and does not affect results. Record it as a known difference,
or catch the exception per task and replay up to it.

### R5. Nit (G4a). The fold index list is not frozen

`TiltInputs.folds` (`_tilt_targeting.py:482-486`) is a list of writable index arrays. Nothing
writes into them. For consistency with finding 8, pass them through `_frozen` too.

### R6. Nit (G4b). A warning whose source module is not found replays without a registry

`_replay` searches `sys.modules` for the module whose `__file__` equals the warning's filename. A
warning from a frozen or extension module, or one whose path differs between parent and worker,
gets `registry=None` and `module=None`. If R1 is resolved by keeping the registry, this mixed
behaviour should be stated. If R1 is resolved with `registry=None`, the lookup can go.

### Summary (rev 2)

G4a READY. G4b READY: the warning loss and the memory limit of review 1 are fixed. R1 is a smaller
residual: under Python's default filters the caller sees 1 of 20 repeated warnings where the
serial loop shows all 20, and it must be matched or declared before acceptance runs. G4c READY as a
decision record, once R2 corrects the "cheap part" premise and gives the question an owner. New
findings: 0 blocker, 0 major, 2 minor, 4 nit.
