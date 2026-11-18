# X106 part K3 design review

Stage: **plan review** (procedure "Review the plan before implementation"). Reviewed:
`rows/X106/K3/comparison-plan.md` rev 1. Binding context: `rows/X106/plan.md` rev 3 sections 2
(2.1 modes, 2.2 comparison plans and default numbers, 2.3 witnesses, 2.4 studies) and 3.11 (K3
row), `external-review/scaling-assessment-2026-11-14/review-procedure.md`, and part K6's plan and
review for format. Evidence: `rows/X106/K3/evidence/2026-11-18/` (profiles, phase logs,
`prototype.diff`). Code: cleverly-tmle main `70ccd445` at `/home/user/cleverly-tmle`
(`estimators/reduced.py` `fit_reduced`, `_roles`, `_slab_column`; `estimators/targeting.py`
`_Companion`, `solve_with_reduction`, `_retargeted_mechanism`, `_reduction_inputs`;
`fluctuation/iterative.py` `solve_fluctuation`, `_solve_fluctuation_ruled`,
`_solve_fluctuation_bounded`, `apply_logistic`; `fluctuation/_score.py` `BestIterate`;
`estimators/_nuisance.py` `fit_inner_designs`, `InnerDesigns`; `estimators/drtmle.py`), and the
prototype worktree `/tmp/claude-0/wtk3/proto` (read only). Reviewer: Opus design review,
2026-11-18.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdicts

| component | verdict | gating findings |
| --- | --- | --- |
| K3a as a whole (changes 1 to 4) | **WITHDRAW**, "assessed, below practical threshold" | 2 |
| K3a change 1, rolling carry | WITHDRAW (would be REVISE if revived) | 1, 2 |
| K3a change 2, carry start without a copy | WITHDRAW (would be REVISE if revived) | 2, 4 |
| K3a change 3, refitted families' roles and slab writes in place | WITHDRAW (bitwise as prototyped) | 2 |
| K3a change 4, slab mechanisms on demand | WITHDRAW (bitwise as prototyped) | 2 |
| Reuse state-independent arrays (fold-index caching withdrawn) | READY as an "assessed" record | none |
| Expose pair fits and correction rounds (no change) | READY | none (nit 8) |
| Foldwise independence (no change) | READY | none |
| Excluded list | READY once finding 3 is added | none |

Counts: **blocker 1, major 1, minor 4, nit 3**, plus one out-of-scope observation.

Outcome for the part: K3 ships no code PR. The withdrawal record (finding 2) carries the numbers,
the change-1 defect (finding 1) and the missed release (finding 3), so a later part neither repeats
the work nor revives change 1 as it stands.

## How the checks were made

Small checks only, on this container (4 cores), `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and
`MKL_NUM_THREADS` at 1, the main venv's Python with `PYTHONPATH=<tree>/src`, the imported
`cleverly.__file__` printed per run. Trees: main `70ccd445`, the prototype worktree, and three
scratch copies of them (described below). No number here counts toward a pilot. Scripts stayed in
the session scratchpad.

- **Digest fixture.** `DRTMLE` with the plan's learners, n = 3,000, 5 folds, a stronger-confounded
  law (`t ~ expit(1.5 W1 - 1.2 W2)`, `y ~ expit(-0.4 + 0.5 t + 0.9 W1 - 0.6 W2 + 0.5 W3^2)`),
  seeds 7 and 11. The digest covers psi, variance and the influence curve; `reduction.rounds`,
  `exit_reason` and a hash of `reduction.trace` are printed beside it.
- **Memory fixture.** The plan's `point_drtmle` law and learners at n = 20,000 and 10 folds,
  whole-fit tracemalloc peak (started before `fit`) plus the same digest with the trace, rounds and
  exit reason hashed in. At 20k the prototype's ratio (1.087) matches the plan's 1.09 at 100k and
  300k, so the ratios below should transfer.
- **Scratch trees.** `fix1`: the prototype with `tuple(carried)` in the two `best.offer` calls.
  `relm`: main plus seven rebindings in `solve_with_reduction` that drop each loop record's
  `carried` once it has been taken (finding 3). `r34`: `relm` plus the prototype's changes 3 and 4
  only, with no change to the shared solvers.
- **Readers.** Grepped every reader of `.carried`, `.inner` and `inner.propensity` under `src/`;
  read `_Companion` and the whole alternation, closing pass included; checked `fit_inner_designs`'
  slab construction and the result's retained arrays with the plan's `retain.py` at 20k.

| tree, 20k, 10 folds | traced peak MiB | ratio to main | digest equal to main |
| --- | ---: | ---: | --- |
| main | 70.3 | 1.00 | yes |
| prototype (changes 1 to 4) | 64.7 | 1.09 | yes (default config) |
| `relm` (release only) | 65.8 | 1.07 | yes (default, `benkeser`, `guard=("g",)`, best + bound) |
| `r34` (release + changes 3, 4) | 62.7 | 1.12 | yes (default, `benkeser`, best + bound) |
| prototype + release | 60.1 | 1.17 | yes (default config) |

## Findings

### 1. Blocker (change 1). The rolling carry corrupts the best-iterate snapshot

`_solve_fluctuation_ruled` (`iterative.py:860-876`) and `_solve_fluctuation_bounded`
(`:1206-1223`) offer `(epsilon, current, carried, ...)` to `BestIterate.offer`, which stores the
tuple object as given (`_score.py:221-227`) and restores it after the walk when an earlier iterate
won. On main `carried` is a fresh tuple per step, so the snapshot is frozen. The prototype makes
`carried` one list and assigns `carried[index] = ...` in place, so every snapshot shares that list.
Later steps then overwrite the "best" iterate's slab and companion arrays, and the walk returns the
best iterate's `epsilon` and production fit with the **last** iterate's carried arrays.
`solve_submodel` routes to these solvers whenever `spec.iterate == "best"`, a declared stopping
rule or a step bound is set (`targeting.py:619`), and `DRTMLE` accepts `iterate="best"` with the
foldwise slabs.

Demonstrated on the digest fixture, `iterate="best", step_bound=0.05`, seed 11:

| tree | psi | digest | trace hash |
| --- | --- | --- | --- |
| main | 0.09267084698336425 | `2021cfcdc832ef82` | `3c90928e34` |
| prototype | 0.09265596219954397 | `a14e7f517d5e18d8` | `ec55d01940` |
| `fix1` (snapshot a tuple) | 0.09267084698336425 | `2021cfcdc832ef82` | `3c90928e34` |

Seed 7 under the same settings, and `iterate="best"` alone, `step_bound=0.02` alone and
`iterate="best", update_order="benkeser"` at both seeds, matched main. The fault needs the best
iterate to be one that is not the last. That is why the prototype's default-config digests at 100k
and 300k could not see it. The plan's witness list has a stopping rule and a step bound but no
`iterate="best"`, and the rolling-carry mutation control (the step applied to the wrong item)
cannot detect a shared snapshot.

Required change: record the defect, the configuration and the three rows above in the withdrawal
note. If change 1 is ever revived, snapshot an immutable tuple at each offer (`tuple(carried)`;
`fix1` restores bitwise equality) and add a fast witness: a foldwise fit with
`iterate="best"` and a step bound on a fixture where `best_iterate` is below the iteration count,
compared bitwise with the verbatim old solver, with a mutation control that offers the live list
and must fail.

### 2. Major (K3a, the practical-threshold question). Withdraw K3a as below practical threshold

**Ruling: withdraw.** I agree with the owner. The reasons are, in order of weight:

- **The effect is small on the measure the plan chose, and smaller on the one a user sees.**
  Traced heap peak 1.09 at 100k and 300k, 10 folds. Peak RSS at 300k went from 1,336 to 1,297 MiB,
  a ratio of 1.03 from one pair, and at 100k it is inside run-to-run noise. Plan 2.2 makes peak RSS
  the primary measure of a memory-focused component. The plan explains why RSS hides the transient
  cut (glibc fragmentation of 2.4 MB arrays as rounds proceed). That explanation is also why a user
  would not see this change.
- **The parts that shipped moved their primary measure by 1.8x to 10x.** K6's review withdrew
  K6b's speed claim at a public ratio near 1.1 for the same reason. A 1.09x heap peak that does
  not reach RSS is in that range.
- **Even the best bitwise package stays under 1.2x traced.** With the release the owner missed
  (finding 3) the whole set reaches 1.17x traced at 20k, and the DR-TMLE-local subset (release
  plus changes 3 and 4, no shared-solver change) reaches 1.12x. The fragmentation argument applies
  to all of it.
- **Cost against benefit.** Changes 1 and 2 edit the three generic solvers that every carry caller
  uses (foldwise slabs, evaluation companion, closing pass). They add up to about 4% of the peak
  (62.7 to 60.1 MiB in the table above), and change 1 already broke one supported configuration
  (finding 1).

Required change: set K3a to "assessed, below practical threshold" in the plan, with the numbers
above, the pointer to finding 1, and finding 3's release as the cheapest piece if a later part
wants it. Keep the stage-0 profile and phase logs as the evidence, as the procedure asks for
earlier attempts.

The owner may instead keep a **no-claim tidy**, as K6's review allowed for K6b. That tidy would be
limited to the DR-TMLE-local pieces (finding 3's release and changes 3 and 4). It would be judged
only on the bitwise witnesses and the 10k public nonregression, with no memory acceptance cell, and
it would not touch `fluctuation/iterative.py`. I do not recommend it. Nothing in the profile is a
user-facing cost it removes.

### 3. Minor (missed win, record in the withdrawal). The loop records keep a stale slab vintage alive

Every `take_outcome(x.carried)` and `take_mechanism(mechanism.carried)` in
`solve_with_reduction` (`targeting.py:2057, 2106, 2129, 2148, 2170, 2198, 2222`) leaves the
`Fluctuation` or `MechanismFluctuation` still holding its `carried` tuple. Under the default order
the previous round's `fluctuation` (its vintage of every slab outcome, 3 floats per row per fold)
stays referenced through the next round's g refit, equation (10) solve and equation (8) solve,
which is the peak phase. The previous `extra` does the same through the next `extra` solve.
Nothing reads `.carried` except the line immediately after each solve (grep: those seven lines and
the closing pass's own solves at `:3236, 3295, 3341`). The result retains no `carried`
(checked at 20k, every order and guard). Rebinding `x = replace(x, carried=())` after each take is
bitwise: digests matched main under the default order, `benkeser`, `guard=("g",)` and
`iterate="best", step_bound=0.05`. It gives 1.07x traced on its own, about what the whole of K3a
gives, from seven lines in one function. The memray figure of 98 MiB of "carried-slab vintages" at
100k is four vintages of 24 MiB: the solve's input, its `shrunk` copy, the overlapping old and new
tuples, and this stale one, which the plan does not separate out.

Required change: add it to the withdrawal note with its 1.07 (alone), 1.12 (with changes 3 and 4)
and 1.17 (with all four) figures, so the record names the largest bitwise memory cut found.

### 4. Minor (change 2, if revived). The identity return keeps the input's layout and any buffer aliasing

`np.clip` always returns a fresh C-contiguous float64 array. The prototype's `_shrunk_once`
returns the input object when every value is in range and the dtype is float64, so it also keeps
the input's strides and any memory shared with a base buffer. Main's slabs are fresh contiguous
arrays (`fit_inner_designs`, `np.array(..., dtype=float)` then row writes), and every
`apply_logistic` output is fresh, so no current caller is affected. The guarantee rests on that,
though, and the plan's read-only witness cannot catch a write made through a base array to a view
that the carry now shares. The value argument (an in-range value clipped is itself, NaN takes the
copy path) is correct, and the bounds use the same `1 - alpha` and `alpha` doubles as
`shrink_probabilities`.

Required change, only if change 2 is revived: also require `values.flags.c_contiguous` and
`values.flags.owndata` (or `values.base is None`) for the identity path, or state why a view
cannot reach the carry. Add a witness that passes a strided view of a larger buffer and checks
that the copy path is taken.

### 5. Minor (measurement design, if any K3a component is revived). Declare the deviations and set the threshold before seeing the candidate

- Traced heap peak as the primary measure departs from plan 2.2, which names peak RSS. The reason
  given (fragmentation hides transient cuts) is sound for a deterministic CI-style measure, but it
  has to be declared as a deviation, and RSS has to stay a reported cell, as the plan already does.
- The acceptance threshold of 1.08 sits just under the prototype's observed 1.09. The procedure
  says not to choose a threshold after seeing candidate results. Choose it from what would be
  worth a PR, before any acceptance run. Under finding 2's reasoning that number is above 1.17.
- The plan's 10k nonregression names wall time only. Plan 2.2 also has incremental stage RSS (at
  most 1.05, 20 MiB floor).
- tracemalloc is close to deterministic for a fixed revision, and "one run per arm, repeated once"
  suits it. It must run in a separate process from any timed run, since tracing slows the fit.

Required change: none now (K3a is withdrawn). A revived component's plan fixes these points
before runs.

### 6. Minor (witnesses, if revived). Two witnesses cannot fail on the defects that matter

The equivalence fixture list has no `iterate="best"` (finding 1). The "memory guard" asks for a
`fit_reduced` refit peak that the baseline exceeds by a wide factor. The slab-output saving in a
refit is at most about a factor two on those buffers, and well under that on the refit's whole
peak (314 against 327 MiB at 100k in `ph_proto2.log` and `ph_base.log`), so no wide-factor bound
exists. A deterministic guard would have to be a count, for example the number of live slab
vintages, or the bytes of `_roles` targets built per refit.

Required change: none now. A revived plan adds `iterate="best"` with a step bound (and a
stopping rule) to the equivalence grid, and replaces the wide-factor guard with a count or a
byte bound that it can actually meet.

### 7. Nit (change 1). The length check the plan promises is absent from the prototype

The plan says the `zip(strict=True)` length check "is kept explicitly". The prototype loops over
`enumerate(carry_submodels)` and indexes `carried` with no check. `split_carry` makes the lengths
equal by construction, so nothing is wrong today. Record it in the withdrawal note as a gap
between the plan and the prototype.

### 8. Nit (expose pair fits and correction rounds). Delivered; say exactly how

Confirmed. `DRTMLE._plan_inner_designs` (`drtmle.py:1235`) counts one fit per unordered pair. In
non-nominal mode it applies the same one-valued-complement skip as `fit_inner_designs`, so the
preview is exact for pair fits, not only an upper bound. `"DR-TMLE reduction rounds"`
(`drtmle.py:1232`) prices the rounds up to `max_outer`, and each fit records
`reduction.rounds`, `exit_reason`, `closing` and `trace`. `fit_inner_designs` discards the
per-pair learner diagnostics (`regression, at_own, _ = ...`) and its `constant` list. Say in the
plan that this is deliberate, so "expose pair fits" is not read as "expose their diagnostics".

### 9. Nit (plan text). Make the numbers agree

The threshold paragraph says "a declared 1.08x" while the table and heading say 1.09, and "a few
percent on RSS" should be the figure (1.03 at 300k, one pair; noise at 100k).

## Out-of-scope observation (no K3 change)

The profile's largest bitwise-removable time is not in DR-TMLE. The `GLM` learner's
`_active_columns` and `_alias_relation` (`learners/glm.py:580-610`) took 1.13 s of the 12.0 s
100k, 10-fold profile over 55 fits. Measured at 90,000 by 6 with nothing aliased:
`_active_columns` 8.3 ms, `_alias_relation` 9.9 ms per call. When no column is aliased,
`_alias_relation` returns a `(p, 0)` array after a full weighted `lstsq`. An early return of the
same empty array is trivially bitwise and would save about 0.5 s (about 4%) here. It is still
small, it touches every `GLM` fit in the library, and it belongs to whichever part owns learner
costs, not to K3.

## Checks with no finding

- **The bottleneck diagnosis holds.** Time is learner-bound (7.44 of 12.0 s in `fit_on_rows`,
  with `fit_inner_designs` 3.42 s and 300 reduced fold fits 4.52 s), and the fit counts are the
  method's. Memory grows about 30 MiB per fold at 100k, about 39 floats per row per fold, and the
  per-phase table matches `ph_base.log` and `ph300_base.log`. The peak is the outcome solve on
  main, and the RSS creep is consistent with arena fragmentation (heap flat at round entry).
- **Change 3 is bitwise as prototyped.** `_roles(..., families=)` builds the same expressions and
  skips only pure work (`Propensity.bounded` is `truncate(...).values`, with no warning or
  record). The preallocated `(n, arms)` outputs are float64, C-ordered and written once per arm.
  `names` never contains `gr2` under `bivariate` (`available` excludes it), so no `np.empty` slab
  is left unwritten. `reduced_designs` still builds every family's design (including the
  bivariate `column_stack`), a small further saving the prototype leaves.
- **Change 4 is bitwise as prototyped.** `build_submodel` never reads `current.inner`. The only
  reader of slab propensities on `current` is `_reduction_inputs` → `fit_reduced` → `_roles`.
  Between a `take_mechanism` on the slabs and the next refit, `slabs.mechanism` changes only
  through another `take_mechanism`, and main always follows that with `_retargeted_mechanism`, so
  the on-demand build reads the same arrays. The closing pass moves only the evaluation
  companion's mechanism and refits nothing. Before any mechanism solve (`guard=("g",)`, the
  `benkeser` order's steps 3 and 5 in round 1) both trees read the fitted `inner.propensity`.
  Multi-arm `(n, K)` slabs take `_propensity_from(each, arms, simplex=...)` in both trees, and a
  known mechanism is the shared `KnownPropensity` in both. Missing-outcome targeting refuses
  foldwise slabs (`targeting.py:2592`).
- **Change 2 is bitwise on values** for every current caller (finding 4 concerns robustness, not
  today's values). No code writes into an `InitialFit` array in place.
- **Retained state.** `retain.py` at 20k shows the retained slabs on `nuisance.inner` and no
  `carried` anywhere on the result. The plan's reason for keeping the fitted slabs (a retarget
  restarts from them) is right.
- **Excluded list.** Each exclusion is justified: own-fold rows (a representation change for
  1/K), the slab `observed` column (carried and never read by a reduced fit, but an `InitialFit`
  change across the shared carry machinery), releasing fitted slab reduced sets (a retarget would
  refit them), lazy slab submodels (trades memory for repeated builds) and float32 (changes
  results).
- **Fold-index caching** is under 2% of the profile, so withdrawing it is right.
- **Foldwise independence.** No component moves an array between slabs or changes a training
  row.
- **Study impact, library and rollback** are complete for a bitwise E component: none, NumPy
  only, each change local.
