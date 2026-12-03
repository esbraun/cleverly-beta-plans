# Fix plan: the continuous-time engine's survival-underflow refusal (found by X131)

**Rev 3** (2026-12-02): rev 2 adopted every finding of plan review 1. Rev 3 folds in plan review 2
("implement after small amendments"). Both remediation tables are at the end. Rev 1 is kept at
`/tmp/claude-0/-home-user/bb385749-af2c-5981-9eb2-5fbb5f6f7e19/scratchpad/plan-rev1.md`.

Base: `origin/main` at `249ed4ce9`. Every `file:line` below is on main unless it says *branch*
(`claude/x131-declared` at `412be1d2d`). This plan writes no library code. Scratch probes that back
the claims are in `/tmp/claude-0/-home-user/bb385749-af2c-5981-9eb2-5fbb5f6f7e19/scratchpad/probe/`.
Those are a monkeypatch prototype, not a patch.

## 1. The defect, measured

`engine.py:1594-1595` forms `survival = np.cumprod(1.0 - total, axis=-1)` per block and sets
`low_survival` when any (unit, arm) pair's survival at the walk grid's last time is below
`SURVIVAL_UNDERFLOW = 1e-250` (`engine.py:102-105`). `engine.py:1619-1630` then raises
`DataError("The initial survival falls below 1e-250 ...")`. The guard reads every pair, both
arms, at the grid's end. That is wider than the set of values any formula divides by.

Probe on law NPHc (D4) replicate 7, with the guard switched off (`probe.py`):

| reading | value |
| --- | --- |
| walk grid, kept times | 1,622, 1,199 |
| pairs with S(u_M) < 1e-250 ("deep" pairs) | 2 (one per arm). One is the received arm, but only *after* the unit's own time |
| deep pairs that are also jump-bounded | 2 of 2 (bounded pairs: 2 at arm 0, 1 at arm 1) |
| smallest received-arm S through the unit's own time | 0.0188 |
| smallest log S(u_M) (sum of log1p(−dΛ̃)) | **−2,734** |
| smallest S(u_M) over the other pairs | 3.6e-149 |
| fit with the guard off and nothing else changed | runs, then **0 steps, not converged, every standard error NaN, no exception** |

So removing the guard alone is wrong: it turns a refusal into silent NaN. The NaNs come from
two places:

* `_targeting.py:300`: `ratio = weighted.sum(axis=0) / survival[a]` is 0/0 wherever the
  numerator is masked to zero (another arm, or not at risk) and S has underflowed to 0.
* `_targeting.py:220`, `conditional_risk`: `_after(tail * _before(S) * dΛ_j) / S`. It divides an
  underflowed reverse sum by an underflowed S at the counterfactual arm. The quotient is a true
  conditional risk in [0, Σω], and the direction tilts it into the counterfactual hazards
  (`_direction`, `_targeting.py:380-412`).

Log S reaches −2,734, which is far below the −708 where `exp` underflows. One offset per row
therefore cannot rescue a ratio `exp(L_{s−1} − c)/exp(L_k − c)`. Any log-scale formula for the
quotient would need a pairwise difference (O(M²)), a segmented rescaling, or the recurrence
below.

## 2. Approach (recommended): change only the ratios, keep S itself bit for bit

The survival values are correct as they stand. An underflowed `S = 0` is the double-precision
value of a probability below 1e-308, and the plug-in, the incidences, the PIT readers and the
floors may read it as such. Only quotients of two such numbers fail. The plan therefore keeps
`curves()` (`_targeting.py:168-186`) unchanged and changes each quotient as follows.

**(a) The clever covariate's quotient, by a ratio-free backward recurrence.** With
f_s = 1 − dΛ̃(u_s) = S(u_s)/S(u_{s−1}) and x_s = W(u_s) dΛ_j(u_s):

    H_j(u_k) = Σ_{s>k} x_s S(u_{s−1})/S(u_k) = x_{k+1} + f_{k+1} · H_j(u_{k+1}),   H_j(u_M) = 0.

Proof: the s = k+1 term has ratio 1, and every later ratio factors as
f_{k+1} · S(u_{s−1})/S(u_{k+1}). The recurrence multiplies by factors in [1e-8, 1] (the jump
bound guarantees f ≥ 1e-8). No S appears, every term is non-negative, and H stays in
[0, Σω]. A small H underflows to 0 only when its true value is below 1e-308. This is the same
estimand and the same clever covariate: a change of representation, not of method.

**(b) Dispatch by row, so every current fit is untouched.** A row (arm, unit) is *deep* when
`S[..., -1] < SURVIVAL_UNDERFLOW` (the existing constant, moved to `_targeting` as the shared
threshold). S does not increase, so a non-deep row has every S ≥ 1e-250. The existing
cancellation-free formula is accurate there and is kept unchanged. Deep rows take (a). NaN rows
compare False and keep today's path, so NaN propagates as it does now. Every fit that runs
today has no deep row at the initial fit (the guard sees to that), and none during the walk
(§3, the floor). The arithmetic of those fits is therefore unchanged bit for bit.

**(c) The residual ratio divides only where its numerator is nonzero.** On deep rows only, set
the ratio to 0 where the numerator is 0 and divide elsewhere. The code shape matters, because
`ratio[deep][num == 0] = 0` writes to a copy. Use `idx = np.flatnonzero(deep_a)` and
`num_deep = ratio[idx]` (a d×G copy taken before the division). Divide under `np.errstate` only
when `idx.size` is nonzero, then write
`ratio[idx] = np.divide(num_deep, survival[a][idx], out=np.zeros_like(num_deep), where=num_deep != 0)`. On non-deep rows keep the
unconditional `/ survival[a]`, which gives the same bits, including the sign of zero. The
products that follow, `S(u_{s−1}) dΛ_j R(u_{s−1})` (`_targeting.py:311-313`), then read 0 × finite
= 0 where S underflowed. That 0 is the true value to double precision.

**(d) A narrowed refusal.** The score still divides the nonzero numerator by S at the *received*
arm while the unit is at risk or has its event, that is, at grid times u ≤ min(T̃_i, u_M). S does
not increase, so the smallest such divisor is S(A_i, i, through_i), with
`through_i = min(searchsorted(grid, T̃_i, "right") − 1, M − 1)`. That is the index the branch
already computes for `survival_through_time` (*branch* `engine.py:1579-1580`). The fit refuses
when that value is below 1e-250. Then the ratio w/S can overflow or lose its digits (w is up to
1/g_min). No other quotient needs a guard. Proposed message (DataError):

> The initial survival of {k} unit(s) at the arm each received falls below 1e-250 by its own
> observed time, while the unit is still followed. The score divides by that survival, and
> double precision cannot hold the quotient. The unit's own fitted hazard drives its survival
> to zero while it is observed: check the hazard learner's fit at those units, or choose an
> earlier last target time or restricted horizon.

When some bounded cell falls at the received arm while the unit is at risk (`bounded_at_risk`,
`engine.py:1563-1566`), append `jump_bound_underflow_text` as today (`engine.py:1627-1629`). The
infinite-jump refusal (`engine.py:1612-1618`) stays as it is.

**(e) A post-condition that catches any future gap.** `_chunked._initial_rows`
(`_chunked.py:833-858`) also returns whether the block's parts and plug-ins are finite. When no
initial jump is NaN and a part is not finite, the engine raises DataError: "the initial score of
{k} units is not finite at the initial hazards ...". With the fix this never fires on the
witnesses. It replaces today's silent-NaN outcome with a refusal if a later change reopens a
quotient. NaN-jump fits keep their current behaviour.

(e) changes behaviour: a fit that today returns NaN estimates or standard errors silently, with
no NaN jump, becomes a DataError. With today's guard no such fit is known. Checked: no committed
record of a continuous-time study holds a non-finite estimate or standard error. Across the
`replicates.parquet` and `property-replicates.parquet` files of `continuous_survival`, `_variance`,
`_functionals`, `_causes`, `_concrete`, `_bootstrap`, `_bootstrap_cross_fitted`,
`refuter_calibration_continuous_survival` and `survival_calibration_continuous`, the count of
non-finite `estimate` or `std_error` values is 0. So (e) moves no committed result.

**(f) The walk protects the value the refusal protects (review 1, major 1).** Guard (d) is
checked once, at the initial fit. A pair that is deep at its *received* arm only after its own
time, like r7's, takes its own deep floor (§3). A step could then push its received-arm S *at
its own time* below 1e-250, and the score would divide by a subnormal: finite, but silently
without digits. `_Walker.trial` (`_chunked.py:506`) therefore also flags such a pair low when
`survival[A_i, i, own_i] < min(WALK_SURVIVAL_FLOOR, S_initial[A_i, i, own_i])`. Here `own_i` is
`through_i` mapped to the walk's grid (the last kept index ≤ through_i). The flag is checked only
for pairs that are deep at the received arm, a `(c,)` read per block, and the held pair is
retried as any low pair is. A non-deep pair's S at its own time is at least its S_end, which is
at least its floor (≥ 1e-250), so it needs no check. That is why the check is restricted to deep
pairs: fits that run today take no new comparison and stay bit for bit. `run_walk` carries
`own_time_floor` beside `own_floor`: a `(2, n)` array, NaN where it does not apply, and None when
no pair is deep at its received arm. A pair with `own_i = −1` (no kept time ≤ through_i) is
skipped: its S at its own time is 1 on the walk's grid.

**Evaluation of the proposed direction (log S everywhere).** Carrying `log S = cumsum(log1p(−dΛ̃))`
for every row is sound for the floors and for the residual ratio, as `num · exp(−L)`. It has three
costs. (1) The quotient H still needs (a) or a segmented logsumexp, since log S spans −2,734.
(2) `exp(cumsum(log1p))` differs from `cumprod` in the last bits on every row of every fit. That
moves every plug-in by about 1e-16 relative. The ladder's accept/halve comparisons can then flip,
which changes step counts and moves estimates by up to the cutoff scale. Every continuous-time
study would then need regeneration. (3) It also needs a new (2, c, G) log array per block in the
memory model. Logs are used only where §3 needs them: the deep pairs' floor, on the pair's last value
alone.

## 3. Every site that forms S, an S ratio, or divides by S

| site (main) | what it does | change |
| --- | --- | --- |
| `_targeting.py:20-40` module docstring | says both forms "need S in the normal range ... `engine.SURVIVAL_UNDERFLOW`" | rewrite: normal-range rows use the swapped sum; deep rows use the recurrence; the residual ratio divides only nonzero numerators |
| `_targeting.py:168-186` `curves` | `S = cumprod(1 − Σ dΛ)`, `F = cumsum(S(u⁻) dΛ)` | **none**. Values, not ratios; an underflowed S gives F increments of 0, which is correct |
| `_targeting.py:201-220` `conditional_risk` | `_after(W S(u⁻) dΛ_j) / S` | add a parameter `jumps`: the arm's `(J, ..., M)` jump array, passed as a **view** (no all-cause sum is formed for every row). If no row is deep (`survival[..., -1] < SURVIVAL_UNDERFLOW` is all False), return today's expression unchanged. Otherwise compute it under `np.errstate(invalid, divide="ignore")`, then overwrite the deep rows with (a): `idx = np.flatnonzero(deep)`, `f = np.ones((d, G))`, then `f -= jumps[l][idx]` cause by cause (no `(J, d, G)` gather), and `x = W·dΛ_j[idx]`. Run the loop over k from M−2 down to 0. The peak is about 3·d·G floats: x, f, and the per-cause gather. The deep mask is taken over `survival`'s batch shape, and the recurrence runs over the broadcast leading axes; for `_martingale_block` those are `(Q, b)`, with `W` varying over Q. The parameter is named `jumps` everywhere. Add a sibling `inclusive=True` result G_g = x_g + f_g H_g for `reach` |
| `_targeting.py:300` `evaluate_rows` | `ratio = Σ weighted / S` | (c), in the code shape given there (an index set and `np.divide(..., where=)`, never chained indexing) |
| `_targeting.py:309-313` | `before · dΛ_j · ratio_before` | none. 0 × finite on deep rows; finite × finite elsewhere |
| `_targeting.py:409` `_direction` | `conditional_risk(survival, dlam[a, j], own)` | pass `jumps=dlam[a]` (a view) |
| `_targeting.py:678-690` `_martingale_block` | `rho = S(u⁻)·w` (a value); `conditional_risk(...)` | `rho` unchanged; pass `jumps=dlam[a][:, rows][:, None]` (a basic-slice view). Deep rows are taken over `survival[rows]`'s unit axis and broadcast over Q |
| `_targeting.py:56-59` `WALK_SURVIVAL_FLOOR` comment | — | mention that deep pairs take their own floor on the log scale (§3 floor row) |
| `_chunked.py:412-415, 450-457` `_Walker.fresh/state` | `T.curves` per block and per replayed step | none |
| `_chunked.py:479-528` `_Walker.trial` | `low = survival[..., -1] < floor` | (i) for pairs whose floor is their own *deep* floor (S = 0 in linear scale), compare `log S_end(candidate) < log S_end(initial)`, with `log S_end = Σ_m log1p(−total)` read for those pairs only ((2, c) work); (ii) §2(f): for pairs deep at the received arm, also flag low when S at the own time falls below `min(1e-8, initial)`. Every other pair compares linearly, unchanged |
| `_chunked.py:530-609` `_Walker.reach` | `shared += total[:, ends] / before[:, ends]` (line 592), NaN → ∞ | deep rows: use `conditional_risk(..., inclusive=True)[:, ends]`. Today a deep row's NaN reads ∞, which forces the exact full-grid overflow check every pass. That is correct but slow (the prototype ran this way) |
| `_chunked.py:622-726` `run_walk` floor; `_initial_rows` `:833-858` | lowest S_end over pairs without their own floor; own pairs take `fmin(floor, own_last)` | the engine passes `own_floor = jump_bounded \| deep`, and **None when both are empty**, so a fit with neither runs today's one-floor path exactly. Each own pair keeps its initial S_end, plus its initial log S_end when deep, and the own-time floor of §2(f) when deep at the received arm. `_initial_rows` returns the finite flag of (e) |
| `_chunked.py:1007-1048` `bound_jumps` docstring | names the underflow refusal | reword (the refusal is now the received-arm one) |
| `engine.py:102-105` `SURVIVAL_UNDERFLOW` | the threshold, with its comment | moves to `_targeting` (the engine re-exports it; `tests/studies/refuter_calibration_continuous_survival.py:43` and `tests/unit/test_refuter_calibration_continuous_survival_design.py:72-73` name it); the comment becomes the received-arm meaning plus the dispatch threshold |
| `engine.py:1594-1595` | the guard | replace with (d): `rec = survival[A[lo:hi], rows, through[lo:hi]]`, `low_received += (rec < SURVIVAL_UNDERFLOW).sum()`; record `deep = survival[..., -1] < SURVIVAL_UNDERFLOW` into a `(2, n)` mask |
| `engine.py:1619-1630` | the message | the message of (d) |
| `engine.py:1667-1670`, `:1738` | `_Initial(jump_bounded=...)`, `run_walk(own_floor=initial.jump_bounded)` | add `_Initial.deep` (a mask, or None when empty). Pass `own_floor = jump_bounded \| deep`, or None when both are None. Records `jump_bound_share` and `jump_bound_at_risk_share` keep reading `jump_bounded` |
| `ContinuousSurvivalRecord` (`engine.py:~240-330`) | the record | add `survival_underflow_share: float`, the share of the 2n pairs that are deep. It is one float from the `(2, n)` mask the initial pass already builds, so it costs no memory. It is observability only: no label or warning reads it (row decision 1) |
| `engine.py:2052-2116` `_FitPlan.overflow` | full-grid S by padding, then `T._direction` | covered by `_direction`. Full-grid jumps are 0 at dropped times, so f = 1 there and H agrees with the kept grid |
| `engine.py:2206-2232` `_Predictable._flush` | `curves(dlam)` → `PredictableVariation.add` → `_martingale_block` | covered by `_martingale_block` |
| `engine.py:2341-2370` `_OffGrid.add` | `evaluate_rows` | covered by `evaluate_rows` |
| `engine.py:1067-1106` bootstrap; refute and subset refits; `truncation_curve` | refit through `fit`/`_initial`/`_target` | no own S code. Refits that refused on underflow now fit (see §5) |
| `result.py` support status | experimental when the jump bound acted | **unchanged** (row decision 1: no label for a deep pair without a bounded cell) |
| *branch* `engine.py:1586-1660` PIT/risk readers | `survival_before_time`, `survival_through_time` read S values from the cumprod; `risk_at_targets` sums S(u⁻) dΛ | **none**. They read values, not quotients, and the received arm through the own time is exactly what (d) keeps ≥ 1e-250. A row followed past u_M reads S(u_M), which (d) also covers (through = M−1). *branch* `_pit.py:242-264` uses 1 − S values only. `_pit.py:428` divides by the censoring retention, not S. Rebase note: the guard edit conflicts textually with the branch's block at *branch* `engine.py:1640-1660`; keep both |
| `src/cleverly/survival/_longitudinal_targeting.py:249, 267-268` | the continuous longitudinal engine: `z = _after(weighted) / survival`, then `np.where(survival > 0, z, visit_value[p])` | **not in this PR.** A different silent defect: where S is subnormal-but-positive, or 0 with a nonzero reverse sum, the guard keeps z or substitutes the visit value without saying so. It becomes PR 2 (§10), with its own witness and replay, so this PR's A/B replay stays attributable to one change |
| `tests/unit/_continuous_dense_reference.py:65` | a frozen copy of `conditional_risk` that the blocked walk is compared against | mirror the new signature and the deep path, or the dense/blocked comparisons on the new witnesses diverge |

**Memory model (`_memory.py`).** `conditional_risk` takes the arm's jump array as a view and sums
the causes over the deep rows only, so no (c, G) all-cause total is ever formed. Forming one would
add 8·cG to the `_direction` term at `_memory.py:224-227` and break its claim. The deep work runs
after the ordinary expression has released its increment and reverse-sum temporaries (2·c·G
floats). It writes into the quotient's rows and holds x, f and one cause's gathered jumps for the deep rows: about 3·d·G floats (Q·3·d·G in `_martingale_block`, inside its `3 Q` term)
with d ≤ c. The peak of `_direction`
(`_memory.py:221-231`, `16 J cG + 32 cG`) therefore does not move. The same holds for the
`reach` term (`:243-246`), the overflow run (`:250-252`) and `_variation`'s quotient term
(`:306-310`). The residual ratio's copy of the deep numerators is d·G floats. It is taken after the
`weighted` sum and freed before the cause loop, inside the score's `48 cG`. The floor's log
values and the own-time floor are (2, c). No coefficient changes, so the memory section of
`continuous-time-survival.md` (`:528-586`) stands. `tests/unit/test_continuous_survival_memory.py`
should gain one deep-row fixture so the measured peak is checked against the prediction on the
new path. The deep path runs O(G) Python iterations per arm and cause per direction or reach call,
about 25 ms per block-pass at G = 1,200. It runs only in fits that refuse today.

## 4. When a fit still refuses

1. An infinite combined jump: unchanged.
2. **New, narrowed:** S at the received arm by the unit's own time (capped at u_M) below 1e-250,
   with the message of (d). This is the only S the score divides a nonzero quantity by.
3. **New post-condition (e):** a non-finite initial part or plug-in when no jump is NaN.
4. During the walk, a trial whose score is not finite is halved, as now
   (`_chunked.py:291`). A deep pair's floor on the log scale keeps the walk from driving it
   lower than the initial fit did. §2(f) keeps a step from taking a received-arm S below
   `min(1e-8, initial)` at the unit's own time, so the value guard (d) checked stays at least
   1e-250 through the walk.

A counterfactual-arm survival, or a received-arm survival after the unit leaves follow-up,
no longer refuses at any depth.

## 5. Do the results of fits that run today change?

**Fits that run today: no, bit for bit.** By construction (§2b) no deep row exists in their
initial pass. Their walk floor is at least 1e-250, so a trial that would create a deep row is
flagged low. Its rows come from the retry, which holds that pair (`_chunked.py:758-761, 781`). The
dispatch never takes the new path, and every expression on the old path is the same text. The
expected change is 0 ULP, not "rounding level".

**Exceptions: fits whose inner refits refused on underflow.** These are a bootstrap replicate
(counted as failed, `engine.py:2549-2553`), a refute or subset refit, or a sensitivity refit. Such
a refit now fits. The outer fit's bootstrap interval, `bootstrap_failures` and the withheld
decision change, and so does a refutation's count. This is a real result change for those
outer fits.

**Committed records this touches** (each a fit that today refuses on underflow):

| study (canonical dir) | fit(s) | record today | per-fit cost |
| --- | --- | --- | --- |
| `continuous_survival_variance` | `v3_half_n` r4272 | `failures.csv` row 5 | 2.6 s (`targeting-readings.csv`) |
| `continuous_survival_functionals` | `functionals_cf_1k` r10023 | failure (refuses on underflow since the jump bound) | 5.4 s |
| `continuous_survival` (reported cell) | `positivity_4k` r283, r292 | `reported-replicates.csv` failures (398 of 400 kept) | about 30 to 60 s at n = 4,000 (estimate) |
| `refuter_calibration_continuous_survival` | one size trial: its fit and 40 refits, lost at subset refit 8 (`README.md:62-67`). The committed run was at `927379cf`, before the jump bound, and failed there on a combined jump of one or more. It fails on underflow only when refitted on main. The targeted rerun replaces a record whose committed reason is the old one | 599 of 600 trials | 41 fits, a few minutes |
| `continuous_survival_bootstrap`, `..._cross_fitted` | withheld fits b1 r2894 and b2 r543 (all their failed refits are underflows), plus whatever the screening names; see "Bootstrap refits, enumerated" below | `failures.csv` (withheld fits) | about 1,900 s (b1), 3,500 s (b2) per fit |
| `survival_calibration_continuous` (*branch*, X131) | 36 D4 fits | `property-failures.csv`, failure bound exceeded | rerun whole (§8) |

`continuous_survival_causes` and `continuous_survival_concrete` record no underflow refusal.

**Handling under CLAUDE.md (review 1, major 2: targeted reruns now, not deferral).** This change
is result-determining for exactly the fits above and neutral for every other one.
`method-benchmarking.md:638` and CLAUDE.md ("Regenerate only the studies whose results a
result-determining change can move") require the moved results to be regenerated, and the
jump-bound precedent did so (`method-evidence/continuous-survival-variance.md:130`).
`provenance-revisions.md` is not involved: no container or R-runner hash moves, and Python module
hashes are not gated (`method-benchmarking.md:634, 651-654`). So declare nothing there and rewrite
no hash.

The route is a **targeted rerun** (`testing-strategy.md:190-202`), with
`tests/studies/evidence/band_rerun.py` as the machinery precedent (an audit plan written before any
fit, a capture of keys, a fit, a replay, a splice and a composite manifest). Each condition of the
testing-strategy table is met as follows:

| condition | evidence in this PR |
| --- | --- |
| bounded change | the affected keys are named before any replacement fit, from the committed failure reasons (the table above) and, for the bootstrap, from the enumeration below |
| fixed design | laws, learners, n, seeds, margins and reading rules are unchanged; only the engine commit moves |
| reusable evidence | pin each study's artifact commit (its `manifest.json`) and verify every inherited artifact hash |
| unchanged path | the A/B replay (below): every non-moved key is identical at `rtol 0`, plus the bit-for-bit argument at the top of this section |
| independent fits | each replacement fit builds a fresh estimator through the study's own `fit_replicate`/`fit_with` path |
| runtime | compare each replacement fit's runtime with the original's (the committed `mean_seconds`, and `seconds` where a study keeps it per fit), and investigate any gap the change does not explain before splicing |
| complete accounting | each affected key is replaced exactly once; every other row and every declared count is retained; failure accounting is recomputed with the study's own code |
| dependent fits | the refuter trial reruns all 41 fits of the trial; a bootstrap fit reruns with all its 500 refits; `continuous_survival`'s reported-cell summary is recomputed |

**The A/B replay** (`tests/studies/continuous_survival_underflow_replay.py`, modelled on
`tests/studies/continuous_survival_jump_bound_replay.py`, with `run A|B` and `compare` at `rtol 0`)
is the unchanged-path evidence. It is not the deliverable. Its keys:

* `MOVED`: the four primary-study fits above (variance 4272, functionals 10023,
  `positivity_4k` 283 and 292), plus the refuter trial;
* `REFUTER_SPREAD`: three to five refuter-calibration size trials beside the moved one, all expected identical;
* `JUMP_BOUND_RECOVERED`: the seven fits the jump bound recovered (`v3_half_n` 657, 1209, 2184,
  3179, 4433, 4586, 5932). They are the fits nearest the underflow and must stay identical;
* the spread: about 40 replicates per primary cell of the four studies, plus six per reported cell
  of `continuous-time-survival`;
* the bootstrap leg: the enumerated bootstrap fits below.

Expected: every spread and jump-bound-recovered fit identical at `rtol 0`; every `MOVED` fit
"refused before, fit now"; and a bootstrap fit changed only where a refit's reason was the
underflow. A replay miss on any non-moved key stops that study's targeted route and triggers a
complete rerun, as in `band_rerun.py`.

**Bootstrap refits, enumerated.** The committed records do not carry per-refit failure reasons.
`failures.csv` holds only the withheld fits with their counts, and `failed_refits` is computed by
`fit_replicate` but not published (`targeting-readings.csv` keeps only the jump-bound columns). The
four fits whose bootstrap was withheld were therefore refitted at their recorded seeds on the
branch (`boot.py`; the engine is identical to main outside the PIT readers) to read each failed
refit's reason:

| study | fit (seed) | failed refits | reason of each failed refit | under the fix |
| --- | --- | --- | --- | --- |
| `continuous_survival_bootstrap` | `b1_in_sample` r27 (916177716) | 9 of 500 | 9 × "Arm 'treated' has no event of cause 'cause2' at or before the first target time 0.46" | unchanged: still withheld |
| `continuous_survival_bootstrap` | `b1_in_sample` r2894 (2786826917) | 34 of 500 | **34 × "The initial survival falls below 1e-250 ..."** | **moves**: a targeted key. If guard (d) admits all 34, the bootstrap runs (0 failed) and the fit joins the kept set |
| `continuous_survival_bootstrap_cross_fitted` | `b2_cross_fitted` r171 (1331971478) | 6 of 500 | 6 × the same no-cause-2-event refusal | unchanged: still withheld |
| `continuous_survival_bootstrap_cross_fitted` | `b2_cross_fitted` r543 (1124654660) | 7 of 500 | **7 × "The initial survival falls below 1e-250 ..."** | **moves**: a targeted key, as r2894 |

The four refits reproduced the committed counts exactly (9, 34, 6, 7). So 41 of the 56 failed
refits in withheld fits are underflows, in 2 of the 4 withheld fits. Each of those two studies
gains one fit (3,198 → 3,199 of 3,200, and 998 → 999 of 1,000). Its summary, performance
tests, failure accounting and targeting record are recomputed. The calibration, early-time and
paired-Wald tables read per-fit bootstrap and Wald intervals that the committed rows do not hold,
so they keep the declared run's 3,198 and 998 fits (`CARRIED_TABLES`; none carries a verdict).

**Which bootstrap fits need screening.** A bootstrap fit none of whose refits failed cannot
change: the new path runs only where the old code refused, and §5's bit-for-bit argument covers
every refit that ran. Only fits with at least one failed refit need screening. The committed
records do **not** carry a per-fit count of failed refits, with or without reasons. Every column
of both studies was checked:

* `replicates.parquet` (38,376 and 17,964 rows): implementation, scenario, replicate, n,
  estimand, truth, estimate, inference_estimate, std_error, ci_lower, ci_upper, inference_scale,
  covered, initial_estimate.
* `property-replicates.parquet`: 0 rows. Its `failed_replicates` column counts failed *fits*, not
  refits.
* `targeting-readings.csv`: one aggregate row per study. It has `mean_jump_bounded_refits` and
  `fits_with_jump_bounded_refits`, and no failed-refit column.
* `failures.csv`: only the withheld fits, with their counts in `message` (above).
* `failure-accounting.csv`: `failed` counts failed fits per estimand.
* `calibration`, `early-time`, `paired-wald`, `performance-tests`, `summary`, `equivalence` and
  `properties`: no refit columns.
* `manifest.json`: no per-fit data.

`fit_replicate` computes `failed_refits` per fit (`continuous_survival_bootstrap.py:384`) and
places it beside each row, but the published schema drops it. So the "≥ 1 failed refit" set
cannot be read from the records. Naming it is the "bounded change" step and must come before any
replacement fit, so it costs one screening pass over every bootstrap fit that ran. The pass
replays each refit's resample index from the fit's seed (`run_index_bootstrap`, as `_bootstrap`
draws it) and runs only the refit's initial pass, through `_initial`, which is where the refusal
is raised. It records the refits that raise the underflow DataError, and from those the fits
with at least one. Measured on this machine, with one thread and idle cores (`tinit.py`), the initial pass takes
0.28 to 0.34 s for an in-sample refit and 1.9 to 2.1 s for a cross-fitted one. Over 3,198 × 500
in-sample refits and 998 × 500 cross-fitted ones, the pass costs about 133 + 277 ≈ 410
core-hours. That is roughly 4.3 days on 4 cores or about 1 day on 16, and about 15% of a complete
rerun of both studies (about 2,660 core-hours at the committed mean runtimes). The fits it names
are expected to be few. The committed pilot saw 3 failed refits, for any reason, in 80,000
in-sample refits and none cross-fitted (`pilot-diagnosis.md:213`). That projects about 60 failed
refits over b1's 1.6 million, so at most about 60 fits with at least one.

Two ways to make it cheaper were checked and rejected. (1) Reading `failed_refits` from the
original run's local outputs: the run logs show both runs wrote to machine-local Windows worktree
paths outside the repo, so they are not available here. If the owner still has those
outputs, the screening set shrinks to the fits with `failed_refits ≥ 1`, and §10 should use them.
(2) Screening only a sample: that would leave the "complete accounting" condition unmet.

The screening also publishes `failed_refits` and `failed_refit_reasons` per fit at the next
regeneration (a schema addition to `FIT_COLUMNS`' published rows), so a later change can restrict
its set directly. Every fit with at least one underflow refit, plus the two withheld fits above,
is then rerun in full as a targeted key.

**The screening harness is validated before any long pass.** On main it must find 0, 34, 0 and 7
underflow refits for b1 r27, b1 r2894, b2 r171 and b2 r543. It must reproduce each refit's
`replicate_plan` seed and resample index exactly as `_bootstrap` draws them; the check compares
with the reasons `boot.py` read from full fits. A harness that misses any count does not run.

**Estimated cost of the targeted reruns.** The primary studies need 4 fits (under 5 min) and the
refuter trial 41 fits (minutes). The bootstrap needs the two withheld keys (about 1,900 s and
3,500 s), the screening (about 410 core-hours), and about 1,900 s or 3,500 s per fit the screening
names. The pilot rate (3 failed refits, for any reason, in 80,000 in-sample refits) projects about 60 failed refits over b1's 1.6 million, so at most about 60 affected fits (about 32 core-hours). The cross-fitted pilot had none. The aggregation and splice per study take minutes. `tests/unit/test_planned_fits_refit.py`
and the blocks tests' byte-identity checks (`GOLDEN` and `_bitwise` in
`tests/unit/test_continuous_survival_blocks.py`) refit ordinary fixtures, so they must pass
unchanged. That is part of the exactness check. Docs that quote the moved counts are updated with
the reruns (§7).

## 6. Tests

All fast and in existing tiers unless marked. The new unit module joins the continuous-survival
tier list in `tests/tiers.py` and the `tests/docs_map.py` area of the engine.

**Witnesses that fail on main:**

* W1 (unit, `tests/unit/test_continuous_survival.py`): a synthetic `dlam` of shape (2, J = 3, n = 4,
  M = 80), seeded. Each cause's jumps are drawn independently and vary over time
  (`rng.uniform(0, 0.25)` per cause and cell, so the totals vary between about 0.1 and 0.7 and
  dΛ_1 ≠ dΛ_2 ≠ dΛ_3). For units 0 and 1, the arm they did *not* receive has a stretch of 35
  cells whose cause jumps are scaled to sum to 1 − 1e-8, interleaved with ordinary cells, so S
  underflows to 0 near m = 33 while later cells still carry f ≠ 1 terms. Units 2 and 3 are
  ordinary. Check `conditional_risk` (all three causes) and `_direction` against exact
  `Fraction` arithmetic (extend `_exact_quotient`, `:295-310`) at `rtol 1e-12`. Main returns NaN
  there.
* W1r (reduced grid, restricted mean): the same arrays read on a reduced grid (`Problem.expand`
  and `kept` set, with some all-zero-jump columns dropped) and with `restricted_weights` rows next
  to point rows. `_direction` on the reduced grid equals the full-grid `_direction` read at the
  kept times, and both equal the exact values. This covers the `W` that moves within a run of
  dropped times and `reach`'s inclusive form against the exact G_g.
* W2 (unit): `evaluate_rows` on W1's arrays gives finite parts equal to a `Fraction` reference
  of the swapped score. Main gives NaN from 0/0 at `_targeting.py:300`.
* W2m (`_martingale_block` / `PredictableVariation`, Q ≥ 2): W1's arrays with a point row and a
  restricted-mean row. The martingale moment equals an exact `Fraction` evaluation of
  `_multinomial_moment` with the exact clever covariates at `rtol 1e-12`. Main returns NaN.
* W3 (engine, `tests/unit/test_continuous_survival_blocks.py`): a `Wrapped` hazard learner that
  jumps by 30 per cause at the *counterfactual* arm of the rows with `w0 < −1.8`, and only there.
  Main raises "survival falls below". The fix gives finite estimates and standard errors,
  converged, with the bounded-pair warning and `survival_underflow_share > 0`. The blocked walk
  equals the dense reference (`_reference`, `_close`) at one block and at several blocks with a
  few kept (replay path), and `reach` reads finite values on the deep rows.
* W4 (study tier, not the fast suite, in the X131 properties test module): D4 r7 by
  `P._draw`/`P._fit_key` fits with finite standard errors. Prototype on all 36 refused D4
  replicates: see §8.
* W5 (event-time off-by-one, review 1 minor): two fixtures from one learner whose received-arm
  survival of one unit crosses 1e-250 between two grid times. In (i) it crosses exactly at the
  unit's own observed time (S(through_i) < 1e-250 ≤ S(through_i − 1)), and the fit refuses with
  message (d). In (ii) it crosses one grid time later (S(through_i) ≥ 1e-250 > S(through_i + 1)),
  and the fit runs. Main refuses both.
* W6 (walk own-time floor, review 1 major 1; it asserts the `low` mask that `trial` returns): a deep-after-own-time received-arm pair whose
  received-arm S at its own time is, initially, just above 1e-250 (for example 1e-245), with a
  direction that lowers it. Drive one `_Walker.trial` by hand at a large step. The pair is
  flagged low, held and retried, and in the accepted state its S at its own time stays at least
  `min(1e-8, initial)`.

**Deliberate-mutation controls** (each must make a named test fail):

* M1a: replace the recurrence factor f_{k+1} by 1. W1 fails (totals vary, so the factor is
  visible at every cell).
* M1b: index off by one, f_k for f_{k+1} (or x_k for x_{k+1}). W1 fails. Because the totals vary
  over time, this is not invisible as it would be with constant totals.
* M1c: use the cause's own 1 − dΛ_j in place of the all-cause 1 − Σ_l dΛ_l. W1 fails, since the
  three causes differ.
* M1d: pick the deep rows by `S[..., 0] < threshold` in place of `S[..., -1]`. No row is deep at
  the first time, the deep path never runs, and W1 and W2 return NaN.
* M1e: pick the deep rows from the wrong arm (`survival[1 − a]`). W1 fails: units 0 and 1 are
  deep only at their counterfactual arm, so the received-arm rows take the recurrence and the
  deep rows take the NaN path.
* M1f: on the reduced grid, run the recurrence on the full-grid `W` without `take(kept)`. W1r
  fails.
* M2: put the old guard back (grid end, both arms). W3 refuses, which shows the narrowed guard
  is what admits it.
* M3: guard (d) reads the received arm at the grid end instead of through the own time. W5(ii)
  refuses. With through − 1 in place of through, W5(i) runs. A fixture whose received S
  underflows *before* the own time refuses under both, with message (d). This replaces
  `test_a_bounded_survival_that_underflows_is_refused` (`test_continuous_survival_blocks.py:1378-1388`):
  check that its rows reach the received arm at risk at more than 31 times; if not, move its spike
  to the received arm.
* M4: run the walk with `own_floor = jump_bounded` only on a deep, *unbounded* fixture (jumps of
  0.9 per time, no bound). The other pairs' floor drops to 0, which the test catches, as
  `test_a_bounded_pair_takes_its_own_walk_floor` (`:1341-1375`) does for bounded pairs. Also check
  that with neither bounded nor deep pairs, `run_walk` receives `own_floor=None`.
* M5: remove the post-condition (e) and reintroduce an unconditional `/ survival` on deep rows.
  A W3 fit returns NaN standard errors silently, and the guarded build raises.
* M6: drop the own-time check of §2(f). W6 accepts a step that leaves the pair's received-arm S
  at its own time below 1e-250.
* M7: write (c) as chained indexing (`ratio[deep][num == 0] = 0`). W2 returns NaN, because the
  assignment lands on a copy.

**Exactness on ordinary fits:**

* E1: property test over random ordinary inputs (S ≥ 1e-200). New `conditional_risk`,
  `evaluate_rows` and `_direction` equal the old expressions byte for byte (`tobytes()`), and a
  counter or monkeypatched sentinel shows the deep branch never ran.
* E2: the deep path, forced on ordinary rows (a private switch), agrees with the old form at
  `rtol 1e-12`. This checks that the two forms compute one quantity.
* E3: the existing `GOLDEN`, `_bitwise` and dense-reference tests in
  `test_continuous_survival_blocks.py`, `test_continuous_survival.py`,
  `test_continuous_survival_variance.py`, `test_continuous_survival_causes.py` and
  `test_continuous_survival_functionals.py`, plus `test_planned_fits_refit.py`, pass *unmodified*.
  Only the signature edits listed below are allowed.

**Existing tests to edit:** `test_continuous_survival.py:968-1003`. The 0.5-bounded and 0.45 cases
put the jump at the received arm too, so they should still refuse, with message (d); change
`match`, and confirm the `_sample()` grid reaches more than 31 and more than 250 times at risk
respectively. Also update the `conditional_risk` call sites in `test_continuous_survival.py:320`
and `test_continuous_survival_causes.py:319` and the reference at `_continuous_dense_reference.py:65`
(new `total` argument).

Gates before handoff: `pytest -q -n auto --dist loadgroup`, `nox -s docs`, ruff and mypy, and
`python -m tests.docs_impact --worktree --body-file <body>`.

## 7. Documentation

* `docs/technical-reference/continuous-time-survival.md:117-123`: the underflow paragraph becomes
  the narrowed refusal, the replay outcome and the D4 count. `:150-158`: add the recurrence and
  why deep rows need it. `:126-129`: deep pairs take their own floor.
* `docs/technical-reference/validation-methods.md:2886-2890`: the refuter page names the old
  message and says "No roadmap item changes that floor". Reword it to the received-arm refusal.
* `docs/technical-reference/method-evidence/continuous-survival-variance.md:136-139`: r4272.
* `tests/studies/refuter_calibration_continuous_survival.py:40-45` docstring.
* Committed run records (`pilot-diagnosis.md`, the refuter `README.md` results) describe past runs.
  Leave them, and amend them at their next regeneration.

## 8. Follow-on for X131

Prototype (`proto.py`, run on the branch): it monkeypatches (a) and (c) and switches the guard
off; `reach` is left on its slow exact-overflow fallback. It ran over all 36 D4 replicates the
declared run lost (7, 9, 12, 85, ..., 923; `sweep.txt` beside it):

* **36 of 36 fit, converge in 2 to 5 steps (mean 3.4), and give finite standard errors**, with
  `-W error::RuntimeWarning` and 4 to 9 s per fit.
* The survival PIT rejects at 0.05 in 34 of 36. The two that do not are r7 (p = 0.072) and r159
  (p = 0.078). D4 survival is a power reading, so recovered fits are informative, not neutral:
  the run lost them because the extrapolation that makes the hazard model misfit also
  underflows S.

This also confirms §1: with the guard off and no other change, r7 returns NaN standard errors
after 0 steps.

The X131 study then reruns:

1. X131's declared run at `703e410d` is void for D4 (failure bound exceeded, 36 > 10). After PR 1
   lands, rebase `claude/x131-declared` onto it. The only conflict is the guard block in
   `_initial` (*branch* `engine.py:1640-1660`); the PIT readers need no change.
2. Write a **fresh declaration** at the rebased commit. It changes nothing in the design: cells,
   seeds, streams and gates stay as they are. It names the engine fix as the reason, and
   pre-states that every non-D4 cell must reproduce the committed run's readings exactly. By §5
   they are byte-identical, which is a free falsifiable check of the no-change claim.
3. Rerun in full. The declared run took two shards of about 7,100 to 7,400 s wall on 4 cores
   (`manifest.json`), so plan on about 4 h wall on two machines, or about 8 h on one. D4's 36
   recovered fits add under a minute. The D4 power gate (today 907/964, Wilson lower 0.924 ≥
   0.75) cannot fail from 36 added fits; the prototype predicts 941/1000. The failure accounting
   goes from 36 to 0 or near 0.

## 9. Open questions

None remain open. The row thread's decisions below settle rev 1's four, and review 1 amended
decisions 1, 2 and 4. One residual risk is for the owner: if the bootstrap screening (§5) finds
many affected fits, the targeted reruns of the bootstrap studies may approach the cost of a
complete rerun. The rule in that case is the one in `band_rerun.py`: a complete rerun replaces a
targeted route, never a deferral.

## 10. Order of work

1. **PR 1 (this plan):** §2-§7. The witnesses W1-W6 and the mutation controls M1-M7, then the
   implementation, then the fast suite and `nox -s docs`.
2. **PR 1, evidence:** the A/B replay (base side from an export of main), then the bootstrap
   screening, then the targeted reruns of the moved keys (primary studies, refuter trial,
   bootstrap fits), then the docs that quote the moved counts. All of this lands with or directly
   after the code, within the row.
3. **PR 2 (separate follow-on, from this row): the continuous longitudinal engine's guard**
   (`_longitudinal_targeting.py:267-268`, `np.where(survival > 0, z, visit_value[p])`). It needs
   its own witness: a subnormal-positive S whose `z` loses its digits, and an S = 0 whose reverse
   sum is nonzero. It needs its own mutation control and its own A/B replay over the
   `continuous_time_longitudinal` study. Kept out of PR 1 so PR 1's replay is attributable to one
   change.
4. **X131:** rebase, fresh declaration, full rerun (§8).
5. Effort: PR 1 code and tests about 1 to 1.5 days. Replay about half a day of compute. Bootstrap
   screening and reruns: see §5. PR 2 about 1 day. X131 rerun 4 to 8 h of compute plus review.

## Row thread decisions on the open questions (2026-12-02; amended after review 1)

1. No experimental label. The recurrence is an exact rewrite of the same quotient, and the X131
   rerun reads D4 at the fixed commit; a label needs evidence of a problem, not its absence.
   *Amended:* add the cheap observability field `record.survival_underflow_share` (one float, no
   memory cost). No label or warning reads it.
2. *Replaced (review 1, major 2):* do not wait for the replay to decide. The moved records get
   targeted reruns within this fix: the four primary-study fits, the refuter trial, and every
   bootstrap fit the enumeration and screening name (§5). The replay is the unchanged-path
   evidence for the targeted route. A replay miss forces a complete rerun of that study.
3. Keep 1e-250: it is a floating-point floor, not a statistical threshold.
4. *Replaced (review 1):* `_longitudinal_targeting.py:267-268` is a different silent defect (a
   `where` guard, not a refusal). It is fixed in a separate follow-on PR 2 from this row, with its
   own witness and replay (§10), not in PR 1.

## Review 1 remediation

| finding | action |
| --- | --- |
| Major 1: the walk does not protect the own-time S that guard (d) protects | §2(f): `trial` flags a deep-at-received-arm pair low when its S at its own time falls below `min(1e-8, initial)`; `run_walk` carries `own_time_floor`; §3 rows for `trial` and `run_walk`; §4 item 4; witness W6, mutation M6. Restricted to deep pairs, so fits that run today stay bit for bit |
| Major 2: targeted reruns now, not deferral | §5 rewritten: the moved keys get targeted reruns under `testing-strategy.md:190-202`, condition by condition, with `band_rerun.py` as the precedent; the replay is the unchanged-path evidence; the four withheld bootstrap fits were refitted and their failed refits enumerated by reason; a screening pass names the remaining bootstrap keys before any replacement fit; costs given. Row decision 2 replaced |
| Major 3: M1 too weak | W1 now has three causes with independently varying jumps; M1a-M1f add a factor of 1, an off-by-one, a cause's own 1 − dΛ_j, deep rows by `S[..., 0]`, deep rows from the wrong arm, and a reduced-grid restricted-mean case (W1r) |
| Minor: off-by-one at the event time | W5(i) refuses when S crosses 1e-250 exactly at the own time; W5(ii) runs when it crosses one grid time later; M3 covers both directions |
| Minor: memory | `conditional_risk` takes the arm's jumps as a view and sums causes over deep rows only; the `_memory.py:224-227` claim is kept true (§3, memory paragraph) |
| Minor: (e) turns silent-NaN fits into refusals | stated in §2(e); every committed continuous-time record checked: 0 non-finite estimates or standard errors |
| Minor: replay spread | the seven jump-bound-recovered `v3_half_n` fits added as `JUMP_BOUND_RECOVERED` |
| Open question 4: longitudinal guard | a separate PR 2 with its own witness and replay (§10); §3 row and row decision 4 updated |
| Nit: `ratio[deep][num == 0] = 0` writes to a copy | §2(c) gives the index-set and `np.divide(where=)` form; M7 catches chained indexing |
| Nit: `own_floor` None with neither bounded nor deep pairs | §3 `run_walk` and `engine.py:1738` rows; checked in M4 |
| Nit: `survival_underflow_share` | added to the record (§3), observability only; row decision 1 amended |

## Review 2 remediation

| finding | action |
| --- | --- |
| (1) memory: f from `np.ones((d, G))` minus `jumps[l][idx]` per cause | §3 `conditional_risk` row and memory paragraph: peak about 3·d·G |
| (2) `_martingale_block` broadcasting | deep mask over survival's batch shape, recurrence over the broadcast Q axis (§3); witness W2m with Q ≥ 2 |
| (3) `own_i = −1` | §2(f): the pair is skipped (S = 1) |
| (4) validate the screening harness first | §5: it must find 0, 34, 0, 7 on the four withheld fits, reproducing each refit's seed and index |
| (5) refuter trial history | §5 table: committed at `927379cf` on a jump ≥ 1, underflow only on main; `REFUTER_SPREAD` added to the replay |
| (6) runtimes | §5 targeted-rerun table: compare with the originals; investigate any unexplained gap |
| nits | one name `jumps`; `own_time_floor` None when empty; W6 asserts `trial`'s `low` |

## Implementation review remediation

| finding | action |
| --- | --- |
| Major 1: `reach`'s deep path had no witness (1e300 or a clamp at 0 passed) | W1r `test_the_overflow_bound_of_a_deep_row_is_exact`: `Walker.reach` against its inclusive quotient in decimal arithmetic, with mixed signs across causes so the bound stays above 0.1 on deep rows. Both mutations (R1 `quotient[deep] = 1e300`, R2 clamp at 0) now fail. W3 `test_the_block_walk_of_a_fit_with_deep_pairs_is_the_dense_walk`: `_continuous_dense_reference.py` learns deep pairs on its own (recurrence, residual ratio, log and own-time floors), and an engine fit with counterfactual deep pairs and a reduced grid walks as the dense walk does. W3 catches M7, not M1a: that fit holds its deep pairs on every step, so their quotient never reaches the result; the exact witnesses carry M1 |
| Major 2: targeted reruns inside the PR | `tests/studies/continuous_survival_underflow_rerun.py`: plan (keys from the committed failure records, baseline 249ed4ce9, every inherited artifact hashed against its manifest), fits through each study's own code with unaffected neighbours as replay witnesses (tolerance 1e-9, declared before fitting), splice and recompute with the fast suite's functions (`summarize`, `independent_performance_tests`, `truth_accounting`, `correct_performance`, the reported-cell and property summarizers). Results and the bootstrap leg in the PR body. Not done: installing the composites into `tests/canonical/` needs a generation mode and its validator in `test_method_evidence.py` (as `band_rerun` and `seed_repair` have) |
| Major 2: bootstrap screening harness | `tests/studies/continuous_survival_bootstrap_screen.py`, validated on this branch and on 249ed4ce9: 0, 34, 0, 7 underflow refits and 9, 0, 6, 0 no-cause-2 refusals; seeds, index hashes and underflow refits identical refit by refit between the two trees. The 410-core-hour pass waits on the owner's decision |
| Major 2: withheld bootstrap fits r2894 and r543 | rerun in full: 0 of 500 refits failed in each, so both bootstraps run; no verdict changes |
| Minor 3: post-condition gate | gated on a NaN survival of any pair, a bounded pair's included; `test_a_nan_jump_on_a_bounded_pair_gets_no_numerical_failure_message`; mutation M9 (gate on `undefined`) caught |
| Minor 4: memory model | measured with tracemalloc (J = 1, every row deep): `reach` peaks at 6.006 c G deep against 6.004 ordinary, the predictable block at the same peak deep or not (5, 13 and 25 b M at Q = 1, 3, 6), inside the existing terms. The model keeps its terms; `reach` frees the reverse sums before the recurrence; `test_the_deep_path_holds_no_more_than_the_memory_model_allows` holds both deep paths to the ordinary peak. A mutation that keeps the reverse sums alive (M8) does not raise the peak, so it is not a defect |
| Minor 5: refusal wording | the bound text says its pair count covers the fit, "refused or not" |
| Minor 6: off-main citation | the NPHc sentence is removed from `continuous-time-survival.md` |
| Minor 7: W6 retry and accepted state | the retry reads no pair low; `test_an_accepted_step_keeps_a_deep_pair_s_survival_at_its_own_time` (ten copies of the fixture). It found a defect: a zero step rounds near-one jumps by an ulp, which moved the log floor, so the walk only halved on a fit with a pair deep at its received arm. Fixed with a relative slack of 1e-6 (`DEEP_LOG_SLACK`); M6b (no deep floor in `trial`) now caught |
| Nit: PR body count | 13 of the original 13 fail on main; about 7 of them fail on the new signature, and the NaN-quotient, NaN-score and engine tests are the witnesses that fail by behaviour |
| Follow-up: install into the committed records | generation mode `targeted_underflow_rerun` (`install-plan`, `install-check`, `install` in the rerun module); plan `tests/canonical/underflow-rerun-plan.json` from the baseline; the control rebuilds every written artifact as committed, bytes in four studies and last-ulp library rounding in the two bootstrap performance tables; the six records installed, the bootstrap calibration, early-time and paired tables carried as baseline; the validator branch in `test_method_evidence` with five mutation controls caught; the evidence tables regenerated and the counts in the prose updated |

## Re-review remediation

| finding | action |
| --- | --- |
| Major 1: the bootstrap selection is the withheld fits only | both bootstrap composites' `replacement.reason` says the selection covers withheld fits and that a kept fit may have lost up to 1% of its refits, unidentified until the screen; both bootstrap evidence pages say so; the last paragraph of "Survivals that underflow" no longer claims every lost refit fits. The screen is the follow-up (`rows/X131/brief-bootstrap-screen.md`) |
| Minor 2: the gate's mutation controls as a test | `tests/unit/test_underflow_rerun.py` (tier `once`): every committed composite passes, and seven single-field mutations are refused (restamped field, baseline artifact, keys, carried receipt, record digest, an unclean producer with no note, a carried table re-owned), plus the carried-row digest moving with one row by 1e-12 |
| Minor 3: the replacement producer's clean state | the record's environment says `cleverly_worktree_clean: false` with the reason (the rerun module did not exist at 04f068f2e); the manifests' `replacement.producer` carry it; the gate refuses an unclean producer without a note. The plan was rewritten for the record's digest and the six records reinstalled from the baseline |
| Minor 4: §5's "every interval row is recomputed" | §5 now names the recomputed tables and the carried ones (3,198 and 998 fits) |
| Nit 5: the DataError gives a count | the sentence says it gives the number of such units |

