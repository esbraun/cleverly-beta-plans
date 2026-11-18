# X106 part J2 comparison plan: longitudinal designs, shared arrays and the hazard budget

Rev 1, 2026-11-18. Owner (implementation): cloud thread "Cache longitudinal designs and release
training state". Design review, implementation review and acceptance review: Opus medium
subagents of the same thread, each independent of the implementer's context. Plan:
`rows/X106/plan.md` rev 3, section 3.10 J2, shared method section 2. Procedure:
`external-review/scaling-assessment-2026-11-14/review-procedure.md`. Worked examples:
`rows/X106/K6/`, `rows/X106/J1/`.

Baseline: cleverly-tmle main `70ccd44` (contains X70 (b2) #694, X54 PR B, J1, K1, K4, K6, K7, K8,
L), re-pinned to each subpart's branch point when its PR opens. Candidates: J2a on
`claude/project-thread-6so5bq`, J2c on `claude/x106-part-j2c`, J2d on `claude/x106-part-j2d`.
Evidence: `rows/X106/J2/evidence/<date>/`; the stage-0 profile and its scripts are in
`evidence/2026-11-18-profile/`. Machine: the assessment's cloud class (4-core quota, 16 GiB, the
five thread variables at 1), recorded in `environment.json`.

## Subparts and components

| subpart | component | mode | claim |
| --- | --- | --- | --- |
| J2a | a1 shared per-plan and per-node arrays across horizons, causes and folds | E, bitwise | retained and peak memory |
| J2a | a2 observed-history design cache | E, bitwise | time |
| J2a | a3 shared regimen arm in the node fluctuation | E, bitwise | retained memory |
| J2a | a4 presence check of object-valued treatment columns | E, bitwise | time (data build) |
| J2c | c1 per-horizon hazard states released after their influence curves | E, bitwise | peak memory |
| J2c | c2 hazard path budget: `PEAKS` re-measured in both targeting modes, constants refitted, `max_memory_bytes=` | G (existing guard, plan 2.1 R2) | guard correctness |
| J2d | d1 retention guard for `LTMLE`, `SDR`, `IPSI` and deterministic hazard fits over `n*T*R*H` | G (new) | refusal before an infeasible fit |

Each subpart is one cleverly-tmle PR. J2a and J2c are independent and can merge in either order.
J2d calibrates its prediction on the retained memory J2a leaves, so it follows J2a, and it gets
its own comparison-plan revision and design review before implementation (section "J2d"), as
K7b did. The facade-level `max_memory_bytes` waits for D3 (plan 2.1, "One facade-level override,
last"), so no J2 PR adds it.

## Public entry points and configurations

`cleverly.longitudinal.LTMLE`, `SDR`, `IPSI` (and the `ltmle`, `sdr`, `ipsi` aliases and the
`CausalStudy` methods that route to them), with every outcome form (end of study, survival with
horizons, competing causes, repeated), every regimen form (static, dynamic rule, stochastic
policy, modified treatment policy with continuous nodes, incremental odds, learned regimen),
`n_folds` 1 and above, `repeats`, weights, clusters, `markov_order`, `msm=` working models,
`survival_model="hazard"` with `targeting="iterative"` (the default) and `"one_step"`. The
baselines (`SequentialGComputation`, `SequentialIPW`, `ParametricGFormula`,
`StructuralNestedMean`), `SurvivalCTMLE` and `SurvivalDRTMLE` share the longitudinal fit and
therefore pass through `fit_cache` too: they are in scope for the bitwise witnesses, and no claim
is made for them.

**Dimensions stressed.** Nodes T (2, 4, 8), horizons H (1 at end of study, T on a survival
curve), regimens R (2), causes J (1, 2 in the witnesses), folds (1, 3), rows (10k to 1m). Covariates
stay at two baseline plus one per node; the cached designs grow with them linearly and the
shared arrays do not depend on them.

## Diagnosed bottlenecks (stage 0, main `70ccd44`, 100k, threads at 1)

Fixtures are explicit GLM/logistic learners, three folds, simultaneous bands off, and a
generated panel with two baseline covariates, one time-varying covariate per node after the
first and one binary treatment per node (`tfix.py`; survival form with an absorbing event at
every node). Raw output in `evidence/2026-11-18-profile/profile-main-70ccd44.log`.

**Memory: the result holds the fit's peak, and half of it is duplicate.** The traced peak of a
fit sits within 5 to 15 per cent of what the returned result retains:

| fixture | fit traced peak | retained by the result | duplicate content in the result |
| --- | ---: | ---: | ---: |
| LTMLE end of study, T = 2 (assessment `long_tmle`) | 56 MiB | 51 MiB | |
| LTMLE end of study, T = 8 | 195 MiB | 183 MiB | 53 MiB |
| LTMLE survival, T = 8, H = 8 (S8) | 671 MiB | 659 MiB | 345 MiB |
| SDR end of study, T = 8 | 405 MiB | 279 MiB | 88 MiB |
| IPSI end of study, T = 8 | 446 MiB | 329 MiB | 135 MiB |
| hazard LTMLE, T = 8 (assessment `hazard_t8`, per-horizon targeting) | 861 MiB | 321 MiB | |

At S8 the 16 `RegimenFit`s (2 regimens × 8 horizons) each hold their own `cumulative` and
`cumulative_unbounded` (n, T) products (98 MiB each in total), and every step of every horizon
holds its own `clever`, `at_risk` and `trained_on` (55, 7 and 7 MiB). All of them are functions of
the regimen and the node only, so 7 of every 8 copies are equal by construction. Each step's
fluctuation record also holds `targeted.observed`, computed separately from and equal to the
step's `targeted` (55 MiB). At 1m S8 would retain about 6.6 GB.

Locators: `Mechanism.cumulative_with_unbounded` (`sequential.py:465`), `Plan.masks` and
`Plan.cumulative_numerator` (`regimen.py:1047`, `:1073`), `RegimenMasks.at_risk` and `following`
(`data.py:3985`, `:3992`), `_clever_covariate` (`sequential.py:3888`), called per horizon from
`fit_regimen` (`:4907-4912`), `_fit_regimen_crossfit` (`:5676-5689`), `pooled_node_inputs`
(`:6024`) and their SDR, IPSI, MSM, learned and baseline twins (`sdr.py:288`, `ipsi.py:313`,
`msm.py:640-649`, `learned.py:928`, `baselines.py:204`). `apply_logistic` and
`InitialFit.map_arms` (`fluctuation/iterative.py:1349`, `:211`) compute the regimen arm a second
time although `_fluctuate_node` passes it as the same array object as `observed`
(`sequential.py:4091`).

**Time: observed histories rebuilt at every read.** cProfile at T = 8, 100k:

| fixture | wall | `covariate_history` calls (cum s) | `history_design` calls (cum s) | `_check_presence` (cum s) |
| --- | ---: | ---: | ---: | ---: |
| IPSI, end of study | 11.7 s | 272 (0.96) | 128 (0.99) | 1.06 |
| LTMLE survival S8 | 9.4 s | 248 (0.93) | 32 (0.32) | 1.11 |
| SDR, end of study | 8.1 s | (similar) | | 1.09 |

`covariate_history(t)` is `hstack` plus `nan_to_num` of the same blocks every time (`data.py:3209`),
read by `outcome_design` at every node of every horizon, fold and regimen. `history_design(t)` with
the observed treatment (`data.py:3468`) is rebuilt for each mechanism model. `_check_presence`
(`data.py:4201`) runs `_categorical_value_is_present` once per row per node in Python (800,000
calls, 0.9 to 1.0 s) because `from_frame` hands the treatment block over as an object array.

**Hazard: the guard does not cover the default targeting.** `PATH_SLOT_BYTES` and
`PATH_STATE_BYTES` (`hazard.py:2031-2042`) were calibrated on one-step fits at `iterate="best"`;
`PEAKS` (`tests/unit/test_hazard_multinode.py:982`) records them. Re-measured with this plan's
harness (`peaks.py`: the test's `_random_panel` and coin policy, logistic learners, one fold,
`iterate="best"`, traced peak of the whole `fit`), the one-step peaks reproduce the record within
3 per cent (513 vs 523, 257 vs 261, 352 vs 362, 692 vs 712 MB). The default
`targeting="iterative"` peaks 23 to 63 per cent higher than the record (454, 1,215, 700, 460, 907,
314, 350, 394 MB for the eight fixtures in order) and above the prediction on every fixture (for
example 394 MB against a predicted 290 MB at `(1000, 7, 1, 8, 128)`), at the original commit
`d69823f` as on main. So the 2 GiB limit refuses on a prediction that undercounts the default
path by up to about a third. The cause is `_target`'s per-horizon loop (`hazard.py:4036-4051`):
it keeps every horizon's targeted `HazardState` (four `(n, T, U, J)` arrays) until `_cell_fits`
(`:4157`) computes each state's influence curves over every horizon, so the peak grows with H.
The same loop is the 540 MiB gap between peak and retention at `hazard_t8` above.

## J2a: shared arrays and cached designs (E, bitwise)

**One mechanism: a fit-scoped cache.** A new module `longitudinal/_fit_cache.py` holds a context
variable. `_SequentialEstimator._fit_draw` runs each draw inside `with fit_cache():`. Readers call
`cached(name, sources, extra, compute)`: inside the block the value is computed once per
`(name, identities of sources, extra)`, its arrays are marked read-only, the source objects are
held by the cache so no identity is reused while it lives, and the value is shared by every later
reader; outside the block, and in a worker thread that does not inherit the context, `compute()`
runs as before. The cache is dropped when the draw returns, so what survives is only what the
result itself references. No cache spans two fits, two draws or a refit.

- **a1, shared per-plan and per-node arrays.** Cached: `Mechanism.cumulative_with_unbounded`
  (sources mechanism, panel, plan; extra the bounds), `Plan.masks`, `Plan.cumulative_numerator`,
  `RegimenMasks.at_risk` and `following` (source the masks; extra the node), and
  `_clever_covariate` (sources the two masks, the cumulative product and the numerator's base
  array; extra the node, and the numerator view's data pointer and strides, so two columns of one
  numerator never share a key). Every call site keeps its call; the sharing happens behind it, so
  the SDR, IPSI, MSM, learned, hazard and baseline paths share without edits.
- **a2, observed-history designs.** Cached: `covariate_history(t)`, `window_covariates(t)` under a
  Markov order, and `history_design(t, treatment=None, include_current)`. A design under a
  regimen's assignment is still built on demand from the cached covariate block, since it is read
  once per plan and node.
- **a3, regimen arm.** `apply_logistic`, `apply_linear`'s `moved` and `InitialFit.map_arms` reuse
  the observed result for an arm whose input array and submodel column are the same objects as the
  observed ones, which is exactly the regimen arm of `_fluctuate_node`. Point TMLE passes distinct
  arrays and is unaffected. The reused array is the same expression on the same inputs, so it is
  bitwise what the second computation gives.
- **a4, presence check.** `_check_presence` on an object array first collects the set of element
  types (`set(map(type, values))`, a C-level pass). When every type is `float` or a NumPy floating
  type, it uses `np.isfinite(values.astype(float))`; when no type is `NoneType`, a pandas `NAType`,
  `float` or a NumPy floating type, every value is present; otherwise it runs the shipped per-row
  loop. Python `int` never goes through `astype`, so a huge integer cannot overflow to `inf`.
  This is data validation, not a history design; it is in J2a because it is the largest remaining
  cost in building the observed history of every longitudinal fit (declared here as a deviation
  from the plan text, as K6 declared its change of target).

**Read-only arrays in results.** Shared arrays are marked read-only, so an in-place write through
one record cannot change another. The result arrays that become read-only are the shared ones
(`RegimenFit.cumulative`, `cumulative_unbounded`, `SequentialStep.at_risk`, `trained_on`, `clever`,
the mechanism products a fit reports). Reading them is unchanged; writing into them raised nothing
before and raises `ValueError` now. No shipped code writes into them (the targeted test files below
pass with them read-only); the docs of `RegimenFit` and `SequentialStep` say so in one line.

**Prototype** (on `claude/project-thread-6so5bq`, a1 and a2 only, before this plan): S8 at 100k
retains 434 MiB (659 at baseline, 1.52x) with a traced peak of 542 MiB (671, 1.24x); a full digest
of every array and scalar reachable from the result (`digest.py`) is equal to the baseline's at
5k, T = 4, survival, apart from the provenance timestamp. a3 should remove the remaining 55 MiB of
`targeted.observed`.

**What stays expensive.** The cache holds the observed designs of every node while the draw runs
(about `8 n (p_0 + T)` bytes at most), which is the difference between the prototype's peak and
its retention; it is released with the draw. Each horizon's own `pseudo_outcome`, `initial`,
`targeted` and `regression_target` are genuinely different arrays and stay. The work of the node
regressions and fluctuations is unchanged.

## J2c: hazard per-horizon states and the existing budget

- **c1 (E, bitwise).** `_target` runs each horizon's `solve_per_horizon`, then at once the same
  `influence(state, inputs, horizons)` call `_cell_fits` makes today and keeps only that horizon's
  levels and curves slice, the `HazardFit` record and nothing else of the state; the one-step walk
  keeps its one shared state as today. `_bounded_records` and `_cell_fits` read the kept slices.
  `_secant_step` and the fallback build `np.asarray(basis)` once per outer iteration instead of
  once per halving. The same calls on the same inputs, so every output is bitwise. The MSM and MTP
  hazard routes (`target_hazard_msm`, `target_mtp`) read `_target`'s reports and move with it.
- **c2 (G, existing guard).** After c1, `PEAKS` is re-measured on the candidate for the eight
  recorded fixtures in both targeting modes with `peaks.py` (the harness above; the record gains a
  `targeting` column). `PATH_SLOT_BYTES`, `PATH_STATE_BYTES` and `PATH_DESIGN_BYTES` are refitted
  by least squares on the larger of the two modes' peaks and raised so that every measured peak
  sits at least 5 per cent below the prediction and above half of it (the existing test, now over
  sixteen rows). The 2 GiB `PATH_PEAK_LIMIT`, `API_REDIRECTION` and the message stay. `LTMLE` (and
  the hazard routes that reach `_enumerate_paths`) gains `max_memory_bytes=`, `None` meaning the
  fixed 2 GiB limit, an explicit value replacing it in both directions, checked with
  `check_max_memory_bytes`. The refusal names the override. The `max_memory_bytes=` value is
  stored on the estimator and read by every refit of the fit (truncation replay, bootstrap,
  refuters), as part C1 does.
- **Outcome changes (plan 2.1 R2).** If the refitted constants rise, requests whose new prediction
  crosses 2 GiB while the old one did not now refuse. The comparison lists them as a band of
  `(n, T, U, J, p)` and checks that no registered study cell and no test fixture falls in it
  (section "Studies"). If c1 brings the iterative peak under the one-step calibration, the
  constants may instead fall; either way the PR states the old and new predictions of every
  `PEAKS` row.
- **Target iterations** are already exposed on every hazard record (`HazardFit.n_iter`,
  `best_iterate`, `trace`), so c1 adds no field.

## J2d: retention guard (G, new), outline

A preflight in `_SequentialEstimator.fit` after the plans and horizons are resolved and before
any learner runs, predicting the draw's retained-plus-working bytes from the counts it will
allocate: `a · n·T·R·H·J` (per-horizon step arrays) plus `b · n·T·R` (shared per-plan arrays, J2a)
plus `c · n·Σp_t` (cached designs), with constants fitted to tracemalloc peaks of J2a's candidate
over a declared grid of T, H, R and folds, and the 2.1 witnesses (prediction at least the measured
peak and at most k times it at small n; refusal one byte below, completion one byte above; a
mutation control). Default budget `available_memory()`, `max_memory_bytes=` on `LTMLE`, `SDR` and
`IPSI` (stored on the fit and reused by refits), `check_memory_budget`'s refusal. Deterministic
multi-node hazard fits get the same guard over their per-horizon arrays. J2d's comparison-plan
revision lists every registered study cell on these paths with its predicted bytes per worker at
the study's declared `--jobs`. It is reviewed on its own before implementation.

## Harness and counts

Part A's harness, copied into `evidence/<date>/`: a fresh subprocess per arm, `PYTHONPATH` set to
the arm's worktree `src`, `cleverly.__file__` and the worktree's `git rev-parse HEAD` recorded and
checked (a run whose import path is outside its worktree is refused), a sentinel that differs
between the arms (the source hash of `longitudinal/_fit_cache.py`, absent at baseline, for J2a; of
`hazard._target` for J2c), seeded alternating arm order per pair, stage markers flushed,
parent-side psutil RSS polling at 20 ms. The fixture is built and the warm-up fit (n = 2,000, T = 2)
runs before the stage starts, so imports are outside it. Stage `fit` is `estimator.fit(...)`.
Each child also records the tracemalloc traced peak of the stage and the traced bytes the result
retains after `gc.collect()`, in a separate traced run per arm (tracemalloc slows the fit, so the
timed runs are untraced). Budgets: 600 s per child at 100k and below, 1,800 s at 1m.

Counts follow plan 2.2: a 5-pair pilot per timed acceptance or nonregression cell, n from the
2.2 rule (at least 7, REVISE above 30), pilot pairs not counted; acceptance on the lower 95% bound
of the mean paired log ratio; nonregression on the upper bound. Traced bytes are deterministic
(one run per arm, re-run once to confirm equality). Pilot seeds 71 (S8), 73 (I8), 75 (10k cells),
77 (H8); acceptance seeds 81, 83, 85, 87; descriptive 89; data seed 20261114 throughout.

## Acceptance cells

| cell | fixture | measure | limit |
| --- | --- | --- | --- |
| J2a-M1 | S8, 100k | retained traced bytes, baseline over candidate | at least 1.5 |
| J2a-M2 | S8, 100k | incremental stage peak RSS (above the pre-stage RSS), paired | lower bound at least 1.2 |
| J2a-M3 | S8, 100k | stage wall, candidate over baseline | upper bound at most 1.15 |
| J2a-T1 | IPSI T = 8 (I8), 100k | stage wall, baseline over candidate | lower bound at least 1.08 |
| J2a-K1 | `LongitudinalData.from_frame` at I8, 100k | stage wall (kernel, median of 3 after one warm-up) | lower bound at least 1.5 |
| J2a-N1 | assessment `long_tmle`, 10k | wall and incremental RSS | plan 2.2 small-data limits |
| J2a-N2 | S8, 10k | wall and incremental RSS | plan 2.2 small-data limits |
| J2c-M1 | assessment `hazard_t8`, 100k (per-horizon) | fit traced peak, baseline over candidate | at least 1.4 |
| J2c-M2 | `hazard_t8`, 100k | incremental stage peak RSS, paired | lower bound at least 1.2 |
| J2c-M3 | `hazard_t8`, 100k | stage wall, candidate over baseline | upper bound at most 1.15 |
| J2c-N1 | assessment `hazard`, 10k | plan 2.2 small-data limits | |

Expected values from the profile: J2a-M1 about 1.75 (1.52 from a1 and a2, the rest from a3), M2
about 1.25, T1 about 1.15 (history designs and presence check together), K1 about 2; J2c-M1 about
2 (eight horizons' states held at once fall to one).

Descriptive, 3 pairs each, no limit: S8 at 300k and 1m (baseline about 6.6 GB retained at 1m);
LTMLE end of study T = 8, SDR T = 8, IPSI T = 8 at 300k; the assessment's `long_tmle`, `long_sdr`,
`long_ipsi`, `hazard`, `mtp`, `learned` and `msm` cases at 100k; `hazard_t8` at 300k.

**Deterministic guards in the fast suite (plan 2.2, no wall clock).** J2a: at n = 2,000, T = 4,
survival, a fit holds one `cumulative` object per regimen and cause across its horizons (an
identity count), one `clever` array per regimen and node, and `targeted` is the same object as
`fluctuation.targeted.observed`; `covariate_history` is computed once per node per draw (a call
count through the cache); the tracemalloc retained bytes of the result at that size stay below a
bound the baseline exceeds by at least 1.3x. J2c: at n = 2,000, T = 6 hazard, the number of live
`HazardState` objects after each horizon's solve is at most two (a weakref count), against T at
the baseline.

## Semantics and witnesses

- **Bitwise, every cell.** The full digest of every array, scalar and string reachable from the
  result (`digest.py`, provenance timestamps excluded), the printed `summary()`, and every
  estimate's psi, variance, influence curve, inference and status, equal in both arms.
- **Untimed bitwise cells (10k, one pair each).** Every configuration named under "Public entry
  points": single fold and three folds; end of study, survival, two competing causes, repeated
  outcome; static, rule, stochastic policy, MTP shift with fixed bins, incremental odds, learned
  regimen; weights; clusters; `markov_order=1`; an MSM; `repeats=2`; SDR and IPSI; hazard
  iterative and one-step, held and multi-node (a coin policy); `SurvivalCTMLE`, `SurvivalDRTMLE`
  and the four baselines; and after the fit `truncation_curve()`, `diagnostics()` and one refuter,
  which replay the recursion outside the fit's cache.
- **Cache invalidation witnesses (m7).** Two fits on different panels in one process share
  nothing (the second fit's arrays are not the first's, and equal a fresh process's); a refit with
  different `g_bounds` gets different cumulative products; a plan resolved twice gets its own
  masks; two numerator columns of one plan never share a clever covariate (a mutation control
  that drops the pointer from the key must fail); a fit run in a thread pool worker, outside the
  context, gives the same digest; after the fit the cache is empty (the context variable is unset).
- **Mutation controls.** Dropping `bounds` from the cumulative key, or `time` from the masks key,
  must fail the bitwise witnesses (the first on the `g_bounds` refit, the second on any T > 1 fit).
  Turning off read-only must fail the test that an in-place write raises. a3 with the identity check
  replaced by "always reuse" must fail on a point TMLE fit with two arms. a4 with `int` sent through
  `astype` must fail on a column holding `2**1100`.
- **Read-only.** A test writes into a shared array of a result and expects `ValueError`.
- J2c: the `PEAKS` test over both modes; the H17 refusal test unchanged except the constants; a
  test that `max_memory_bytes` above the prediction admits a fit the 2 GiB limit refuses, and one
  below refuses a fit it admits, each naming the override.

## Library and native decision

NumPy and the standard library only. No new dependency, no native code.

## Studies

J2a and J2c's c1 are bitwise, so they move no study and regenerate none (plan 2.4). c2 changes
only which hazard requests are refused; before the PR, the registered study cells on the
multi-node hazard path with a known policy (the X70 (a) and (b2) studies, `hazard_multinode`,
`hazard_time_varying_multinode`) are listed with their `(n, T, U, J, p)` and their old and new
predictions, and each must stay under 2 GiB. J2d lists its own cells (section "J2d").

## Rollback

J2a: remove the `with fit_cache()` line and every reader computes as before; each component is a
separate commit. J2c: c1 is one function; c2's constants revert with their test.
