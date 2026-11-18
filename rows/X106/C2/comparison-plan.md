# X106 part C2 comparison plan: bounded-memory continuous-time survival TMLE

Rev 2.2, 2026-11-18 (implementation thread). Records what the implementation changed from rev
2.1 and the measured differences section 3 asks to be written in before acceptance: see
[section 11](#11-revisions-after-implementation-rev-22). The two loosened limits (R-2.2b,
R-2.2c) carry an Opus review in `implementation-review.md`.

Rev 2.1, 2026-11-15. Rev 2.1 adopts every finding of the re-review of rev 2 (`design-review.md`,
"Re-review of rev 2": C2a READY, C2b READY, C2c REVISE; R1 to R9), cited where each lands. The
re-review released C2a and C2b for implementation once R1 is written in; C2c's R2 is specified
here (2.10) and the implementation review checks it before C2c's PR.

Rev 2, 2026-11-15. Rev 2 adopts every finding of [design review 1](design-review.md) (C2a, C2b,
C2c REVISE: 2 blockers, 9 majors, 12 minors, 2 nits) and its answers to Q1 to Q4; finding ids
(DR1 to DR24) are cited where each change lands. Rev 1 (same day) is in git history.

Cloud thread "Design bounded-memory continuous survival". This file is the part's design note
and its comparison plan in one: section 2 is the algorithm design that
[X106 plan](../plan.md) rev 3 section 3.3 asks for (planned at Opus high, Eric's model rule for a
genuinely difficult design); sections 3 to 9 are the fields of the
[review procedure](../../../external-review/scaling-assessment-2026-11-14/review-procedure.md),
"Review the plan before implementation". The Opus medium design review is `design-review.md`
(this folder). Implementation, the acceptance runs and the PRs go to an Opus medium continuation
(section 9). Pilot evidence: [`evidence/2026-11-15/`](evidence/2026-11-15/README.md); the
review's checks are in `evidence/2026-11-15/review/`.

**Order with X6 PR A (DR20).** Plan 3.3 put C2 after X6 PR A. The coordinator's brief for this
part (2026-11-15) changed that: C2 does not wait; it lands on main, and whichever of C2 and PR A
merges second ports the other (section 7).

Components and modes (plan 2.1):

| id | component | mode | PR |
| --- | --- | --- | --- |
| C2a | subject-chunked walk: initial hazards regenerated from fitted models, per-unit state replayed from the walk's history or kept resident, every reduction over units on full `(n, .)` arrays | E, bitwise for risk targets with the shipped learners (section 3) | first |
| C2b | event-support grid: the walk runs on the grid times where some hazard jumps or some event is observed | E, bitwise for risk targets | first |
| C2c | chunk passes on threads, `n_jobs=` | E, results independent of `n_jobs` | second (DR11, Q3) |

## 1. Entry points, configurations, baseline, bottleneck

**Entry points.** As C1 ([C1 plan](../C1/comparison-plan.md) section 1): every fit, refit,
refuter and assessment replay goes through `ContinuousSurvivalTMLE._initial` and `_target`
(`survival/engine.py:671`, `:881`); `continuous_truncation_curve` (`survival/diagnostics.py:474-489`)
calls both with `consume=False`; `CausalStudy` with `TimeToEvent(grid="continuous")` reaches
`fit_data`.

**Configurations.** Binary baseline treatment; `J >= 1` causes; `H` target times and `R >= 0`
restricted horizons (`Q = H + R`, `P = 2JQ`; DR23 and R9 rename the target count from `K`); cross-fitted
or not; the default Cox library, `StratifiedNelsonAalen`, or a user hazard learner; `tilt` "all" or
"factual"; bands on or off; `variance` as on main at implementation time (X6 PR A, section 7).

**Baseline.** cleverly-tmle main at the branch point; currently `b2cc2573` (C1 #687 and #688
merged). Locators below are at `b2cc2573`.

**Bottleneck.** The engine holds `dlam (2,J,n,M)` and `dgam (2,n,M)` (`engine.py:770-771`),
products and indicators, and inside each walk trial a direction, a candidate and the trial's
curves, each `(2,J,n,M)` (`_targeting.py:230-251, 431-470`). C1 measured the whole-fit peak at
about `(100J + 72) n M` bytes; `M` grows like `0.6 n` on the assessment law, so the 100k fixture
needs about 1 TB and C1's guard refuses it before fitting (C1 acceptance: refusal in 0.3 s at 100k
and 1m).

**Pilot (`b2cc2573`, `evidence/2026-11-15/probe-out.jsonl`).** Assessment law, `J = 1`, horizons
1 and 2, 3/3 folds, cross-fitted unless marked:

| n | seed | M | distinct event times `M_E` | `M_E / M` | steps | halvings | walk s | evaluate ns/cell | direction | tilt |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | 1 | 606 | 418 | 0.69 | 3 | 4 | 0.44 | 30.5 | 11.2 | 6.2 |
| 2,000 | 1-5 | 1,167-1,219 | 765-821 | 0.66-0.68 | 1-3 | 2-6 | 1.4-3.5 | 45-50 | 18-19 | 12-13 |
| 4,000 | 1-3 | 2,342-2,401 | 1,560-1,632 | 0.67-0.68 | 1-2 | 4-5 | 9.8-14.0 | 56-57 | 23-25 | 13-14 |
| 4,000 in sample | 1 | 2,342 | 1,560 | 0.67 | 3 | 6 | 15.5 | 50 | 23 | 12 |
| 8,000 | 1 | 4,812 | 3,196 | 0.66 | 2 | 5 | 51.6 | 54 | 23 | 12 |

A cell is one (arm, unit, grid time); per-cell costs are per call on dense arrays streamed from
memory. Three facts shape the design: walks take 1 to 3 accepted steps and 2 to 6 rejected ones;
the walk recomputes the direction after every rejection although its inputs have not changed
(`_targeting.py:439`); about a third of the grid times are censoring-only times where no hazard of
the default library jumps.

## 2. Design

### 2.1 What the walk needs from each unit

The plan asked whether the initial hazards factor into subject terms times a baseline over time,
and whether targeting keeps that form.

- **The initial hazards factor, for the shipped learners.** `CoxHazard.cumulative_hazard` is
  `exp(lp(x))[:, None] * base[None, :]` (`cox.py:254-272`): rank one per (fold, arm, cause). The
  censoring hazard is the same with one cause. `StratifiedNelsonAalen` predicts one curve per cell
  of its discrete columns (`cox.py:361-391`). A user learner gives no structure.
- **Targeting does not keep it.** Each step multiplies every (unit, time) jump by
  `exp(eps * c(u, a, L_i))` through the multinomial tilt (`tilt_jumps`, `_targeting.py:254`), and
  the clever covariate `c` reads the unit's own survival and incidences at that step. After one
  step the jumps have no rank structure.
- **Targeting is subject-separable, which is enough.** Every quantity the walk reads for unit `i`
  is a deterministic function of that unit's rows (`T_i`, `D_i`, `A_i`, its initial hazards and
  censoring weights) and of global quantities: the vector `v_s` and step `eps_s` of each accepted
  step and its held pairs. The direction is `_direction(problem_i, curves(X_{s-1,i}), v_s)`, the
  candidate `tilt_jumps(X_{s-1,i}, eps_s * direction)`, and the curves are cumulative products and
  sums along time for that unit. Units interact only through `psi`, `score`, the covariance that
  fixes the metric, `sigma`, the walk's survival floor (a minimum), `ever.mean()` and the off-grid
  reductions (the review verified this list against `_targeting.py:405-493` and
  `engine.py:903-935, 1024-1052`, and row-locality with the real kernels for `J` up to 3,
  `review/walkcheck.py`).

So peak memory `O(n k + M k)` is reachable exactly, `k` a small multiple of `P` and the folds, at
the price of recomputation: a unit whose state is not kept is rebuilt by replaying the accepted
steps. That is the subject-blocked option of plan 3.3. There is no exact factored representation
of the targeted hazards, and the work stays `O(J n M)` per pass.

### 2.2 Hazard sources (C2a)

`_initial` keeps the fitted models and their per-unit factors instead of the dense arrays. The
dispatch is by exact type (DR9): factors only for a fitted model whose type is exactly
`CoxHazard` or `StratifiedNelsonAalen` (the library's `_clone`, `cox.py:421-425`, turns any
subclass back into these); every other model goes through `cumulative_hazard` per chunk.

- `CoxHazard` gains `hazard_factors(X, times) -> (scale (n,), base (m,))`, and
  `cumulative_hazard` becomes `scale[:, None] * base[None, :]` from it (same bits). The engine
  calls `hazard_factors` once per (fold, cause or censoring, arm) on that fold's rows, as it calls
  `cumulative_hazard` today, and stores `scale` per unit and `base` on the grid per fold. `exp(lp)`
  must come from the full-fold call: a gemv over a subset of rows is not bitwise equal to the
  full-fold one (`bitcheck.py`), while regenerating from the cached scale is (`bitcheck2.py`).
- `StratifiedNelsonAalen` gains `hazard_cells(X, times) -> (index (n,), curves (cells, m))`, and
  `cumulative_hazard` becomes `curves[index]`. Its table is `cells x M` per (fold, cause, arm) and
  can approach `(n, M)` when `by` names a column with many values (DR16). The table is kept only
  while `cells <= c` (the chunk's rows, 2.4); above that the source predicts per chunk, which is
  also bitwise, since its prediction is a per-row copy (`cox.py:380-390`). The rule depends on the
  data only.
- Any other learner: the source keeps the fitted model and calls `cumulative_hazard` on a chunk's
  rows of one fold. The learner must predict each row from that row alone and return the same
  values on every call. On the first chunk the engine predicts twice and refuses with
  `MethodConfigurationError` if the two differ ("a hazard learner whose predictions change between
  calls cannot be replayed"); the docs state the row-wise condition. Results match the baseline to
  tolerance, not bitwise (section 3).

A chunk's initial jumps are `_jumps(scale[rows, None] * base[None, :])` per arm and cause (the
operations of `engine.py:787`). Its censoring weight is rebuilt as `engine.py:827-830` and `:903`
do, from the censoring source, `p1[rows]` and the floor, on the full grid. Pass 0 treats a non-finite
jump as nonzero (DR10, R4: no new refusal; a NaN jump propagates as in the baseline, which then
completes with NaN estimates), runs `_initial`'s checks (the combined jump below one, `engine.py:812`;
the survival floor, `:820`) by collecting each check's flag over every chunk and raising in the
baseline's order (DR13), and fills the record arrays (`retention_at_targets`,
`retention_at_time`). Each walk's first pass fills `_target`'s shares (`bounded_share`,
`last_time_floor_share`, `:907-908`), which are integer counts and exact in any order. Storage:
`16 (J + 1) n` bytes of scales, `8 (J + 1) M` per fold of baselines, and each fold's model, which
the engine now keeps for every fold instead of the first only (a user learner's own size is not
counted, as C1's scope says).

### 2.3 Event-support grid (C2b)

The walk runs on `G`, the grid positions where some unit's initial jump of some cause in some arm
is nonzero or non-finite, or some event is observed, or a target time's point weight sits (`M_G` times;
`M_G = M_E` for the default library, about `0.67 M` on the pilot). `G` is computed in pass 0 as
the union over chunks of `(dlam != 0).any(...)` (DR10, R4: a user learner's negative jump counts, and
a non-finite one keeps its column), plus the event and target columns. It depends on the data, learners and
seed only. At a dropped column every jump is exactly zero for every unit, arm and cause (Cox jumps
are exactly zero off the training event times, `bitcheck.py`) and no event occurs, so for risks:

- the survival factor there is `1 - 0 = 1` and every cumulative sum adds `0.0`: the curves, score
  parts and clever covariates at the kept columns are bitwise those of the full grid, and the value
  at a dropped column equals the value at the last kept column before it;
- a tilt of a zero jump stays zero, except where `exp` overflows (DR12): the baseline's tilt of a
  zero jump with `|step * direction| > 709.78` is `inf * 0 = nan`, which makes the trial
  non-finite and halves the step (`_targeting.py:469`). C2b keeps that behaviour exactly: for each
  (arm, unit) of a chunk it bounds `|step * direction|` over the dropped columns by
  `2 * step * w_max * 2 max|W|` (on X6's formulation `0 <= H_j` and the cause sum is at most one,
  so `|shared| <= max|W|`; the factor 2 covers main's cancelling formulation, R3), and where the
  bound passes the overflow limit it computes that pair's direction on the full grid (row-local, the
  baseline's operations). A pair with an overflowing dropped-column increment gets NaN jumps, so its
  survival, `parts` and `plugins` rows are NaN exactly as in the baseline (`low` is False for it),
  and the trial goes through `ladder_decision` unchanged: the low and retry branches run before the
  non-finite trial length halves the step (`_targeting.py:451-469`);
- a risk's point weight sits on a kept column, and a GEMM with unit-vector rows equals a gather
  (`bitcheck2.py`);
- the censoring weight at a kept column needs `S_c(u^-)` multiplied over the full grid, so each
  chunk's weight is built on the full grid and then restricted to `G` (an `O(c M)` term per pass,
  2.9);
- the off-grid diagnostic maps each random time to the last kept column at or before its full-grid
  position (an all-zero row before the first kept column, which the full grid also scores zero and
  drops as uninformative).

The review checked the whole walk end to end: the dense walk on the reduced grid equals the full
grid bit for bit in steps, halvings, history, `psi`, influence curves, final jumps and the off-grid
score and `sigma`, with forced freezes too (`review/walkcheck.py`).

**Restricted means (DR4).** Their weights `Delta_m(tau)` are not unit vectors and sit on dropped
columns too. (a) Score parts and plug-ins: the kept columns are expanded back to the full grid by an
index gather before the same `@ rows` product. (b) The direction: the tail `W(u) =
sum_{m' >= m} omega_m'` is unit-independent and has `M` floats, so it is computed on the full grid
once per step and gathered at `G`. On X6's formulation (`conditional_risk`, `_after`) the gathered
tail is all the direction needs, and the review measured the direction at `G` bitwise equal to the
dense one. On main's pre-X6 formulation, `weighted_f`'s reverse cumulative sum over `F` needs `F` on
the full grid, so the chunk expands `F` by the same gather before it. Whichever formulation is on
main when C2 is implemented is the one specified; a witness pins the direction at `G` to the dense
direction (section 5). Restricted fits stay under section 3's tolerance only because of the
restricted `@ rows` GEMM (2.5).

`grid_size` and every record share still count the full grid.

### 2.4 Chunks, passes, residency and replay (C2a)

- **Canonical chunks (DR3).** Units are split into contiguous row ranges of
  `c = clamp(floor(CHUNK_CELLS / (J * M)), 1, n)` rows, `CHUNK_CELLS = 2**18`, so one `(J, c, M)`
  slice is about 2 MiB while `J M <= 2**18`; above that `c = 1` and a slice is `8 J M` bytes
  (4.8 MB per cause at 1m, R5). `c` depends on `(n, J, M)` only: never on the fitted learners, the
  budget or `n_jobs`. It is known before any nuisance fit, so the guard keeps C1's place (2.8), and
  the full-grid censoring rebuild of a chunk is `48 c M` bytes however rare the events (at most
  `48 CHUNK_CELLS / J` while `c > 1`). At 32k `c = 13` and at 100k `c = 4`, so the per-chunk
  Python overhead is measured in the 16k and 32k per-pass timings before the 100k estimate is
  recomputed (R5).
- **Passes.** A pass visits every chunk once. Pass 0 builds the initial jumps, runs the checks,
  computes `G`, and evaluates the initial fit. Each later pass serves one step of the walk; the final
  pass evaluates the targeted fit and its diagnostics (2.6). Each pass logs one `INFO` record
  through the module logger (Q1): pass kind, step, elapsed seconds, replayed steps and the resident
  share. No warning.
- **Residency (DR6).** A resident chunk keeps its current jumps `X_{s-1}`, their survival and
  incidences, its direction `x_s` and its weight: `(48 J + 32) c M_G` bytes. It keeps no pending
  candidate. After the global decision it recomputes the accepted entry's tilt and curves (one tilt
  and one `curves` per accepted step), with the same operations, so the result is bitwise the trial
  it evaluated. A non-resident chunk keeps nothing and replays: it rebuilds `X_0` from its sources
  and applies `X_r = tilt_jumps(X_{r-1}, eps_r * mask_r * _direction(..., curves(X_{r-1}), v_r))`
  for each accepted step `r < s`, with the same operations in the same order, so the replayed jumps
  are bitwise the resident ones. The first `R` chunks in canonical order are resident; `R` is
  computed after pass 0 (it needs `M_G`) as the largest count whose resident bytes fit
  `RESIDENT_SHARE * budget - fixed - working` (2.8), `RESIDENT_SHARE = 0.75` under the default
  budget and 1.0 under an explicit `max_memory_bytes`. It never refuses.
- **Trial ladder.** With some chunk not resident, a pass evaluates `L = 4` trial step sizes
  `step, step/2, step/4, step/8`, cut at the halving cap and `MIN_STEP`, so one replay serves the
  usual run of rejections (pilot: 2 to 6 rejections over 1 to 3 steps). The walk then consumes the
  entries in order exactly as the dense loop would and discards the rest; if all are rejected the
  next pass continues the ladder. With every chunk resident, `L = 1`, and each trial costs what it
  costs today, without the repeated direction. `L` changes which trials are computed, never their
  values. `L` and `RESIDENT_SHARE` may be retuned from a recorded pilot before the first acceptance
  pair, never after (Q2).
- **Frozen pairs, chunk-locally.** The dense loop's freeze retry (`_targeting.py:451-466`) is per
  (arm, unit): a trial's pairs whose survival at the grid's end falls below the walk floor are held
  and the same step is retried with their direction zero; unheld pairs keep their trial bit for
  bit, and if a held pair still reads low the step halves. So each chunk, per ladder entry,
  evaluates the trial and, only if the chunk has low pairs, the retry with them held, and returns
  the low and still-low masks with its rows of `parts` and `plugins` for the trial and the retry.
- **The decision function (DR8).** The global decision is a pure function, `ladder_decision`, of
  the walk's counters (`steps`, `halvings`, `step`, the caps), the current length and, per entry,
  `low.any()`, `still_low.any()`, the trial length or retry length and its finiteness, and the low
  masks. It returns the consumed entries, the accepted one (if any), the halvings counted, the
  updated step and the pairs added to `ever`: the low pairs of every entry up to and including the
  last one consumed, never of an entry after it. The walk driver only feeds it. It reproduces
  `_targeting.py:432-481`, including `length == 0` (`:436`), a non-finite trial length (`:469`),
  the halving cap, `MIN_STEP` and `max_iter` inside a ladder, and the step doubled after an
  acceptance up to its first value.
- **History.** Per accepted step: `v_s (P,)`, `eps_s`, the held pairs as index arrays.
  `O(S P + held)`.
- **Cost of replay (DR19).** A non-resident chunk replays `s - 1` steps in step `s`'s pass and `S`
  in the final pass: `S (S + 1) / 2` replayed steps per walk of `S` steps, plus a further replay per
  used-up ladder. The pilot's walks take 1 to 3 steps. Nothing bounds `S` but `max_iter` (500), so a
  long unconverged walk on data too large to keep resident is quadratic in its steps; the docs say
  so.

### 2.5 Reductions over units: the bitwise contract

Each pass writes its chunks' rows into full arrays: `parts (n, P)` and `plugins (n, P)` for each
ladder entry and its retry, and at pass 0 the initial ones. After the pass the engine computes
`psi = plugins.mean(axis=0)`, `score = parts.mean(axis=0)`, `influence = parts + plugins - psi`,
`sigma = sqrt(mean(influence**2, axis=0))`, the metric `np.cov(initial.influence, ...)`, the trial
length and the stopping statistic with the same numpy calls on the same full arrays as `evaluate`,
`walk` and `standardized` today (`_targeting.py:179-181, 225-227, 346-363, 405-416, 468, 480`).
Within a chunk every operation is elementwise, a sum over causes, or a cumulative sum or product
along time, each per row, and a risk's `@ rows` is a gather. So for risks with the shipped learners
every public number equals the baseline's bit for bit, whatever the chunk size, residency, ladder or
`n_jobs`. Two places can differ in the last bits, under section 3's tolerance: a restricted mean's
`@ rows` with dense weights runs on `c` rows instead of a fold's or `n`, and OpenBLAS is not
row-count invariant there (`bitcheck.py`, `review/prim.py`); a user learner predicts on a chunk's
rows instead of a fold's. Keeping full arrays costs `16 n P (2L + 3)` bytes in the walk.

Why full arrays rather than sums carried across chunks (DR14, corrected): a row-sequential
accumulator carried across chunks does reproduce numpy's axis-0 sum and mean on this numpy for
`P >= 2` (`review/merge.py`), and only one-column groups differ in `colcheck.py` (rev 1 misread
it). But the walk's `sigma` needs `psi` first, and the carried form relies on numpy's reduction
order; at `16 n P (2L + 3)` bytes (about 70 MB at 100k with `P = 4`) the full arrays are cheap, so
the walk keeps them. The off-grid diagnostic, where the term is large, uses the carried form (2.6).

### 2.6 Final pass

The final pass replays to the accepted jumps (or reads the resident ones) and computes, per chunk:

- the targeted fit's `parts` and `plugins` if the last pass did not keep the accepted entry's rows
  (it does when the last step was accepted in the last pass);
- the off-grid diagnostic at the `OFF_GRID_TIMES` random points (`engine.py:1024-1052`), with one
  full `(n, 2J * 100)` array (Q4): each chunk writes `s = parts + plugins` into its rows and adds
  its rows to carried row-sequential accumulators of `parts` and `plugins`, giving `score` and
  `psi` with numpy's axis-0 order; then `influence = s - psi` and its square are formed in place
  and reduced with `mean(axis=0)` as today. Peak `1,600 J n` bytes (1.6 GB at 1m with one cause).
  Rows are added to the accumulators in canonical row order (with C2c, through the ordered commit
  of 2.10). A test hook returns the off-grid `score`, `psi` and `sigma` vectors, and a witness
  compares them bit for bit with the dense reference, because `off_grid_share`, a count against a
  threshold, would show a last-bit change only at a near-tie (R1). If a numpy version changes its
  reduction order that witness fails, and the fallback is two full arrays (`3,200 J n`);
- with X6 PR A on main (DR5, DR18), `predictable_covariance`: the centred plug-in covariance on the
  full plug-ins, and the martingale blocks over X6's own unit blocks sized from the full `M`
  (`_PV_BLOCK_CELLS // (J * J * Q * M)`), each regenerated on the full grid (jumps zero at dropped
  columns, survival and incidences, weight, and the reach factor `min(1, pi S_c / floor)` from the
  censoring source), because X6's `flat @ flat.T` sums over `units x M` and is not bitwise on the
  reduced grid or under another block size (`review/prim.py`). X6's dense reach array and its
  `floored` index arrays (`np.nonzero(product < floor)`, up to `32` bytes per binding cell) both go
  away: binding is recomputed per block. A block spans several chunks (about 50 units against
  `c = 4` at 100k), so chunks in canonical order fill the current block's full-grid input buffer
  (jumps, survival, incidences, `rho`: `(J + 3) F8 b M` bytes, R8) and the block's moment runs when
  it is full.

### 2.7 Truncation curve, refits, facade

`continuous_truncation_curve` keeps its structure: `_initial` builds the sources once, and each
floor runs its own walk from them (a floor changes every weight, so residency does not carry across
floors). The retained `(2, J, n, M)` jumps and `(2, n, M)` product of today (`diagnostics.py:446-450`)
disappear; `lowest`, the per-unit minimum of the product over arms and times (`:481`), is filled in
pass 0. `_reproduces` compares a replay with the fit as today. `refit`, refuters and assessment
replays need nothing new. The facade route and C1's refusal text stay.

### 2.8 Memory model and the guard

`survival/_memory.py` is rewritten for the chunked engine. Every term is in bytes; `F8 = 8`.

- `fixed` (full `n`):
  - data and design, `F8 n (p + 4) 3` as C1 (DR24); scales and indices `16 (J + 1) n`; `p1`; the
    record arrays `16 n H + 8 n`; `G`; the history; the walk's full arrays `16 n P (2L + 3)` and
    masks `2 n (L + 2)`; the models' baselines `8 (J + 1) M` per fold; `StratifiedNelsonAalen`
    tables `cells x M x 8` where kept (DR16);
  - **nuisance** (DR1): the hazard fits' `(n_train, d, d)` arrays in `_loglik_parts`
    (`cox.py:100-112`, with `_tail`'s reversed cumulative sum and concatenated copy, `cox.py:92`),
    `k_cox F8 n_train d^2`, where `d` is the design width of the widest `CoxHazard` in either library
    and `n_train` the largest training set, with `k_cox` measured term by term from those lines
    (review: 2,270 bytes per row at `d = 9`, `review/coxmem.py`), plus the default treatment
    model's selection, `k_g F8 n_train p` with `k_g` measured at 2,000 units the same way (R7; a
    user treatment learner is not counted, as for hazards);
    this phase coexists with the data and the `16 (J + 1) n` scales filled so far;
  - **band** (DR1): C1's band phase at full `n` (`BAND_BUFFER + 24 n_multiplier P + 3` influence
    arrays, `_memory.py:185`), beside the walk's held arrays;
  - **off-grid**: `1,600 J n` in the final phase (2.6);
  - the phases are maxed as in C1: the peak of `fixed` is the largest phase total, not the sum.
- `working`: one chunk's peak, which is C1's walk, curves, indicators, weights and off-grid phases
  evaluated at `n = c` and grid `M` (an upper bound for `M_G <= M`, known before fitting), plus the
  full-grid censoring rebuild `48 c M`, plus, with X6 on main, X6's `(J, P, b, M)` block temporaries
  (about 50 MB, DR5) and its block input buffer `(J + 3) F8 b M` (R8); times `n_jobs`, plus with
  C2c the chunks buffered by the ordered commit (2.10).
- `resident`: `R (48 J + 32) c M_G`, sized after pass 0.

The guard runs where C1's runs, before any nuisance fit (`engine.py:744-763`), and refuses only when
the largest phase of `fixed + working` exceeds the budget, with C1's message, error class and
override. `resident` is sized to the remainder and never refuses. The budget is C1's:
`max_memory_bytes`, else `available_memory()`, and no check where that is `None`, in which case
every chunk is resident (today's behaviour on such a platform). `max_memory_bytes` thus sets how
much the fit may keep resident, so how fast it runs, and never what it returns. No record field,
warning, status or support label reads the budget, `R`, `L` or `n_jobs`: a seeded fit stays a
function of its data and seed (docs/architecture-invariants.md, "A seeded fit is a function of its
data and seed"). The only budget-dependent outcome is C1's refusal.

C1's witnesses carry over with the new model: predicted at least the traced peak and at most
`k = 1.10` times it, per phase, in the all-resident, zero-resident and mixed regimes.

### 2.9 What stays expensive

Memory is bounded; work is not. Each pass costs about `kappa * J n M_G` cell operations plus the
full-grid weight rebuild, about `16 n M` cell operations (DR19); a walk costs pass 0, one pass per
step (more if a ladder is used up), the final pass, and in replay mode `S (S + 1) / 2` replayed
steps per non-resident chunk. From the pilot's per-cell costs (evaluate 54 ns, direction 23, tilt
12 per cell at 8k, dense), for the walk alone, without the weight rebuild or the nuisance fits:

| n | M (0.6 n) | cells `2 n M_G` (J = 1) | estimate, single thread, replay mode, S = 2, 5 halvings |
| ---: | ---: | ---: | ---: |
| 100k | 60k | 8.0e9 | about 2 h (about 3 h without C2b) |
| 300k | 180k | 7.2e10 | about 18 h, not measured end to end (section 6) |
| 1m | 600k | 8.0e11 | about 200 h |

So C2 makes 100k a single-machine fit and 1m memory-feasible but compute-bound. The 300k figure is
an extrapolation and does not go into the docs unless measured (DR20). The docs state the
`O(J n M)` work per pass, the `S (S + 1) / 2` replay term and `max_iter`'s effect (Q1); part I's
preview may report `n M_G` cells and the chunk count. No compute refusal (Q1): it would refuse a
well-posed fit by a machine-dependent forecast.

### 2.10 Threads (C2c, second PR)

`ContinuousSurvivalTMLE(n_jobs: int = 1)`. A pass hands chunks to a thread pool; each chunk writes
only its own rows of the full arrays and its own resident slot, and the global reductions run after
the pass. Two reductions run during the pass and need rows in canonical order: the off-grid
accumulators (2.6) and X6's martingale blocks (2.6, R8). So a finished chunk's accumulator rows and
block rows are committed in canonical order (R2): a chunk that finishes early waits in a buffer until
every earlier chunk has committed, and the pool's queue depth, at most `2 n_jobs` chunks, bounds the
buffer, which `working` counts. Results are then bitwise independent of `n_jobs`. Workers never change BLAS thread settings
(DR15): the restricted `@ rows` GEMM gives different bits at `OPENBLAS_NUM_THREADS` 1 and 4
(`review/thr.py`), while concurrent calls at one setting match, so leaving the setting alone keeps
every target invariant. Shipped learners are never called during passes (their factors are cached);
a user learner's `cumulative_hazard` is called under a lock. Each worker preallocates its chunk
buffers (`out=`), since the kernels scaled only 1.9 times on four threads in the review's
micro-pilot (`review/thrscale.py`). Working memory scales with `n_jobs`, which the guard counts.

The facade maps `Runtime.n_jobs` (today read and unused for this route, `survival/data.py:207`) to
it (DR22): a positive integer as given, `-1` as the CPUs the process may use (the cgroup quota where set, as
`available_memory()` reads the memory limit, else `os.sched_getaffinity`; R9), `None` as 1. A study driver's
process count multiplies it, so the study drivers keep `n_jobs=1`.

### 2.11 Code layout and merge friendliness

- `_targeting.py` keeps its kernels (`curves`, `evaluate`, `_direction`, `tilt_jumps`, X6's
  `conditional_risk`, `_after` and `predictable_covariance`) with their maths unchanged; `evaluate`
  gains a row-level variant that returns per-row `parts` and `plugins` for a chunk; `walk` becomes
  the pass-driven walk around `ladder_decision`. X6 PR A's kernel edits port unchanged; its
  `_direction(..., current)` line moves to the driver.
- New `survival/_chunked.py`: hazard sources, the chunk plan, residency, the pass runner,
  `ladder_decision`.
- `engine.py`: `_initial` returns sources, `_target` runs the driver, `_Initial` loses `product`,
  `jumps`, `at_risk` and `events`. `_memory.py` rewritten (2.8); `diagnostics.py` as 2.7; `cox.py`
  gains the two factor methods.
- The baseline's dense walk moves to `tests/unit/_continuous_dense_reference.py`, built from the
  shared kernels, as the oracle of the bitwise witnesses, and is anchored by committed output hashes
  of a few fixtures computed at `b2cc2573` (DR17), so a kernel edit in the PR cannot move oracle and
  engine together. X6 keeps it in step.

## 3. Mode and equivalence contract (DR7)

| scope | contract |
| --- | --- |
| every target without a restricted horizon, shipped learners (`CoxHazard`, `StratifiedNelsonAalen`) | bitwise equal to the baseline: estimates, standard errors, influence curves, bands, record (steps, halvings, convergence, every share, `initial_psi`, `off_grid_share`), refusals and warnings, at every chunk size |
| fits with a restricted horizon, or a user hazard learner | discrete outcomes exact (steps, halvings, convergence, frozen and bounded shares, statuses, refusals, warnings); floats within `1e-12` relative with a `1e-14 x scale` floor (plan 2.1); a decision within that distance of a threshold may flip (plan M1 (b)), counted by the replay of section 7 |
| across residency, ladder length, `n_jobs` and `max_memory_bytes`, at the canonical chunk size, for every fit | bitwise equal to each other |
| across chunk size | bitwise for the first row's fits; within the second row's tolerance for restricted means and user learners |
| the C1 guard | refuses only when the largest phase of `fixed + working` exceeds the budget; every request the baseline completes completes |

If the tolerance rows cannot hold on the replay fixtures because the metric amplifies rounding (the
covariance is floored and ridged, `_targeting.py:286-296`), the plan is revised with the measured
differences before any acceptance run.

## 4. Library and design alternatives

- **Memory-mapped spill of the dense state** (`np.memmap`): exact, but 96 GB per fit at 100k
  (`J = 1`) on disk, written and read every pass; cloud sessions have a fixed disk allowance and the
  I/O is of the order of the compute. Not adopted; reconsider only if the 100k run shows long walks
  dominated by replay.
- **Float32 or compressed state**: not exact. Rejected.
- **Dask or xarray chunked arrays**: they would chunk the arrays but not the walk's control flow,
  which needs a global decision after each trial; a new dependency for a loop NumPy expresses.
  Rejected.
- **Numba kernels**: a new compiled dependency (Eric's OK) that loses the bitwise contract. Not
  proposed; part K's procedure applies if a later profile asks for it.
- **A dense path for small fits beside a chunked path for large ones**: results would depend on the
  memory free at the moment of the fit. Rejected; one algorithm whose memory use adapts without
  changing its arithmetic.
- **Carried sums for the walk's reductions**: bitwise on this numpy (DR14) but order-dependent and
  saving only `16 n P (2L + 3)` bytes. Used only for the off-grid diagnostic (2.5, 2.6).
- **A coarser time grid**: an analysis change, out of scope (plan 3.3).

## 5. Witnesses and CI guards (fast tier)

Private module constants (`CHUNK_CELLS`, `RESIDENT_SHARE`, the ladder length) can be patched by
tests; the witnesses force small chunks so a 1k fit spans many. Every fit-level edge fixture
asserts its own precondition (for example `frozen_share > 0`, `halvings >= 1`, ladder used up), so a
fixture that stops reaching its branch fails (DR8).

| witness | fixture | pass condition |
| --- | --- | --- |
| bitwise vs dense reference | assessment law at 600 to 1,500 units: `J` in {1, 2, 3}; cross-fitted and not; `StratifiedNelsonAalen` library; `tilt="factual"`; at least 2 steps and a halving; a walk that freezes a pair (`frozen_share > 0`, forced by a patched walk floor where the law does not reach it); bands on; `variance="switched"` once X6 PR A is on main | estimates, SEs, influence curves, band and record equal bit for bit to `_continuous_dense_reference`, whose own outputs equal the committed `b2cc2573` hashes |
| tolerance vs dense reference | one restricted horizon; a user learner wrapping a `CoxHazard` by composition (`get_params`, so `sklearn.base.clone` copies it), with a call counter (DR9) | the user path ran (counter above zero); discrete fields equal; floats within section 3's tolerance |
| off-grid vectors (R1) | the bitwise fixtures, through a test hook | the off-grid `score`, `psi` and `sigma` vectors equal the dense reference's bit for bit; with C2c also at `n_jobs=2` (R2) |
| off-grid accumulator mutation control (R1) | the accumulator patched to add per-chunk sums (`acc += rows.sum(axis=0)`) | the off-grid vector comparison fails |
| restricted direction (DR4) | one restricted horizon, reduced grid | the direction at `G` equals the dense direction bit for bit |
| scheduling invariance (DR7) | the fixtures above at the canonical chunk size under residency all, none and half; `L` 1, 2 and 4; `max_memory_bytes` small and huge; with C2c, `n_jobs` 1 and 2, once with `OPENBLAS_NUM_THREADS=2` (DR15) | every run equal to every other bit for bit, including the restricted and user-learner fixtures |
| chunk-size invariance | chunks of 1, 3 and 7 rows | bitwise for the first contract row's fixtures; within tolerance for restricted and user-learner fixtures |
| ladder decision (DR8) | `ladder_decision` against a transcription of the dense loop (`_targeting.py:432-481`) over thousands of random scripted outcome sequences: low and still-low pairs in any entry, retries in non-first entries, non-finite lengths, `length == 0`, the halving cap, `MIN_STEP` and `max_iter` inside a ladder, step doubling | identical consumed entries, acceptances, counters, step and `ever` |
| ladder mutation control | `ladder_decision` patched so `ever` takes an unconsumed entry's low mask | the scripted test fails |
| event-support grid | default library; a learner with a smooth cumulative hazard; a learner with a negative jump on an event-free column (DR10) | `G` holds every event column and every column with a nonzero jump; smooth learner keeps every column and stays bitwise; the negative-jump column is kept |
| C2b mutation controls (DR17) | the grid builder patched to drop (i) an event column that the unit's own fold gives zero hazard (cross-fitted, a unique event time), (ii) a column with a positive jump and no event, (iii) a target column | each makes the bitwise witness fail |
| overflow at a dropped column (DR12, R3) | a patched direction scale that overflows `exp` at a dropped column only; once alone and once coinciding with low pairs elsewhere in the same trial; plus a scripted `ladder_decision` case with NaN rows and low pairs | record and estimates equal to the dense walk on the full grid (NaN rows, retry and `ever` as there, then the halving) |
| non-finite initial jump (R4) | a user learner returning a NaN cumulative hazard for one row | no refusal; the column is kept; the result equals the dense reference (NaN where the baseline gives NaN) |
| replay mutation control | the replay patched to skip one accepted step's held pairs | the zero-resident fit differs from the all-resident fit |
| refusal order (DR13) | a combined jump of one in one chunk and a zero survival in another | the baseline's error (the combined-jump `DataError`) |
| learner determinism probe | a learner whose `cumulative_hazard` adds call-dependent noise | refused before the walk with the message of 2.2 |
| user learner under threads (C2c) | a learner that asserts it is not entered by two threads at once, `n_jobs=2` | completes, equal to `n_jobs=1` |
| memory upper bound and tightness | 2,000 units, `J` in {1, 3}, all-resident, zero-resident and mixed; a nuisance-phase fixture with `CoxHazard("interaction")`, 8 covariates and the default treatment selection (DR1, R7); steps at least 2 | traced peak at most predicted, predicted at most 1.10 times traced, per phase (C1's window rules; forwarding wrappers name their keywords) |
| memory mutation controls (plan M3, DR17) | per phase, drop one term from the prediction: a chunk working array, the walk's full arrays, the off-grid array, the nuisance term | "predicted at least traced" fails for that phase |
| bounded growth (DR17) | zero-resident fits at 1,000 and 2,000 units, `CHUNK_CELLS` patched small so the chunk working set is a few MB | traced peak ratio at most 2.5 (the dense walk's is about 4, since `M` doubles too) |
| guard edges | small fit | refuses at the predicted minimum minus one byte, completes at it; the refusal names the override; the check runs before any learner `fit` (spy learner) |
| no budget leak (DR17) | the same seeded fit under a budget that makes every chunk resident and one that makes none | records, warnings and `result.to_frame()` equal |
| truncation curve | three floors, zero-resident | the replay reproduces the fit; rows equal to the all-resident run |

Time: each fixture at most a few seconds at these sizes; the PR reports the total, and fixtures
shrink if it exceeds about 90 s.

## 6. Benchmark

Machine: the cloud 4-core class (`available_memory()` about 13 GiB, thread variables 1), each arm in
its own worktree under the plan 2.2 isolation rule (`PYTHONPATH=<arm worktree>/src`,
`cleverly.__file__` and HEAD recorded per stage; sentinel: the candidate's `_targeting` has
`ladder_decision`, and with C2c `ContinuousSurvivalTMLE([1.0]).n_jobs`). Fixture: the assessment law
(C1 `bench.py`), `J = 1`, horizons 1 and 2, 3/3 folds, `random_state=20261114`. Stage markers:
import, fixture, fit start, nuisance end, pass 0 end, each pass end with its kind and wall time, fit
end; whole-process `ru_maxrss` and incremental `VmRSS` polled every 50 ms.

**Small-data control (DR20).** Plan 2.2's 10k control is replaced by 1k, as in C1: the baseline's
10k fit predicts about 10.3 GB of the 13.1 GiB budget, too close to the limit to be a control.

| cell | baseline | candidate | claim and limit (fixed before runs) |
| --- | --- | --- | --- |
| 1k (small-data control) | run | run | output hash equal; wall ratio at most 1.10 on the upper 95% bound (0.05 s floor), incremental RSS at most 1.05 (20 MiB floor); pairs sized by plan 2.2's formula from a 5-pair pilot, REVISE above 30 |
| 4k, 8k | run | run | output hash equal; wall ratio at most 1.10 (upper 95% bound, pairs sized as above); incremental RSS at least 1.5 times lower (lower 95% bound) |
| 8k zero-resident (`max_memory_bytes` set so `R = 0`) | not applicable | run | output hash equal to the baseline's; per-pass times recorded for the cost model |
| 16k, 32k | unsafe on the cloud class (about 26 GB and 106 GB by C1's model), C1 refusal recorded | run, default budget, runner thread | completes; peak RSS at most the budget and within each phase's prediction; per-pass times recorded; the 100k budget below is recomputed from them, and revised before the 100k run if the recomputed estimate exceeds it |
| 100k | memory-guarded (C1 refusal in 0.3 s, C1 acceptance) | run on a runner thread, `n_jobs=1` (and `n_jobs=4` with C2c) | primary claim, new capacity: completes within 10 h at `n_jobs=1`, peak RSS at most 13 GiB and within each phase's prediction, converged, finite estimates, steps and halvings recorded; with C2c the two runs' output hashes are equal; no runtime ratio is claimed |
| 300k | memory-guarded | runner thread, budget 6 h | a measurement, with no pass or fail limit (DR20): nuisance time, pass 0 and the first step pass, peak RSS per phase; a budget stop is a censored observation, reported with the extrapolated total |
| 1m (DR2, R6) | memory-guarded | run with a test hook that, after the nuisance end marker, allocates and touches the walk's full arrays and the off-grid array, then stops after the first 200 chunks of pass 0 (200 units, since `c = 1` at 1m) | memory feasibility, each phase against its own predicted increment: the nuisance window (fit start to nuisance end); the array allocation window; pass 0 with the resident chunks so far. A phase's reading is the peak VmRSS inside its stage window minus the level at the window's start. Any phase above its prediction fails. RSS reported against `fixed + working` (no resident term); compute recorded as source-bound from pass-0 throughput |
| C2b on/off at 8k and 32k | not applicable | candidate with a private grid switch off vs on | output hashes equal (risks); wall ratio at least 1.25 on the lower 95% bound |
| C2c at 32k (second PR) | not applicable | `n_jobs=4` vs `n_jobs=1` | output hashes equal; the wall-ratio threshold is fixed from a 5-pair pilot of a 32k pass before any acceptance pair, at no more than the pilot's lower bound allows by plan 2.2's formula (DR11) |

The 1k to 8k pairs run in the part's thread (under 90 minutes). The 16k, 32k, 100k, 300k and 1m
cells and the C2b and C2c 32k pairs (each pair about 25 minutes by 2.9's per-cell cost) go to
run-only runner threads under the study-runner rules, with briefs, budgets and checkpoints written by
the continuation thread (DR20). A cell that misses its limit stops the claim and the plan is revised
with the reading kept; the procedure's rule against picking thresholds after seeing results applies.

## 7. Studies, registered cells and the X6 overlap

Studies on this path: `continuous_survival` (gated `both_cf_1k`, reported 1k and 4k cells),
`continuous_survival_functionals` (restricted means: gated and reported cells), and X6's
`continuous-survival-variance` once PR A merges.

- Risk-only cells are bitwise by contract. The replay of plan 2.4 runs anyway: 50 committed keys per
  gated cell, refit at baseline and candidate under the isolation rule, must be equal bit for bit. A
  difference is a defect of C2a or C2b, fixed before merge.
- Restricted-mean cells: the 2.4 replay with section 3's tolerance over 200 keys per gated cell,
  including every key within `1e-9` relative of a decision threshold: a trial's acceptance
  (`trial_length >= length`), the stopping statistic against the cutoff, the freeze test
  (`survival < floor`, `_targeting.py:451`) and the off-grid test (`|score| <= cutoff * sigma`,
  `engine.py:1051`) (DR21), selected by a test-only instrumentation of the baseline walk. If a
  discrete outcome moves, the study regenerates under the normal rule. X6's plan regenerates
  `continuous_survival_functionals` under its switched variance; if that regeneration runs on a
  commit that contains C2, it is the evidence and this replay is not needed for it.
- No registered cell can be refused: `fixed + working` at 4k is tens of MB beside the nuisance term.
- **X6 PR A** (branch `claude/x6-part-a`): whichever merges second ports the other. If C2 is second,
  it moves `predictable_covariance` into the final pass on the full grid (2.6) and drops the dense
  reach and `floored` arrays; if X6 is second, PR A ports its kernel edits (row-local, unchanged),
  its walk line and the full-grid block pass, and keeps C2's bitwise witnesses green with
  `variance="switched"`. The dense reference moves with the kernels. X6 parts B, D and F keep the
  witnesses green.

## 8. Option table rows (plan M11)

| option | where it applies | elsewhere | pinned by | docs |
| --- | --- | --- | --- | --- |
| `max_memory_bytes=` (meaning changed) | `ContinuousSurvivalTMLE` and every replay of its fits: the budget for what the fit keeps in memory; refusal only below the chunked minimum | facade: default budget, C1's spelled call | section 5 guard and no-budget-leak rows | `docs/technical-reference/continuous-time-survival.md` "Memory" rewritten: chunked passes, the bitwise contract, the work per pass and the replay term; "What is refused" row narrowed; `docs/user-guide/survival.md`: the sentence on refusing very large data becomes one on running time growing with `n` times the number of distinct event times; prose check and ledger |
| `n_jobs=` (C2c, second PR) | `ContinuousSurvivalTMLE`; facade `Runtime.n_jobs` on the continuous route (2.10 mapping) | other survival routes unchanged | the scheduling-invariance and threads rows | same technical-reference section; the facade's runtime table |

## 9. Owner, review, rollback, handoff

- Design: this thread (Opus high for this note). Design review: Opus medium, `design-review.md`
  (review 1 on rev 1; re-review on rev 2).
- Implementation, implementation review, acceptance runs, the plans and cleverly-tmle PRs and the
  admin merge: an Opus medium continuation thread, which the coordinator starts when the design
  review says READY. C2a and C2b ship in one PR; C2c follows in a second PR of the part (Q3).
- Rollback: revert the PR; C1's guard returns, refusing what C2 runs. A bitwise difference on a
  risk target after merge is a defect, fixed by restoring the baseline's operation order, never by
  widening the tolerance.

## 10. Answers to review 1's questions (adopted)

- **Q1.** No compute refusal. One `INFO` record per pass (2.4); the docs state the work per pass,
  the `S (S + 1) / 2` replay term and `max_iter`'s effect; part I may report `n M_G` and the chunk
  count.
- **Q2.** `L` and `RESIDENT_SHARE` may be retuned from a recorded pilot, with the values and reason
  written into a plan revision, before the first acceptance pair only.
- **Q3.** C2c stays in C2 as its own component and second PR, its threshold set from a pilot.
- **Q4.** The off-grid diagnostic keeps one full array with carried accumulators for `score` and
  `psi` (2.6), peak `1,600 J n`.

## 11. Revisions after implementation (rev 2.2)

Written 2026-11-18 by the implementation thread, after the implementation review
(`implementation-review.md`) and the in-thread section 7 replays.

- **R-2.2a (section 5, bitwise witness anchor).** The dense reference
  (`tests/unit/_continuous_dense_reference.py`) is compared with the block engine bit for bit
  from the same nuisance fits. It is anchored to the engine before blocks by golden numbers
  (`tests/unit/_continuous_dense_golden.py`, generated at `5d34744`: every estimate and SE,
  steps, halvings, frozen and off-grid shares of each section 5 fixture) at `rtol=1e-10`, not by
  output hashes: hashes would break on any platform or library rounding change, which CLAUDE.md
  forbids a test to fail on. The reviewer's direct bitwise comparison with main covered the
  same fixtures and more.
- **R-2.2b (section 5, memory tightness).** Tightness 1.10 holds on the walk and the final pass.
  The nuisance phase on the interaction Cox fixture measured 1.08 to 1.21 (the Cox `(n, d, d)`
  temporaries are counted at their peak, which only some Newton steps reach); its limit is 1.25.
  The nuisance phase is not slack in general: with no block kept it is the largest phase once a
  Cox design is wide (about `d >= 9` at the default block), so for such a fit the guard can refuse
  a budget the fit would have met by up to about 20%. That errs on the safe side and is accepted. The initial and band phases do not bind and carry the upper bound only.
  Mutation controls drop a term larger than the phase's slack (kept blocks, or one block's trial
  arrays, the off-grid spread, a block's initial arrays, the Cox term); dropping one `(n, P)`
  array is below the slack of a phase within 10%, so it cannot witness.
- **R-2.2c (section 3, restricted-mean tolerance).** The section 7 replay of 200
  `functionals_cf_1k` keys (replicates 0 to 199, baseline `5d34744` and candidate `d7c43b3`,
  `evidence/2026-11-18/restricted-*.jsonl`): every status, step count, halving count,
  convergence flag, frozen, bounded and off-grid share is equal; no fit is bitwise; 135 of 13,134
  estimate and SE values exceed `1e-12` relative, on six keys, the largest `1.6e-9` (key 176,
  the SE of a cause-2 incidence; four keys reach `8e-12`). The metric's condition number on key
  176 is 545, so the metric does not explain it. Isolated: key 176 replayed at `0a312ae` with the
  block size forced to `n` (one block, `replay.py --one-block`) is bitwise equal to the baseline,
  with the event-support grid on and off (`key176-oneblock*.jsonl`). The difference therefore
  comes from the block size alone: the restricted sums' matrix products run over `c` rows
  instead of `n`, so BLAS accumulates in a different order, and the walk's quotients by small
  survivals amplify that rounding. Section 3's float
  tolerance for restricted means and user learners becomes `1e-8` relative, with the same
  `1e-14 x scale` floor; the discrete contract is unchanged. The unit witnesses keep `1e-12` on
  their fixtures, which they meet. The full replay (runner brief R6) reports against `1e-8`.
- **R-2.2d (R1).** The off-grid vectors are read through `_OffGrid.vectors`, set where the share
  is computed; the accumulator mutation control patches `engine._carried`.
- **R-2.2e (2.8, model terms added).** The exact overflow check at dropped times runs over runs of
  `max(1, c G // (4 M))` units, counted in `_trial`; the overflow bound's working arrays are
  counted (`24 c M + 16 c (M - G)` for a restricted mean, `48 c G` otherwise); a stratified
  learner's kept cell tables are counted, `16 (J + 1) folds c M`. The determinism probe repeats
  the censoring hazards too.
- **R-2.2f (2.4).** A trial that overflows at a dropped time lets NumPy's error state answer as
  the dense tilt did (an overflow in `exp` and an invalid product), so warnings and a raising
  error state match.
- **R-2.2g (section 6, phase readings in RSS; R1 runner, PR #688).** The memory model counts
  array bytes; the runner cells read the resident set's increment. At 16k and 32k the walk's
  reading missed its registered limit: 8.8% and 7.0% above the prediction (the fit total 9% and
  7%). That record stands. The cause is the C library allocator: once glibc's dynamic mmap
  threshold rises, freed block-sized arrays stay in its heap. At 8k, every block kept, the walk
  read 1.077 times its prediction by default and 0.997 times with
  `MALLOC_MMAP_THRESHOLD_=131072` (at a 70% wall-time cost, so the engine does not set it); with
  no block kept it read 0.975 times. Code `5d386f9` sizes the kept blocks so the walk's
  prediction times `ALLOCATOR_MARGIN = 1.15` fits the budget, so that, on glibc, the walk's and
  final pass's resident increment stays within an explicit budget in the regimes measured; the
  guard, the nuisance, initial and band phases, and the process's base RSS carry no margin, and
  other allocators are untested. Results are unchanged. From R2 on (100k, 300k, 1m: the margin's
  first out-of-sample tests) the walk and final-pass readings and the fit total are held to the
  prediction times 1.15; the nuisance and initial readings, R4's array window, `ru_maxrss` at
  most the available memory and R2's 13 GiB stay as registered. The tracemalloc witnesses keep
  their limits (1.10, nuisance 1.25), which measure the array bytes the model predicts. A unit
  witness checks the margin in `resident_count` and fails with it removed.
- **R-2.2h (R1 cost model).** R1's extrapolation (`seconds = a + b n (blocks rebuilt)`) grows as
  `n^2 M`, while a rebuilt block costs about `c M`, a constant, and a pass with some block not
  kept runs `LADDER = 4` trials on every block, which dominates. Decomposed from the passes:
  rebuild about 100 to 115 ns per (unit, full-grid time), one trial on kept blocks about 140 ns
  per (unit, walk-grid time), four trials about 360 ns (32k step pass and 8k with no block kept
  agree), replay negligible. At 100k (9.8 times the 32k cells, about 97% rebuilt) pass 0 takes
  about 700 to 800 s, a step pass about 0.6 to 0.9 h and the final pass about 1,100 s, so 10 h
  holds up to about 12 to 14 step passes (16k took 14 one-trial passes, 32k two four-trial
  passes). At 100k a block is 4 rows, so per-block work weighs more and the cost per cell may
  rise. R2 runs at `4a8427d` (`5d386f9` plus the margin's unit witness) with its 10 h limit unchanged; a timeout is a failed cell. The runner
  reports pass 0 and the first step pass as they arrive.
