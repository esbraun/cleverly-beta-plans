# X106 part J2 comparison plan: longitudinal designs, shared arrays and the hazard budget

Rev 2, 2026-11-18 (rev 1 the same day). Rev 2 adopts every finding of `design-review.md`; the
section "Rev 2 changes" at the end maps each finding to its edit. Owner (implementation): cloud thread "Cache longitudinal designs and release
training state". Design review, implementation review and acceptance review: Opus medium
subagents of the same thread, each independent of the implementer's context. Plan:
`rows/X106/plan.md` rev 3, section 3.10 J2, shared method section 2. Procedure:
`external-review/scaling-assessment-2026-11-14/review-procedure.md`. Worked examples:
`rows/X106/K6/`, `rows/X106/J1/`.

Baseline: cleverly-tmle main `70ccd44` (contains X70 (b2) #694, X54 PR B, J1, K1, K4, K6, K7, K8,
L), re-pinned to each subpart's branch point when its PR opens. Candidates: J2a on
`claude/x106-part-j2a`, J2c on `claude/x106-part-j2c`, J2d on `claude/x106-part-j2d`.
Evidence: `rows/X106/J2/evidence/<date>/`; the stage-0 profile and its scripts are in
`evidence/2026-11-18-profile/`. Machine: the assessment's cloud class (4-core quota, 16 GiB, the
five thread variables at 1), recorded in `environment.json`.

## Subparts and components

| subpart | component | mode | claim |
| --- | --- | --- | --- |
| J2a | a1 per-plan and per-node arrays shared across horizons, causes and folds while a reader holds them | E, bitwise values; read-only declared | retained memory, peak no higher |
| J2a | a2 cleaned covariate blocks held per draw; history designs shared while held | E, bitwise | time |
| J2a | a3 shared regimen arm in the node fluctuation | E, bitwise | retained memory |
| J2a | a4 presence check of object-valued treatment columns | E, bitwise (declared target deviation) | time (data build) |
| J2c | c1 per-horizon hazard states released after their influence curves | E, bitwise | peak memory |
| J2c | c2 hazard path budget: `PEAKS` re-measured in both targeting modes and at default folds, constants kept, `max_memory_bytes=` | G (existing guard, plan 2.1 R2) | guard correctness |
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

| fixture | fit traced peak | retained by the result | content-equal arrays in the result |
| --- | ---: | ---: | ---: |
| LTMLE end of study, T = 2 (assessment `long_tmle`) | 56 MiB | 51 MiB | |
| LTMLE end of study, T = 8 | 195 MiB | 183 MiB | 53 MiB |
| LTMLE survival, T = 8, H = 8 (S8) | 671 MiB | 659 MiB | 345 MiB |
| SDR end of study, T = 8 | 405 MiB | 279 MiB | 88 MiB |
| IPSI end of study, T = 8 | 446 MiB | 329 MiB | 135 MiB |
| hazard LTMLE, T = 8 (assessment `hazard_t8`, per-horizon targeting) | 861 MiB | 321 MiB | |

The last column counts arrays whose content hashes are equal (`dup.py`), which includes
coincidentally equal arrays (for example IPSI's all-ones weights); expected gains are derived
only from the arrays a1 and a3 name. Raw outputs: `evidence/2026-11-18-profile/raw/`.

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

**One mechanism: a fit-scoped cache whose entries hold their values weakly.** A new module
`longitudinal/_fit_cache.py` holds a context variable. `_SequentialEstimator._fit_draw` keeps its
signature and runs inside `fit_cache()` through a `functools.wraps` decorator. Readers call
`cached(name, sources, extra, compute)`. Inside the block the value is computed once per
`(name, identities of sources, extra)`, its arrays (and the array fields of a dataclass value,
such as `RegimenMasks`) are marked read-only, and the entry keeps a weak reference to the value
(to each part of a tuple value) and a strong reference to the sources. When the last record or
reader drops the value, a weakref callback removes the entry and releases the sources, so an
identity can never be reused under a live entry and no cached value outlives its last reader. Two
things can live longer than on main: the held cleaned blocks (below) and the sources of a value
a record keeps (a regimen's masks behind the node masks its records hold), which is what lets
later horizons share that value. Retained bytes do not rise; the peak can rise by about the held
blocks where nothing is shared (the implementation review measured 0.7 to 2.3 per cent on SDR,
IPSI, MTP and learned-regimen fits at n = 5,000, inside P1's 1.05). Outside the block every reader
computes as before. The cache is emptied when the draw returns. No cache spans two fits, two
draws or a refit. A thread or process that does not see the context (loky workers at
`n_jobs > 1`, a replay after the fit) computes as before; a thread that shares the context
shares the cache, where a race only computes a value twice.

Why weak values: rev 1 held every entry until the draw ended, and the design review measured the
prototype raising the end-of-study traced peak 1.49x (LTMLE T = 8) to 2.0x (IPSI T = 32), where
SDR and IPSI never hit `cumulative` or `clever` again. With weak values, a value nobody keeps is
freed exactly when it would have been. Measured on the candidate at 20k, T = 8 (traced, one run
per arm, `evidence/2026-11-18/tr2.log`): end of study 37.5 against 39.1 MiB, SDR 81.4 against
81.2, IPSI 89.8 against 89.6 (the 0.2 MiB is the held covariate blocks, 0.25 per cent).

- **a1, shared per-plan and per-node arrays.** Cached weakly: `Mechanism.cumulative_with_unbounded`
  (sources mechanism, panel, plan; extra the bounds), `Plan.masks` (frozen dataclass, arrays
  read-only), `Plan.cumulative_numerator`, `RegimenMasks.at_risk` and `following` (source the
  masks; extra the node), and `_clever_covariate`'s two outputs as two entries on one key
  (sources the two masks, the cumulative product and the numerator's base array; extra the node
  and the numerator view's data pointer, shape and strides), so a record that keeps `clever`
  shares it although nothing keeps the counterfactual weight. Every call site keeps its call; the
  sharing happens behind it, so the SDR, IPSI, MSM, learned, hazard and baseline paths share
  without edits, and only where a record holds the value across horizons.
- **a2, observed-history designs.** Held strongly for the draw: the panel's cleaned covariate
  blocks (`nan_to_num` of the baseline and of each node's block, once per panel object), at
  exactly the panel's own covariate size `8 n (p_0 + Σ_t p_t)`, the only strong entry.
  `covariate_history(t)` and `window_covariates(t)` join the cleaned blocks (filling each block
  then joining is bitwise joining then filling: the fill acts cell by cell, and the join gives the
  same layout either way); `history_design(t, None, include_current)` is cached weakly with
  `include_current` in its key. Outside the cache the readers clean only the blocks they join, so
  `n_jobs > 1` workers and replays pay no more than before. The held size replaces rev 1's wrong
  bound; rev 1's prototype held every node's full designs, `8 n Σ_t (3 w_t + arms)`, about
  100 MiB at S8 100k (design review finding 2), and rev 2 holds none of them past their readers.
- **a3, regimen arm.** `apply_logistic`, `_solve_linear`'s `moved` and `InitialFit.map_arms`
  reuse the observed result for an arm whose input array and submodel column are the same objects
  as the observed ones, which is exactly the regimen arm of `_fluctuate_node`. The node solvers
  that reach it are `solve_fluctuation`'s Newton loops (`fluctuation/iterative.py` logistic and
  linear) and `map_arms` in the bounded node fit. Point TMLE passes distinct arrays and is
  unaffected. The reused array is the same expression on the same inputs, so it is bitwise what
  the second computation gives.
- **a4, presence check.** `_check_presence` on an object array first collects the set of element
  types (`set(map(type, values))`, a C-level pass). When every type is exactly `float`,
  `float64`, `float32` or `float16` (identity on the type), it uses
  `np.isfinite(values.astype(float))`, exact because each converts to `float64` exactly. When no
  type is `NoneType`, a subclass of `float` or `np.floating`, or a pandas `NAType`, every value is
  present. Otherwise it runs the shipped per-row loop: `longdouble` (a finite value above the
  `float64` range would become `inf`), a `float` subclass, and a Python `int` never go through
  `astype`. This is data validation, not a history design; it is in J2a because it is the largest
  remaining cost in building the observed history of every longitudinal fit (a declared deviation
  from the plan text, as K6 declared its change of target).

**Read-only arrays: a declared public behaviour change.** Shared arrays are marked read-only, so
an in-place write through one record cannot change another. Mode E's equality is on values; the
flag is declared here as a deviation, as a4's target is. The arrays that may be read-only are the
shared ones (`RegimenFit.cumulative`, `cumulative_unbounded`, `SequentialStep.at_risk`,
`trained_on`, `clever`, the mechanism products a fit reports). They are read-only only when the
fit built them inside its cache: arrays built in a loky worker at `n_jobs > 1` or by a replay come
back writeable and unshared. The `RegimenFit` and `SequentialStep` docs say the arrays "may be
shared between records and read-only; copy before writing". Learners now receive read-only
designs at predict time (`cross_fit_predictions` predicts on the cached design), which is a
refusal change: a user learner that writes into `X` there raises NumPy's `ValueError`. joblib
already passes arguments over 1 MB to workers as read-only memmaps at `n_jobs > 1`, and the
default library tolerates it (design review, checked). A fast-suite test with a learner that
writes into `X` pins the error. Pickling keeps the flag and the sharing (checked with
cloudpickle). The targeted files run on the candidate: every `tests/unit/test_longitudinal*`,
`test_sequential*`, `test_sdr*`, `test_ipsi*`, `test_option_markov_order*`,
`test_influence_gateaux_longitudinal*`, the longitudinal mutation files, and the new
`test_longitudinal_fit_cache.py`.

**What stays expensive.** The held cleaned blocks (the panel's covariate size); each horizon's
own `pseudo_outcome`, `initial`, `targeted` and `regression_target`, which are genuinely
different arrays; and the work of the node regressions and fluctuations. A design read by
several models at one node is shared only while one of them holds it, so a2's time gain is the
cleaning (one `nan_to_num` per block per draw instead of one per read) plus the sharing within a
node; T1 measures it with its own attribution arm.

## J2c: hazard per-horizon states and the existing budget

- **c1 (E, bitwise).** `_target` runs each horizon's `solve_per_horizon`, then at once the same
  `influence(state, inputs, horizons)` call `_cell_fits` made, keeps a copy of that horizon's
  `levels[:, :, h]` and `curves[:, :, h]` slices (a copy, since the baseline's curves are views
  of the state's whole `(R, J, H, n)` array) and the `HazardFit` record, and drops the state. The
  one-step walk keeps its one shared state's levels and curves for every horizon, computed once.
  `_bounded_records` and `_cell_fits` read the kept reports. The direction basis is one
  `(size, n, T, L, J)` array filled once per outer step, replacing the list, so the Jacobian
  probes, halvings and fallback read one copy. `target_hazard_msm` does not call `_target`: it
  builds its one report from its `walk_curve` state and moves with `_cell_fits`. The same calls
  on the same inputs, so every output is bitwise; retention also falls, by about
  `(H − 1)·R·J·H·n·8` bytes, which J2c-M1 reports beside the peak.
- **c2 (G, existing guard).** After c1, `PEAKS` was re-measured on the candidate for the eight
  recorded fixtures in both targeting modes (`evidence/2026-11-18/peaks.py`, logistic learners,
  `n_folds=1`, `iterate="best"`), and for two fixtures (one with `J = 2`) at `n_folds=10` in
  both modes and at both `iterate` values. Results in "c2 measurements" below. Every measured
  peak sits at least 13 per cent below the current prediction, so the constants stay
  (`PATH_SLOT_BYTES` 165, `PATH_STATE_BYTES` 150, `PATH_DESIGN_BYTES` 8) and no request's outcome
  changes at the default (plan 2.1 R2: the band of changed outcomes is empty). The
  `PATH_SLOT_BYTES` comment and the technical reference state the configurations the prediction
  covers. The 2 GiB `PATH_PEAK_LIMIT` and `API_REDIRECTION` stay. The message keeps its text and
  gains the override in its remedy, which plan 2.1 requires of every guard.
- **The override.** `LTMLE(max_memory_bytes=...)`, validated with `check_max_memory_bytes` when
  the estimator is built, `None` meaning the fixed 2 GiB limit and a positive integer replacing it
  in both directions. It is read only by the multi-node hazard path preflight, which `LTMLE` with
  `survival_model="hazard"` on a design with a treatment at several nodes, no covariate after
  baseline and a known-policy regimen reaches; the docstring says every other fit ignores it,
  until J2d adds its guard on the same argument and the docstring then states each guard's `None`.
  The value is threaded to every slot build: the fit preflight (`estimator.py`, before any
  learner), the fit preview (`_plan_draw`, part I), the mechanism's level plans, and the
  targeting rebuild (`hazard._path_inputs`), which passes `capped=False` because its fit already
  passed the preflight on the same panel and plans, so a truncation replay or refuter of an
  admitted fit replays. A bootstrap replicate is a full fit of a copy of the estimator and reads
  the stored value. Tests: one byte below the prediction refuses and names the override, the
  prediction admits (learners that raise if touched), with and without the bytes per state
  raised past 2 GiB; an admitted fit above 2 GiB (raised bytes per state, real learners) previews,
  fits, targets and reports; mutating any of the three estimator call sites to `None` fails a
  test; invalid values refuse at construction. `CausalStudy` has no route to
  `survival_model="hazard"` (`study.py` names no hazard model), so no facade path reaches H17;
  the refusal names `LTMLE(max_memory_bytes=...)` for direct callers. `hazard_inputs`, exported,
  rebuilds the slots without the cap and says so in its docstring.
- **Target iterations** are already exposed on every hazard record (`HazardFit.n_iter`,
  `best_iterate`, `trace`), so c1 adds no field.

### c2 measurements

Traced peak in MB on the J2c candidate at `df9fef1` (`evidence/2026-11-18/peaks/`:
`c2_iter_head.log`, `c2_one_*.log`, `c2_folds_*.log`; the earlier `c1_iter.log` predates the
basis fill and is superseded), against the prediction of the unchanged constants. "rec" is the
original one-step record; one fold and `iterate="best"` unless named.

| fixture | rec | one-step | iterative (main) | 10 folds, max of 4 modes | prediction | prediction / max |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 (20k, 4, 1, 5, 16) | 367.7 | 346.2 | 331.1 (454) | 346.2 | 416.0 | 1.20 |
| 1 (20k, 5, 1, 6, 32) | 874.0 | 848.9 | 806.2 (1,215) | | 1,038.7 | 1.22 |
| 2 (20k, 4, 2, 5, 16) | 522.6 | 513.4 | 485.8 (700) | | 608.0 | 1.18 |
| 3 (20k, 4, 1, 44, 16) | 362.2 | 352.4 | 337.3 (460) | | 515.8 | 1.46 |
| 4 (40k, 4, 1, 5, 16) | 711.9 | 692.2 | 662.0 (907) | | 832.0 | 1.20 |
| 5 (2k, 6, 1, 7, 64) | 219.8 | 202.2 | 191.1 (314) | | 249.1 | 1.23 |
| 6 (10k, 4, 2, 5, 16) | 261.4 | 256.8 | 243.0 (350) | 256.8 | 304.0 | 1.18 |
| 7 (1k, 7, 1, 8, 128) | 241.8 | 235.5 | 221.5 (394) | | 290.4 | 1.23 |

c1 and the basis fill bring the default iterative peak from 23 to 63 per cent above the record to
3 to 8 per cent below the one-step peak. Ten folds peak no higher than one (iterative 331.1 and
243.0, one-step 346.2 and 256.8, equal at both `iterate` values). Over all 24 rows the prediction
sits 18 to 53 per cent above the peak (18 to 31 except the 44-column fixture), inside the test's
5 per cent and factor 2, so the constants stay and the band of changed outcomes is empty.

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

The J2d revision must contain (design review finding 18):

- the prediction with every term: per-horizon step arrays `n·T·R·H·J`; shared per-plan arrays;
  the held covariate blocks `8 n (p_0 + Σ_t p_t)` per panel object in the draw (two in a
  survival draw); SDR and IPSI fold mechanisms (folds × `n·T·R`); influence curves `n·R·H·J`;
  `repeats`, since the result keeps every draw's fits; bootstrap replicates;
- the declared grid, `k`, and the M3 witnesses, including a mutation that drops one term;
- one `max_memory_bytes=` across this guard and H17, with each guard's `None` stated;
- the deterministic multi-node hazard term over `n·T·R·H` (plan 3.10);
- per-worker bytes at `n_jobs > 1`, and the registered cells per worker at each study's `--jobs`;
- how the part I preview reports the prediction;
- the facade refusal naming the direct call;
- a check that no fixture or registered cell that completes today refuses.

## Harness and counts

Part A's harness, copied into `evidence/<date>/`: a fresh subprocess per arm, `PYTHONPATH` set to
the arm's worktree `src`, `cleverly.__file__` and the worktree's `git rev-parse HEAD` recorded and
checked (a run whose import path is outside its worktree is refused), a sentinel that differs
between the arms (the source hash of `longitudinal/_fit_cache.py`, absent at baseline, for J2a; for
J2c the code hash of `hazard._target` and the value of `PATH_STATE_BYTES`, so a c2-only change is
also seen), seeded alternating arm order per pair, stage markers flushed,
parent-side psutil RSS polling at 20 ms. The fixture is built and the warm-up fit (n = 2,000, T = 2)
runs before the stage starts, so imports are outside it. Stage `fit` is `estimator.fit(...)`.
Each child also records the tracemalloc traced peak of the stage and the traced bytes the result
retains after `gc.collect()`, in a separate traced run per arm (tracemalloc slows the fit, so the
timed runs are untraced). Budgets: 600 s per child at 100k and below, 1,800 s at 1m.

Counts follow plan 2.2: a 5-pair pilot per timed acceptance or nonregression cell, n from the
2.2 rule (at least 7, REVISE above 30), pilot pairs not counted; acceptance on the lower 95% bound
of the mean paired log ratio; nonregression on the upper bound. Traced bytes are deterministic
(one run per arm, re-run once to confirm equality). Pilot seeds 71 (S8), 73 (I8, I32), 75 (10k
cells), 77 (H8), 79 (E8, D8); acceptance seeds 81, 83, 85, 87, 91; descriptive 89; data seed
20261114 throughout. The evidence scripts run from the evidence directory with no import from
outside it.

## Acceptance cells

| cell | fixture | measure | limit |
| --- | --- | --- | --- |
| J2a-M1 | S8, 100k | retained traced bytes, baseline over candidate | at least 1.5 |
| J2a-M2 | S8, 100k | incremental stage peak RSS (above the pre-stage RSS), paired | lower bound at least 1.2 |
| J2a-M3 | S8, 100k | stage wall, candidate over baseline | upper bound at most 1.15 |
| J2a-P1 | LTMLE end of study T = 8 (E8), SDR T = 8 (D8), IPSI T = 8 (I8), IPSI end of study T = 32 (I32), 100k | fit traced peak, candidate over baseline | at most 1.05 each |
| J2a-P2 | E8, D8, I8, I32, 100k | incremental stage peak RSS, candidate over baseline, paired | upper bound at most 1.05 (20 MiB floor) each |
| J2a-T1 | I8, 100k | stage wall, baseline over candidate | lower bound at least 1.05 |
| J2a-T2 | I8, 100k | stage wall, candidate without the a2 commit over candidate | descriptive: a2's share of T1 |
| J2a-N1 | assessment `long_tmle`, 10k | wall and incremental RSS | plan 2.2 small-data limits |
| J2a-N2 | S8, 10k | wall and incremental RSS | plan 2.2 small-data limits |
| J2c-M1 | assessment `hazard_t8`, 100k (per-horizon) | fit traced peak, baseline over candidate; retained bytes reported | at least 1.4 |
| J2c-M2 | `hazard_t8`, 100k | incremental stage peak RSS, paired | lower bound at least 1.2 |
| J2c-M3 | `hazard_t8`, 100k | stage wall, candidate over baseline | upper bound at most 1.15 |
| J2c-N1 | assessment `hazard`, 10k | plan 2.2 small-data limits | |

J2a-T1's limit falls from rev 1's 1.08 to 1.05: rev 1's expected 1.15 added nested cProfile
times, and a2 no longer keeps full designs past their readers, so its gain is the cleaning and the
sharing within a node. The pilot fixes T1 at the measured lower bound if that is higher, before
the acceptance pairs; a candidate whose pilot T1 falls below 1.05 is REVISE for a2 and a4, and
J2a ships a1 and a3 alone if they pass.

The `from_frame` kernel (a4 alone) is descriptive: median of three builds after one warm-up per
arm, with the per-arm spread, no limit; a4's acceptance rests on T1 and T2 and on its exactness
tests.

Expected values: J2a-M1 about 1.75 (1.52 from a1 and a2 in the prototype, the rest from a3), M2
about 1.25, P1 and P2 about 1.0, T1 about 1.1; J2c-M1 about 2 (eight horizons' states held at
once fall to one).

Descriptive, 3 pairs each, no limit: S8 at 300k and 1m (baseline about 6.6 GB retained at 1m);
E8, D8, I8 at 300k; the assessment's `long_tmle`, `long_sdr`, `long_ipsi`, `hazard`, `mtp`,
`learned` and `msm` cases at 100k; `hazard_t8` at 300k; `SurvivalCTMLE` at the J1 fixture
(traced peak, to show the cache does not undo J1's release).

**Deterministic guards in the fast suite (plan 2.2, no wall clock).** J2a
(`tests/unit/test_longitudinal_fit_cache.py`): at three horizons a regimen's records hold one
`cumulative` and one `cumulative_unbounded` object, one `clever` array per node, and `targeted` is
the same object as `fluctuation.targeted.observed`; the cleaned blocks are held once per panel; an
entry dies with its value and its sources are released (the guarantee behind "peak no higher",
in place of a traced-peak figure that would move with library versions); the cache is inactive and
empty after the fit; an object column of floats is never read cell by cell. J2c
(`tests/unit/test_hazard_survival_law.py`): no earlier horizon's state is alive when the next
horizon is solved (a weakref count: zero on the candidate, `0, 1, 2` at the baseline), and no
reported influence curve views an array spanning every horizon.

## Semantics and witnesses

- **Bitwise, every cell.** The full digest of the result (`child.py`'s `sha`: dataclass fields,
  `__dict__` and `__slots__` of `cleverly` objects, pandas objects by content, fitted
  scikit-learn models by their `__dict__`, the recorded warnings; it fails on a structure deeper
  than its limit rather than truncating), the printed `summary()`, and every estimate's psi,
  variance, influence curve, inference and status, equal in both arms.
- **Fast-suite bitwise witness.** LTMLE survival, LTMLE end of study, SDR and IPSI at n = 600,
  T = 3, three folds: every estimate, variance, influence curve and the summary are bitwise the
  fit with the cache replaced by a no-op.
- **Untimed bitwise cells (10k, one pair each).** Every configuration named under "Public entry
  points": single fold and three folds; end of study, survival, two competing causes, repeated
  outcome; static, rule, stochastic policy, MTP shift with fixed bins, incremental odds, learned
  regimen; weights; clusters; `markov_order=1`; an MSM; `repeats=2`; SDR and IPSI; hazard
  iterative and one-step, held and multi-node (a coin policy); `SurvivalCTMLE`, `SurvivalDRTMLE`
  and the four baselines; LTMLE survival at `n_jobs=2` with three folds (workers run without the
  cache); and after the fit `truncation_curve()`, `diagnostics()` and one refuter, which replay
  the recursion outside the fit's cache. The identity guards and M1, M2 hold at `n_jobs=1`.
- **Cache invalidation witnesses (m7), unit tests inside one `fit_cache()` block.** Two bound
  pairs give two bounded cumulative products and one raw; two columns of one numerator at one
  node give two clever covariates; one cumulative product read at two nodes gives two; the design
  with and without the current arm differ; a value nobody holds is dropped and rebuilt.
- **Mutation controls** (each run against the tests above and recorded in the packet): dropping
  the bounds from the cumulative key; dropping the numerator view from the clever key; dropping
  the node from the clever key; dropping `include_current` from the design key; turning off
  read-only; a4's float test widened to every `float` and `np.floating` subclass (fails on
  `longdouble('1e400')`); a3's identity check replaced by "always reuse" (must fail on a point TMLE
  fit with two arms and on a bounded node fit). J2c: each of the three estimator call sites of
  `path_slots` with the override dropped; c1 reverted (fails the live-state guard); the
  `PATH_STATE_BYTES` term dropped from `path_peak` (must fail the `PEAKS` test).
- **Read-only.** Writes into a shared result array raise `ValueError`; a learner that writes into
  its design at predict time raises NumPy's error.

## Library and native decision

NumPy and the standard library only. No new dependency, no native code.

## Studies

J2a and J2c's c1 are bitwise, so they move no study and regenerate none (plan 2.4), once the
bitwise witnesses pass on the listed configurations, including `n_jobs=2`, with the digest of
"Semantics and witnesses" and a4's exact types. The read-only flag cannot move a study's numbers;
it can only make study code raise, so before the PR `tests/studies/` and `tests/canonical/` are
searched for in-place writes into longitudinal result arrays, and the result is recorded in the
packet.

c2 keeps the constants, so no request's outcome changes at the default and no study cell moves.
H17 runs only for `survival_model="hazard"` on a multi-node design with no covariate after
baseline and a known-policy regimen; the X70 (b2) and `hazard_time_varying_multinode` cells have
covariates after baseline and never reach it. The guard's registered cells are
`canonical_hazard_multinode`'s scenarios at n = 2,000 (up to five nodes and the 32-path policy
variant) and the `hazard_multinode` pilot and property cells; the packet lists each with its
`(n, T, U, J, p)`, its prediction (unchanged) and its predicted bytes per worker at the study's
declared `--jobs` against the per-worker share. Every known-policy multi-node fixture under
`tests/unit/` is listed the same way. J2d lists its own cells (section "J2d").

## Rollback

J2a: remove the `in_fit_cache` decorator and every reader computes as before; each component is a
separate commit. J2c: c1 is one function and the basis fill; c2 is the override and its tests.

## Rev 2 changes

Each finding of `design-review.md` and where rev 2 answers it:

| finding | edit |
| --- | --- |
| 1 (cache lifetime) | entries hold values weakly (J2a); P1 and P2 nonregression cells at E8, D8, I8, I32; the entry-lifetime unit test as the fast-suite guard; `SurvivalCTMLE` descriptive peak |
| 2 (a2 bound and attribution) | a2 holds only the cleaned blocks, `8 n (p_0 + Σ p_t)`; designs weak; T2 attribution arm; T1 limit and expectation corrected |
| 3 (a4 exactness) | exact-type fast path, subclass test for "may be absent", `longdouble` and float-subclass tests and mutation |
| 4 (default folds) | `n_folds=10` rows in both modes and both `iterate` values (c2 measurements) |
| 5 (override contract) | one documented reading of `None`, the no-op stated, all four call sites threaded and tested, the estimators named, the facade stated |
| 6 (c1 details) | copies, one stacked basis replacing the list, the MSM route corrected, retention reported in M1 |
| 7 (c2 tests) | admission tested with untouched learners; the over-2-GiB fit uses raised bytes per state at small n; `PATH_STATE_BYTES` mutation; H17 message change declared |
| 8 (c2 cells) | Studies lists the cells H17 reaches, with per-worker bytes |
| 9 (masks) | `frozen` marks a dataclass value's array fields |
| 10 (mutation controls) | unit witnesses inside one cache block; `include_current` and clever-node controls added |
| 11 (guards) | the per-node call-count guard replaced (designs are no longer held); blocks held once per panel object; a4 zero-call guard; c1 live-state and curve-base guards |
| 12 (read-only) | declared as a public behaviour change, "may be" wording, the learner refusal tested, the targeted files named |
| 13 (`n_jobs > 1`) | untimed bitwise cell at `n_jobs=2` |
| 14 (evidence) | raw outputs added under `evidence/2026-11-18/`; "content-equal" wording; scripts self-contained |
| 15 (K1) | the kernel cell is descriptive |
| 16 (ordering) | J2a's candidate re-runs the `PEAKS` fixtures in both modes before its PR, or J2c's calibration is re-checked after J2a merges, whichever merges second |
| 17 (digest) | `__slots__`, scikit-learn and pandas content, warnings, recursion failure instead of truncation |
| 18 (d1) | the list under "J2d" |
| 19 (signature) | `_fit_draw` keeps its signature under a `wraps` decorator |
| 20 (key, threads) | shape in the clever key; the threading sentence rewritten |
| 21 (a3 paths) | the node solvers named; the mutation also on a bounded node fit |
| 22 (sentinel) | J2c's sentinel adds `PATH_STATE_BYTES` |

## Handed over by the X106 lead (2026-11-18): assessed

- **`RegimenFit.hazard_clever` per horizon and cause (from J3).** `hazard._cell_fits` and the
  separable, collaborative, backward-hazard and drift producers build a fresh `(n, T)` matrix per
  regimen, cause and horizon, zeroed from column `t`. Every reader (`scored_nodes`, the constant
  nodes, the weighted score at `sequential.py` 4500) reads only columns before the horizon. A
  candidate is one read-only `(n, T)` per regimen with each record holding the view
  `base[:, :t]`: no copy, the same values at every read, the field's shape becoming
  `(n, horizon)`. About 580 MB at 1m with `T = H = 6`. **Taken, as J2e**, after J2a and J2c
  merge, with its own plan revision and design review beside J2d. Assessment: in `hazard._cell_fits`
  the base (`carried[r]`, or `q[r] * inverse` on the at-risk cells) depends on neither the cause
  nor the horizon, so the records hold R·n·T floats instead of R·J·H·n·T; separable, collaborative,
  backward-hazard and drift build theirs the same way (`clever[:, t:] = 0.0` on a fresh matrix).
  The readers in `sequential.py` (`scored_nodes`, `boundary_coefficient`) read only columns
  `time - 1` with `time <= horizon`. The field's shape changes, so the record digest is not
  bitwise; every derived value is. Tests that read the field directly
  (`test_hazard_time_varying.py` 865 and 879, `test_boundary_node_variance.py`) read columns before
  the horizon and need a width check only.
- **GLM learner alias checks (from K3).** `learners/glm.py` `_active_columns` and
  `_alias_relation` cost about 1.1 s of a 12 s fit at 100k with 10 folds; an early return when no
  column is aliased is bitwise. **Not taken in J2.** On J2's profiles at 100k the two checks take
  0.07 s of a 9.0 s S8 fit and 0.35 s of a 10.8 s I8 fit (`_active_columns` plus
  `_alias_relation`, cumulative), so an early return saves under 2 per cent of these fits.

## Pilots and rev 3 declarations (2026-11-18, before the acceptance pairs)

Pilots on main `70ccd44` against J2a `9fd2f83` and J2c `f87e193` (5 pairs each, files
`evidence/2026-11-18/pilot-j2a.jsonl`, `pilot-j2c.jsonl`; not counted):

| cell | geomean | 95% bound | sd log | pairs |
| --- | --- | --- | --- | --- |
| J2a-M2 S8 100k RSS, base/cand | 1.655 | lower 1.651 | 0.002 | 7 |
| J2a-M3 S8 100k wall, cand/base | 0.750 | upper 0.817 | 0.070 | 7 |
| J2a-P2 E8 / D8 / I8 / I32 RSS, cand/base | 0.946 / 1.016 / 1.023 / 1.019 | upper 0.960 / 1.023 / 1.029 / 1.030 | at most 0.012 | 7 |
| J2a-T1 I8 wall, base/cand | 1.137 | lower 1.091 | 0.033 | 9 |
| J2a-N1 long_tmle 10k wall, cand/base | 0.841 | upper 1.179 | 0.272 | see below |
| J2c-M2 hazard_t8 100k RSS, base/cand | 1.981 | lower 1.977 | 0.001 | 7 |
| J2c-M3 hazard_t8 100k wall, cand/base | 1.039 | upper 1.082 | 0.033 | 7 |
| J2c-N1 hazard 10k RSS, cand/base | 0.906 | upper 0.973 | | 9 |

Declarations, made before any acceptance pair ran:

1. **T1's limit is fixed at 1.09**, the pilot's lower bound, as the plan's rule requires (above 1.05).
2. **N1 and J2c-N1 walls use the 0.05 s absolute floor on differences** (part I's precedent): the
   fits take 0.10 to 0.26 s, so their ratio SD (0.27) sized against 1.10 asks 41 pairs. The cell
   passes when the upper 95% bound of the mean paired difference is at most 0.05 s, or the ratio's
   upper bound is at most 1.10. The count formula applied to differences gives 7.
3. **N2 runs S8 at 50k, not 10k.** At 10k, 20k and 30k the S8 fixture's GLM refuses on both arms
   (singular information, a `DataError` before any changed code is reached; the 10k pilot pairs
   refused identically). 50k is the smallest tried size that fits.
4. **The child digest skips `LTMLE.max_memory_bytes` when it is `None`.** The J2c pilot's digests
   differed; a per-path comparison of the whole result at n = 3,000 (`pathdiff.py`) found the new
   attribute, absent at baseline, as the only difference among 2,043 paths. A set value is
   still hashed.
5. **T2** compares the candidate (base arm) with the candidate reverted at a2 (`1d8eb55`, a scratch
   branch, never pushed), 3 pairs, seed 89, `sentinels-J2a-noa2.json`.

## Rev 4 declarations (2026-11-18, after the acceptance review, before any rev 4 run)

The [acceptance review](acceptance-review.md) ruled a2 and a4 REVISE (T1 lower bound 1.079 against
the declared 1.09; the count against 1.09 was 26 pairs, not 9) and c1 short of bitwise cells.

1. **J2a ships a1 and a3 only**, head `e96e173` (`claude/x106-part-j2a`: reverts of a2 and a4,
   then the `held` store and the a2/a4 tests removed). Claim: memory only (M1, M2), wall no
   worse (M3), no regression on P1, P2, N1, N2. No wall-time gain is claimed; T1 and T2 are
   withdrawn. a2 and a4 need a new plan revision, a fresh pilot sized against its declared limit,
   and a report of the failed run before they come back.
2. **J2a re-runs on `e96e173`**, sentinel `sentinels-J2a.json` regenerated: M1 and P1 traced (one
   run per arm, repeated once); M2 and M3 (S8 100k, 7 pairs, seed 93); P2 (E8, D8, I8, I32 100k,
   7 pairs each, seed 95); N1 (long_tmle 10k, 14 pairs, seed 97, wall on the ratio's upper bound
   at 1.10 or the 0.05 s floor on differences); N2 (S8 50k, 7 pairs, seed 99); the 31 untimed
   bitwise configurations. Counts come from the first acceptance round's SDs as pilots (same
   fixtures; the reviewer's count for N1 is 14).
3. **J2c-N1's wall is re-measured as the median of 5 fits after one warm fit** in each child
   (`child.py --laps 5`), because single 0.2 s fits gave a count of 32 on differences. A fresh
   5-pair pilot (seed 101) sizes the acceptance pairs (seed 103) by the plan 2.2 rule against
   1.10, with the 0.05 s floor on differences; above 30 is REVISE.
4. **J2c gets five more untimed bitwise cells** at 10k, base against `f87e193`: hazard MSM, hazard
   MTP, hazard with two causes, hazard with `step_bound`, and a hazard fit followed by
   `truncation_curve`, `diagnostics.run_all()` and a refuter. The bitwise records add the arm's
   HEAD.
5. **Harness:** the RSS sampler skips a sample on a `psutil` error instead of stopping (the
   three drop-outs of round 1). The S8 refusals at 20k and 30k are recorded in
   `s8-refusals.log`. The H17 listing adds the study's 1,600 and 8,000-row fits.

Rev 4 note on declaration 3, before its acceptance pairs: the laps pilot (`r4-pilot-j2c.jsonl`)
sizes 355 pairs on the ratio against 1.10 and 25 on differences against the 0.05 s floor (upper
80% SD bound 0.048 s, halved gap), so the cell runs 25 pairs (seed 103) and is judged on the floor.

## Rev 5: J2e, one clever-weight base per regimen (2026-11-19, before any J2e run)

Requested by the X106 lead after J2a and J2c merged: J2e first, then J2d, each with its own plan
revision and design review. Baseline: cleverly-tmle main `51e1f9a` (J2a and J2c merged).
Candidate: `claude/x106-part-j2e`. Mode E for every derived value, with one declared change to the
record (below). Evidence: `evidence/2026-11-19-j2e/`, scripts copied from `evidence/2026-11-18/`.

### What changes

`RegimenFit.hazard_clever` is today a fresh `(n, T)` matrix per regimen, cause and horizon, zero
from column `horizon` on. Each producer builds the same base for every cause and horizon of a
regimen and zeroes a different tail. J2e builds the base once, marks it read-only, and gives each
record the view `base[:, :horizon]`. The field becomes `(n, horizon)`: the zero tail is dropped,
and the records of one regimen share one buffer.

| producer | base today | J2e |
| --- | --- | --- |
| `hazard._cell_fits`, single node | `where(at_risk, q[r] * inverse, 0)` per (r, j, t) | one per r |
| `hazard._cell_fits`, multi-node | `array(carried[r])` per (r, j, t) | one per r |
| `separable._fits` (the loop over `targets`) | `where(at_risk & reads & before > 0, weight, 0)` per target; `before` reads `state.composed(target.levels)` on the final state, `factual` is the same for every target | one per `target.levels`, shared by both roles (causes) and every kept horizon; `factual` computed once |
| `hazard_backward._regimen_fits` | `where(at_risk, weight, 0)` per (j, t) | one per regimen pass |
| `drift` fits loop | `where(view.at_risk & arm > 0, 1 / bounded, 0)` per (plan, t); `view` and `bounded` do not depend on `t` | one per plan |
| `collaborative._regimen_fit` | one per (arm, horizon) from that horizon's selected state | no sharing (the state differs by horizon); builds only the first `horizon` columns |

Every reader reads column `time - 1` with `time <= horizon` only: `RegimenFit.scored_nodes`
(through which `leverage`, `max_weight`, `effective_n`, `_summary`, `weights.py`, the estimator's
diagnostics and `validation/longitudinal.py` read it), `boundary_coefficient` (also called by
`tests/studies/boundary_node_ltmle.py`), and the `None` checks in `constant_nodes` and
`boundary_cells`. No reader reads the shape. The field's comment says `(n, horizon)`, read-only,
possibly a view shared with the other causes and horizons of the regimen.

Saving: pickle writes each view as its own array, so a saved result holds `n · horizon` floats
per record (less than today's `n · T`) and a loaded result no longer shares the buffer. Not a
compatibility question (no backward compatibility); stated so nobody reads the in-memory figure as
the on-disk one.

### Size

`hazard_t8` at 100k (R = 2, J = 1, H = T = 8): 16 records hold 97.7 MiB of `hazard_clever` on
main (measured at 20k: 19.53 MiB, 16 records, 16 buffers, linear in n); J2e holds 12.2 MiB.
J2c's packet records 243.5 MiB retained traced on main, so the expected retained ratio is
243.5 / 158.0 = 1.54. At 1m with `T = H = 6`, two regimens and two causes, the field falls from
about 1.07 GiB to 92 MiB. The traced peak and RSS fall less: the matrices are built after the
targeting, when the per-horizon states are already released (J2c), so the peak moves by the
records only if the peak falls in `_cell_fits`.

### Cells

| cell | fixture | measure | limit |
| --- | --- | --- | --- |
| J2e-M1 | `hazard_t8`, 100k | retained traced bytes, baseline over candidate | at least 1.4 |
| J2e-P1 | `hazard_t8`, 100k | fit traced peak, candidate over baseline | at most 1.01 |
| J2e-P2 | `hazard_t8`, 100k | incremental stage peak RSS, candidate over baseline, paired | upper bound at most 1.05 (20 MiB floor) |
| J2e-P3 | `hazard_t8`, 100k | stage wall, candidate over baseline, paired | upper bound at most 1.15 |
| J2e-N1 | assessment `hazard`, 10k, `--laps 5` | wall and incremental RSS | plan 2.2 small-data limits (wall 1.10 or the 0.05 s floor on differences; RSS 1.05, 20 MiB floor) |

Traced cells: one run per arm, repeated once to confirm equality. Timed cells: a 5-pair pilot per
cell (seed 105 for `hazard_t8`, 107 for N1), n by the plan 2.2 rule (at least 7, REVISE above 30;
for N1, sized on differences against the floor with the upper 80% SD and the halved gap, as rev 4
declaration 3), acceptance pairs seed 109 (`hazard_t8`) and 111 (N1); data seed 20261114. The
pilot and acceptance JSONL and this revision are committed before the acceptance pairs start, and
the counts are written into `acceptance.md` before those pairs run. Sentinel: the source hash of
`hazard._cell_fits` (absent difference would mean the arm is wrong).

Descriptive, no limit: retained traced bytes, one run per arm, at 20k for a separable fit, a
backward-hazard fit (time-varying covariate), `SurvivalDRTMLE` and `SurvivalCTMLE`, each with two
regimens and four horizons; `hazard_t8` at 1m, one pair, incremental RSS.

### Bitwise

Untimed cells at 10k, one run per arm, base `51e1f9a`: the existing hazard cells of
`bitcells.py` (held iterative and one-step, multi-node coin iterative and one-step, MSM, MTP, two
causes, `step_bound`, post-fit replays single and multi-node, `SurvivalCTMLE`, `SurvivalDRTMLE`)
plus three new ones: a separable fit with two regimens, a backward-hazard fit with a time-varying
covariate, and hazard LTMLE at `n_jobs=2` with three folds. Each cell compares the full result
digest, the summary, the recorded warnings, and every estimate's psi, variance, influence curve,
inference and status. Before hashing, both arms replace each record's `hazard_clever` by
`ascontiguousarray(hazard_clever[:, :horizon])`; the baseline arm first asserts that its columns
from `horizon` on are all exactly zero and the candidate arm asserts the width is `horizon`. A
cell fails if either assertion fails. Every other field is hashed unchanged.

### Fast-suite guards and witnesses

In `tests/unit/test_longitudinal_fit_cache.py` (or a new `test_hazard_clever_views.py`), at
n = 400 to 600, one test per producer:

- **Sharing:** the records of one regimen (single-node and multi-node hazard, backward hazard,
  drift) share one base across causes and horizons (`np.shares_memory`, and the same `.base`);
  two regimens do not. Separable: the records of one level pair share a base; two regimens with
  different levels do not.
- **Width and read-only:** every record's field is `(n, horizon)`, and a write raises
  `ValueError`. Collaborative: width only.
- **Values:** the existing column-by-column checks against the iterated-mean clever covariate
  (`test_hazard_time_varying.py` 865 and 879, `test_hazard_time_varying_multinode.py` 448) stay as
  they are and pass unchanged. A new separable check: on each record the nonzero rows at each node
  are exactly the rows at risk whose observed level is one the target's levels read, with
  `before > 0` (a nonzero witness: it fails if one level pair's base is given to the other).

Mutation controls, each run and recorded in the packet: the freeze removed (read-only test
fails); `base[:, :horizon + 1]` (width fails); a fresh copy per record (sharing fails);
separable's base keyed by role instead of levels (the separable value witness fails); drift's base
built from the first plan for every plan (sharing across plans fails).

### Studies and docs

Every derived value is bitwise, so no study moves or regenerates (plan 2.4). The read-only flag can
only make code raise: `tests/studies/` and `tests/canonical/` are searched for writes into
`hazard_clever` before the PR (the J2a search found none for the other fields), and the result is
recorded in the packet. The field comment in `sequential.py` is the only doc that names the shape;
the roadmap X106 (j) sentence gains J2e.

### Rollback

One commit per producer group (hazard; separable; backward and drift; collaborative), so any one
can be reverted alone and its records go back to the full zero-tailed matrix.

### a2 and a4 (lead's condition)

a2 and a4 come back only on a fresh profile with a margin clear of the declared T1 limit. After
J2e merges, one descriptive profile of I8 at 100k on main against main with the a2 and a4 commits
re-applied (5 pairs, seed 113, stage wall). If its lower 95% bound is below 1.10 (clear of the
declared 1.09), they stay withdrawn and the progress file says so; no new plan revision is written.

### Rev 5 changes after the design review

[design-review-j2e.md](design-review-j2e.md) is READY WITH CHANGES. Every finding is adopted:

1. The single-node base line `where(inputs.at_risk, q[r][:, None] * inverse, 0.0)` stays inside
   `_cell_fits`, once, so the source-text mutation in `test_boundary_node_variance.py` 960 to 972
   still finds it. That file joins the reader list.
2. Separable's base is keyed by the ordered pair `target.levels`; two labels with equal levels
   share one base (it depends only on the levels and the final state). The value witness
   recomputes each record's columns from the final state (`state.composed(levels)`, the factual
   survival and `inputs.inverse`) on a fixture with both pairs `(1, 0)` and `(0, 1)`, and a
   mutation keyed by the unordered level set must fail it.
3. The bitwise normaliser runs inside `child.py`'s `feed` on every `RegimenFit` it reaches, and
   the child records how many records it normalised (equal in both arms, above zero). A
   self-test before the cells: a nonzero baseline tail trips the assertion, and one changed entry
   in the kept columns changes the digest.
4. Two-cause sharing tests for single-node hazard and backward hazard, and a descriptive
   traced-retained cell at 100k with two causes (the 1m figure in "Size" is arithmetic, not a
   measurement).
5. Three more bitwise hazard cells: `node_bounds=`, `repeats=2`, non-unit observation weights.
6. Each regimen's base owns its buffer (`np.array(carried[r])`, not a view of `carried`); "share
   a base" means `np.shares_memory` and the same `.base` object. A deterministic check sums the
   distinct buffers to `R · n · T · 8` bytes.
7. Collaborative freezes its field too.
8. A loaded result's field is writable and unshared; one fast `dumps()`/`loads()` round trip of a
   hazard fit checks the values and widths.
9. P2 and P3 share one pair count, the larger of the two. The 1m descriptive pair uses seed 115.
   No 300k run: the change is linear in n, and 100k and 1m bracket it.
10. M1's expectation is B / (B − 85.5 MiB) with B measured this round on `51e1f9a`; 1.4 holds
    while B is at most about 299 MiB.
11. More mutation controls: the hazard base from `r = 0` for every regimen (single and
    multi-node), collaborative building `horizon + 1` columns, the level-set key of 2. Drift's
    values rest on the `SurvivalDRTMLE` bitwise cell plus a per-arm row check in the fast suite.
12. Each producer group's tests go in that group's commit. The roadmap edit runs through
    `python -m tests.prose` and `nox -s docs`. The packet records the command of the write search
    over `tests/studies/` and `tests/canonical/`.

### Rev 5 note after the implementation review

[implementation-review-j2e.md](implementation-review-j2e.md) was REVISE on one finding: the
single-node hazard mutation "r = 0 for every regimen" failed only because it removed the source
anchor of `test_boundary_node_variance.py`. The single-node test now checks that each static arm
weights only its own arm's rows, and the control is re-run with an anchor-preserving mutation
(`q = inputs.q_observed()[[0] * len(plans)]`); `mutate.py` logs the failing tests' names. The
other findings are adopted: the normaliser self-test covers both arms and all four checks; the
field comment and the test docstring name the separable and collaborative cases and the loaded
copies; the save test asserts no sharing after loading; distinct bases are checked with
`np.shares_memory`; `bitcompare.py` fails a hazard cell with no normalised record.

Rollback (amends finding 12): the tests sit in one file, one test per producer
(`test_a_single_node_*`, `test_a_multi_node_*`, `test_a_separable_*`, `test_a_backward_*`,
`test_a_drift_*`, `test_a_collaborative_*`), in the last commit. Reverting one producer commit
also removes that producer's tests.

## a2/a4 profile result (2026-11-19, rev 5 condition)

`evidence/2026-11-19-j2e/a2a4.jsonl` (`a2a4.sh`, seed 113): I8 at 100k, main `2e52eb6` against
main with a2 (`8166496`), a4 (`175920a`) and the held store re-applied (local `32e9813`, profile
only). Five pairs, all bitwise, isolation passing: stage wall 8.59 s to 7.28 s, baseline over
candidate 1.180 [1.144, 1.217]. The lower bound clears 1.10, so a2 and a4 re-enter under their
own revision (rev 6, next), with this run as its pilot (8 pairs against 1.10 by the 2.2 rule).
Whole-process peak RSS rose 720 to 730 MiB in these pairs (the held covariate blocks), which
rev 6 must judge against the memory nonregression limits. For the record, the failed run that
withdrew them (rev 4): T1 lower bound 1.079 against the declared 1.09 on main `70ccd44`
(`acceptance-review.md`); main has since gained J2a (a1, a3), J2c and J2e.

## Rev 6: a2 and a4 re-enter as J2f (2026-11-19, before any J2f acceptance run)

The rev 5 profile cleared its condition (1.180 [1.144, 1.217] against 1.10, section above), so
a2 and a4 come back as their own subpart, J2f, with the design of section "J2a" unchanged:
a2 holds the panel's cleaned covariate blocks for the draw (the strong `held` store, at
`8 n (p_0 + Σ_t p_t)`), joins them for `covariate_history` and `window_covariates`, and caches
`history_design(t, None, include_current)` weakly; a4 gives `_check_presence` its exact-type
fast path. Mode E, bitwise. Baseline main `2e52eb6`; candidate `claude/x106-part-j2f`: the
commits `8166496` (a2) and `175920a` (a4) cherry-picked, the `held` store restored in
`_fit_cache.py` with its docstring paragraph, and the a2/a4 tests and mutation targets that
`e96e173` removed restored in `tests/unit/test_longitudinal_fit_cache.py`. Evidence:
`evidence/2026-11-19-j2f/`.

What changed since the withdrawal: nothing in a2 or a4. Main gained J2a (a1, a3), J2c and J2e,
which moved the baseline; on main `2e52eb6` a2/a4 save about 1.3 s of I8's 8.6 s stage (rev 5
profile). The claim is wall time only, on the cell that failed.

### Cells

| cell | fixture | measure | limit | pairs, seed |
| --- | --- | --- | --- | --- |
| J2f-T1 | I8, 100k | stage wall, baseline over candidate | lower bound at least 1.10 | 8 by the 2.2 rule on the rev 5 profile as pilot; seed 121 |
| J2f-P1 | E8, D8, I8, I32, S8, 100k | fit traced peak, candidate over baseline | at most 1.05 each | 1 per arm, repeated once |
| J2f-R1 | the same | retained traced bytes, candidate over baseline | at most 1.01 each (the held blocks die with the draw) | the same runs |
| J2f-P2 | E8, D8, I8, I32, S8, 100k | incremental stage peak RSS, candidate over baseline, paired | upper bound at most 1.05 or the 20 MiB floor on differences, each | 5-pair pilot (seed 123), count by the 2.2 rule (at least 7, REVISE above 30) |
| J2f-N1 | assessment `long_tmle`, 10k, `--laps 5` | wall and incremental RSS | 1.10 or 0.05 s floor; 1.05 or 20 MiB floor | 5-pair pilot (seed 125), count on differences as rev 4 declaration 3 |
| J2f-N2 | S8, 50k | wall and incremental RSS | the same | 5-pair pilot (seed 127), count by the 2.2 rule |
| J2f-T2 | I8 100k, candidate without a4 | stage wall, descriptive | none | 3 pairs, seed 129 |

The rev 5 profile is the T1 pilot and is not counted. Every count is written into the packet and
committed before its acceptance pairs run (seeds 131 for P2, 133 for N1, 135 for N2). Sentinel:
the source hash of `_fit_cache.py` (component `J2a`), base main, candidate the J2f head.

### Bitwise

The 31 untimed configurations of J2a (`evidence/2026-11-18/bitcells.py`, every `c_*` that is not
a hazard cell) at 10k, base main `2e52eb6`, candidate the J2f head, plus the J2e hazard cells
(18), since a2's designs feed the hazard fits' covariate reads. Full digest, summary and
warnings equal; the J2e normaliser stays (both arms have the `(n, horizon)` field).

### Tests and controls

Restored from `ab924ef` and `bfa58c5`: the cleaned blocks are held once per panel; a design with
and without the current arm differ; an object column of floats is never read cell by cell; the
a4 exactness tests (`longdouble('1e400')`, a `float` subclass, `pd.NA`, Python `int`). Mutation
controls, each recorded with the failing test's name: `include_current` dropped from the design
key; a4's float test widened to every `float` and `np.floating` subclass; the held store keyed
without the panel identity; the cleaned block reused across two panels. Targeted files as in
"J2a" (every `tests/unit/test_longitudinal*`, `test_sequential*`, `test_sdr*`, `test_ipsi*`,
`test_option_markov_order*`, `test_influence_gateaux_longitudinal*`, the longitudinal mutation
files) plus the J2e file.

### Reviews, studies, rollback

A design review of this revision (Opus medium), an implementation review of the J2f diff, and an
acceptance review, as for every subpart. Bitwise, so no study moves (plan 2.4). Rollback: a2 and
a4 are separate commits, and the `held` store goes with a2.

### Rev 6 changes after the J2f reviews

[design-review-j2f.md](design-review-j2f.md) was REVISE (a2) and READY WITH CHANGES (a4);
[implementation-review-j2f.md](implementation-review-j2f.md) was REVISE on one missing test.
Every finding is adopted; the J2f head is now `e2d2d4d` (two commits: a2 with the held store and
its tests, `674dcab`; a4 with its tests).

1. **a2 gets its own cell, and every timed cell a sentinel that differs.** Sentinel `J2f`: the
   source hash of `longitudinal/data.py`, which differs between main, a2 alone and a2 + a4.
   - **J2f-T3**, I8 100k, main against `674dcab` (a2 alone): stage wall, baseline over
     candidate, lower bound at least 1.05. A 5-pair pilot (seed 137, balanced order) sizes it by
     the 2.2 rule; a pilot ratio at or below 1.05 is REVISE for a2, and a2 and a4 then stay
     withdrawn together (a4 alone is not worth its own subpart).
   - **J2f-T2** (a4's share, descriptive): `674dcab` against `e2d2d4d`, I8 100k, 3 pairs,
     seed 129; and the `from_frame` kernel (`k_presence`, median of three builds after a warm
     build) for the same two arms, 3 pairs, seed 139, with the per-arm spread.
2. **The rev 2 rule "the pilot sets the T1 limit" is retired** for J2f; T1's limit is the 1.10
   fixed in rev 5 before the profile ran. The profile was a pass/fail gate and an earlier round
   drifted between batches, so T1 is sized conservatively: 15 pairs (the 2.2 count at a pilot
   ratio of 1.15 with the profile's upper 80% SD), seed 121, in balanced order (`drive.py
   --balanced` alternates the arm order pair by pair; four of the profile's five pairs ran the
   baseline first). T3's acceptance pairs (seed 141) are balanced too.
3. **A wide-covariate memory cell.** `w8` (end of study, T = 8, 22 baseline covariates and five
   per node after the first, regularized outcome learner because the noise columns put the GLM
   at separation) at 100k joins P1 and R1 (traced, one run per arm, repeated once). The held
   store's bound is restated as "one copy of the cleaned blocks per panel object read in the
   draw" (one panel per draw today), in the module and `held` docstrings, and a fast test now
   checks the held bytes equal `8 n (p_0 + Σ_t p_t)` and that the store is empty after the fit.
   I32 covers large T; 1m needs no limit.
4. **Witnesses for every keying decision**, each with a mutation control that fails it by name
   (`evidence/2026-11-19-j2f/mutations.log`): two panels read in one cache keep their own
   blocks (held key); the windows of several nodes held at once are each their own (window key,
   `time`); the design with and without the current arm differ (`include_current`); a4's float
   path widened to every float subclass fails the `longdouble` case; a4 forced to the per-cell
   loop fails a new guard through `from_frame`. The cleaned-blocks test now uses a survival panel
   whose covariates are missing after the event, so the fill acts.
5. **Bitwise list.** Every configuration of `evidence/2026-11-19-j2f/bitcells.py`: 48 cells (30
   non-hazard, 18 hazard), including five new ones: string treatment labels at both nodes,
   numeric covariates handed over as objects, and three refusals (a string baseline column,
   `None` in a covariate, `pd.NA` in a covariate). A refusal cell compares the exception type
   and message across arms. (`pd.NA` in an object covariate raises a `TypeError` on main too, a
   crash rather than a `DataError`; recorded, not changed here.)
6. **Read-only designs.** The refusal change stated in "J2a" holds for a2's designs: a learner
   that writes into `X` at predict time raises NumPy's `ValueError` (fast test). The search for
   writes into a returned history or design on main `2e52eb6`
   (`grep -rnE "(covariate_history|window_covariates|history_design)\([^)]*\)\s*\[[^]]*\]\s*(=[^=]|\+=|-=|\*=)" src tests`)
   finds none. `survival/_chunked.py` copies the fit context into its threads; a race there only
   computes a value twice.
7. **Commits and docs.** a2's commit carries the held store and its own tests, a4's commit its
   own, so either reverts alone. The public docstrings of `covariate_history`,
   `window_covariates` and `history_design` say the matrix may be shared and read-only inside a
   fit. After acceptance the roadmap X106 (j) sentence gains J2f, with `python -m tests.prose`
   and the Sphinx build. The `longdouble('1e400')` case is skipped where `longdouble` is
   `float64`.

## Rev 7: a2 REVISE again, a4 alone (2026-11-19, after the rev 6 pilots, before any rev 7 run)

Rev 6 stage 1 (`evidence/2026-11-19-j2f/`, `runs1.sh`):

- Bitwise: 48 of 48 configurations equal (main `2e52eb6` against `e2d2d4d`), refusals with
  equal type and message.
- P1/R1 (traced, two runs per arm, equal): traced peak c/b E8 1.020, D8 1.017, I8 1.016,
  I32 1.015, S8 1.004, W8 0.941; retained 1.000 on all six. All within 1.05 and 1.01.
- P2 pilots (5 pairs, seed 123): incremental RSS c/b at most 1.025 upper on every fixture
  (I32's difference is +30 MiB, inside the ratio limit).
- N1, N2 pilots within limits.
- **T3, a2 alone** (`pilot-t3.log`, 5 balanced pairs, seed 137): 1.093 [1.030, 1.160],
  sd_log 0.048. The 2.2 count against 1.05 is 56 pairs, above 30: **REVISE for a2** under plan
  2.2. a2 is withdrawn again; it re-enters only with a new revision whose pilot sizes it at 30
  pairs or fewer against a limit declared before the pilot.

The profile's 1.180 for a2 + a4 against a2's 1.093 says a4 carries a share of its own; a4 holds
no memory and needs nothing of a2. So **J2f becomes a4 alone**: branch
`claude/x106-part-j2f-a4`, head `4a2d13a` (main `2e52eb6` plus the a4 commit with its tests;
the a2 tests, witnesses and the held store leave with a2). Sentinel `J2f` (the hash of
`data.py`), `sentinels-J2f-a4only.json`.

| cell | fixture | measure | limit | pairs, seed |
| --- | --- | --- | --- | --- |
| J2f-T4 | I8, 100k, main against `4a2d13a` | stage wall, b/c | lower bound at least 1.05 | 5-pair balanced pilot (seed 143), count by the 2.2 rule, REVISE above 30 or at a pilot ratio at or below 1.05; acceptance pairs balanced, seed 149 |
| J2f-P2a | the T4 pairs | incremental stage peak RSS, c/b | upper at most 1.05 or the 20 MiB floor | the T4 pairs |
| J2f-N1a | `long_tmle` 10k, `--laps 5` | wall and incremental RSS | 1.10 or 0.05 s floor; 1.05 or 20 MiB floor | 5-pair pilot (seed 145), count on differences; acceptance seed 151 |
| J2f-K | `k_presence` (`from_frame` on the I8 panel, median of three builds after a warm build) | build time, descriptive | none | 3 pairs, seed 147 |

Bitwise: the 48 configurations, main against `4a2d13a`. Mutation controls: the two a4 controls
of rev 6 change 4 (widened float path; forced per-cell loop), re-run on the a4 branch. Reviews:
an implementation review of the a4-only diff and an acceptance review. Every count goes into the
packet, committed before its acceptance pairs.

### Rev 7 result: a4 REVISE; a2 and a4 stay withdrawn

`evidence/2026-11-19-j2f/runs2.sh`:

- Bitwise: 48 of 48 configurations equal, main against `4a2d13a`.
- **T4, a4 alone** (`pilot-t4.log`, 5 balanced pairs, seed 143): I8 100k stage wall
  1.046 [1.019, 1.075], at or below the declared 1.05, so **REVISE** under the rev 7 rule. P2a
  1.003 (upper 1.019) and N1a (long_tmle 10k: wall 0.80, RSS 0.99) within limits.
- **K, the `from_frame` kernel** (descriptive, 3 pairs, seed 147): building the I8 panel at 100k
  takes 1.08 s on main and 0.52 s with a4 (2.08x [2.01, 2.16]).

Both components are withdrawn again, by their declared rules: a2 needs 56 pairs at 1.093 against
1.05, and a4's fit-level gain is 1.046 against 1.05. No acceptance pairs ran and no PR is
opened; the branches `claude/x106-part-j2f` and `claude/x106-part-j2f-a4` stay as records.
A future revision could claim a4 on what it changes, the `from_frame` build, with a limit
declared before a fresh pilot; this revision does not move its claim after seeing the data.

## Rev 8: J2d, the retention guard (2026-11-19, before any J2d implementation)

Requested by the X106 lead after J2e: J2d next, with its own revision and design review. This
section replaces the outline in "J2d: retention guard (G, new), outline" and answers its eight
required items (design review finding 18). Baseline: cleverly-tmle main `2e52eb6` (J2a, J2c and
J2e merged). Candidate: `claude/x106-part-j2d`. Mode G (plan 2.1 M2, M3). Evidence:
`evidence/2026-11-19-j2d/`.

### What the guard does

Before any learner, `LTMLE`, `SDR` and `IPSI` predict the traced peak of the whole call from
counts known once the plans, horizons and draws are resolved, and refuse when the prediction
exceeds the budget. The check sits at the end of `_SequentialEstimator._preflight`, after the
per-draw preflights and before `return _Preflight(...)`, so `fit` and the part I preview
(`_planned_fits`) run the same check on the same counts. An admitted fit runs exactly as today:
the guard reads counts and settings, allocates nothing the fit uses and changes no value, so
every admitted result is bitwise (checked below).

Scope. Guarded: `LTMLE` (iterated mean, every outcome form; `survival_model="hazard"` with one
treatment node, with several nodes and covariates after baseline (the backward pass), and with
several nodes and none (the path fits)), `SDR` and `IPSI`, and every route that builds them,
including `CausalStudy`. Not guarded, stated in their docstrings: `SurvivalCTMLE` and
`SurvivalDRTMLE` (subclasses of `LTMLE` whose memory is their own; J1 and J3 own it), the
baselines (`SequentialGComputation`, `SequentialIPW`, `ParametricGFormula`) and
`StructuralNestedMean`. A class attribute `_retention_guard: ClassVar[bool]` switches the check
on for the three guarded classes only; the subclasses set it off. A configuration outside the
calibrated set (section "Coverage") is checked with its family's prediction only where the
coverage cells pass; any that fails gets its own term or is listed as unguarded, with no check.

### The prediction

Counts (all known at the preflight): `n` units; `T` nodes; `R` plans (slots on a path fit);
`H` reported horizons (1 at end of study); `S = Σ_h h` over the reported horizons, the
horizon-node pairs the recursion fits (`S = T` at end of study); `J` causes (1 without competing
events); `F` outer folds; `p = p_0 + Σ_t (q_t + k_t)`, the width of the widest history design
(baseline columns, time-varying covariates, and one column per binary or continuous treatment or
`K − 1` per categorical node), an upper bound under a Markov window; `B` density bins at
continuous nodes (0 without).

One draw:

    draw = c0 + 8 n · Σ_k c_k x_k,   x over {R S J, R T, R T J, T, T J, R H J, p, 1, F R T, F T, T B, B², T B²}

with one constant set per family (table below): iterated-mean `LTMLE` with discrete nodes
(also the regimen working model), iterated-mean `LTMLE` with continuous nodes (modified
treatment policies), `SDR` with discrete nodes, `SDR` with continuous nodes, `IPSI`, hazard with
one treatment node, hazard backward pass, hazard path fits. A path fit whose regimens draw from a
known policy uses H17's calibrated `path_peak(n, T, U, J, p)` instead (J2c re-measured it on
those fits); the deterministic path fits, which H17 never checks, use their own constants,
because `path_peak` with `U = R` sits 5 to 54 per cent *below* their measured peaks
(`pathcheck.py`, 5k: ratios 0.46 to 0.95).

The whole call:

    predicted = MARGIN · ( repeats · draw + bootstrap + workers )

- `repeats`: the result keeps every draw's fits (checked at `repeats = 2`: margined prediction 1.23 to 1.70 times the peak).
- `bootstrap`: with `n_bootstrap > 0` at one worker, one replicate fit lives beside the kept
  result: `+ draw` (checked at three replicates: 1.37 to 1.61). With `n_jobs = j > 1` the replicates run in
  parallel, each a full fit at one worker on a resampled copy of the panel:
  `+ min(j, n_bootstrap) · (draw + panel)`, `panel = 8 n (p_0 + Σ_t (q_t + 2) + J T)`.
- `workers`: without a bootstrap, `n_jobs = j > 1` fans the fold recursions out to processes:
  `+ min(j, F · R) · w · draw`, with `w = 0.5` for `LTMLE` and 1 for `SDR`, `IPSI` and the hazard
  fits (measured below; hazard not measured, so the bound is one whole draw per worker).
- `MARGIN = 1.25`: the constants are fitted to `tracemalloc` peaks, and the budget is resident
  memory. One worker's RSS rose 1.16 times its traced peak (`w100.jsonl`, LTMLE T = 8 at 100k:
  212 MiB RSS, 183 MiB traced); the rest of the margin covers library drift in allocation.

`max_memory_bytes`, `available_memory()` and `n_jobs = -1` (resolved with
`utils.parallel.resolve_n_jobs` and the CPU count) are read once, in the preflight.

### Stage 0 (the calibration grid)

`grid2.py`, `grid3.py`, `grid4.py`, `grid5.py` (with `grid2_cases.py`), `tfix.py`, `fit2.py`,
`pathcheck.py`, `workers.py`, `breakdown.py`, with their JSONL and logs (`grid.py` and
`grid-20k.jsonl` are the first pass, without a warm-up fit, kept as a record and not fitted). One process per n, a warm-up fit first, each fit after
`gc.collect()` under a fresh `tracemalloc.start()`; peak and retained traced bytes per fit.
Learners: GLM binomial outcome (logistic regression on hazard fits), logistic treatment and
censoring, linear pseudo-outcome. Fixture: `tfix.py` (two baseline covariates, one time-varying
covariate per node after the first, binary treatment per node; survival form with an absorbing
event per node; `causes=2`, `censor=True` and `extra` columns draw after the default stream,
so the default panel is the 2026-11-18 profile panel, hash-checked); hazard with one node:
`make_point_survival`.

| family | grid | n |
| --- | --- | --- |
| iterated mean (end of study, survival) | T 2, 4, 8 × R 1, 2, 4 × F 1, 3 × H 1, T/2, T | 2k, 5k, 20k, 100k |
| SDR, IPSI (end of study, survival) | same | 2k, 5k, 20k, 100k |
| MTP (`LTMLE`, `SDR`) | T 2, 4, 8 × R 1, 2, 4 × B 5, 10, 20 × F 1, 3 | 5k, 20k, 100k |
| regimen working model | T 2, 4, 8 × R 2, 4 × F 1, 3, end of study and survival | 5k, 20k, 100k |
| hazard, one node | T 2, 4, 8 × R 1, 2 × F 1, 3 × J 1, 2 × H | 2k, 5k, 20k, 100k |
| hazard backward, hazard paths | T 2, 4, 8 × R 1, 2, 4 × F 1, 3 × H | 5k, 20k, 100k (backward to T 4 at 100k) |
| wide designs | every family at T 2, 4 × R 1, 2 × 2, 12 and 32 baseline columns | 5k, 20k, 100k |
| checked, not fitted | censoring, repeats 2, bootstrap 3; learned regimen, three-level node, weights (1.22 to 1.80 margined) | 2k to 100k |

A fit that refuses (GLM separation at T = 8 with R ≥ 2 on survival, a follower set of a few
units at small n) records its peak to the refusal and is left out. `fit2.py` fits each family's
constants by the linear program that minimizes the total prediction over the family's completed
cells subject to covering every one of them, with `c ≥ 0`; the guard uses them times `MARGIN`.
The table is the fit on every cell completed when this revision was written; the 100k cells of
`grid4.py` and `grid5.py` that were still running join before implementation, the same program
refits, and the packet records the final table beside this one.

Constants (bytes per unit per count; `c0` in MiB), before `MARGIN` (`evidence/2026-11-19-j2d/constants.json`):

| family | R S J | R T | R T J | T | T J | R H J | p | 1 | F R T | F T | F T B | B² | T B² | R S (MSM) | c0 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| LTMLE, discrete nodes | 3.96 | 4.39 |  |  |  | 3.61 | 5.39 |  | 0.571 |  |  |  |  | 8.51 | 0.14 MiB |
| LTMLE, continuous nodes | 20.4 |  |  |  |  |  | 8.21 |  | 0.0913 |  |  | 1.05 | 0.0985 |  | 0.08 MiB |
| SDR, discrete nodes | 16.9 |  |  |  |  | 2.24 | 4.58 |  | 3.13 | 1.2 |  |  |  |  | 0.41 MiB |
| SDR, continuous nodes | 20.2 |  |  | 11.7 |  |  |  |  | 6.04 | 0.509 | 0.626 | 1.08 | 0.0634 |  | 0.30 MiB |
| IPSI | 17.4 |  |  |  |  | 2.07 | 7.3 | 6.24 | 3.46 | 1.16 |  |  |  |  | 0.32 MiB |
| hazard, one node |  | 0.123 | 5.88 | 22.1 | 27 | 1 | 4.08 | 2.48 |  |  |  |  |  |  | 0.16 MiB |
| hazard, backward pass | 0.648 | 14.8 |  | 36.4 |  |  | 7.71 |  | 2.3 |  |  |  |  |  | 1.16 MiB |
| hazard, deterministic paths |  | 27.3 |  | 51.8 |  | 1 | 2.7 | 24.7 |  |  |  |  |  |  | 0.11 MiB |

Margined prediction over traced peak, fitted cells (`fit2.out`):

| family | cells | n | min | median | max |
| --- | ---: | --- | ---: | ---: | ---: |
| hazard, backward pass | 60 | 5,000 | 1.250 | 1.561 | 2.127 |
| hazard, backward pass | 58 | 20,000 | 1.250 | 1.517 | 1.999 |
| hazard, backward pass | 29 | 100,000 | 1.366 | 1.602 | 1.789 |
| hazard, deterministic paths | 60 | 5,000 | 1.250 | 1.541 | 2.383 |
| hazard, deterministic paths | 60 | 20,000 | 1.250 | 1.541 | 2.385 |
| hazard, deterministic paths | 43 | 100,000 | 1.250 | 1.414 | 2.347 |
| hazard, one node | 64 | 2,000 | 1.250 | 1.277 | 1.342 |
| hazard, one node | 76 | 5,000 | 1.250 | 1.268 | 1.740 |
| hazard, one node | 76 | 20,000 | 1.250 | 1.263 | 1.733 |
| hazard, one node | 64 | 100,000 | 1.250 | 1.257 | 1.286 |
| IPSI | 19 | 2,000 | 1.250 | 1.359 | 1.661 |
| IPSI | 91 | 5,000 | 1.250 | 1.323 | 1.658 |
| IPSI | 91 | 20,000 | 1.250 | 1.313 | 1.641 |
| IPSI | 19 | 100,000 | 1.250 | 1.315 | 1.529 |
| LTMLE, discrete nodes | 42 | 2,000 | 1.250 | 1.449 | 1.685 |
| LTMLE, discrete nodes | 107 | 5,000 | 1.250 | 1.480 | 1.951 |
| LTMLE, discrete nodes | 121 | 20,000 | 1.250 | 1.473 | 2.324 |
| LTMLE, discrete nodes | 71 | 100,000 | 1.250 | 1.411 | 1.610 |
| LTMLE, continuous nodes | 66 | 5,000 | 1.250 | 1.497 | 1.961 |
| LTMLE, continuous nodes | 66 | 20,000 | 1.250 | 1.500 | 1.959 |
| SDR, discrete nodes | 15 | 2,000 | 1.323 | 1.494 | 2.036 |
| SDR, discrete nodes | 76 | 5,000 | 1.250 | 1.389 | 1.774 |
| SDR, discrete nodes | 82 | 20,000 | 1.250 | 1.354 | 1.636 |
| SDR, discrete nodes | 30 | 100,000 | 1.250 | 1.355 | 1.599 |
| SDR, continuous nodes | 54 | 5,000 | 1.250 | 1.367 | 1.720 |
| SDR, continuous nodes | 54 | 20,000 | 1.250 | 1.360 | 1.708 |

### k

Over every fitted and checked cell the margined prediction sits between 1.22 (a checked cell: censoring) and 2.39 (a deterministic path fit at 5k) times
the traced peak. The fast-suite witness uses `k = 3` at its fixtures (n 1,000 to 2,000, where the
fixed term `c0` weighs most), so a library release that moves allocations by a few per cent does
not fail it, while a dropped term does (controls below).

### Budget, override and the two guards' `None`

One keyword, `max_memory_bytes`, validated by `check_max_memory_bytes` at construction, on
`LTMLE` (it exists), `SDR` and `IPSI` (new). It is stored on the estimator, so the refit template,
the refuter refits and every bootstrap replicate (copies of the estimator) read it. Each guard's
`None`:

| guard | applies to | `None` | a positive integer |
| --- | --- | --- | --- |
| H17 path cap (unchanged) | multi-node hazard path fits with a policy regimen | the fixed 2 GiB limit | that limit |
| J2d retention guard | every guarded fit | `available_memory()`; no check where it is `None` (macOS) | that budget, higher or lower |

A policy path fit meets H17 first (its message unchanged), then J2d. The docstrings of the three
classes state both rows.

### Refusal

Through `utils.memory.check_memory_budget`, which gains two keyword arguments: `alternative`
(the remedy sentence; default today's text) and `error` (the class to raise; default
`MethodConfigurationError`). J2d raises `LongitudinalMemoryError(MethodConfigurationError)`,
with `predicted` and `budget` in bytes as C1's `ContinuousSurvivalMemoryError`, reason
`INVALID_DECLARATION` (what `check_memory_budget` raises today), no roadmap id. `what` names the
counts: "LTMLE's fit (n units, T nodes, R regimens, H horizons, J causes, F folds, repeats,
bootstrap replicates and workers)". The alternative names `LTMLE(max_memory_bytes=...)` (the
class's own name), `n_jobs=1` when workers add more than a draw, and fewer horizons or regimens
per fit. A refusal row joins `docs/technical-reference/scope-and-refusals.md`.

### Facade

`CausalStudy` has no memory setting until D3 adds the shared facade override (plan 2.1). The
facade guards at the default budget, and `_estimate_longitudinal` and `planned_fits` wrap the
engine call as C1's `_spelled_memory_refusal` does: a `LongitudinalMemoryError` is re-raised
with an alternative that spells the direct call,
`cleverly.longitudinal.<Class>(<interventions>, reference=..., horizons=..., msm=..., <estimator
kwargs>, max_memory_bytes=...).fit(study.data)`, with the seed sentence C1 uses.

### Preview

`_planned_fits` runs the same `_preflight`, so a refused fit refuses in the preview with the same
message. An admitted preview adds one note: "The fit is predicted to need about X MiB at its peak
(units, nodes, regimens, horizons, causes, folds, repeats, bootstrap and workers counted), which
the memory guard checks against max_memory_bytes or the memory available when the fit starts."
X is deterministic; the available memory is not printed (it changes between calls).

### Workers (`workers.py`, 100k, one process per arm)

Resident memory polled every 20 ms in the parent and in every loky worker, workers warmed first;
per-worker figure = a worker's peak RSS above its idle RSS.

| fit | traced peak at one worker (MiB) | per worker at `n_jobs` 2 and 4 (MiB) | ratio | margined `w · draw` (MiB) |
| --- | ---: | ---: | ---: | ---: |
| LTMLE end of study, T 8, R 2, F 3 | 183 | 60, 60 | 0.33 | 127 |
| LTMLE survival, T 8, R 1, H 8, F 3 | 214 | 54, 53 | 0.25 | 151 |
| SDR, T 8, R 2, F 3 | 399 | 266, 268 | 0.67 | 513 |
| IPSI, T 8, R 2, F 3 | 440 | 351, 351 | 0.80 | 586 |
| LTMLE bootstrap 4, T 4, R 2, F 3 | 92 | 114, 112 | 1.23 | 144 (`draw + panel`) |

The parent at `n_jobs > 1` stayed at or below its one-worker figure in every row, so
`draw + workers` bounds the total.

### Coverage

Before the PR, `coverage.py` measures on the candidate, at 5k and 20k, one cell each of: a
separable-effects hazard fit, a hazard fit with a modified treatment policy, a hazard regimen
working model, two causes on the backward pass and on a path fit, a learned regimen, clusters,
observation weights, a three-level node, a stochastic categorical policy, `markov_order`
(where the class takes it) and censoring. Each must have margined prediction ≥ traced peak; a cell
that fails gets a term fitted the same way or its configuration is listed as unguarded (no check)
in the docstring and the technical reference. The packet records each ratio.

### Registered cells (plan 2.1)

`cells.py` hooks the guard on the candidate and runs every registered study whose fits reach
`LTMLE`, `SDR` or `IPSI` for one replicate at its declared n (`tests/canonical/<study>/
regenerate.py`), recording each fit's prediction. Studies run their replicates in a process pool
of `--jobs` workers (default: the core count) with one fit at a time per worker, so the
per-worker figure is the study's largest prediction. The packet lists every study with that
figure against the per-worker share of the assessment machine (16 GiB over 4 workers) and of the
local machine (the 24 GiB Docker VM over 16 workers, 1.5 GiB). Any study above its share stops the
PR for a decision.

### Witnesses (fast suite, `tests/unit/test_longitudinal_memory_guard.py`)

- **M3 bound, per family.** At n 1,000 to 2,000, T 3: iterated-mean end of study, survival with
  two causes, `SDR`, `IPSI`, MTP (B = 20), hazard one node with two causes, hazard backward,
  hazard deterministic path fit, `repeats = 2`, `n_bootstrap = 2`. Each asserts
  `peak ≤ predicted ≤ 3 · peak`, with the traced peak of the fit measured in the test.
- **Count wiring.** For one fixture, the prediction for estimators that differ in one setting
  (R, H, J, F, `repeats`, `n_bootstrap`, `density_bins`, `n_jobs`, an extra covariate) differs by
  exactly the term that setting moves (a value test of each count's source).
- **Edges.** `max_memory_bytes = predicted − 1` refuses before any learner (learners that raise if
  touched) and names the predicted bytes, the budget and `LTMLE(max_memory_bytes=...)`;
  `max_memory_bytes = predicted` completes (real learners). For `LTMLE`, `SDR`, `IPSI` and a
  deterministic path fit.
- **Default and `None`.** `available_memory` patched below the prediction refuses with "is
  available now"; patched to `None`, the same fit completes.
- **Stored and reused.** A fit at a budget that admits one draw and refuses with
  `n_bootstrap = 2` refuses (the replicate counted); a refuter refit of an admitted fit whose
  data the refuter enlarges past the stored budget refuses with the stored value.
- **Facade.** With `available_memory` patched low, `CausalStudy.estimate` refuses with the spelled
  call in its alternative; running that call with `max_memory_bytes=2**62` reproduces the
  facade's estimates bitwise (when unpatched).
- **Preview.** `planned_fits` refuses with the fit's message, and an admitted preview carries the
  note with the same X the guard computed.
- **Construction.** `SDR(max_memory_bytes=0)` and `IPSI(max_memory_bytes="1")` raise as `LTMLE`
  does.
- **No fixture refuses.** The whole fast suite runs under the default budget; a fixture refused
  by the guard fails its own test.

Mutation controls, run and logged (`mutate.py`, failing test names recorded), each failing a value
test: the `R S J` term dropped (iterated mean; survival witness), the `repeats` factor dropped, the
bootstrap term dropped, the `T J` term dropped (hazard one node; two-cause witness), the `B²` term
dropped (MTP witness), the worker term dropped (count wiring), the stored budget not copied into
the refit template (stored-and-reused test), and the facade's spelled call missing
`max_memory_bytes` (facade test).

### Bitwise and cost

Admitted fits: the J2e bitwise harness (`bitcells.py`, every configuration of rev 5 and the J2f
cells, main `2e52eb6` against the candidate) must give equal digests in every cell. Cost: the
guard reads `/proc/meminfo` and the cgroup files once and does a few dozen multiplications; the
packet records the median of 1,000 preflight-guard calls on S8 at 100k, with a limit of 1 ms
(below the 0.05 s small-data floor, so no paired timing cell runs).

### Docs and studies

`docs/technical-reference/longitudinal-tmle.md` gains a "Memory" section: the guarded fits, the
counts, the constants table, `MARGIN`, `k`, the per-worker rule, the budget and each guard's
`None`, and the unguarded configurations; the H17 row stays. `scope-and-refusals.md` gains the
refusal row. `docs/user-guide/longitudinal.md` gains one plain sentence on refusing a fit that
would not fit in memory and on `max_memory_bytes=`. Roadmap X106 (j) gains J2d. Prose check,
ledger and `nox -s docs`. No study moves (admitted fits bitwise).

### Rollback

Three commits: the prediction and the guard with the keyword on `SDR` and `IPSI`; the facade and
preview; docs. Reverting the first removes the refusal and changes nothing else.

### Reviews

Design review (Opus medium, independent) of this revision before implementation; implementation
review of the diff; acceptance review of the packet (`acceptance-j2d.md`). Every count above is
committed before the runs it governs.

## Rev 9a: J2g, hazard held cells counted by key (2026-11-19, found by the J2d design review)

The J2d design review (finding 2) found deterministic path fits beyond eight nodes far above any
J2d constant. The source is `hazard._held_cells`: it built the follower indicator
`observed[:, :, None] == arange(K)`, an `(n, T, K)` boolean array, plus its `&` with the at-risk
mask and the event masks. On a path fit `K` is the number of distinct observed treatment prefixes,
which grows with both n and T, so this array grew faster than linearly in n: a deterministic path
fit at `T = 12` peaked at 187.6 MiB traced at 5k and 546.3 MiB at 10k on main `2e52eb6`. J2g goes
first, as its own PR, because J2d's constants are fitted on top of it.

Baseline: main `2e52eb6`. Candidate: `claude/x106-part-j2g` `468e914`. Mode E (the held cells are
exactly equal, so every result is bitwise). Evidence: `evidence/2026-11-19-j2g/`, scripts copied
from `evidence/2026-11-19-j2e/`.

### What changes

`_held_cells` takes the follower rows once (`np.nonzero` of at risk, positive weight and a key in
`[0, K)`), forms the `(node, key)` index of each, and counts with `np.bincount`: presence, events
of each cause and event-free rows per cell. A cell is empty for cause `j` when it has followers and
no event of `j`, and full when it has followers and none without an event, as before. Counts of
0/1 values are exact, so the three outputs are equal to the dense ones. The bounded-node handling
is unchanged. Memory falls from `O(nTK)` to `O(nT + n_followers·J + TKJ)`.

Not changed: `hazard_backward.soft_held_cells` and `separable._held_cells`, whose key sets are the
treatment levels or the categorical component codes of a mixed node (small and fixed); J2d's grid measures both families.

### Cells (declared in `runs.sh` before the runs)

| cell | fixture | measure | limit |
| --- | --- | --- | --- |
| J2g-M1 | `path_t12` at 10k (deterministic path fit, 12 nodes, two static regimens), 5 pairs traced | fit traced peak, candidate over baseline | upper95 at most 0.25 |
| J2g-P1 | `path_t12` at 10k, 5 pairs, median of 3 laps | stage seconds, candidate over baseline | upper95 at most 1.05 |
| J2g-P2 | `hazard_t8` at 100k, 7 pairs | stage seconds, candidate over baseline | upper95 at most 1.05 |
| J2g-P3 | assessment `hazard` at 10k, 8 pairs, median of 5 laps | stage seconds, candidate over baseline | upper95 at most 1.05 |

A cell short of pairs follows `stats.py`'s `pairs_needed` once. Sentinel: the code hash of
`hazard._held_cells` (`sentinels-J2g.json`); every run checks it and its arm's HEAD.

### Bitwise

`bitcells.py` (copy of J2e's, both arms post-J2e so the `hazard_clever` normaliser reads the same
width on both) at 10k, one run per arm: the 18 J2e hazard cells plus deterministic path fits at
4, 8 and 12 nodes and a policy path fit at 8 nodes with coins at nodes 1 to 3. A policy fit with a
coin at all eight nodes meets the path cap (H17) on both arms with the same refusal. 23 of 23 cells
equal (`bitcompare.out`).

### Tests and control

`tests/unit/test_hazard_held_cells.py`: equality with a dense reference over 200 random inputs
for level keys and prefix keys, a bounded-node case, and a memory witness (traced peak below
`n·T·K/10` at n = 20,000, T = 6, K = 500). Mutation control: restoring the dense body fails the
witness (`test_the_cells_never_build_an_n_by_t_by_k_array`, 120.1 MB against the 6.0 MB limit) and
passes the three equality tests. The hazard, boundary-node, point-survival hazard and separable
test files pass on the candidate (1,082 passed, 4 skipped).

### Result and rev 9a declarations

`acceptance-j2g.md` holds the table. M1 failed at its declared limit (0.482 against 0.25) on the
coin panel, which has few distinct prefixes; rev 9a then declared M1b on the J2d grid fixture
(limit 0.25, 3 pairs traced; result 0.145), P1's extension to the 51 pairs `stats.py` asked for
(upper95 1.001), and P3's reading on paired differences against the plan 2.2 small-data floor of
0.05 s, which the first declaration omitted (upper95 +0.026 s). P2 passed as declared (1.049).

### Studies, docs, rollback

No study result can move (bitwise). No reader-facing claim changes; the roadmap X106 entry names
J2g. Rollback: revert the one commit.

### Rev 9b: P1 and P3 again, after the J2g review (declared before any rev 9b run)

The review (`review-j2g.md`) is REVISE: P1 and P3 are REVISE as first declared (see
`acceptance-j2g.md`), and the floor reading and 51-pair reading are descriptive only. Rev 9b, on
candidate `f01f9f5` (the same code, formatted; new sentinel file `sentinels-J2g-b.json`), with a
quiet machine (after the J2d calibration run ends):

| cell | pilot | count | acceptance | limit |
| --- | --- | --- | --- | --- |
| J2g-P1b | `path_t12` 10k, median of 3 laps, 5 pairs, seed 206 | `stats.py` `pairs_needed` against 1.05 (upper-80% SD, halved gap), at least 7; REVISE above 30 | fresh pairs, seed 208 | ratio upper95 ≤ 1.05 |
| J2g-P3b | assessment `hazard` 10k, median of 5 laps, 5 pairs, seed 207 | plan 2.2 small-data rule as J2e-N1: sized on differences against the 0.05 s floor (upper-80% SD, halved gap), at least 7; REVISE above 30 | fresh pairs, seed 209 | ratio upper95 ≤ 1.10, or difference upper95 ≤ 0.05 s |

Pilot pairs do not count. The counts are written here before the acceptance pairs run.

Rev 9b pilots (`accept9b.jsonl`, `pilot9b-*.log`; every pair isolated and bitwise equal):

- P1b pilot: geomean 1.006, upper95 1.072, sd_log 0.051, `pairs_needed` 56. Above 30, so
  **P1b is REVISE** at its pilot, as plan 2.2 M10 says; no acceptance pairs run.
- P3b pilot: differences −0.018, +0.023, −0.017, +0.006, −0.090 s (mean −0.019, SD 0.043); sized
  on differences against the 0.05 s floor with the upper-80% SD and halved gap: **18 pairs**
  (seed 209).

P1c (declared here, before its pilot): `path_t12` at 10k with the median of 7 laps per run (more
laps per run is the only change; the fit and arms are the same), pilot 5 pairs seed 210, count by
the same rule (at least 7, REVISE above 30), acceptance seed 211, ratio upper95 ≤ 1.05. If P1c is
REVISE too, J2g makes no time claim for path fits and the reviewer and the X106 lead decide
whether the memory change merges without one (P2 covers the eight-node hazard fit's time).

Rev 9b/9c results so far: **P3b passes** at its 18 pairs (ratio geomean 1.036, upper95 1.080 ≤ 1.10;
difference mean +0.007 s, upper95 +0.015 s ≤ 0.05 s; every pair isolated and bitwise). P1c pilot:
geomean 0.974, upper95 1.012, sd_log 0.030, `pairs_needed` **9** (acceptance seed 211).
**P1c passes** at its 9 pairs: geomean 0.960, upper95 0.980 ≤ 1.05 (every pair isolated and
bitwise). J2g's acceptance is then M1b (memory), P1c, P2 and P3b (time) and the 23 bitwise cells.

## Rev 9: J2d, the retention guard, revised (2026-11-19, after the rev 8 design review)

Rev 8's design review (`design-review-j2d.md`) is REVISE with 6 major, 5 should and 3 minor
findings. This revision supersedes rev 8 where they differ; sections not restated here (what the
guard does, its placement at the end of `_preflight`, the scoping `ClassVar`, the error class,
the facade wrap) stand. Baseline: main after J2g (#724). Candidate: `claude/x106-part-j2d`, on
J2g. Evidence: `evidence/2026-11-19-j2d/rev9/` (`runs.sh` lists every run in order; each
declaration was committed before the runs it governs, and `git log` shows the order).

### What changed, by finding

| finding | rev 9 |
| --- | --- |
| 1 `p` without `R` | counts `R p` and `T p` join every family; wide cells R 1, 2, 4 × P 32, 128 × T 4, 8 (P 128 gives widths up to 143) |
| 2 path fits beyond T 8 | the `(n, T, K)` array is gone (J2g, #724: 560 to 81 MiB at T 12, 10k); path cells at T 10 and 12 fitted |
| 3 policy path fits | counts `T U`, `T U J`, `U p` (U = slots from `path_slots`) in the path family, fitted on policy cells at U 4, 6, 10, 18, T 4 and 8, J 1 and 2; the prediction is the larger of the family's and `path_peak` |
| 4 defaults outside the grid | (a) the prediction covers the arrays cleverly holds with the calibration learners, not a learner's own working memory, stated in the docstrings and the technical reference; one default-library cell per family recorded (below); (b) F 10 cells fitted; (c) `density_bins=None` counts as `default_density_bins(n)`, the bins the fit will use, and default-B cells (35, 55, 93 at 5k, 20k, 100k) are fitted |
| 5 workers and bootstrap | `workers = min(j, F) · w · draw` per family; `MARGIN · (repeats · draw + max(workers, bootstrap))`; j resolved by `joblib.effective_n_jobs`; the parent's traced peak at j 2 and 4 measured |
| 6 replicates re-enter | `_replicate_estimator` sets `_check_memory = False`; refit templates keep the check |
| 7 MARGIN on one cell | cold-process RSS per family at 20k and 100k, threads 1 and default (below) |
| 8 ranges | calibrated ranges stated per family; axis-extension cells checked (below); outside the ranges the guard still runs and the docs say the prediction is an extrapolation there |
| 9 mutation fixtures | fixtures chosen so the dropped term is at least 40 per cent of the prediction, with the expected post-mutation ratio written below; count wiring kept but not counted as M3; one warm-up fit per family before any traced witness |
| 10 two-cause fixture | `tfix.make(causes=2)` (event about 8 per cent and competing event 3 per cent per node) completes at 2,000 (`witness-probe.jsonl`) |
| 11 counts | the counts are computed in product code (`_memory_guard.fit_counts`) and the grid records exactly those (it wraps the function); R is the plans the recursion fits (`len(checked) + len(separable)`, so a learned regimen counts its four branch plans), slots on a path fit; width is the widest history design the prepared panel builds |
| 12 numbers | every table below is regenerated from the committed `fit.out` and `packet.out` |
| 13 binned-density guard | stated: `density.py`'s mid-fit refusal reads `available_memory()` only, so `max_memory_bytes` does not override it; J2d now refuses earlier some fits it refused; the refusal names `density_bins=` when bins are counted |
| 14 wording | the refusal and the preview note say the prediction counts the whole call, including the prepared panel already held; X depends on the resolved worker count |

A new family came out of the grid: a hazard fit with separable arms was under-predicted 3 times
as a one-node hazard fit (checked ratio 0.34), so separable fits are their own family
(`hazard_separable`), fitted on 64 cells (T 2, 4, 8 × F 1, 3 × P 2, 32 × H, two causes, two
static and two separable arms).

### The prediction

    draw = c0 + 8 n · Σ_k c_k x_k

over the counts of `_memory_guard.TERMS`: `R S J`, `R T`, `R T J`, `T`, `T J`, `R H J`, `p`,
`R p`, `T p`, `1`, `F R T`, `F T`, `T B`, `R T B`, `F T B`, `B²`, `T B²`, `R S` (regimen working
model only), `T U`, `T U J`, `U p`. `S` is the sum of the reported horizons, `H` their number,
`B` the bins (0 without a continuous node), `U` the slots of a policy path fit (0 otherwise). Nine
families: `ltmle`, `ltmle_continuous`, `sdr`, `sdr_continuous`, `ipsi`, `hazard_one_node`,
`hazard_backward`, `hazard_paths`, `hazard_separable`. A policy path fit takes the larger of its
family's draw and `path_peak(n, T, U, J, p)`.

    predicted = MARGIN · ( repeats · draw + max(workers, bootstrap) )
    workers   = min(j, F) · w · draw                  (j > 1 and F > 1; else 0)
    bootstrap = draw  (j = 1),  min(j, n_bootstrap) · (draw + panel)  (j > 1)

`panel` is the bytes of the prepared panel's arrays. `j` is `joblib.effective_n_jobs(n_jobs)`.
`MARGIN = 1.25`, `k = 3.5`.

Constants: the linear program that minimises the summed prediction over each family's fitted
cells subject to `draw ≥ traced peak`, all constants non-negative (`fit.py`, `constants.json`).
Fitted cells: every completed cell of the main grid with one draw, no bootstrap, no censoring and
one worker, at 5k, 20k and 100k; the cells the unpenalised GLM refused as singular were refitted
with a least-squares outcome regression, same counts (`refit.py`). Checked, not fitted:
censoring, `repeats = 2`, three bootstrap replicates, the axis extensions, a learned regimen, the
default-library cells.

### Results (`fit.out`)

Margined draw over traced peak, fitted cells:

| family | n | cells | min | median | max |
| --- | ---: | ---: | ---: | ---: | ---: |
| ltmle | 5k / 20k / 100k | 142 / 142 / 8 | 1.25 / 1.25 / 1.26 | 1.42 / 1.41 / 1.46 | 2.07 / 2.01 / 1.76 |
| ltmle_continuous | 5k / 20k / 100k | 55 / 55 / 2 | 1.25 | 1.50 / 1.48 / 1.81 | 2.00 / 1.99 / 1.84 |
| sdr | 5k / 20k / 100k | 86 / 86 / 8 | 1.25 | 1.44 / 1.32 / 1.27 | 2.05 / 1.66 / 1.30 |
| sdr_continuous | 5k / 20k / 100k | 55 / 55 / 2 | 1.25 / 1.25 / 1.45 | 1.43 / 1.45 / 1.51 | 3.05 / 3.03 / 1.57 |
| ipsi | 5k / 20k / 100k | 86 / 86 / 8 | 1.25 | 1.33 / 1.32 / 1.25 | 1.67 / 1.64 / 1.34 |
| hazard_one_node | 5k / 20k / 100k | 69 / 69 / 1 | 1.25 | 1.26 / 1.26 / 1.25 | 1.93 / 1.93 / 1.25 |
| hazard_backward | 5k / 20k / 100k | 51 / 51 / 1 | 1.25 / 1.25 / 1.29 | 1.43 / 1.41 / 1.29 | 1.66 / 1.68 / 1.29 |
| hazard_paths | 5k / 20k / 100k | 84 / 85 / 2 | 1.25 / 1.25 / 1.28 | 1.29 / 1.29 / 1.28 | 1.87 / 1.87 / 1.29 |
| hazard_separable | 5k / 20k | 32 / 32 | 1.25 | 1.42 / 1.40 | 1.64 / 1.71 |

Checked cells (predicted bytes over traced peak, at one worker): censoring 1.23 to 1.82;
`repeats = 2` and three bootstrap replicates inside 1.23 to 1.82 (the `extra` rows); axis
extensions T 12 (iterated mean, SDR, IPSI) 1.25 to 2.23, R 8 1.13 (path fit) to 2.06 (backward),
J 3 1.27, a six-level node 1.27 to 1.46; separable variant 1.26 and 1.34; a learned regimen 3.02
and 3.07 (its four branch plans counted against one fitted rule). Over every fitted and checked
cell: 1.13 to 3.07. The lowest, the R 8 path fit at 1.13, is above the peak but inside the
margin, so R 8 is outside the stated range for path fits.

### Calibrated ranges

| family | n | T | R | J | F | width p | B | U |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ltmle, sdr | 5k-100k | ≤ 12 | ≤ 8 | ≤ 3 | ≤ 10 | ≤ 143 | 0 | 0 |
| ipsi | 5k-100k | ≤ 12 | ≤ 4 | ≤ 3 | ≤ 10 | ≤ 143 | 0 | 0 |
| ltmle_continuous, sdr_continuous | 5k-100k | ≤ 8 | ≤ 4 | 1 | ≤ 10 | ≤ 17 | ≤ 93 | 0 |
| hazard_one_node | 5k-100k | ≤ 8 | ≤ 2 | ≤ 2 | ≤ 10 | ≤ 129 | 0 | 0 |
| hazard_backward | 5k-100k | ≤ 8 | ≤ 8 | ≤ 2 | ≤ 10 | ≤ 135 | 0 | 0 |
| hazard_paths | 5k-100k | ≤ 12 | ≤ 4 | ≤ 2 | ≤ 10 | ≤ 132 | 0 | ≤ 18 |
| hazard_separable | 5k-20k | ≤ 8 | 4 | 2 | ≤ 3 | ≤ 33 | 0 | 0 |

Outside these ranges the guard still checks, with the same formula; the technical reference and
the docstrings say the prediction there is an extrapolation and may under-count. Below 5k the
fixed term dominates and the prediction over-counts (the witnesses at 2k read 1.25 to 1.96).

### MARGIN and k (`packet.py`, `packet.out`)

Cold-process peak RSS rise over the fit (no warm-up, fixture built first) against the traced
peak of the same cell, one cell per family: at 20k, 1.09 to 1.32 at threads 1 and the same at
the default threads; at 100k, 1.02 to 1.09 at both. The margined prediction over that RSS is
1.08 to 1.35 at 20k and 1.18 to 1.71 at 100k, so `MARGIN · draw ≥ RSS` in every cell. The default
BLAS threading moved no cell by more than 0.01. `MARGIN = 1.25` is a judgement over these ratios
(the largest, 1.32, is a 20k MTP cell 28 MiB above its traced peak, which the LP's own slack
covers) plus library drift; it does not cover a default learner library's own memory (below) or
BLAS buffers beyond what these runs saw.

`k = 3.5`: the largest checked ratio is 3.07 (learned regimen); every fitted ratio is at most
3.05. The refusal says the prediction may exceed the true peak by up to that factor.

### Default learner library (finding 4a, `gap.jsonl`)

One cell per family at 5k with the default learners (two nodes, two regimens; the T 8 cells
first declared did not finish in an hour under `tracemalloc`). The prediction does not cover
the library's own memory; the ratios record the gap: [filled from `gap.jsonl` when the last
cells finish; so far iterated-mean survival 1.18, SDR 1.07, MTP 0.87].

### Workers (`workers-100k.jsonl`)

Per-worker RSS peak over the one-worker traced draw, at j 2 and 4 with F 3: LTMLE 0.24 to 0.33,
SDR 0.67, IPSI 0.80, MTP 0.78, hazard one node 0.05, hazard backward 0.11, hazard paths 0.08.
`w` per family is the largest of these: `ltmle` 0.33, `sdr` 0.67, `ipsi` 0.80,
`ltmle_continuous` 0.78, `hazard_one_node` 0.05, `hazard_backward` 0.11, `hazard_paths` 0.08;
`sdr_continuous` and `hazard_separable`, not measured, take 1. The parent's traced peak at
j 2 and 4 is the one-worker figure for LTMLE and the hazard families, 1.10 to 1.11 times it for
SDR and IPSI (inside `MARGIN`), and about half for a bootstrap and for MTP, whose fold work moves
to the workers. Bootstrap replicates at j 2 and 4 held 0.61 to 0.62 of a draw each, under the
`draw + panel` per replicate the formula counts. The worker term has no traced fast-suite
witness (it spans processes); this run is its evidence.

### Witnesses (fast suite, `tests/unit/test_longitudinal_memory_guard.py`)

As rev 8, with these changes. Every traced witness runs one untraced warm-up fit of the same
family first. The M3 bound fixtures are at n = 2,000 and assert `peak ≤ predicted ≤ 3.5 · peak`.
Mutation controls, each dropping one term set from the installed constants and expected to fail
the bound (`witness-probe.jsonl`, measured on the calibration candidate; share of the prediction
dropped, then margined ratio after the mutation):

| control | fixture (n 2,000, F 1) | dropped | share | ratio after |
| --- | --- | --- | ---: | ---: |
| iterated mean | LTMLE survival, T 4, R 4, H 4 | `R H J` | 0.51 | 0.89 |
| SDR | SDR survival, T 4, R 4, H 4 | `R S J` | 0.80 | 0.29 |
| IPSI | IPSI survival, T 4, R 4, H 4 | `R S J` | 0.78 | 0.28 |
| MTP | LTMLE, T 2, R 2, B 40 | `B²`, `T B` | 0.94 | 0.08 |
| SDR MTP | SDR, T 2, R 2, B 40 | `B²`, `T B` | 0.89 | 0.14 |
| path fit | hazard, T 8, R 4, no covariate after baseline | `R T`, `R T J` | 0.89 | 0.14 |
| policy path fit | hazard, T 4, R 2 plus a policy with coins at 4 nodes (U 18) | `T U`, `T U J` and the `path_peak` floor | 0.70 | 0.42 |
| one node | hazard, T 8, R 2, two causes | `T J`, `T` | 0.72 | 0.35 |
| backward | hazard, T 4, R 4 | `R T J`, `T J` | 0.44 | 0.86 |
| separable | hazard, T 8, two static and two separable arms | `R S J`, `R T` | 0.93 | 0.10 |

Plus the rev 8 controls on the `repeats` factor, the bootstrap term, the replicate skip (a fit
admitted at the start, with `available_memory` patched below the prediction after the main fit,
completes its bootstrap; restoring the check in replicates fails it), the stored budget in the
refit template, and the facade's spelled call.

### Budget, refusal, facade, preview

As rev 8, with finding 13 and 14's wording: the refusal reads "LTMLE's fit (…) is predicted to
need about X at its peak, counting the whole call including the prepared panel; the budget is
Y", and the preview note says X depends on the resolved worker count. `max_memory_bytes` joins
`SDR` and `IPSI`. Each class's docstring states both guards' `None` (H17: 2 GiB; J2d:
`available_memory()`, no check where it is `None`), that an explicit value replaces both, that
`density.py`'s mid-fit refusal is not overridden, that the prediction excludes a learner's own
working memory, and the calibrated ranges by reference to the technical reference.

### Registered cells, bitwise, cost, docs, rollback

As rev 8 (`cells.py` at each study's `--jobs`, per-worker figures against both machines'
shares; the J2e bitwise harness on admitted fits; the 1 ms preflight cost limit; the
"Memory" section, refusal row and user-guide sentence; three commits). The constants table in
the technical reference is generated from `constants.json`.

## Rev 10: J2d after the second design review (2026-11-19)

The rev 9 design review (`design-review-j2d-rev9.md`) returned REVISE: 2 major, 6 should and 4
minor findings. This revision supersedes rev 9 where the two differ. The baseline is main after
J2g (`8e339be`, #724). The candidate is `claude/x106-part-j2d`. Its prototype commit `58f239d`
already holds findings 1 and 6 and a crash fix, so that the width witness and the cost probe had
code to run on.

The evidence is in `evidence/2026-11-19-j2d/rev9/`. `runs.sh` lists every rev 10 run, under the
headings "Rev 10", "Rev 10b" and "Rev 10c". Each declaration was committed before its run.

- Rev 10: separable cells at R 2 and 3, box corners, F 10 workers, RSS for the LTMLE twin and the
  separable family. Declared in `9f2c842c` and `e3cc45c1`.
- Rev 10b: RSS on binding cells, F 5 workers, width probes. Declared in `9f5a1104`.
- Rev 10c: concurrent worker footprint. Declared after kfactor.py, in the commit before
  `workers-conc-100k.jsonl`.

The runs were stopped twice, by a container restart and by a full disk, and resumed from their
records each time. No cell was dropped.

The constants were refitted with `MARGIN = 1.35` over every rev 9 grid plus `rev10.jsonl`
(`fit.out`, `constants.json`). The rev 9 outputs are kept as `constants-rev9.json`,
`fit-rev9.out` and `packet-rev9.out`.

### What changed, by finding

| finding | rev 10 |
| --- | --- |
| 1 width builds the design | `LongitudinalData.history_width(time, include_current=)` computes the width from block sizes: the window's covariate columns, then per decision node in the arm range `K − 1` for a `K`-level node, `1 + a` for a continuous node with `a` declared atoms, the components' blocks for a mixed node, and nothing for a held node. `fit_counts` uses it. Equal to `history_design(...).shape[1]` on 2,964 calls over 254 tests (binary, categorical, continuous, mixed, Markov-order and held panels; `hwcheck.py`). At n 100,000, `fit_counts` allocates 1.1 KiB in 0.11 to 0.26 ms (`alloc.py`), against 270 MiB and 596 ms in rev 9. |
| 2 `w` only at F 3 | Worker rows at F 5 and F 10 (100k, j 2 and 4). At F 10, SDR and IPSI workers hold 1.5 and 1.4 draws each, and the parent holds 1.8 and 1.6 draws, not 1.1. A sum of per-worker RSS peaks overstates concurrent memory, so rev 10c measured the concurrent footprint directly. The worker term now carries a parent multiple `m` and a share `w`, both piecewise linear in F through the measured folds (below). |
| 3 MARGIN and binding cells | `MARGIN = 1.35`. Cold RSS was measured on one binding cell per family at 20k (draw / traced 1.00 to 1.01): RSS over traced 1.03 to 1.17, margined / RSS 1.16 to 1.32 (`rss10b.jsonl`). The largest RSS over traced in any run is 1.32, on a non-binding MTP cell. Default threads moved RSS over traced by at most 0.02 (`hz_path` 100k: 1.08 at threads 1, 1.09 at the default). |
| 4 `k` at j > 1 | `k = 3.5` holds at one worker: the largest margined ratio over fitted and checked cells is 3.31. With workers the over-count is larger (up to about 3.8 times the concurrent footprint before family slack). The refusal now states the one-worker bound and says it can be larger with `n_jobs > 1`. |
| 5 in-range rule | One rule: a cell is in the stated range when its prediction is at least 1.32 times its traced peak (the largest measured RSS over traced), so that the prediction covers RSS. Fitted cells meet it by construction. Checked cells below it put their shape outside the range. Axes extended at one point are footnoted. Joint corners were run where the fixture allows them; censoring is now a column. |
| 6 separable family | `fit_counts` returns `hazard_separable` for a hazard fit with any separable plan (`separable > 0`). Separable cells at R 2 (one static plus one separable arm) and R 3 are fitted beside R 4. A fit with separable arms only is refused by the estimator (a separable fit needs a static arm), so R 2 to 4 is the whole space. |
| 7 learner wording | "The arrays the estimator holds, calibrated with GLM, logistic and linear learners; other learners' own memory is not counted." This sentence goes in the docstrings, the technical reference, the user-guide sentence ("a fit that passes the check can still run out of memory with heavier learners") and the preview note. The default-library cells are a packet record (below). |
| 8 thin controls | New controls with post-mutation ratio at most 0.71 (below). Width control `p`, `R p`, `T p`: 0.38. Policy control stated as "family terms plus floor". |
| 9 numbers | Every number below is read from `fit.out`, `packet10.out`, `workerterm.py`, `witness10.jsonl`, `rss10b.jsonl`. `packet10.py` labels fitted and checked ranges separately. |
| 10 scaffold differences | In the implementation checklist (below). |
| 11 refusal wording | Wording below. |
| 12 concurrent refits | One sentence in the technical reference: the guard predicts one call, and callers that run guarded refits in parallel processes own the sum. |

The prototype also found a crash in the scaffold. `fit_counts` called `is_continuous_node` on a
mixed node, which raises `CapabilityError`. It now reads `node_kind(t) in ("continuous",
"mixed")`. The mixed-node audit tests list `history_width` beside `history_design` as a
reviewed reader.

### The prediction

    draw      = c0 + 8 n · Σ_k c_k x_k              (TERMS as rev 9; nine families)
    predicted = MARGIN · ( repeats · draw + max(workers, bootstrap) )
    workers   = ( m(F) − 1 + min(j, F) · w(F) ) · draw        (j > 1 and F > 1; else 0)
    bootstrap = draw (j = 1),  min(j, B) · (draw + panel) (j > 1)

`MARGIN = 1.35`. `m(F)` and `w(F)` are piecewise linear in F through each family's measured
folds and flat outside them (`worker-share.json`):

| family | measured (F, w, m) |
| --- | --- |
| ltmle | (3, 0.33, 1.00), (10, 0.38, 1.00) |
| sdr | (3, 0.67, 1.11), (5, 0.84, 1.44), (10, 1.52, 1.83) |
| ipsi | (3, 0.80, 1.10), (5, 0.84, 1.23), (10, 1.38, 1.64) |
| ltmle_continuous | (3, 0.78, 1.00), (10, 0.79, 1.00) |
| sdr_continuous | (10, 0.68, 1.36) |
| hazard_one_node | (3, 0.05, 1.00), (10, 0.06, 1.00) |
| hazard_backward | (3, 0.11, 1.00) |
| hazard_paths | (3, 0.08, 1.00) |
| hazard_separable | (10, 0.02, 1.00) |

Above F 10 the flat extension is an extrapolation and is footnoted in the range table. The
parent's growth at F 10 is real: SDR and IPSI hold every fold's returned mechanism in the parent
beside the unpickled copies. Making those copies smaller is a separate memory change and is not
J2d's.

### Results (`fit.out`, MARGIN 1.35)

Margined draw over traced peak, fitted cells:

| family | n | cells | min | median | max |
| --- | ---: | ---: | ---: | ---: | ---: |
| ltmle | 5k / 20k / 100k | 142 / 142 / 8 | 1.35 / 1.35 / 1.36 | 1.54 / 1.52 / 1.58 | 2.24 / 2.17 / 1.91 |
| ltmle_continuous | 5k / 20k / 100k | 55 / 55 / 2 | 1.35 / 1.35 / 1.92 | 1.62 / 1.60 / 1.95 | 2.16 / 2.15 / 1.99 |
| sdr | 5k / 20k / 100k | 86 / 86 / 8 | 1.35 | 1.56 / 1.42 / 1.37 | 2.22 / 1.79 / 1.40 |
| sdr_continuous | 5k / 20k / 100k | 55 / 55 / 2 | 1.35 / 1.35 / 1.56 | 1.54 / 1.57 / 1.63 | 3.30 / 3.27 / 1.69 |
| ipsi | 5k / 20k / 100k | 86 / 86 / 8 | 1.35 | 1.44 / 1.43 / 1.36 | 1.80 / 1.77 / 1.45 |
| hazard_one_node | 5k / 20k / 100k | 69 / 69 / 1 | 1.35 | 1.36 / 1.36 / 1.35 | 2.09 / 2.08 / 1.35 |
| hazard_backward | 5k / 20k / 100k | 51 / 51 / 1 | 1.35 / 1.35 / 1.39 | 1.55 / 1.52 / 1.39 | 1.79 / 1.82 / 1.39 |
| hazard_paths | 5k / 20k / 100k | 84 / 85 / 2 | 1.35 / 1.35 / 1.39 | 1.39 | 2.02 / 2.02 / 1.39 |
| hazard_separable | 5k / 20k / 100k | 48 / 48 / 2 | 1.35 | 1.75 / 1.49 / 1.38 | 2.50 / 1.78 / 1.41 |

The hazard families have one or two 100k cells each. Linear scaling in n between 20k and 100k
rests on those cells and on J2g's removal of the one superlinear array.

Checked cells, predicted bytes over traced peak at one worker (default-library cells apart):

| check | shapes | ratio |
| --- | --- | --- |
| censoring | LTMLE, SDR, IPSI, end of study and survival, J 1 and 2, T 4, R 2 | 1.33 (SDR end of study, 20k) to 1.86 |
| `repeats = 2`, three bootstrap replicates | the `extra` rows | 1.72 to 1.97 |
| T 12 | iterated mean, SDR, IPSI, R 2, F 3 | 1.35 to 1.43 |
| T 12 × R 4 × F 10 (joint corner) | IPSI survival | 1.41, 1.42 |
| R 8 | LTMLE, SDR end of study and LTMLE survival at T 4 | 1.41 to 1.79 |
| R 8 | hazard backward T 4; T 8 (joint corner) | 2.12, 2.23; 1.75, 2.27 |
| R 8 | hazard paths T 4 | **1.22** |
| T 12 × J 2 × F 10 (joint corner) | hazard paths R 4 | **1.24** |
| J 3 | iterated mean, SDR, IPSI at T 4, R 2; iterated mean T 8, R 4, F 10 | 1.38 to 1.91; 1.56, 1.59 |
| six levels | LTMLE, SDR at T 4, R 2 | 1.51 to 2.41 |
| learned regimen | T 2 | 3.26, 3.31 |

Two cells fall below the 1.32 rule: hazard paths at R 8, and hazard paths at T 12 with two
causes and ten folds. Both are outside the stated ranges. The LTMLE and SDR survival corners at
T 12 with R 8 cannot be measured on this fixture, because no unit follows `odd` or `first`
through node 11 or 12 at 5k and 20k. Rev 10 leaves them out of the range instead of changing the
fixture after seeing the data. Many T 12 and six-level cells are least-squares refits. On a
shape where both learners complete, the GLM and least-squares peaks agreed to 0.1 MiB (review
2), so the refits do not bias the constants.

### Calibrated ranges

The rows are fitted ranges; the footnotes give checked extensions, each at the base values of the
other axes. Joint corners outside a row are an extrapolation.

| family | n | T | R | J | F | width p | B | U | censoring |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ltmle | 5k-100k | ≤ 8 (a) | ≤ 4 (b) | ≤ 2 (c) | ≤ 10 | ≤ 143 | 0 | 0 | checked T 4, R 2 |
| sdr | 5k-100k | ≤ 8 (a) | ≤ 4 (b) | ≤ 2 (c) | ≤ 10 | ≤ 143 | 0 | 0 | checked T 4, R 2 |
| ipsi | 5k-100k | ≤ 8 (d) | ≤ 4 | ≤ 2 (c) | ≤ 10 | ≤ 143 | 0 | 0 | checked T 4, R 2 |
| ltmle_continuous, sdr_continuous | 5k-100k | ≤ 8 | ≤ 4 | 1 | ≤ 10 | ≤ 17 | ≤ 93 | 0 | no |
| hazard_one_node | 5k-100k | ≤ 8 | ≤ 2 | ≤ 2 | ≤ 10 | ≤ 129 | 0 | 0 | no |
| hazard_backward | 5k-100k | ≤ 8 | ≤ 4 (e) | ≤ 2 | ≤ 10 | ≤ 135 | 0 | 0 | no |
| hazard_paths | 5k-100k | ≤ 12 (f) | ≤ 4 | ≤ 2 | ≤ 10 | ≤ 132 | 0 | ≤ 18 | no |
| hazard_separable | 5k-100k (g) | ≤ 8 | 2-4 | 2 | ≤ 3 | ≤ 33 | 0 | 0 | no |

(a) T 12 checked at R 2, F 3, J 1. (b) R 8 checked at T 4 (SDR at end of study only). (c) J 3
checked at T 4, R 2, and for LTMLE at T 8, R 4, F 10. (d) T 12 checked at R 2, F 3 and at R 4,
F 10. (e) R 8 checked at T 4 and T 8. (f) T 12 at J 2 with F 10 falls below the rule, so T 12
is J 1 only. (g) Two 100k cells. The worker term is measured at j ≤ 4 on a 4-core machine. At
larger j it is an extrapolation, linear in j by construction, which is conservative only while
workers do not share pages. Above F 10 the flat `m` and `w` are an extrapolation.

Outside the ranges the guard still checks with the same formula, and the refusal and the preview
say the prediction is an extrapolation there (finding 11). Below 5k the fixed term `c0` is a
larger share. The 2k witnesses read 1.35 to 2.12 margined.

### MARGIN and k

The largest cold RSS over traced peak in any run is 1.32. It is MTP T 4, R 2 at 20k, whose draw
over traced is 1.42, so margined over RSS is 1.46. On the binding cells (draw over traced 1.00 to
1.01) RSS over traced is 1.03 to 1.17 at 20k, and margined over RSS is 1.16 to 1.32. Every RSS
row in `packet10.out` has margined over RSS of at least 1.16.

`MARGIN = 1.35` covers the largest ratio with drift. It does not cover a default learner
library's own memory or BLAS buffers beyond what these runs saw.

`k = 3.5` at one worker: the largest margined ratio is 3.30 among fitted cells (`sdr_continuous`,
5k) and 3.31 among checked cells (learned regimen). At `n_jobs > 1` the prediction can exceed
the concurrent footprint by more. On the concurrent rows, `workerterm.py` gives 1.47 to 3.77
before family slack.

### Workers (`workerterm.py`, `workers-conc-100k.jsonl`)

The concurrent footprint is the parent's RSS rise plus each child's RSS above idle, at one
instant. A child that starts during the fit counts whole, including its import baseline. The
prediction over that footprint at 100k, j 2 and 4:

| fit | F 3 | F 5 | F 10 |
| --- | --- | --- | --- |
| SDR T 8, R 2 | 1.47, 1.58 | 1.67, 2.12 | 1.84, 1.68 |
| IPSI T 8, R 2 | 1.57, 1.78 | 1.52, 1.82 | 1.51, 1.92 |
| SDR MTP T 4, R 2 | | | 2.04, 3.77 |
| LTMLE end of study T 8, R 2 | | | 2.43, 2.93 |

The lowest is 1.47, so the worker term covers the concurrent footprint with room inside the
margin. The F 3 rows of rev 9 (LTMLE, MTP and the hazard families) used the sum of per-worker
peaks. That sum is at least the concurrent footprint, so those rows are conservative for this
check. Bootstrap replicates at j 2 and 4 held 0.61 to 0.62 of a draw each, under the `draw +
panel` that the formula counts. The worker term has no traced fast-suite witness because it spans
processes. These runs are its evidence.

### Default learner library (packet record)

Eight cells at 5k (T 2, R 2; hazard one node T 4) with the default learners. Predicted bytes
over the traced peak (`fit.out`, gap rows):

| family | ratio |
| --- | ---: |
| MTP | 0.94 |
| SDR MTP | 0.94 |
| IPSI | 1.00 |
| SDR | 1.16 |
| LTMLE survival | 1.28 |
| hazard one node | 1.33 |
| hazard backward | 1.37 |
| hazard paths | 1.38 |

These shapes take 6 to 62 minutes each under `tracemalloc`. The acceptance packet adds one
isolated default-library nuisance fit, a single default treatment learner on `n × p`, traced at
20k and 100k. That fit gives the technical reference the size of the gap at realistic n.

### Witnesses (fast suite, `tests/unit/test_longitudinal_memory_guard.py`)

As rev 9, plus:

- Width: `history_width(t, include_current=…) == history_design(t, include_current=…).shape[1]`
  for every t on six panels: binary, categorical (three levels), continuous with an atom, mixed,
  `markov_order=1`, and a held node.
- Cost: `fit_counts` traced bytes below 64 KiB at n 20,000, and equal within 4 KiB at n 2,000
  and 20,000, so the cost does not grow with n.
- Separable wiring: a separable fit's counts carry `hazard_separable`. A one-node fit without
  separable arms carries `hazard_one_node`.
- Mixed-node counts: `fit_counts` on a mixed panel returns `ltmle_continuous` and does not raise.

Mutation controls drop one term set from the installed constants. The bound
`peak ≤ predicted ≤ 3.5 · peak` must then fail. Ratios are from `witness10.jsonl` on the rev 10
constants, n 2,000, F 1:

| control | fixture | dropped | margined | after |
| --- | --- | --- | ---: | ---: |
| iterated mean | LTMLE survival T 4, R 4, H 4 | `R S J`, `R H J` | 1.97 | 0.63 |
| end of study | LTMLE T 8, R 4 (least squares) | `R T`, `R S J`, `F R T` | 1.37 | 0.71 |
| width | LTMLE T 4, R 4, P 64 (least squares) | `p`, `R p`, `T p` | 1.47 | 0.38 |
| SDR | SDR survival T 4, R 4, H 4 | `R S J` | 1.61 | 0.32 |
| IPSI | IPSI survival T 4, R 4, H 4 | `R S J` | 1.37 | 0.30 |
| MTP | LTMLE T 2, R 2, B 40 | `B²`, `T B` | 1.38 | 0.09 |
| SDR MTP | SDR T 2, R 2, B 40 | `B²`, `T B` | 1.39 | 0.15 |
| path fit | hazard T 8, R 4, no later covariate | `R T`, `R T J` | 1.35 | 0.15 |
| policy path fit | hazard T 4, R 2 + coins at 4 nodes (U 18) | `T U`, `T U J` and the `path_peak` floor | 1.52 | 0.45 |
| one node | hazard T 8, R 2, two causes | `T J`, `T` | 1.35 | 0.37 |
| backward | hazard T 4, R 4 | `R T J`, `T J`, `R S J`, `F R T` | 1.65 | 0.51 |
| separable | hazard T 8, two static and two separable arms | `R S J`, `R T` | 1.72 | 0.53 |

The policy control witnesses the family terms plus the floor together. `T U` alone binds only
above the fixture's U. The rev 9 controls on `R H J` alone (0.96) and backward `R T J, T J`
alone (0.93) are dropped as too weak. The rev 8 controls on the repeats factor, the bootstrap
term, the replicate skip, the stored budget in the refit template and the facade's spelled call
stand.

### Refusal and preview wording

    LTMLE's fit (20,000 units, 8 nodes, 4 regimens, 8 horizons, 3 folds, 2 repeats, n_jobs 4)
    is predicted to need about 3.1 GiB (3,312,345,678 bytes) at its peak, counting the whole call
    including the prepared panel; the budget is 2.0 GiB. The prediction counts the arrays the
    estimator holds, calibrated with GLM, logistic and linear learners. At one worker it can
    exceed the true peak by up to 3.5 times, and by more with n_jobs > 1. [This fit lies outside
    the calibrated range of the memory model (T 12 > 8), so the prediction is an extrapolation.]
    Pass max_memory_bytes= a value above 3,312,345,678, or n_jobs=1, …

The message omits "repeats" when it is 1 and omits `n_jobs` when it is 1. It offers `n_jobs=1`
only when the worker term is non-zero (j > 1 and F > 1, or a bootstrap at j > 1). It names
`density_bins=` when B is counted. The bracketed clause appears when any count lies outside the
family's range table, which the guard holds. The preview note carries the same learner sentence,
the same range clause and "X depends on the resolved worker count".

### Implementation checklist (finding 10)

- `MARGIN = 1.35`, `FACTOR = 3.5`, `WORKER_SHARE` as the table above (F, w, m), interpolation in
  `predicted_bytes`. `CONSTANTS` from `constants.json`. The technical reference table is
  generated from it.
- `history_width` and the `fit_counts` change (done in `58f239d`), the separable family rule
  (done), the mixed-node fix (done).
- The range table in `_memory_guard` and the out-of-range clause.
- The `n_jobs=1` remedy only when the worker term is non-zero.
- `max_memory_bytes` on `SDR` and `IPSI`. Docstrings state both guards' `None`, the learner
  sentence and the ranges by reference.
- The witnesses and controls above. `cells.py` registered cells, the bitwise harness on admitted
  fits, the 1 ms cost check, and docs: the "Memory" section, the refusal row, the user-guide
  sentence, the roadmap, and the concurrent-refits sentence.

### Reviews

A third design review (Opus medium) of this revision, then the implementation review and the
acceptance packet and review, as rev 8.

## Rev 11: J2d after the third design review (2026-11-19)

The rev 10 design review (`design-review-j2d-rev10.md`) returned REVISE: 2 major, 4 should and
4 minor findings. Its probes are in `evidence/2026-11-19-j2d/rev9/review10/`. This revision
supersedes rev 10 where the two differ. The rev 11 runs were declared in `c5a016c3` before they
ran:

- hazard paths R 4 × J 2 at T 4, 8, 12, F 1 and 3, fitted (`rev11.jsonl`);
- the cold worker footprint, one fresh process per case, n and `n_jobs` (`coldworkers.py`,
  `coldworkers.jsonl`).

The worker term's form (parent multiple `m`, share `w`, piecewise linear in F) was chosen in
rev 10 after seeing the F 10 rows. Rev 11 adds a per-worker and a helper constant after seeing the
review's cold probes. Both choices were made after seeing data, as rev 9's separable family was.
The constants were refitted over every earlier grid plus `rev11.jsonl` (`fit.out`,
`constants.json`; the rev 10 outputs are kept as `constants-rev10.json`, `fit-rev10.out` and
`packet10-rev10.out`). The refit moved only `hazard_paths`. Candidate code is on
`claude/x106-part-j2d` at `e09499d`.

### What changed, by finding

| finding | rev 11 |
| --- | --- |
| 1 paths R 4 × J 2 | Twelve fitted cells were added (one refused at 5k, T 12, F 3: no follower of `first` to node 12). Every fitted `hazard_paths` cell now reads 1.35 or more. The T 12 × J 2 × F 10 corner moved from 1.24 to 1.37, so footnote (f) is gone. R 8 (1.22) stays outside the range. |
| 2 cold workers | The footprint is taken in a fresh process per case, n and `n_jobs`, with the executor cold. The parent counts at least its traced peak. The term gains a per-worker constant and a helper constant (below). Over all 46 parallel rows the prediction over the cold footprint is 1.35 to 2.13 (`coldterm.out`). |
| 3 Markov width | `fit_counts` takes `max(history_width(t, include_current=True) for t in 1..T)`, which is still independent of n. `alloc.py` at 100k: 1.1 KiB, 0.20 to 0.36 ms (`alloc.out`). The width witness gains a Markov panel whose early block is the widest. |
| 4 in-range predicate | `FitCounts` gains `censored`, `markov` and `levels`. The predicate is defined below on named fields, and a witness covers one out-of-range fit of each kind. |
| 5 worker witness | Unit witnesses of `predicted_bytes` on fixed counts, plus two mutation controls (below). |
| 6 one n, flat above F 10 | `m` and `w` are now the larger of the 20k cold and the 100k warm figures. For SDR and IPSI they are measured at F 3, 5, 10 and 20 and extend above F 20 along the last segment, never below the largest measured value. The other families were measured at F 3 and 10 and take their largest value, flat in F. Above F 10 the draw itself is outside the fitted range, so the clause fires. |
| 7 refusal mechanism | The guard builds its own message and raises `LongitudinalMemoryError` directly. It reads only `available_memory()` and `check_max_memory_bytes` from `utils/memory.py`. `check_memory_budget` and the B2, C1 and D3 message tests are unchanged. The example is corrected. |
| 8 numbers | Corrected below. `hwcheck.out` and `alloc.out` are committed. |
| 9 separable space | "For a binary treatment, R 2 to 4 is the whole space." `R > 4`, or `levels > 2` with separable arms, is outside the range. |
| 10 wording | Both sentences are reworded (below and above). |

### The worker term

    workers   = (m(F) − 1) · draw + min(j, F) · (w(F) · draw + WORKER) + HELPER   (j > 1, F > 1)
    bootstrap = draw (j = 1);  min(j, B) · (draw + panel + WORKER) + HELPER        (j > 1)

`WORKER = 240 MiB` covers the idle RSS of a started loky worker. After the light fits (LTMLE end of
study and the hazard families) it read 213 to 238 MiB. After heavier fits a worker can keep more,
which `w` absorbs. `HELPER = 64 MiB` covers loky's two helper processes, measured at 14 and 39 MiB.
Both are constants of the library stack, not of the data. Where workers are already warm, their
memory is outside `available_memory()`, so the constants over-count. That is the conservative
direction.

`worker-share.json` (`coldterm.py`) gives, per family, (F, w, m):

| family | (F, w, m) |
| --- | --- |
| sdr | (3, 1.15, 2.10), (5, 0.85, 1.71), (10, 1.52, 2.22), (20, 1.81, 2.67) |
| ipsi | (3, 1.31, 1.92), (5, 0.85, 1.47), (10, 1.39, 1.96), (20, 0.94, 2.46) |
| ltmle | 0.39, 1.54 (flat) |
| ltmle_continuous | 0.80, 1.00 (flat) |
| sdr_continuous | 0.68, 1.61 (flat; F 10 only) |
| hazard_one_node | 0.06, 1.07 (flat) |
| hazard_backward | 0.12, 1.20 (flat) |
| hazard_paths | 0.09, 1.20 (flat) |
| hazard_separable | 0.02, 1.09 (flat; F 10 only) |

The prediction over the cold footprint at j 2 and 4 (`coldterm.out`) is 1.35 to 1.69 at 20k and
1.51 to 2.13 at 100k for SDR and IPSI at F 3 to 20. For the other families at F 10 it is 1.40 to
1.64, and for two parallel bootstraps it is 1.54 to 1.58. The lowest is 1.35, at the rows that set
`w` and `m`, because those values were fitted there. The footprint already counts RSS, so 1.35 is
the margin over RSS. Between measured folds the term is interpolated. The F 5 rows, which sit
between F 3 and F 10, are fitted and not a test.

The worker evidence is j ≤ 4 on a 4-core machine. At larger j the term is linear in j by
construction. What could grow faster with j is memory the parent holds per worker, such as
pre-dispatched arguments and results arriving at once. That growth was not measured above j 4. A
sum of per-worker RSS would count shared pages more than once, which errs on the safe side.

### The in-range predicate

The guard holds, per family, bounds on named `FitCounts` fields. A fit is in range when every
field is within its family's fitted bounds, or when it matches one of the checked extensions
below, with every other field within the base given. Otherwise the refusal and the preview add
the clause.

| family | n | T | plans | causes | folds | width | bins | paths |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ltmle, sdr | 5k-100k | ≤ 8 | ≤ 4 | ≤ 2 | ≤ 10 | ≤ 143 | 0 | – |
| ipsi | 5k-100k | ≤ 8 | ≤ 4 | ≤ 2 | ≤ 10 | ≤ 143 | 0 | – |
| ltmle_continuous, sdr_continuous | 5k-100k | ≤ 8 | ≤ 4 | 1 | ≤ 10 | ≤ 17 | ≤ 93 | – |
| hazard_one_node | 5k-100k | ≤ 8 | ≤ 2 | ≤ 2 | ≤ 10 | ≤ 129 | 0 | – |
| hazard_backward | 5k-100k | ≤ 8 | ≤ 4 | ≤ 2 | ≤ 10 | ≤ 135 | 0 | – |
| hazard_paths | 5k-100k | ≤ 12 | ≤ 4 | ≤ 2 | ≤ 10 | ≤ 132 | 0 | ≤ 18 |
| hazard_separable | 5k-100k | ≤ 8 | 2-4 | 2 | ≤ 3 | ≤ 33 | 0 | – |

All families require `markov = False`. Every family except ltmle and sdr requires `levels = 2`.
Only ltmle, sdr and ipsi may be censored.

The checked extensions are explicit points. Each is in range only with the base on the other
fields.

| family | extension | base |
| --- | --- | --- |
| ltmle, sdr | T ≤ 12 | plans ≤ 2, folds ≤ 3, causes 1 |
| ltmle, sdr | plans ≤ 8 | T ≤ 4 (sdr: end of study only) |
| ltmle, sdr, ipsi | causes 3 | T ≤ 4, plans ≤ 2; ltmle also T ≤ 8, plans ≤ 4, folds ≤ 10 |
| ltmle, sdr | levels ≤ 6 | T ≤ 4, plans ≤ 2 |
| ltmle, sdr, ipsi | censored | T ≤ 4, plans ≤ 2 |
| ipsi | T ≤ 12 | plans ≤ 4 |
| hazard_backward | plans ≤ 8 | T ≤ 8 |

Censoring and six-level nodes are therefore in range only at the shapes checked. A censored LTMLE
fit at T 8 gets the clause. The guard still checks it with the same formula, and the checked
ratios (1.33 to 1.86) suggest the formula holds there. Rev 11 says this no more strongly than the
evidence allows.

### Witnesses added (fast suite)

- **Worker arithmetic.** `predicted_bytes` on fixed `FitCounts`:
  - SDR at F 3, 5, 7 (between points), 10, 20 and 30 (extension);
  - ltmle at F 3 and 10 (flat);
  - j 1 and F 1, where the term is zero;
  - j > F;
  - a bootstrap against workers, both orders;
  - the `n_jobs=1` remedy present exactly when the term is non-zero.

  Each value is checked against the formula written out in the test.
- **Mutation controls on the worker term.** Setting `m := 1`, or freezing `w` at its F 3 value,
  must fail the SDR F 10 witness. Dropping `WORKER` must fail the j 4 witness.
- **In-range predicate.** The clause appears for one fit of each kind: T 12 at R 4 (ltmle), J 2 ×
  R 8 (hazard paths), censoring at T 8, a Markov order, levels 3 on IPSI, and n 2,000. It is
  absent for an in-range fit.
- **Width under a Markov order.** A panel with 20 baseline covariates at node 1 and order 1: the
  counted width equals the widest node's design width (26), not the last node's (6).

### Numbers corrected (finding 8)

- `repeats = 2` and the bootstrap rows read 1.64 to 1.97.
- The end-of-study control reads 0.70 after the mutation (0.705), and SDR 0.31 (0.315).
- The `sdr_width` (0.81) and `sep2_RSJ` (0.72) controls were declared and are dropped as too weak,
  like the rev 9 `R H J` and backward controls.
- The separable checked cells read 1.46 (20k) and 1.74 (5k).
- The width equality held on 2,964 `history_design` calls over 254 tests (`hwcheck.out`).
- "No cell was dropped" is wrong: the separable R 2 records that refused under the first design
  were dropped when R 2 became one static and one separable arm (`runs.sh`). No other cell was
  dropped.

### Refusal wording

    LTMLE's fit (20,000 units, 12 nodes, 4 regimens, 12 horizons, 3 folds, n_jobs 4) is predicted
    to need about 3.1 GiB (3,312,345,678 bytes) at its peak, counting the whole call including
    the prepared panel and the parallel workers; the budget is 2.0 GiB. The prediction counts the
    arrays the estimator holds, calibrated with GLM, logistic and linear learners, and other
    learners' own memory is not counted. At one worker it can exceed the true peak by up to 3.5
    times, and by more with n_jobs > 1. This fit lies outside the calibrated range of the memory
    model (12 nodes with 4 regimens), so the prediction is an extrapolation. Pass
    max_memory_bytes= a value above 3,312,345,678, or n_jobs=1.

The rest of the rev 10 wording rules stand.

### Implementation checklist (replaces rev 10's)

- `_memory_guard`:
  - `MARGIN = 1.35` and `FACTOR = 3.5`;
  - `WORKER_SHARE` from `worker-share.json`, with `WORKER_BYTES` and `HELPER_BYTES`;
  - the interpolation and extension rule;
  - the range table with its extensions and `in_range(counts)`;
  - a guard-local message and raise.
- `FitCounts.censored`, `markov` and `levels`, and the widest-width change (done in `f4d3a8b` and
  `e09499d`).
- Every rev 10 checklist item not replaced here.
- The witnesses and controls of rev 10, minus the two dropped controls, plus those above.

### Reviews

A fourth design review (Opus medium) of this revision, scoped to rev 11's changes and to whether
rev 10's findings are resolved. Then the implementation, its review, and the acceptance packet and
review.

## Rev 11b: changes from the fourth design review (2026-11-19)

The rev 11 design review (`design-review-j2d-rev11.md`) returned READY WITH CHANGES: 1 major, 2
should and 3 minor findings. Its condition was that findings 1 to 3 enter the plan before any
code, with the confirming cold rows declared and run. They were declared in `runs.sh` ("Rev 11b")
before they ran, and their records are in `coldworkers-b.jsonl`. Findings 4 to 6 are made during
implementation.

### Finding 1: loky starts j workers

The first parallel submit starts all j workers, however many tasks there are. The worker term
therefore counts `j · WORKER`, not `min(j, F) · WORKER`, and the parallel bootstrap does the same:

    workers   = (m(F) − 1) · draw + min(j, F) · w(F) · draw + j · WORKER + HELPER   (j > 1, F > 1)
    bootstrap = draw (j = 1);  min(j, B) · (draw + panel) + j · WORKER + HELPER     (j > 1)

`coldterm.py` re-derives `w` from the rev 11 rows with `j · WORKER` subtracted. For SDR and IPSI
at F 3, `w` falls from 1.15 and 1.31 to 0.68 and 0.81. That was the over-subtraction the review
diagnosed. Every other value is unchanged (`worker-share.json`):

| family | (F, w, m) |
| --- | --- |
| sdr | (3, 0.68, 2.10), (5, 0.85, 1.71), (10, 1.52, 2.22), (20, 1.81, 2.67) |
| ipsi | (3, 0.81, 1.92), (5, 0.85, 1.47), (10, 1.39, 1.96), (20, 0.94, 2.46) |
| others | as rev 11 (flat) |

The confirming rows, checked and not fitted, give the prediction over the adjusted cold
footprint (`coldterm.out`):

| row | j 2 | j 4 |
| --- | ---: | ---: |
| F 2 (j > F): LTMLE end of study, hazard paths, hazard one node, 5k | 1.49 to 1.50 | 1.50 |
| two-replicate bootstrap (j > B), 5k | 1.53 | 1.51 |
| hazard paths F 3, 20k | 1.46 | 1.48 |
| LTMLE survival F 3, 20k | 1.51 | 1.52 |

### Finding 2: n 5k and j

Cold rows at 5k: SDR and IPSI at F 3 and 10, and SDR at F 7 (interpolated between F 5 and F 10).
They read 1.29 to 1.46. The lowest is SDR F 10 at j 4 (1.29), then SDR F 7 at j 2 and IPSI F 10
at j 2 (1.30). All are above 1 against an RSS footprint, so none is an under-count. But they sit
below `MARGIN`, so "the lowest is 1.35" holds only for the rows that fitted `w` and `m`. Across
all 68 parallel cold rows the lowest is 1.29. The predicate gains `jobs ≤ 4`: above four workers,
the refusal and the preview add the extrapolation clause.

### Finding 3: the predicate as a function of `FitCounts`

The predicate is generated from the cells (`extbox.py`, `extbox.out`). For each family it has:

- **Fitted bounds:** the minimum and maximum of every field over the fitted cells. The fields are
  n, T, plans, causes, folds, width, bins, paths, the number of horizons, repeats, bootstrap,
  levels, censored and msm. Fitted cells all have repeats 1, bootstrap 0, levels 2 and no
  censoring. `msm` is 0 or 1 for ltmle and 0 elsewhere.
- **Checked extensions:** one box per group of checked cells, grouped by the fields that leave the
  fitted bounds. Each field's box is from the fitted minimum to the largest value over that
  group's checked cells. So a field that an extension leaves out is bounded by what was checked.
  For example, IPSI T 12 with J 2 is outside, because the IPSI T 12 cells have causes 1. Every
  box tops out at n 20,000, because no checked cell was run at 100k.
- **Jobs:** `jobs ≤ 4`. `markov` is always outside.

A fit is in range when it lies in its family's fitted bounds or in one of its extension boxes.
The guard holds `extbox.out`'s tables as a literal generated by a script and checked by a test.

The extension groups are:

- ltmle, sdr, ipsi: T 12 at end of study and with horizons; repeats 2; bootstrap 3 (at j 1);
  causes 3; censored.
- ltmle, sdr: levels 6; plans 8 (sdr at end of study only, horizons 1).
- ipsi: T 12 with plans 4 and folds 10.
- hazard_backward: plans 8 at T ≤ 8.
- hazard paths at plans 8 (1.22) is the only excluded group.

The LTMLE `causes 3` box spans its two checked corners (T 4, R 2, F 3, and T 8, R 4, F 10). So
shapes such as T 8, R 4, F 3, J 3 are in range through the T 8, R 4, F 10 cell, not through a
cell of their own. The `levels` sentence of rev 11 is replaced: levels 2 everywhere, except the
ltmle and sdr `levels 6` boxes.

Joint pairs fitted. The `im` grid fits T, R, F (1, 3) and H jointly for the six iterated-mean,
SDR and IPSI estimators. `wide` fits width with T and R at F 3. `f10` fits F 10 at R 2 and T 4
and 8. `extra` fits J 2 with T and R ≤ 2 at F 3. `rev11` fits hazard paths at J 2 × R 4. The
continuous families fit T, R, B and F jointly. The hazard families fit T, R, F, H and J (one node)
jointly. Any other pair is covered only through the box rule.

### Findings 4 to 6 (implementation)

- **Finding 4.** Add predicate witnesses for an in-range extension point (LTMLE T 12 at plans 2,
  folds 3) and the edge of its base (plans 3, out). Add a `HELPER` mutation control. The j > F
  witness asserts `j · WORKER`.
- **Finding 5.** The rev 11 numbers are corrected:
  - Under rev 11b's term, SDR and IPSI read 1.64 to 1.87 at 100k (rev 11's term gave 1.64 to
    2.13) and 1.35 to 1.69 at 20k. The other families at F 10 read 1.45 to 1.77.
  - Eleven paths cells were fitted, not twelve.
  - `coldterm.py` divides by the one-worker traced peak of the same case, not by the guard's
    model draw. The model draw is at least the peak, so the guard's own ratio is higher.
  - `packet10.py` now reads `rev11.jsonl`.

  Rev 11b's refit of the term moved the F 3 rows. The full table is `coldterm.out`.
- **Finding 6.** The technical reference sizes the warm-worker over-count. A repeated parallel
  call is over-counted by about `j · (WORKER + HELPER / j)`, about j × 300 MiB, because warm
  workers are already outside `available_memory()`. Under mode G this errs toward a needless
  refusal near the budget. `max_memory_bytes=` is the override.

## Rev 11c: density bins above the fitted range (2026-11-19)

The registered-cell probe (`evidence/2026-11-20-j2d-accept/cells.jsonl`) found two studies above the
local per-worker share of 1.5 GiB: `longitudinal_mtp` and `longitudinal_sdr`. Their continuous fits
use 320 density bins at n 2,000, width 4, T 2, plans 4. The guard predicts 2.2 GiB for them, and a
traced check (`bins.out`) measured 1.6 GiB on the candidate, so the ratio is 1.37 to 1.38. These
cells lie outside the calibrated range on three fields: bins (fitted 5 to 93), n (fitted from
5,000) and width (fitted from 5). Eric chose to hold J2d for a bins calibration. The constants do
not change. The calibration checks the prediction at high bin counts and widens the in-range
predicate where the checks hold. It does not lower the 2.2 GiB prediction.

### Cells (checked, not fitted)

- **`bins` grid** (`grid.py` family `bins`, n 2,000 and 5,000): `mtp` and `sdr_mtp` at T 2 and 4,
  R 1 and 4, F 1 and 5, and B 40, 80, 160 and 320. At T 2, R 4 the grid adds P 1 (one baseline
  column), so width 4 is checked. That is 80 cells per n. A cell whose prediction is above 10 GiB
  at n 5,000 is skipped, because the container has 15 GiB.
- **Cold workers** (`coldworkers.py`, `J2D_COLD=c`): `mtp` and `sdr_mtp` at n 2,000, T 2, R 4,
  F 5 and B 160 and 320, at j 1, 2 and 4. Each row must read at least 1 against the adjusted cold
  footprint under rev 11b's flat (w, m) for the two continuous families. These rows are checks:
  they do not move w or m.
- **RSS** (`rss.py`, `J2D_RSS=rev11c`): `mtp` and `sdr_mtp` at T 2, R 4, F 1, B 320 and n 2,000,
  at threads 1. As in rev 10, the RSS rise over the traced peak must stay at most 1.32.

### The predicate

An extension box gains lower bounds. Each box is the hull of its group's checked cells, from the
smaller of the fitted minimum and the checked minimum up to the checked maximum, on every field.
Rev 11b took each box's lower bound from the fitted minimum, so no box could reach below a fitted
range. In the generated module, `EXTENSIONS` holds `(fields, low, top)`.

A checked cell below 1.32 times its traced peak is excluded, as in rev 11b. New in rev 11c: a box
stands only if no excluded cell of its family lies inside it. Before this revision, `extbox.py`
built each box from the remaining cells only. Rev 11c re-runs `extbox.py`. Every rev 11b box must
come out unchanged except for its lower bounds, and the packet records the difference.

The decision rule for the new cells is the rev 11b rule. A cell enters a box only if its
prediction is at least 1.32 times its traced peak. The k bound (at most 3.5 times at one worker) is
reported for every checked cell. A cell above 3.5 times is listed, and it keeps its group out of
range.

### Implementation

- `generate.py` reads `extbox.out` with the lower bounds. `outside_range` tests `low <= value <=
  top` per box.
- Witnesses:
  - The registered shape (`mtp`, n 2,000, T 2, plans 4, width 4, B 320) is in range.
  - One field past the box edge (B 321, or n 1,999) is out.
  - A mutation that drops the lower bounds (rev 11b semantics) fails the in-range witness.
- The technical reference's range table gains the bins box.

### After the runs

The registered-cell probe re-runs `longitudinal_mtp` and `longitudinal_sdr` with the hook. The
packet lists every study's largest prediction against both shares, as before. The two studies stay
above the local share (2.2 GiB against 1.5 GiB), so the packet puts the local `--jobs` question
back to Eric with the evidence.

### Amendment after the first rows (declared before the refit)

A checked cell inside the fitted range read below 1.32. `sdr_mtp` at n 5,000, T 4, R 1, F 5 and
B 40 reads 1.20 (`extbox.py` on the first 151 rows), and at B 80 it reads 1.32. Both fields are
inside the fitted bounds (F 1 to 10, B 5 to 93), but the fitted grid never paired F 5 with B 40.
The prediction is still above the traced peak, but by less than the 1.32 that covers the RSS
over the traced peak (rev 10). So the fitted range of `sdr_continuous` is not honoured at F 5, and
widening boxes on top of it would be wrong.

The amendment replaces "The predicate" and the implementation list above:

- **Refit the two continuous families.** `fit.py` counts the `bins` cells as fitted (n 2,000 and
  5,000) beside the `mtp` and `big` cells. It refits `ltmle_continuous` and `sdr_continuous` only,
  because the linear program is per family and no other family's cells change. MARGIN stays 1.35,
  so every fitted cell reads at least 1.35, the 1.20 cell included.
- **Fitted bounds come from the refit cells.** `extbox.py` is unchanged from rev 11b. The
  continuous families' fitted bounds become n 2,000 to 100,000, width 4 to 17, B 5 to 320, and F 1
  to 10. That puts the registered shape inside the fitted range, so no box needs lower bounds and
  the rev 11b predicate code stands.
- **Checks, all reported:**
  - the largest ratio over the refit cells against k 3.5;
  - every other continuous cell (rev 10 corners and the default-library cell) against the new
    constants;
  - the cold-worker rows at B 160 and 320 against rev 11b's flat (w, m), at least 1;
  - the RSS rise over the traced peak at B 320, at most 1.32.

  If a check fails, the refit stops and the packet reports it.
- **Implementation.** `generate.py` regenerates `CONSTANTS` and `FITTED` from the new
  `constants.json` and `extbox.out`. Exact-value witnesses on the two continuous families take the
  new constants. Add a witness that the registered shape (`mtp`, n 2,000, T 2, plans 4, width 4,
  B 320) is in range, and one at B 321 that is out. A mutation that restores the rev 11b constants
  must fail a value test on the F 5, B 40 cell.

### Second amendment: the objective of the continuous refit

The first refit failed the k check, as the amendment declared it could. It used the rev 9
objective, which minimises the sum of predictions. `sdr_continuous` read 3.99 on `g5`'s smallest
cell (n 5,000, T 2, R 1, F 1, B 5, a 3.8 MiB peak), and the bound is 3.5. The 1.6 to 4 GiB bins
cells dominate that sum, so the program buys their fit with a 5.9 MB `c0` that small fits pay for.
`fit11c.out` (sum objective) records this.

For the two refit families only, the objective becomes the sum of prediction over peak. The
constraint stays the same (prediction at least the peak on every fitted cell), and so does MARGIN.
Each cell then weighs by its ratio rather than its bytes. A probe of both objectives on the same
cells gave these ratios:

| family | objective | min | median | max | max at B ≥ 160 |
| --- | --- | ---: | ---: | ---: | ---: |
| `ltmle_continuous` | sum | 1.35 | 1.66 | 2.73 | 1.69 |
| `ltmle_continuous` | relative | 1.35 | 1.56 | 2.18 | 1.73 |
| `sdr_continuous` | sum | 1.35 | 1.58 | 3.99 | 1.64 |
| `sdr_continuous` | relative | 1.35 | 1.49 | 1.93 | 1.69 |

The other seven families keep their rev 11b constants unchanged, byte for byte. `fit.py` takes
`J2D_RELATIVE=ltmle_continuous,sdr_continuous`, and only those two families' entries of
`constants.json` are replaced. The checks of the first amendment apply to the new constants
unchanged.

### Third amendment: the design review of rev 11c

The rev 11c design review (`design-review-j2d-rev11c.md`) returned READY WITH CHANGES, with 1
major, 4 should and 4 minor findings. This amendment was declared before its runs.

- **Finding 1 (major): low bins at n 2,000.** The refit's n 2,000 cells all had B ≥ 40. The
  acceptance cell `mtp` at n 2,000, T 2, R 4, B 20 reads 1.26 under the refit constants, inside
  the new fitted box. The `bins_low` grid fits n 2,000 at B 5 and 20, for `mtp` and `sdr_mtp`,
  at T 2, 4 and 8, R 1 and 4, and F 1, 3 and 10 (72 cells). The two continuous families are then
  refit with the relative objective, as in the second amendment.
- **Finding 6: held-out corners.** The `bins_check` cells are checked, not fitted:
  - `mtp` and `sdr_mtp` at n 2,000, T 8, R 1, F 1 and B 320;
  - both at n 2,000, T 2, R 4, F 10 and B 320;
  - both at n 5,000, T 2, R 4, F 3 and B 20.

  Each must read at least 1.32.
- **Finding 3: the floor as a mechanical check.** `extbox.py` exits non-zero when a checked cell
  reads below 1.32 inside its family's fitted bounds or inside a standing box. The check skips
  default-library cells and cells the plan already lists as excluded. The fast suite gains the
  same check over the generated bounds and the recorded rows: the continuous cells of
  `bins_check`, kept as literals.
- **Finding 2: the objective was chosen after the data.** The relative objective was chosen after
  the sum objective had failed k. The relative fit had also been probed before it was declared.
  This is recorded here and in the packet. The guarantee on fitted cells comes from the constraint
  and MARGIN, so it is unchanged. Held-out cells move: the B 20 cell reads 1.39 under the sum
  objective and 1.26 under the relative one. The other seven families keep the sum objective.
  `fit.py`'s docstring and the technical reference say which families use which objective.
- **Findings 4 and 5: the technical reference.** The page states once that the 1.35 margin covers
  the RSS rise on fitted cells, and that interior shapes left out of the fit read down to 1.19,
  never below 1 (the reviewer's leave-one-shape-out refit). It also gives the refit's numbers.
- **Finding 8: deviations from the declarations.**
  - The n 5,000 rows are in `bins-5k.jsonl`.
  - The failed sum fit is in `fit11c-sum.out`.
  - `merge11c.py` replaces the continuous entries of `constants.json` and is now a recorded
    command.
- **Finding 9.** The packet reports the default-library gap of 0.94. It names the 8 · n · B²
  density transient as the reason the two studies exceed the local share.

## Rev 11d: the density route (2026-11-19)

The J2d acceptance review (`acceptance-review-j2d.md`) returned REVISE, with 2 major, 2 should
and 4 minor findings. This revision was declared before its runs.

### Findings 1 and 2 (major)

**The guard counts a binned density that many fits never build.** `fit_counts` reads
`density_bins` for every continuous fit, but the density step has three routes.

| route | when | what the density step holds | traced peak, n 2,000, T 2, R 4, B 320 |
| --- | --- | --- | ---: |
| binned | the default | the pooled hazard design with its `K − 2` indicator columns, about 8 · n · B² bytes | 1,600 MiB |
| index-only | the treatment learner sets `bin_design = "index"` | the pooled design without the indicator block, linear in B | 43 MiB |
| classifier | `ratio="classifier"` | no binned density | 3.5 to 3.9 MiB |

The peaks come from `smoke11d.py`. The registered MTP studies use the index-only route (their
oracle hazards) or the classifier route (the `p4` fits of `mtp_policy_variance`). Rev 11c
calibrated only the binned route, so the guard over-counts those fits by up to about 45 times.
One study, `mtp_boundaries`, is refused on the 15 GiB cloud machine. Rev 11c's 1.6 GiB "study"
figure came from a calibration case, not from the studies' own fits.

**The registered-cell probe missed studies.** `cells.sh` searched only each `regenerate.py`, but
most studies build their fits in `tests/studies/`.

### Fix

- **Families.** `fit_counts` reads the route:
  - `ratio == "classifier"` on any continuous node gives `ltmle_continuous_classifier` or
    `sdr_continuous_classifier`, with bins counted as 0;
  - otherwise a treatment learner whose `bin_design` is `"index"` gives
    `ltmle_continuous_index` or `sdr_continuous_index`, with bins counted;
  - otherwise the rev 11c families.

  Each new family is fitted by the same linear program with the relative objective (rev 11c, second
  amendment), MARGIN 1.35, and its own fitted bounds. The other nine families do not change.
- **Grid `dens`** (`grid.py`, `cases.py` `density=`), fitted, for `mtp` and `sdr_mtp`:
  - index-only, n 2,000 and 5,000: T 2, 4 and 8; R 1 and 4; F 1, 3 and 10; B 20, 80 and 320 (108
    cells per n);
  - classifier, n 2,000 and 5,000: the same T, R and F (36 cells per n);
  - n 20,000: index-only at T 2 and 8, R 1 and 4, F 1 and 10, B 20 and 320 (32 cells), and
    classifier at the same T, R and F (16 cells);
  - n 100,000: T 4, R 2, F 3, index-only B 80 and classifier (4 cells).

  The index-only learner is `cases.IndexLogistic`, a logistic regression with
  `bin_design = "index"`.
- **Held out, `dens_check`** (checked, each at least 1.32): both routes, both estimators, at
  n 5,000, T 4, R 2, F 5 and B 160 (index-only) or the default bins (classifier).
- **Cold workers** (`J2D_COLD=d`): both routes, both estimators, n 20,000, T 4, R 2, F 10,
  B 80, at j 1, 2 and 4. `coldterm.py` derives the new families' flat (w, m) from these rows,
  as rev 11 did for the other families. The 5,000-unit rows (F 3) are checks, each at least 1.
- **RSS** (`J2D_RSS=rev11d`): the index-only route at n 20,000, T 2, R 4, F 1, B 320, at most
  1.32 against the traced peak.
- **Floor check.** `extbox.py`'s check covers the new families.

### Registered cells, complete

The probe runs every directory in `tests/canonical/` with the hook. The hook records each guarded
fit's prediction and then runs the real guard, so a refusal is observed and logged as one. After
two records of a fit shape, the hook skips that shape's later fits with a recordable `DataError`.
Each study runs at `--replicates 2`, or at its reference-prefix minimum, with
`--primary-only --skip-properties --allow-failures`, under a timeout of 20 minutes. The runs use
an isolated cache: `HOME` and `XDG_CACHE_HOME` point under `/tmp/claude-0/scratch/`, so no stale
checkpoint is reused. A study that records no guarded fit is listed with its exit code. The packet
lists every study's largest prediction against both shares. It also lists the traced peaks of the
studies' own fits that the acceptance reviewer measured (`trace.jsonl`, copied into the evidence).

### Findings 3 to 8

- **3.** The implementation review covers every commit after `ac50f857e`.
- **4.** The cost check runs at 1,000 calls per family. The plan's S8 is read as the cost probe's
  8 families, and the packet records that reading.
- **5 to 8.** The packet is corrected:
  - each figure says which constants it uses;
  - the cold-worker ratios come from j 2 and 4;
  - `bins.out` traces a calibration case on the candidate only;
  - every checked continuous cell is reported under both objectives.

## Rev 11e: the simultaneous band and mixed nodes (2026-11-20)

The implementation review of rev 11c and 11d (`review-j2d-rev11cd.md`) returned READY WITH
CHANGES: 1 major, 2 should and 6 minor findings. Two of them are older gaps that need a plan
decision. This revision was declared before its runs.

### Finding 1 (major): the band is not counted

Every calibration cell ran with `simultaneous=False`, but the default is `True`. With two or
more estimates the multiplier band runs inside the call. Its reused draw buffer holds
`block · n` doubles (`cleverly.inference.multiplier._block_size`):

- the byte budget is 32 MiB;
- the block holds 4 to 256 replicates, rounded down to a multiple of four;
- intermediates add at most 0.6 of the buffer: the multiplier bits, one uint32 or uint8 per
  element, and the draws.

So the peak rises by up to about 32 MiB, or by `4 · 8n` bytes at very large n. In-range fits read
0.49 to 0.82 with the band on, which is below 1 (the reviewer's `simul2.py`).

**Fix.** Add one term outside MARGIN, because it is an analytic bound rather than a fitted one:

    BAND = 2 · block(n) · 8n    when the estimator's simultaneous is True

`block(n)` is the package's own `_block_size(n, n_replicates)`. The factor 2 covers the buffer
plus the intermediates. The term applies whenever `simultaneous` is on, whatever the estimate
count, so a fit with one estimate is over-counted by it. The term is added once per call. Bands
run in the parent after the workers return, so it does not scale with the workers.

**Cells: `band.py`, checked.** Each cell runs with the band on and off:

- families: `ltmle_eos`, `ltmle_surv`, `sdr`, `ipsi`, `mtp` (binned B 20, index B 80 and
  classifier), `sdr_mtp` index B 80, `hz_point`, `hz_back`, `hz_path` and `hz_separable`;
- R 2 and 4 (at least two estimates), T 2 and 4, F 1;
- n 2,000, 5,000 and 20,000;
- plus `ltmle_eos` and the `mtp` classifier at n 100,000, T 4, R 2.

Every cell with the band on must read at least 1.32, under the rev 11d constants plus `BAND`.
The band-off cells are printed beside them, as a check against the existing constants.

### Finding 3 (should): mixed nodes are uncalibrated

On a mixed law, fits read 1.07 to 1.51, below the floor on the index route. No mixed cell was ever
calibrated. **Fix:** the in-range predicate adds the out-of-range reason "a mixed treatment
node". The prediction is unchanged. Calibrating mixed nodes is left for later.

### Finding 2 and the minor findings

- **2.** The packet states that the registered shapes behind rev 11d lie outside the new
  families' ranges:
  - `longitudinal_mtp`, width 4;
  - `mtp_boundaries`, B 590;
  - the `mtp_policy_variance` tail, n 104,400.

  Their predictions apply, with the out-of-range clause. Calibrating width 4 and more than 320 bins
  is left for later.
- **4.** The reference cites `dens.jsonl` and `bins.jsonl`, not `smoke11d.py`.
- **5.** The four `dens_check` rows join the fast-suite floor literals.
- **6.** `coldterm.out` labels the route and B.
- **7.** The binned-route refusal offers `ratio="classifier"` as a remedy.
- **8.** An explicit witness checks that a `None` or `SuperLearner` treatment learner counts as
  binned.
- **9.** The reference drops the plan wording, and states that `c_k` is in units of 8n bytes.

### Amendment after the band runs

The declared term failed the floor, as this revision allowed. With `BAND` outside MARGIN, the
band-on cells read down to 1.30: the `mtp` classifier at n 2,000 and 5,000
(`band_check-outside.out`). The measured band increment, band-on peak minus band-off peak, runs
from 0 to 1.85 buffers. It is largest on survival fits with many estimates, because the band
runs over every horizon.

The term moves inside MARGIN:

    predicted = MARGIN · (repeats · draw + max(workers, bootstrap) + BAND),  BAND = 2 · block(n) · 8n

The term applies whenever `simultaneous` is True.

**Results** (`band_check.out`, 280 cells, the rev 11d constants):

- band-on cells read 1.54 to 5.02;
- band-off cells read at least 1.35.

Three band-on cells read above 3.5. All three are `hazard_separable` at T 2 with traced peaks
under 20 MiB:

- n 2,000, R 2: 5.02;
- n 2,000, R 4: 4.08;
- n 5,000, R 2: 3.58.

The two at n 2,000 lie outside that family's fitted range. On fits that small, a fixed band
buffer of 2 to 8 MiB dominates.

**Wording.** The refusal's bound sentence changes to "At one worker it can exceed the true peak by
up to 3.5 times, more on fits under about 20 MiB with the simultaneous band on, and more with
n_jobs > 1." The technical reference states the band term and these readings.
