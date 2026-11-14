# X106 C1 design review: comparison plan rev 1

**Verdict: REVISE** (plan-review stage; implementation may start once the four majors are
resolved in a rev 2 of the comparison plan. No blocker: nothing found makes the guard design
wrong in kind, and every fix is a change to the plan's phase model, witnesses, cell table or
benchmark limits.)

Counts: blocker 0, major 4, minor 6, nit 3.

Reviewer: Opus medium design review (X106 plan 2.2), 2026-11-14. Code at cleverly-tmle
`ace81996`; X6 PR A at `origin/claude/x6-part-a` `2221f6b3`; X106 plan rev 3 from
`origin/claude/x106-plan`. Scratch probe:
`/tmp/claude-0/-home-user/82c85e63-3e5c-5499-b0ab-d453f31c150b/scratchpad/review/pilot.py`
(the assessment's continuous fixture from `longitudinal/probe.py`, `horizons=(1, 2)`,
`n_folds=3`, `learner_folds=3`, `random_state=20261114`; prints the `tracemalloc` peak of
`fit` over `n*M`).

## Verified plan claims

| claim | verdict |
| --- | --- |
| `_fit_data` at `engine.py:610`, `_initial` at `engine.py:657`, grid at `engine.py:702`, `dlam`/`dgam` at `engine.py:732-733` | verified |
| `study.py:6825` `_estimate_continuous` builds the engine and calls `fit_data` | verified |
| `refit` -> `_copy` -> `_fit_data`; `_copy` is `copy.copy`, so a new attribute is carried (`engine.py:589-595`) | verified |
| refuter replays all go through `estimator.refit` (`validation/_continuous_survival_refute.py:295-299`) | verified |
| `continuous_truncation_curve` calls `_initial` directly, then `_target(..., consume=False)` per floor (`diagnostics.py:472-490`) | verified |
| every path that builds `(.., n, M)` arrays passes through `_initial` | verified: result methods (`result.py`) read `(n,)` influence curves; `covariate_balance` reads `(2, n, K)` record arrays (`sensitivity/balance_time.py:1052-1128`); plots read the record (`plotting/_continuous.py`); `simulated_confounding`, `omitted_variable_bounds`, `sensitivity_elements` and `benchmark` refuse continuous fits (`refuse_continuous_survival`); `sensitivity/positivity.py:1491-1495` routes to `continuous_truncation_curve`. No other path |
| direction `(2, J, n, M)` at `_targeting.py:240` | verified |
| binned density's guard raises `MethodConfigurationError`, `learners/density.py:211-216`; `available_memory()` with no check on `None`, `density.py:177-180` | verified |
| `available_memory()` is cgroup-aware (`utils/memory.py:129-153`) | verified; on this cloud class it reads 13.13 GiB, not 16 (finding 2) |
| `M = 59,980` at 100k; `dlam`+`dgam` = 178.75 GiB there and 17.47 TiB at 1m | verified (`M` recomputed: 59,980; `32 * 1e5 * 59980 = 1.919e11` B) |
| pilot: whole-fit peak about 188 nM at n = 1,000, J = 1 | verified: 188.0 (M = 599 in my draw, plan says 601; nit 1) |
| pilot: "walk peak falls from 152 to 136 nM because fixed costs stop dominating" | **wrong reason**: the 16 nM difference is one caller-held `(2, J, n, M)` array (finding 1) |
| 8k predicted about 6.6 GB | verified at 172 nM (6.64 GB); 7.26 GB with the term of finding 1 |
| 10k predicted about 10 GB | verified (10.24 GB; 11.19 GB with finding 1's term) |
| the study path's band is on by default | verified (`survival/data.py` `continuous_kwargs`: `simultaneous=True` when `None`); engine default is `False` (finding 7) |
| a guard refusal in a study replication | `MethodConfigurationError` is `FATAL` (`validation/_failures.py:31-37`): it stops the run, never becomes a failure row |
| fast-suite fixtures, docs examples and notebooks fit at n <= 2,000 | verified (sweep `n = 300`; `docs/examples/plots.ipynb` n = 1,000; `docs/user-guide/survival.md` n = 1,000; no unit fit above 2,000). No refusal risk |
| registered cells and per-worker share (plan section 7) | **incomplete and partly unsupported** (finding 2) |
| X6 PR A merges with "mechanical" rebase and witnesses kept green by the second PR | **not achievable as written for tightness** (finding 3) |

## Findings

### 1. major: the walk phase omits the initial jumps that `_target` keeps alive; the peak depends on the step count

Evidence. `_target` binds `jumps = initial.jumps.pop() if consume else initial.jumps[0]`
(`engine.py:875`), passes it to `walk`, and only deletes it after `walk` returns. `walk`'s
`del dlam` (`_targeting.py:410`) removes only its own name, so the initial `(2, J, n, M)` jumps
stay live through the whole walk. Once a step is accepted, `current` is a new array, and every
later trial holds the initial jumps beside `current`, `candidate` and both evaluations. A fit
whose walk accepts no step, or accepts one and stops, never pays it.

Measured (pilot.py, `tracemalloc` peak of `fit` / nM, same data, J = 1):

```text
$ python pilot.py 2000 fs nosim   ->  n=2000 M=1193 cf=False steps=1 peak/nM=170.6
$ python pilot.py 2000 cf nosim   ->  n=2000 M=1193 cf=True  steps=2 peak/nM=186.6
$ python pilot.py 1000 fs nosim   ->  n=1000 M=599  cf=False steps=2 peak/nM=188.0
```

Control: a scratch copy of the package with `_target` passing `initial.jumps.pop()` straight
into `walk` (no local name), run with `PYTHONPATH` pointing at the copy (`cleverly.__file__`
printed as the scratch path):

```text
n=2000 M=1193 cf=True  steps=2 peak/nM=170.6
n=2000 M=1193 cf=False steps=1 peak/nM=170.6
```

The 16 nM gap (`16 J` bytes per cell) is exactly that array. It also explains the plan's pilot
table: walk peak 152.2 at n = 1,000 against 136.1 at n = 2,000 (J = 1) is this array, not fixed
costs. For J = 3 it is 48 nM, about 13% of the pilot's 372.6.

Consequences. (a) Phase (d) as listed ("held `Problem`, `current`, `evaluation`, then ...")
under-predicts every fit with a second trial after an acceptance. (b) The upper-bound witness
passes for the wrong reason on any fixture whose walk takes at most one step. (c) If the term is
added, a fixture with at most one step overshoots by `16 J` nM, which at J = 3 alone exceeds
k = 1.10. (d) The truncation curve's docstring ("one extra `(2, J, n, M)` array over the fit's
peak", `diagnostics.py` Notes) is wrong in the same way, so `retained=True` must not add that
array a second time.

Remediation. Choose one in rev 2 and state it:
- preferred: drop the caller's reference (pass `initial.jumps.pop()` straight to `walk`, or
  `del jumps` before the call when consuming). Results are unchanged; the plan's bitwise
  "no result change" witness covers it. The walk peak then no longer depends on the step count,
  and the fit's peak falls by `16 J n M` bytes. List it as the third `engine.py` edit, and
  correct the truncation curve's Notes.
- or keep the code and add the term to phase (d) as a worst case.

Either way, every upper-bound, tightness and mutation fixture asserts `record.steps >= 2`
(the binding phase ran after an acceptance). Rewrite the pilot paragraph's reading.

### 2. major: the registered-cell table is incomplete, uses the wrong cloud budget, and "nothing reruns them" is contradicted by X6's next step

Evidence.
- Missing cells. The continuous-time study's properties module also runs `positivity_4k`
  (n = 4,000) and `both_fs_1k` as reported cells, and the robustness cells on the
  dependent-censoring law at n = 1,000 (`tests/studies/continuous_survival_properties.py:76-127`).
  The plan calls the 4k cells "pilot"; they are reported cells whose artifacts
  (`reported-cells.csv`, `reported-replicates.csv`) a declared run regenerates
  (`continuous_survival.py:145`). Measured `M` (5 draws each, `law.sample`):

  ```text
  base 4000: [2988, 3001, 2967, 2974, 2997]   positivity 4000: [2975, 2988, 2958, 2952, 2988]
  dependent_censoring 1000: [774, 787, 786, 786, 765]   base 1000: [736, 751, 751, 741, 730]
  ```

- Wrong budget. On this cloud machine class, `available_memory()` reads 13.13 GiB: MemTotal
  16,473,776 kB, MemAvailable 15,821,616 kB, but the cgroup v1 limit is 14,338,772,992 B
  (`/sys/fs/cgroup/memory/process_api/.../claude-code-bash/memory.limit_in_bytes`), and no swap.
  The plan's "16 GiB, 4 GiB per worker" does not hold. With about 3.3 GB per 4k fit
  (`272 * 4000 * 3000`), plus finding 1's term where the walk takes two steps, four concurrent
  4k fits and their interpreters sit at or over 13.1 GiB.
- Reruns. TRACKER row 58 (X6) lists "regenerate both continuous-time studies under S" as
  PR A's next step. That reruns the 4k reported cells, under `variance="switched"`, which adds
  arrays. So "Nothing reruns them" is false, and the run may meet C1's guard.
- Why it matters. Each worker checks its own predicted peak against what is free at that
  instant. A worker that starts while the others are in their walks can be refused even when
  the baseline would have finished, because the baseline's peaks need not coincide. The
  refusal is `FATAL` in the study driver (`validation/_failures.py:31-37`), so it stops the
  regeneration. The plan's per-worker-share argument is the right criterion only in the form
  `jobs x (predicted peak + interpreter) <= available_memory()`.

Remediation. Rev 2 lists every cell on this path (gated, reported, robustness, calibration,
both studies' properties modules), with exact `M` and `peak_bytes` per cell, including the
term of finding 1, and the S arrays if X6 merges first. For each cell, state the largest
`--jobs` that satisfies the inequality above on the cloud class (13.1 GiB measured) and on the
local machine. Before merge, send the result to the X6 thread so its regeneration brief
declares that job count (4k cells: at most 3 on the cloud by the numbers above; recompute
exactly). As an alternative, a test-only change can bound the reported cells' pool with the
existing `tests.parallel.memory_capped_workers(n_jobs, peak)`, which `longitudinal_mtp_properties.py:957`
already uses. Correct "pilot" to "reported".

### 3. major: X6 PR A adds a data-dependent array held through the walk, so "whichever merges second keeps tightness green" may be unachievable

Evidence. On `2221f6b3`, `engine.py` with `variance="switched"` computes
`binding = np.nonzero(product < floor)` and keeps `floored = (binding, product[binding] / floor)`
from before the walk until after `predictable_covariance` (diff hunk around
`floored: tuple[...] | None = None` ... `del floored`). That is three int64 index arrays and one
float64 array, each of length `B` = the number of binding cells: `32 B` bytes, up to `64 n M`
when every cell binds. `B` is known only after the nuisance fits, after C1's check. Also
`reach_factor = np.ones((2, n, M))` and `predictable_covariance`'s blocks (`_PV_BLOCK_CELLS`)
appear after the walk, and the `evaluate`/`_direction` temporaries change
(`conditional_risk`, `_after`). A guard that must stay an upper bound has to assume the worst
case `B = 2 n M`. That adds 64 nM against a 172 to 188 nM fit at J = 1, so on a fixture where
the floor barely binds, prediction over measurement is about 1.3, far above k = 1.10. Then
neither PR can keep both witnesses green, contrary to section 7's ordering rule.

Remediation. Decide in rev 2, and tell the X6 thread before either PR merges:
- (a) X6 stores the binding cells as a boolean `(2, n, M)` mask (2 nM bytes, independent of
  the data) or recomputes the reach factor from a retained `weight`. C1 then models it exactly.
- (b) Otherwise C1 declares a per-term exception: the tightness witness runs at fixtures where
  the floor binds in a declared share of cells (a positivity fixture), the prediction uses the
  worst case, and k for the S configuration is declared with that reason before acceptance.

Option (a) keeps k = 1.10 meaningful.

### 4. major: the benchmark's completion cells have no declared acceptance limit for "predicted >= measured" against RSS

Evidence. Section 6's 2k/4k/8k row says "checks `predicted >= measured` and the ratio at
scale" but declares no limit, no definition of "measured", and no action on failure. The
prediction counts traced allocations. RSS also carries what `tracemalloc` does not see:
OpenBLAS thread buffers allocated on the first `dgemm` after the check (`cum_own @ rows`), and
native allocations of liblinear and of user learners. The procedure requires limits and their
consequences fixed before runs ("Fixtures, ... budgets, numerical tolerances, practical
improvement threshold and permitted regressions, fixed before runs"). Without them, a
predicted-below-RSS reading at 8k cannot change the verdict, and a pass proves nothing.

Remediation. Declare for each completion cell:
- the traced peak, measured in a separate `tracemalloc` run because tracing perturbs timing;
- the whole-process `ru_maxrss` and the incremental RSS from the fit's start marker, with the
  sampling method;
- `predicted >= traced` (hard) and `predicted / traced <= k`;
- `incremental RSS <= predicted + A`, with a declared untraced allowance `A` (for example
  256 MiB, chosen before runs) and the action if it fails: revise the model or declare the
  allowance in the refusal's budget.

Also state that the 4k and 8k cells run with the default budget and must complete (a refusal
there is a false refusal and fails the row).

### 5. minor: the "guarded section" of the witnesses is not defined

Evidence. Section 5 says "from the check to the result", but the check is inside `_initial`,
which a test cannot reach without a hook. What is live before the check (the frame-to-array
conversion in `fit`, the `ContinuousSurvivalData` arrays) differs between `fit` and
`fit_data`.

Remediation. Define it as: data built outside the window, `tracemalloc.start()` (or
`reset_peak()`) immediately before `fit_data(data)` or `continuous_truncation_curve(result)`,
measured value = peak minus the traced size at start. The prediction covers everything
allocated inside that window, including the result's data copies and record arrays. The
truncation-curve window spans every floor (D3).

### 6. minor: D2, per-phase upper bounds; the binding-phase mutation is implied by tightness

Evidence. Dropping a term worth 12.9% of the prediction makes the mutated prediction
`0.871 x predicted`. That is below measured whenever `predicted <= 1.148 x measured`, so with
k = 1.10 the mutation control fails automatically once tightness passes. It shows the test can
fail, but it adds no independent check, and it says nothing about the non-binding phases:
nuisance (a), off-grid and `build_estimates` (e), band, `retained`. Those become binding in
other mixes of `n`, `P = 2JQ` (many target times), band or `retained`.

Remediation (answer to D2). Keep k = 1.10 for the whole-fit tightness, once finding 1 is fixed
and with fixtures at `steps >= 2`. Add per-phase upper bounds at one fixture: in the test, wrap
the existing function boundaries (`_initial`, `walk`, `_off_grid_share`, `build_estimates`,
`simultaneous_bands`) with `tracemalloc.reset_peak()` and a read-back, and assert each phase's
measured peak is at most its own predicted term sum. Add a second mutation control that drops
one term from a non-binding phase, to show the per-phase check fails.

### 7. minor: D1, the direct-route message must name an equivalent call

Evidence. The facade's `continuous_kwargs` sets `simultaneous=True` when the method leaves it
`None`, while `ContinuousSurvivalTMLE` defaults to `simultaneous=False` (`engine.py:373`). A
bare `ContinuousSurvivalTMLE(..., max_memory_bytes=...).fit_data(study.data)` therefore drops
the band and gives a different result from what the facade would have returned.
`_estimate_continuous` returns the engine's own `ContinuousSurvivalResult`
(`study.py:6818-6830`), and `CausalStudy.data` is public (`study.py:5198`), so a direct route
can reproduce the facade exactly.

Remediation (answer to D1). The direct-route message is adequate for C1; do not add
`Runtime.max_memory_bytes` here. A shared method-level field needs every estimator path to honour
or refuse it, which is an X106-wide decision for parts B, D3 and J. The facade refusal must
spell the call with the method's settings, including `simultaneous`, the band settings, folds,
`g_bounds`, `arms` and `reference`. Add a witness that, at a huge `max_memory_bytes`, that call
reproduces the facade's estimates and band bitwise. Record the facade gap in the option row as
it stands.

### 8. minor: the scope of the prediction is not declared for user learners, the stratified learner and `tilt="factual"`

Evidence. Section 1 lists "default or user hazard libraries", but the witnesses use the default
library only. A user learner's internals (native code, or allocations outside NumPy) are
neither predicted nor traced. `StratifiedNelsonAalen.cumulative_hazard` keeps a per-cell cache
of `M`-vectors (`cox.py:376-388`), up to `n_fold x M` when stratifying on a continuous column.
`tilt="factual"` makes `direction * factual` a second `(2, J, n, M)` while `direction` is live
(`_targeting.py:440-441`). All of these can only cause missed refusals, never false ones.

Remediation. Rev 2 states that the prediction covers the engine's arrays plus the shipped
learners' prediction outputs, and that user-learner internals are not covered (the refusal text
and the docs say so). It either adds the `tilt="factual"` term and a worst-case
`StratifiedNelsonAalen` cache term, or states they are excluded.

### 9. minor: the docs list misses the refusal table

Evidence. `docs/technical-reference/continuous-time-survival.md` has a "What is refused" table
(lines 243-257). A new "Memory" section alone leaves that table incomplete.
`docs/user-guide/survival.md:158-205` documents `grid="continuous"` for data scientists, and the
facade path meets the guard with no override there.

Remediation. Add a row to "What is refused" linking the Memory section. Add one plain-language
sentence to the user guide's continuous-time passage, saying that very large data with many
distinct times are refused before fitting and naming the direct route. Then run the prose check
and update the ledger.

### 10. minor: benchmark stages, budgets and RSS sampling are not named

Evidence. Section 6 says "flushed stage markers" without naming the stages, and gives no wall
or memory budget per cell, while the procedure asks for both, and for the RSS sampling method,
to be declared.

Remediation. Name the stages (import, fixture, fit call entry, check or refusal, fit end).
Declare a timeout and memory ceiling per cell (for example 8k: 30 min, 13 GiB). State that
whole-process RSS is `ru_maxrss` and how incremental RSS is taken.

### 11. nit: pilot `M`

My draw of the assessment fixture at n = 1,000 gives `M = 599` (and 1,193 at 2,000), not 601 /
1,180. Either the pilot used another draw or `M` was counted differently. Record the probe's
seed with its output.

### 12. nit: edit-count claim

C1 also changes `_initial`'s signature (`retained=`) and adds constructor validation, and
finding 1 may add a third `engine.py` edit. X6 PR A also edits
`tests/unit/_capability_sweep_support.py` (+20 lines), which section 5 plans to touch. The rebase
stays mechanical, but the "two places only" sentence should say so.

### 13. nit: refusal edge at equality

Add `max_memory_bytes == predicted` completes, which pins "refuses only when the prediction
exceeds the budget".

## Checks with no finding

- Coverage (check 2): no other path builds `n x M` arrays. Placing the check in `_initial` covers
  fit, `fit_data`, the facade, `refit` and every refuter, and, with `retained=True`, the
  truncation curve by both of its entry points. Refuter replays re-check at each refit before
  any learner. That is acceptable, since a refusal costs no learner time.
- D3: no check inside `_target` is needed. Later floors allocate the same arrays as the first,
  and `retained=True` covers them, provided finding 5's window spans all floors.
- Isolation rule, pair counts and pilot sizing of the 1k control follow plan 2.2 and are fixed
  before runs.
- Replacing the 10k control with 1k is justified. The guard's cost is fixed arithmetic, which a
  smaller control resolves better. At 10k the prediction (10.2 to 11.2 GB) leaves little room
  under the 13.1 GiB budget measured here.
- `tracemalloc` is the right measure for the prediction. NumPy reports its data allocations:
  an 80 MB `np.zeros` reads 80,000,096 traced bytes. Every large array the engine allocates is
  fully written, so traced bytes track touched pages. The gap to RSS is finding 4's allowance.
- Fast-suite fixtures, notebooks and docs examples fit at n <= 2,000 (at most about 1.3 GB
  predicted at J = 3), so none is refused.
- The option row's shape meets plan M11. Storing the value on the estimator reaches every replay
  through `_copy`.

## Re-review of rev 2

**Verdict: READY** (plan-review stage). All 13 findings are resolved. Rev 2 introduces 3 new
minor findings, 1 nit and no blocker or major. Fold them into the implementation; they do not need
another plan revision. Counts: blocker 0, major 0, minor 3, nit 1.

| finding | resolved in rev 2 |
| --- | --- |
| DR1 held jumps | yes: the reference is released (2.3), the pilot is re-read, and every fixture asserts `steps >= 2` |
| DR2 cells, budget, reruns | yes: full table, measured 13.13 GiB, the criterion stated, limits sent to X6, `memory_capped_workers` as fallback (new minor R2 on the local number) |
| DR3 X6 data-dependent term | yes: option (a), with option (b) declared as the fallback before acceptance |
| DR4 completion limits | yes: traced `<=` predicted `<=` 1.10 traced; incremental RSS `<=` predicted + 256 MiB; actions declared |
| DR5 window | yes |
| DR6 per-phase bounds, second mutation | yes (new minor R3 on how they are measured) |
| DR7 facade call | yes (new minor R1 on the re-raise) |
| DR8 scope | yes |
| DR9 docs | yes |
| DR10 stages, budgets | yes |
| DR11 to DR13 | yes |

### R1. minor: the facade re-raise must catch only the guard's refusal

Evidence. `_estimate_continuous` (`study.py:6819-6830`) also calls `continuous_kwargs(method)`,
which raises `MethodConfigurationError` for unread settings and for a capped `g_bounds`
(`survival/data.py:258, 270`). Building the spelled call needs `continuous_kwargs` too. A
`try/except MethodConfigurationError` around the body, or around anything wider than
`engine.fit_data(data)`, would append the memory route to unrelated refusals, or fail while
building it.

Remediation. Raise a dedicated subclass, for example a memory-budget refusal subclassing
`MethodConfigurationError` in `_memory.py`, or carry the `PeakEstimate` on the error. Wrap only
`engine.fit_data(data)`, re-raise `from` the original, and spell the seed the fit resolved. Add
a witness that an unread-setting refusal keeps its text unchanged.

### R2. minor: the local job limit for 4k cells comes from total RAM, not `available_memory()`

Evidence. 9 jobs = floor(34 / (3.27 + 0.3)), which uses the machine's 34 GB total. Section 7's
own criterion uses `available_memory()` at run start, which on a desktop under the study queue's
load sits below the total. The S arrays, a mask of `2 n M` bytes and a reach factor of `16 n M`,
add to the peak if X6 merges first. At 9 jobs the margin is under 2 GB.

Remediation. Send X6 the formula
`floor(available_memory_at_start / (peak_bytes(cell) + 0.3 GB))`, evaluated by the runner
before launch and recorded in the brief, with 8 as the default when it is not evaluated. The
cloud value of 3 is unaffected (floor(14.1 / 3.57) = 3).

### R3. minor: the per-phase `walk` wrapper would bring back the reference that DR1 removes

Evidence. A test wrapper `def wrapped(problem, dlam, **kw): ...; return walk(problem, dlam, **kw)`
holds `dlam` in its own frame for the whole walk. That is exactly the initial jumps DR1
releases, so the measured walk phase gains `16 J n M` bytes that production does not have. The
`_initial` window also spans phases (a) to (c), so mutation (ii) (dropping `dgam` from phase (a)
only) does not fail when phase (b) is the binding sub-phase inside that window.

Remediation. Have the wrapper hand the array on without keeping a name, for example
`box = [dlam]; del dlam; return walk(problem, box.pop(), **kw)`. Define mutation (ii) as dropping
`dgam` from every sub-phase of the `_initial` window, or as dropping a term from that window's
binding sub-phase.

### R4. nit: stale "16 GiB"

Section 6's heading ("cloud 4-core, 16 GiB") and its last paragraph ("too close to the 16 GiB
machine") still say 16 GiB. Use the measured 13.13 GiB budget there.
