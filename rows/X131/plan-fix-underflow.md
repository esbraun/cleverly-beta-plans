# Fix plan: the continuous-time engine's survival-underflow refusal (found by X131)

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
the ratio to 0 where the numerator is 0 and divide elsewhere. On non-deep rows keep the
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

**Evaluation of the proposed direction (log S everywhere).** Carrying `log S = cumsum(log1p(−dΛ̃))`
for every row is sound for the floors and for the residual ratio, as `num · exp(−L)`. It has three
costs. (1) The quotient H still needs (a) or a segmented logsumexp, since log S spans −2,734.
(2) `exp(cumsum(log1p))` differs from `cumprod` in the last bits on every row of every fit. That
moves every plug-in by about 1e-16 relative. The ladder's accept/halve comparisons can then flip,
which changes step counts and moves estimates by up to the cutoff scale. Every continuous-time
study would then need regeneration. (3) It also needs a new (2, c, G) log array per block in the
memory model. Logs are used only where (d) and §3 need them: the deep pairs' floor, on the pair's
last value alone.

## 3. Every site that forms S, an S ratio, or divides by S

| site (main) | what it does | change |
| --- | --- | --- |
| `_targeting.py:20-40` module docstring | says both forms "need S in the normal range ... `engine.SURVIVAL_UNDERFLOW`" | rewrite: normal-range rows use the swapped sum; deep rows use the recurrence; the residual ratio divides only nonzero numerators |
| `_targeting.py:168-186` `curves` | `S = cumprod(1 − Σ dΛ)`, `F = cumsum(S(u⁻) dΛ)` | **none**. Values, not ratios; an underflowed S gives F increments of 0, which is correct |
| `_targeting.py:201-220` `conditional_risk` | `_after(W S(u⁻) dΛ_j) / S` | add a parameter `total` (the all-cause jumps, broadcastable). If no row is deep, return today's expression unchanged. Otherwise compute it under `np.errstate(invalid, divide="ignore")`, then overwrite the deep rows with (a): gather `x = W·dΛ_j` and `f = 1 − total` for the deep rows and run the loop over k from M−2 down to 0, writing H in place over x (shifted one slot), so the extra memory is 2·d·G floats (d ≤ c deep rows). Add a sibling `inclusive=True` result G_g = x_g + f_g H_g for `reach` |
| `_targeting.py:300` `evaluate_rows` | `ratio = Σ weighted / S` | (c): after the division, on deep rows only, `ratio[deep][num == 0] = 0`, with the zero mask taken before dividing (d·G booleans) |
| `_targeting.py:309-313` | `before · dΛ_j · ratio_before` | none. 0 × finite on deep rows; finite × finite elsewhere |
| `_targeting.py:409` `_direction` | `conditional_risk(survival, dlam[a, j], own)` | pass `total = dlam[a].sum(axis=0)`, computed once per arm |
| `_targeting.py:678-690` `_martingale_block` | `rho = S(u⁻)·w` (a value); `conditional_risk(...)` | `rho` unchanged; pass `total = dlam[a].sum(0)[rows][None]` |
| `_targeting.py:56-59` `WALK_SURVIVAL_FLOOR` comment | — | mention that deep pairs take their own floor on the log scale (§3 floor row) |
| `_chunked.py:412-415, 450-457` `_Walker.fresh/state` | `T.curves` per block and per replayed step | none |
| `_chunked.py:479-528` `_Walker.trial` | `low = survival[..., -1] < floor` | for pairs whose floor is their own *deep* floor (S = 0 in linear scale), compare `log S_end(candidate) < log S_end(initial)`, with `log S_end = Σ_m log1p(−total)` read for those pairs only ((2, c) work). Every other pair compares linearly, unchanged |
| `_chunked.py:530-609` `_Walker.reach` | `shared += total[:, ends] / before[:, ends]` (line 592), NaN → ∞ | deep rows: use `conditional_risk(..., inclusive=True)[:, ends]`. Today a deep row's NaN reads ∞, which forces the exact full-grid overflow check every pass. That is correct but slow (the prototype ran this way) |
| `_chunked.py:622-726` `run_walk` floor; `_initial_rows` `:833-858` | lowest S_end over pairs without their own floor; own pairs take `fmin(floor, own_last)` | the engine passes `own_floor = jump_bounded \| deep` (below). Each own pair keeps its initial S_end, and also its initial log S_end when deep. `_initial_rows` returns the finite flag of (e) |
| `_chunked.py:1007-1048` `bound_jumps` docstring | names the underflow refusal | reword (the refusal is now the received-arm one) |
| `engine.py:102-105` `SURVIVAL_UNDERFLOW` | the threshold, with its comment | moves to `_targeting` (the engine re-exports it; `tests/studies/refuter_calibration_continuous_survival.py:43` and `tests/unit/test_refuter_calibration_continuous_survival_design.py:72-73` name it); the comment becomes the received-arm meaning plus the dispatch threshold |
| `engine.py:1594-1595` | the guard | replace with (d): `rec = survival[A[lo:hi], rows, through[lo:hi]]`, `low_received += (rec < SURVIVAL_UNDERFLOW).sum()`; record `deep = survival[..., -1] < SURVIVAL_UNDERFLOW` into a `(2, n)` mask |
| `engine.py:1619-1630` | the message | the message of (d) |
| `engine.py:1667-1670`, `:1738` | `_Initial(jump_bounded=...)`, `run_walk(own_floor=initial.jump_bounded)` | add `_Initial.deep` (a mask, or None); pass `own_floor = jump_bounded \| deep`. Records `jump_bound_share` and `jump_bound_at_risk_share` keep reading `jump_bounded` |
| `engine.py:2052-2116` `_FitPlan.overflow` | full-grid S by padding, then `T._direction` | covered by `_direction`. Full-grid jumps are 0 at dropped times, so f = 1 there and H agrees with the kept grid |
| `engine.py:2206-2232` `_Predictable._flush` | `curves(dlam)` → `PredictableVariation.add` → `_martingale_block` | covered by `_martingale_block` |
| `engine.py:2341-2370` `_OffGrid.add` | `evaluate_rows` | covered by `evaluate_rows` |
| `engine.py:1067-1106` bootstrap; refute and subset refits; `truncation_curve` | refit through `fit`/`_initial`/`_target` | no own S code. Refits that refused on underflow now fit (see §5) |
| `result.py` support status | experimental when the jump bound acted | open question 1: a deep pair with no bounded cell |
| *branch* `engine.py:1586-1660` PIT/risk readers | `survival_before_time`, `survival_through_time` read S values from the cumprod; `risk_at_targets` sums S(u⁻) dΛ | **none**. They read values, not quotients, and the received arm through the own time is exactly what (d) keeps ≥ 1e-250. A row followed past u_M reads S(u_M), which (d) also covers (through = M−1). *branch* `_pit.py:242-264` uses 1 − S values only. `_pit.py:428` divides by the censoring retention, not S. Rebase note: the guard edit conflicts textually with the branch's block at *branch* `engine.py:1640-1660`; keep both |
| `src/cleverly/survival/_longitudinal_targeting.py:202, 249, 267, 428` | the continuous longitudinal engine's own `cumprod` and `_after(weighted) / survival` | out of scope; the same pattern. File a follow-up to check whether that engine can meet a deep row and what guards it |
| `tests/unit/_continuous_dense_reference.py:65` | a frozen copy of `conditional_risk` that the blocked walk is compared against | mirror the new signature and the deep path, or the dense/blocked comparisons on the new witnesses diverge |

**Memory model (`_memory.py`).** The deep work runs after the ordinary expression has released
its increment and reverse-sum temporaries (2·c·G floats). It writes into the quotient's rows and
holds x and f for the deep rows: 2·d·G floats with d ≤ c. The peak of `_direction`
(`_memory.py:221-231`, `16 J cG + 32 cG`) therefore does not move. The same holds for the
`reach` term (`:243-246`), the overflow run (`:250-252`) and `_variation`'s quotient term
(`:306-310`). The residual-ratio zero mask is d·G bytes, below one float column of the score's
`48 cG`. The floor's log values are (2, c). No coefficient changes, so the memory section of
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
   lower than the initial fit did.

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

| study (canonical dir) | fit(s) | record today |
| --- | --- | --- |
| `continuous_survival_variance` | `v3_half_n` r4272 | `failures.csv` row 5 |
| `continuous_survival_functionals` | `functionals_cf_1k` r10023 | failure (refuses on underflow since the jump bound) |
| `continuous_survival` (reported cells) | `positivity_4k` r283, r292 | reported-replicate failures |
| `refuter_calibration_continuous_survival` | one size trial, subset refit 8 (`README.md:62-67`) | 599 of 600 trials |
| `continuous_survival_bootstrap`, `..._cross_fitted` | bootstrap refits that refused on underflow, inside fits that run (`pilot-diagnosis.md:141`: `positivity_4k` r283 was one at the pilot) | intervals and `failed_refits`, unknown count |
| `survival_calibration_continuous` (*branch*, X131) | 36 D4 fits | `property-failures.csv`, failure bound exceeded |

**Handling under CLAUDE.md.** This change is result-determining for exactly those fits and neutral
for every other one. `provenance-revisions.md` is not the instrument: it covers only container and
R-runner hashes, Python module hashes are not gated (`method-benchmarking.md:634, 651-654`), and
no reference source changes. So declare nothing there, and rewrite no hash. Follow the jump-bound
precedent (`continuous-time-survival.md:117-123`, `method-evidence/continuous-survival-variance.md:132-139`):

1. Add `tests/studies/continuous_survival_underflow_replay.py`, modelled on
   `tests/studies/continuous_survival_jump_bound_replay.py`, which has the same `run A|B` and
   `compare` at `rtol 0`. Its keys:
   * `MOVED`: the five refused fits above, plus the refuter trial;
   * the replay's spread of about 40 replicates per primary cell of the four studies, plus six
     per reported cell;
   * a bootstrap leg: every committed bootstrap fit with `failed_refits > 0`. If there are more
     than about 20, take a seeded sample, since each costs about 1,900 s. The leg compares
     `bootstrap_failures` reasons and intervals.

   Expected: all spread fits identical at `rtol 0`, every `MOVED` fit "refused before, fit now",
   and bootstrap fits changed only where a failed refit's reason was the underflow.
2. Record the outcome where the jump bound recorded its own: `continuous-time-survival.md` (the
   underflow paragraph) and the variance method-evidence page (r4272).
3. **Regeneration.** The fast suite recomputes verdicts from committed artifacts. Those artifacts
   do not change, so nothing fails. The four primary studies' committed results are stale for at
   most one or two fits each; none sits near a gate. Regenerate nothing now; the next scheduled
   regeneration of each picks the fit up. The open exception is the bootstrap studies, if the
   replay shows a changed interval or withheld decision (open question 2). `tests/unit/test_planned_fits_refit.py`
   and the blocks tests' byte-identity checks (`GOLDEN` and `_bitwise` in
   `tests/unit/test_continuous_survival_blocks.py`) refit ordinary fixtures, so they must pass
   unchanged. That is part of the exactness check.

## 6. Tests

All fast and in existing tiers unless marked. The new unit module joins the continuous-survival
tier list in `tests/tiers.py` and the `tests/docs_map.py` area of the engine.

**Witnesses that fail on main:**

* W1 (unit, `tests/unit/test_continuous_survival.py`): a synthetic (2, 2, n = 3, M = 60) `dlam`.
  Unit 0 received arm 1. Its arm-0 jumps sum to 1 − 1e-8 at 40 times after an early stretch with
  total 0.3 per time, so S underflows to 0 by about m = 33 while H has many terms with f ≠ 1. Check
  `conditional_risk` and `_direction` against exact `Fraction` arithmetic (extend `_exact_quotient`,
  `:295-310`) at `rtol 1e-12`. Main returns NaN there.
* W2 (unit): `evaluate_rows` on the same arrays gives finite parts equal to a `Fraction`
  reference of the swapped score. Main gives NaN from 0/0 at `_targeting.py:300`.
* W3 (engine, `tests/unit/test_continuous_survival_blocks.py`): a `Wrapped` hazard learner that
  jumps by 30 per cause at the *counterfactual* arm of the rows with `w0 < −1.8`, and only there.
  Main raises "survival falls below". The fix gives finite estimates and standard errors,
  converged, with the bounded-pair warning. The blocked walk equals the dense reference
  (`_reference`, `_close`) at one block and at several blocks with a few kept (replay path), and
  `reach` reads finite values on the deep rows.
* W4 (study tier, not the fast suite, in the X131 properties test module): D4 r7 by
  `P._draw`/`P._fit_key` fits with finite standard errors. Prototype on all 36 refused D4 replicates:
  see §8.

**Deliberate-mutation controls:**

* M1: replace the recurrence factor f_{k+1} by 1, or by f_k (index off by one). W1's exact
  comparison fails. The witness uses totals of 0.3, so every factor is visible.
* M2: put the old guard back (grid end, both arms). W3 refuses, which shows the narrowed guard
  is what admits it.
* M3: narrow guard (d) to the grid end of the received arm instead of through the own time. A
  fixture whose received-arm S underflows only after the unit's own time (r7 has one such pair)
  refuses, and the fix fits it. A fixture whose received S underflows *before* the own time
  refuses under both, with message (d). This replaces `test_a_bounded_survival_that_underflows_is_refused`
  (`test_continuous_survival_blocks.py:1378-1388`): check that its rows reach the received arm at
  risk at more than 31 times. If not, move its spike to the received arm.
* M4: run the walk with `own_floor = jump_bounded` only on a deep, *unbounded* fixture (jumps of
  0.9 per time, no bound). The other pairs' floor drops to 0, which the test catches, as
  `test_a_bounded_pair_takes_its_own_walk_floor` (`:1341-1375`) does for bounded pairs.
* M5: remove the post-condition (e) and reintroduce an unconditional `/ survival` on deep rows.
  A W3 fit returns NaN standard errors silently, and the guarded build raises.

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

Sequence:

1. Land the fix on main (one PR: §2-§7, plus the replay record).
2. Rebase `claude/x131-declared` onto it. The only conflict is the guard block in `_initial`
   (*branch* `engine.py:1640-1660`). The PIT readers need no change.
3. X131's declared run at `703e410d` is void for D4 (failure bound exceeded, 36 > 10). Write a
   **fresh declaration** at the rebased commit. It changes nothing in the design: cells, seeds,
   streams and gates stay as they are. It names the engine fix as the reason, and can pre-state
   that every non-D4 cell must reproduce the committed run's readings exactly. By §5 they are
   byte-identical, which is a free falsifiable check of the no-change claim.
4. Rerun in full. The declared run took two shards of about 7,100 to 7,400 s wall on 4 cores
   (`manifest.json`), so plan on about 4 h wall on two machines, or about 8 h on one. D4's 36
   recovered fits add under a minute. The D4 power gate (today 907/964, Wilson lower 0.924 ≥
   0.75) cannot fail from 36 added fits. The prototype predicts 941/1000. The failure accounting goes from 36 to 0 or near 0.
5. Effort: implementation and tests about 1 day; replay about half a day of compute (the
   bootstrap leg dominates); the X131 rerun about 4 to 8 h of compute plus review.

## 9. Open questions

1. **Labelling a deep fit with no bounded cell.** In every observed case the deep pairs were
   jump-bounded, so the fit already reads experimental with a `PositivityWarning`. A deep pair
   without a bound (a cumulative hazard above about 575 from jumps below one) would read
   supported with no study gating it. Options: label it experimental with a reason, and add
   `record.survival_underflow_share`; or leave it, since the estimand and method are unchanged.
   Recommended: the label.
2. **The bootstrap studies.** If the replay shows that any committed bootstrap fit changes (an
   underflow-refused refit now kept), is a targeted regeneration of the affected cells required,
   or a documented note until the next regeneration? Each fit costs about 1,900 s.
3. Should the 1e-250 threshold of guard (d) stay, or be tied to g_min, since the ratio's numerator
   is at most 1/g_min? 1e-250 leaves headroom of about 1e58 and is the minimal change.
4. The continuous longitudinal engine (`_longitudinal_targeting.py:267`) has the same quotient.
   Should it be audited in this PR or in a follow-up?

## Row thread decisions on the open questions (2026-12-02)

1. No experimental label: the recurrence is an exact rewrite of the same quotient, and the
   X131 rerun reads D4 at the fixed commit. A label needs evidence of a problem, not its absence.
2. Replay first. If a committed bootstrap interval changes, regenerate that study's affected
   cells within this fix (fix within the row; statistical merit over cost).
3. Keep 1e-250: it is a floating-point floor, not a statistical threshold.
4. Audit `_longitudinal_targeting.py:267` in this fix; if it has the same defect, fix it here with
   its own witness.
