# X106 part K3 comparison plan

Rev 1, 2026-11-18. Owner (implementation): cloud thread "Cut DR-TMLE fold-slab copies". Design
review and implementation review: Opus medium subagents, each independent of the implementer's
context. Plan: `rows/X106/plan.md` rev 3, section 3.11 K3 ("reduce fold-slab copies, reuse
state-independent arrays, expose pair fits and correction rounds; foldwise independence kept").
Procedure: `external-review/scaling-assessment-2026-11-14/review-procedure.md`. Harness and rules:
those of part K6 (`rows/X106/K6/comparison-plan.md`, "Counts, harness, budgets"), reused unchanged
except where this plan says otherwise. Dependency X54 PR A (DR-TMLE one-class leave-two-out) is on
main.

Baseline: cleverly-tmle main `70ccd445` (contains K1c), re-pinned to the branch point when the PR
opens. Candidate: branch `claude/project-thread-8244yh`. Evidence: `rows/X106/K3/evidence/<date>/`.
Machine: the cloud class of part A (4 cores, 16 GiB), thread variables at 1, recorded in
`environment.json`.

## 1. Fixture and entry point

Public entry point: `DRTMLE(...).fit(frame, ...)` with `reduced_crossfit="foldwise"` (the default),
`guard` default, `update_order` default, through `TMLE.fit` → `DRTMLE._nuisances`
(`fit_inner_designs`, `fit_reduced`) → `targeting.solve_with_reduction`.

Fixture: the assessment's `point_drtmle` law and learners (`estimators/probe.py`): four normal
covariates, binary treatment and outcome, `GLM(family="binomial")` outcome, sklearn logistic
mechanism, reduced learners `LinearRegression` / `LogisticRegression(max_iter=1000)` /
`LinearRegression`, `random_state=20261114`, estimand `ate`. The assessment ran `n_folds=3`. The
estimator default is `n_folds=10`, and every slab array scales with the fold count, so this plan
runs **both** 10 folds (primary, the default) and 3 folds (the assessment's). Script:
`evidence/2026-11-18/k3_profile.py`.

## 2. Stage-0 profile (baseline `70ccd445`)

Unprofiled single runs (`stage0-timing.log`, `stage0-1m-k10.log`):

| n | folds | fit s | peak RSS MiB | rounds |
| ---: | ---: | ---: | ---: | ---: |
| 10k | 3 | 0.93 | 272 | 9 |
| 100k | 3 | 3.47 | 407 | 4 |
| 100k | 10 | 11.45 | 615 | 4 |
| 300k | 10 | 59.6 | 1,336 | 10 |
| 1m | 10 | 258.9 | 3,878 | 14 |

**Time is learner-bound.** cProfile, 100k, 10 folds (`profile-100k-k10.log`, 12.0 s): learner fits
(`fit_on_rows`) 7.44 s, of which the 45 leave-two-out pair fits (`fit_inner_designs`) 3.42 s and
300 reduced-regression fold fits 4.52 s; the remaining 4.6 s is spread thinly (sklearn validation
0.58 s, `np.unique` inside sklearn's logistic class check 0.7 s, `column_stack` 0.58 s across ten
callers, `score_scale` 0.39 s, fold-index `flatnonzero` in `Folds.__iter__` 0.22 s). At 300k
(`profile-300k-k10.log`, 60 s): learner fits 33.4 s, `fit_reduced` 31.3 s (mostly learners). The
fit count is the method's (K(K-1)/2 pair fits per primary learner, K fits per reduced family per
arm per refit) and part I already previews it; nothing bitwise removes a fit.

**Memory grows with folds.** Peak RSS at 100k: 407 MiB at 3 folds, 615 at 10, about 30 MiB per
fold (about 37 floats per row per fold). Traced heap per phase (`phases.py`, tracemalloc, depth-1
wrappers; `ph_base.log`, `ph300_base.log`):

| phase, 10 folds | 100k entry → peak MiB | 300k peak MiB |
| --- | --- | ---: |
| `fit_inner_designs` | 12 → 97 | 287 |
| initial `fit_reduced` | 50 → 170 | |
| alternation steady state (round entry) | 241 | |
| outcome solve (`solve_submodel`, with 11 submodels built) | 291 → 342 | 1,021 |
| refit `fit_reduced` | 241 → 327 | 976 |
| retained after the fit | 113 | |

memray at the heap high-water mark (100k, 10 folds; `memray_peak.py`), K-scaled items:
carried-slab vintages in the outcome solve (`shrink_probabilities` copies) 98 MiB, slab reduced
sets (initial on `nuisance.inner` plus current on the slabs) 92, slab submodels 50, slab
outcome/mechanism copies from `fit_inner_designs` 38, slab mechanisms rebuilt as `(n, 2)` by
`_retargeted_mechanism` each round 15. A further 1 GiB attributed to a pyarrow string index is an
allocator reservation that never reaches RSS (RSS peak 615 MiB) and is ignored.

Retained after the fit (`retain.py`): 113 MiB at 100k, 10 folds, of which `result.nuisance.inner`
about 70 (outcome, propensity and initial reduced sets of every slab). The retained slabs are what
a retarget (truncation curve, sensitivity analyses) restarts the alternation from, so they stay.

**RSS creeps after the heap is steady** (`phases_rss` run, 300k): peak RSS rises over rounds 1 to
10 (1,034 → 1,347 MiB) while the traced heap at round entry is flat. That is glibc arena
fragmentation of 2.4 MB arrays after the mmap threshold rises, not a leak, and it dilutes any
transient cut at the RSS level.

## 3. K3a: transient slab copies in the foldwise alternation (E, bitwise; memory-focused)

Four changes, all copies or orderings of the same arithmetic:

1. **Rolling carry.** `solve_fluctuation`, `_solve_fluctuation_ruled` and
   `_solve_fluctuation_bounded` (`fluctuation/iterative.py`) rebuild the whole `carried` tuple per
   Newton step, so two full vintages of every slab's outcome coexist. The candidate keeps a list and
   replaces item `i` in place, so one item's old arrays coexist with the new at a time. The same
   `apply_logistic(fit, own, step, alpha)` call per item, in the same order; the returned
   `carried` is a tuple as now. The length check that `zip(strict=True)` made is kept explicitly.
2. **Carry start without a redundant copy.** The first line of each solver,
   `carried = tuple(fit.shrunk(alpha) for fit in carry_fits)`, copies every slab even when every
   value already lies in `[1 - alpha, alpha]` (it does after the first solve, because each solve
   ends on `shrunk`). The candidate returns the same `InitialFit` when every array is float64 and
   inside the bounds, and calls `shrunk` otherwise. `np.clip` of an in-range value is that value,
   NaN fails the test and takes the old path, so values are bitwise. The aliasing argument: no
   code writes into an `InitialFit` array in place (`apply_logistic` and `map_arms` allocate); a
   witness fits with every slab array set read-only (below).
3. **Reduced roles for the families refitted only, and slab writes in place.** `fit_reduced` calls
   `_roles` for every family at the production arrays and at all K slabs on every refit, although a
   refit names one or two families; each `_roles` call also clips a full `(n, 2)` mechanism for the
   `gr2` target. The candidate builds only the selected families' `(design, target)` pairs
   (`_roles(..., families=)`), with the same expressions. `_slab_column` collects the K slab
   predictions in a dict and `np.stack`s them, and `fit_reduced` keeps a `(K, n)` array per arm
   per family until the end and then `column_stack`s per fold. The candidate preallocates the
   `(K, m + n)` slab and, per fold, the `(n, arms)` C-ordered output of each family, and writes each
   arm's column as soon as it is predicted. Same values, same dtype, same layout.
4. **Slab mechanisms materialized for refits only.** `_retargeted_mechanism` rebuilds every slab
   mechanism as an `(n, 2)` `Propensity` after each mechanism solve and keeps it on `current`
   through the next outcome solve, which reads only the production mechanism. The candidate builds
   them in `_reduction_inputs`, the one reader, from `slabs.mechanism` with the same
   `_propensity_from(each, arms, simplex=...)`, and only once a mechanism solve has moved the slabs
   (`_Companion.mechanism_moved`); before that the refit reads the fitted `inner.propensity`
   unchanged, as now (the fitted `(n, 2)` is not `[1 - g1, g1]` bitwise, so rebuilding it early
   would change the first refit).

Prototype (`prototype.diff`, on `70ccd445`): every digest equal (psi, variance, influence curve:
100k `ff86a60dae9ead9a`, 300k `8a6aac9870b44f68`, both arms). Traced heap peak:

| n, 10 folds | baseline MiB | candidate MiB | ratio |
| --- | ---: | ---: | ---: |
| 100k | 342 | 314 | 1.09 |
| 300k | 1,021 | 937 | 1.09 |

Peak RSS moved little in single runs (300k: 1,336 → 1,297; 100k: within run-to-run noise), because
of the fragmentation above. The refit `fit_reduced` is now the peak phase; the outcome solve fell
further (1,021 → 925 at 300k).

**What remains expensive, and why it is not changed here:** the two necessary vintages of slab
state (the fitted slabs retained for retargets, about 11 floats per row per fold, and the current
slabs, about 10), the slab submodels during an outcome solve (about 6 floats per row per fold),
and every learner fit.

### Practical threshold: the question for the design review

At about 1.09x on the traced peak and a few percent on RSS, K3a is near or below a practical
threshold. The owner's reading is that it is below: the other X106 parts that shipped moved their
primary measure by 1.8x to 10x, and a user sees RSS, which fragmentation mostly hides here. The
owner therefore proposes **withdrawing K3a as "assessed, below practical threshold"**, unless the
review judges a declared 1.08x traced-peak reduction at the default 10 folds worth a PR. If the
review keeps it, the acceptance cells are:

- Primary (memory): whole-fit traced heap peak (tracemalloc started before `fit`), 100k and 300k,
  10 folds. tracemalloc is deterministic for a fixed revision, so one run per arm, repeated once to
  confirm; acceptance: ratio at least 1.08 at both. Descriptive: 3 folds at 100k, and 1m at 10 folds
  (peak RSS, one pair).
- Peak RSS: reported per pair beside the traced peak, no limit (fragmentation).
- Wall time (plan 2.2 memory-focused rule): 100k, 10 folds, upper 95% bound of candidate over
  baseline at most 1.15, 5-pair pilot then n by the 2.2 rule. 10k, 3 folds nonregression: upper
  bound at most 1.10 (0.05 s floor).
- Semantics: digests of psi, variance, influence curve, `reduction.trace`, `rounds`,
  `exit_reason`, `closing` and the retained `nuisance.inner` arrays, bitwise, at every cell.

## 4. Other plan items

- **Reuse state-independent arrays.** Profiled: fold index arrays (`Folds.__iter__` recomputes
  `flatnonzero` on each pass, 0.22 s of 12 s, under 2%) and the targets `_roles` recomputes (folded
  into K3a change 3). Everything else `fit_reduced` reads moves with the alternation state.
  Fold-index caching: assessed, below practical threshold.
- **Expose pair fits and correction rounds.** Already delivered: part I's `planned_fits` prices the
  leave-two-out pair fits (`DRTMLE._plan_inner_designs`) and the reduction rounds
  (`"DR-TMLE reduction rounds"` search item) before fitting, and every fit reports
  `fluctuations[group].reduction.rounds`, `.exit_reason`, `.closing` and `.trace`. No change.
- **Foldwise independence.** Unchanged by construction: K3a moves no array between slabs and
  changes no training row.

## 5. Excluded, with reasons

- Dropping each slab's own-fold rows (never a training row of that fold): saves 1/K, changes the
  `InnerDesigns` representation, and relies on production and slab rows staying bitwise equal
  through every tilt. Not taken.
- Dropping the slab outcome `observed` column, which nothing in the reduced fits reads: an
  `InitialFit` representation change across the shared carry machinery. Not taken.
- Releasing the fitted slab reduced sets from the result: a retarget would refit them, which is
  not bitwise for an unseeded learner. Not taken.
- Building slab submodels lazily per Newton step: trades the 6 floats per row per fold for repeated
  builds inside the generic solver. Not taken.
- float32 slabs: changes results.

## 6. Witnesses (if K3a is kept)

- Equivalence (fast suite, `tests/unit/test_drtmle_crossfit.py` or a new
  `test_drtmle_slab_memory.py`): small foldwise fits (binary and continuous outcome, three arms,
  stratified, `update_order="benkeser"`, a guard with only `"Q"` and only `"g"`, a declared
  stopping rule, a step bound, a companion `evaluation=`) compared bitwise against the old code
  paths kept verbatim in the test module, including `reduction.trace`, the companion record and the
  retained slabs.
- Rolling carry: the carried tuple equals the old comprehension bitwise over random fits and steps;
  a mutation control that applies the step to the wrong item fails it.
- Carry start: an out-of-bounds or NaN array takes the copy path (identity check fails); an
  in-bounds float64 fit returns the same object; a full foldwise fit with every slab array
  `flags.writeable = False` completes (no in-place write).
- Roles: `_roles(..., families=)` equals the full call's entries; a mutation that drops the gr2
  truncation fails.
- Mechanisms on demand: a fit whose first refit precedes any mechanism solve (`update_order` and
  guard combinations) keeps the fitted `inner.propensity` (mutation control: building it early
  changes the digest on a fixture where `g0 != 1 - g1` bitwise).
- Memory guard: a tracemalloc peak of `fit_reduced`'s refit at a small n that the baseline's
  `(K, n)` retention would exceed by a wide factor.

## 7. Study impact, library, rollback

Bitwise, so no study moves (plan 2.4). NumPy only. Each change is local and reverts alone.

## Rev 1.1 (2026-11-18): outcome of design review 1, K3a withdrawn

[Design review 1](design-review.md) (blocker 1, major 1, minor 4, nit 3) rules **WITHDRAW** on K3a
as a whole and on each of changes 1 to 4, "assessed, below practical threshold", and READY on the
other plan items as records. The owner adopts it. K3 ships no cleverly-tmle PR. The prototype
(`evidence/2026-11-18/prototype.diff`) is kept as evidence only.

- Threshold (finding 2): the traced heap peak moved 1.09x at 100k and 300k with 10 folds; peak
  RSS at 300k moved 1,336 to 1,297 MiB (1.03x, one pair) and at 100k sat within run-to-run noise.
  Plan 2.2 makes peak RSS the primary memory measure, and arena fragmentation hides a transient
  cut from it. Shipped X106 parts moved their primary measure 1.8x to 10x; K6b was withdrawn at
  about 1.1x.
- Change 1 was wrong as prototyped (finding 1, blocker): `BestIterate.offer` stores the `carried`
  object it is handed, so an in-place list returned the last iterate's slab and companion arrays
  with the best iterate's `epsilon` under `iterate="best"` (n = 3,000, 5 folds, seed 11,
  `step_bound=0.05`: psi 0.09267084698336425 on main, 0.09265596219954397 on the prototype). A
  revival must snapshot `tuple(carried)` per offer and add `iterate="best"` to the witness grid.
- A larger bitwise cut the owner missed (finding 3): the round records `fluctuation`, `extra` and
  `mechanism` keep their `carried` tuples after the slabs take them, so the previous round's slab
  copy stays alive through the peak phase. Releasing them (`replace(x, carried=())` after each take
  in `solve_with_reduction`) gave 1.07x on the traced peak alone at 20k, 10 folds, 1.12x with
  changes 3 and 4, 1.17x with all four, all bitwise in the reviewer's checks. Still under 1.2x on
  the traced peak, so not taken; recorded here for any later memory pass on DR-TMLE.
- If revived, also: change 2's identity path must require C-contiguous arrays that own their data
  (finding 4); traced peak as the primary measure is a declared departure from plan 2.2, a
  threshold may not sit just under the prototype's figure, and the 10k incremental-RSS
  nonregression is required (finding 5); the `fit_reduced` memory guard needs a count or byte
  bound rather than a "wide factor" (finding 6).
- Pair fits and correction rounds (finding 8): delivered by part I's `planned_fits` (exact for pair
  fits when counted against the data) and by `reduction.rounds`, `.exit_reason`, `.closing` and
  `.trace` on every fit. `fit_inner_designs` discards per-pair diagnostics deliberately: the pair
  models exist only to build slab arrays.
- Out of scope, routed to the X106 thread: the GLM learner's alias checks (`_active_columns`,
  `_alias_relation` in `learners/glm.py`) took 1.13 s of the 12 s profile at 100k, 10 folds; an
  early return when no column is aliased would be bitwise and save about 0.5 s.
