# Fix plan: survival underflow in the continuous longitudinal engine (X131, PR 2)

**Rev 1** (2026-12-03). This is the follow-on that `plan-fix-underflow.md` (rev 3) §10 item 3 scopes.
It uses that plan's structure, standards and evidence route. Base: `origin/main` at `628f41347`
(the merge of #986). Every `file:line` below is on that commit. This plan writes no library code.
The probe behind §6 is at
`/tmp/claude-0/-home-user/bb385749-af2c-5981-9eb2-5fbb5f6f7e19/scratchpad/probe2/probe.py`. It
monkeypatches the code and counts cells; it is not a patch.

## 1. The defect

Throughout, `L` is `src/cleverly/survival/_longitudinal_targeting.py`.

`L:249` forms the segment survival `S = cumprod(1 − Σ_e dE_e)` over the exits (deaths by cause,
then the visit, `L:8-12`). For each target p, `L:262-267` forms

    z = _after(S(u⁻) · g) / S,   g = dE_j · 1{u ≤ τ_p} + v^p_v · dE_v,

which is `Z^p_k(u_k) = Σ_{s>k} g_s S(u_{s−1}) / S(u_k)` (`L:19-23`). Then `L:269` sets
`values[p] = np.where(S > 0, z, visit_value[p])`. The guard was written for a *certain* exit
(`L:24-26`): at a scheduled visit (`longitudinal.py:1191-1199` keeps `dV = 1`) the "none" outcome
has probability zero, and the guard makes the visit term vanish row by row.
`test_survival_guard` (`tests/unit/test_continuous_longitudinal_exact.py:192-210`) and
`test_x70_agreement_needs_the_guard` (`:834-854`) hold that convention, and it must stay.

The guard cannot tell a certain exit from underflow:

* **S underflows to 0 with every factor positive.** The guard substitutes `v^p_v(u)`: 0 at a
  node with no visit exit, and `F^ν_j(τ | u)` otherwise. The true quotient is a conditional risk
  in [0, 1], unrelated to either value. The result is silently wrong. It is never NaN.
* **S is subnormal and positive.** z is finite, but numerator and denominator have lost digits.
  At S ≈ 1e-320 only about 3 significant digits remain.

`node_direction` has the same shape for the continuation's bins (`L:364-373`):
`rest = np.where(bin_survival > 0, later / bin_survival, 0.0)` at `L:371`. Here `bin_survival` is
`cumprod(1 − Σ_l λ_l)` over the B bins (`L:202`), and `rest_b = Σ_{b'>b, b' ≤ τ_bin} λ_j(b')
S(b'−1)/S(b)`.

**Every other division and survival in the engine and its callers was checked:**

| site | what it does | verdict |
| --- | --- | --- |
| `L:187-203` `continuation_curves` | `S_bin`, `ν = S_bin(b⁻) λ` | values only, no change |
| `L:266` `start[:, p] = weighted.sum(axis=1)` | `Z^p_k(s_k)`, with S = 1 at entry | a value: a term below 1e-308 is that small in truth. No change |
| `L:273-314` `node_scores` | `h · (own − Z · total_residual)`, plus `h · (Z_{k+1} − F^ν)` | **consumer** of `values`. No division by S |
| `L:340-356` `node_direction`, exits part | `weight · (own − Σ_p v_p Z_p)` | **consumer** of `values`. No division |
| `L:406-439` `soft_outcome` | `S(u⁻) · dE` and `S(u⁻) dE_v · ν` | values only, no change |
| `L:442-458` `node_rows` | calls `node_curves` and returns `start` | covered by `node_curves` |
| `L:568-655` `walk_node` | accepts a trial only when its length is finite (`L:643`) | no survival floor. None is needed (§3) |
| `longitudinal.py:309-324` `floored_weight`, `:1112`, `:1207`, `:1731-1734` | `1 / max(π S_c, δ)`: the censoring retention, floored | not the event survival. Out of scope |
| `_longitudinal_nuisance.py:637-646` `ContinuationModel.fit` | `p / (ρ − earlier)`, where ρ = `1 − cumsum(labels)` is guarded at `> 1e-15` | a survival formed by subtraction, not a product limit. It cannot underflow, and the guard drops a row of weight about 0 on purpose. Out of scope |

So only two quotients are affected: `L:267-269` and `L:370-371`.

## 2. The identities

Write f_s = 1 − Σ_e dE_e(u_s) = S(u_s)/S(u_{s−1}). This is the factor `L:249` multiplies, and
it is ≤ 1. Every term of Z carries `S(u_{s−1})/S(u_k) = f_{k+1} · S(u_{s−1})/S(u_{k+1})`, so

    Z^p_k(u_k) = g_{k+1} + f_{k+1} · Z^p_k(u_{k+1}),    Z(u_{M−1}) = 0.

This is #986's identity with x = g. `tail_ratio` (`_targeting.py:235-268`) computes the inclusive
form `G(u_k) = x_k + f_k G(u_{k+1})`, so **`Z(u_k) = G(u_{k+1})` for x = g**, the same shift
`conditional_risk` makes (`_targeting.py:304-307`). The recurrence holds no S. Because
0 ≤ g ≤ 1 − f, it keeps Z in [0, 1].

For the bins, with f_b = 1 − Σ_l λ_l(b) and x_b = λ_j(b) · 1{b ≤ τ_bin}: `rest_b = G(b+1)`.

**`tail_ratio` can be reused unchanged.** Its `jumps` argument is `(J, ..., M)` with an `index`
from `np.nonzero`. For the exits, `jumps = state.exits` `(E, c, M)` and `index = (rows,)`. For the
bins, `jumps = lam` `(J, c, U, B)` and `index = np.nonzero(deep_cu)` over `(c, U)`. It forms its
factor by adding `jumps[0][index] + jumps[1][index] + …` in order and then subtracting from 1. That
is the order in which `exits.sum(axis=0)` (`L:249`) and `lam.sum(axis=0)` (`L:202`) reduce the
leading axis, so the factor has the survival's own bits. Test E2 checks this.

## 3. Is a refusal needed? No

In #986 a guard remained because the point-treatment score divides a nonzero residual by S at
the received arm (the residual ratio, `_targeting.py:35-38`). The longitudinal score has no such
factor. The clever covariate is `v_e − Z` (`L:26`), and its weight is the slot weight
`h̃ = 1/max(π S_c, δ)` (`longitudinal.py:309-324`). That weight is the censoring and treatment
mechanism, already floored, and not the event survival. Once Z comes from the recurrence, no
expression in `L` or its callers divides by a product-limit S_k. So the plan needs no refusal,
no own-time check and no walk floor, and the engine keeps refusing nothing. Today it has no
survival refusal at all (`grep SURVIVAL_UNDERFLOW` finds nothing in `longitudinal.py`).

The defect matters where `values` is consumed:

* **Results.** `node_scores` reads Z at cells where a following row is at risk (`Y = 1`,
  `h ≠ 0`, `L:299, 305`). An underflowed S there means the walk solves a wrong score equation.
* **Direction only.** `node_direction` reads Z at every cell after the row's visit (`L:356`). At
  cells where S < 1e-250 and the row is not at risk, Z only tilts exits whose mass is below
  1e-250. The tilted bits can still feed back into later values.

## 4. Approach: change only the non-certain deep cells, keep everything else bit for bit

**(a) Certain cells.** A cell is *certain* when f_s ≤ `CERTAIN_EXIT` at that cell or at any
earlier cell of the row: `np.maximum.accumulate(f <= CERTAIN_EXIT, axis=-1)`. The threshold
cannot be `f == 0`. Measured with `tilt_jumps` on 10⁶ cells summing to exactly 1 (J = 3 plus the
visit), the f of a scheduled-visit cell after one tilt is 0 in 53% of cells, positive in 30% and
negative in 17%, with |f| ≤ 8.9e-16 = 2⁻⁵⁰. Before any tilt it is always exactly 0 (`s + fl(1 − s)
= 1`). Today, after the first step, a positive residue makes S tiny and positive, and the
"as-if" quotient z is used, not `v_v`. After about 16 such columns, which a law with daily
scheduled visits reaches within τ = 30, S underflows *with every factor positive*. A rule of
`f ≤ 0` would then send those cells to the recurrence and change the X70 agreement fits'
bits. Proposal: `CERTAIN_EXIT = 2.0**-48` (about 3.6e-15, four times the largest residue
measured). It is a private constant in `L`, with a comment that gives this measurement. It sits far below
`JUMP_BOUND = 1e-8` (`_chunked.py:68`), so a bounded death cell (f ≈ 1e-8) is not certain. The
one corner it misclassifies is listed in Open questions 2.

**(b) Dispatch.** In `node_curves`, after the existing loop:

1. Take `rows = np.flatnonzero(S[:, -1] < SURVIVAL_UNDERFLOW)` (`_targeting.deep_rows`,
   `_targeting.py:219-232`). If it is empty, return today's arrays **untouched**. Every row with
   S(u_M) ≥ 1e-250 has S ≥ 1e-250 everywhere, because |S| does not increase.
2. For those rows only, form `f = 1 − exits[:, rows].sum(axis=0)` and the certain mask, and
   take `deep = (S[rows] < SURVIVAL_UNDERFLOW) & ~certain`. If no entry of `deep` is true (rows
   whose S reached 0 only through certain exits: every certain-visit law today), return
   today's arrays untouched.
3. Let `idx` be the rows with any deep cell. For each p, build
   `x = gain[idx]`, a fresh `(d, M)` array (rebuild `gain` from the loop's expression or keep
   it), call `G = tail_ratio(x, exits, (idx,))`, shift it (`G[:, :-1] = G[:, 1:]`,
   `G[:, -1] = 0`), and write `values[p][idx] = np.where(deep[idx], G, values[p][idx])`. Use an
   index set and no chained indexing (#986's M7). Cells with S ≥ 1e-250 keep z, and certain
   cells keep today's `where(S > 0, z, v_v)`, bit for bit.

In `node_direction` (`L:367-373`), make the same three steps over `(c, U)` with `bin_survival`,
`lam` and x = `lam[cause] · inside`. The existing `rest` is kept where the bins are not deep or
are certain.

The bins can only be deep with B ≥ 16 target times. A positive factor is at least 2⁻⁵³, and
(2⁻⁵³)¹⁵ ≈ 1e-239 > 1e-250. The registered study has B = 3, so this branch matters only for
users with many target times. It costs nothing when it does not run, and fixing it keeps the
two quotients alike.

**(c) Why `SURVIVAL_UNDERFLOW` and not `finfo.tiny`.** With S ≥ 1e-250 the subnormal rounding of
the numerator's terms puts an absolute error of at most M · 2⁻¹⁰⁷⁵ / 1e-250 < 1e-70 into z, so
today's z is exact there to double precision. The same constant as #986 keeps one meaning,
"the threshold where a quotient over S is replaced by its recurrence", across both engines.
Update the comment at `_targeting.py:74-79` to say the constant is shared.

**(d) Cost.** The deep path runs only on blocks that have a non-certain deep cell. It runs
O(M) Python iterations per target over d rows, about 6 · M · 3 µs ≈ 40 ms per block call at
M = 2,000. Memory is x and `tail_ratio`'s factor, 2 · d · M floats per target, against
`longitudinal_peak_bytes`' `6 · block_cells` working term (`_memory.py:692-693`). There
`block_cells ≥ P · E · c · M`, so the term holds the extra arrays with room left. No coefficient
changes.

**(e) Observability (parity with #986's row decision 1).** Add
`ContinuousLongitudinalRecord.survival_underflow_share`
(`longitudinal.py:~140-220`, built at `:1646-1670`): the share of node rows, at the initial
pass, with a non-certain deep cell. It is one integer per node from the mask that step 2 already
builds, and no label or warning reads it. The next regeneration then records whether any fit
came near the threshold. See Open questions 3.

## 5. Bit-identity claim

* **A fit in which no node row has a non-certain cell with S < 1e-250, at any state the walk
  evaluates, is bit-identical.** Step (b)1 or (b)2 returns today's arrays, and every expression
  on that path is the same text.
* **A fit with such a cell** changes on those cells by construction. Through the direction it
  can also change later states, and with them the bits of normal cells near the boundary: a
  normal cell's z sums `S(u_{s−1}) g_s` over deep cells s too. That is the fix, not a rounding
  side effect. It is "same estimand, correct value" where the row is at risk, and an immaterial
  convention elsewhere.
* **Certain-visit fits stay identical** (`test_x70_agreement_*`, `test_survival_guard`,
  `test_visit_term`'s control). Every cell after a certain cell keeps today's expression,
  including the rounding-dependent choice between z and `v_v`.

## 6. Committed results: what can move

Only `continuous_time_longitudinal` (`tests/studies/continuous_time_longitudinal.py`, records in
`tests/canonical/continuous_time_longitudinal/`) fits `ContinuousLongitudinalTMLE`. No other
study, refuter study or notebook does (`grep -rl ContinuousLongitudinalTMLE tests/studies docs`).

* **Refusals or NaN caused by this defect: 0, by construction.** The guard masks the defect
  without refusing and without producing NaN. The records agree: `replicates.parquet` (153,582
  rows) holds 0 non-finite `estimate` or `std_error` values, and `failures.csv` has one failure,
  `cont_cf` r936, a scikit-learn one-class `ValueError` unrelated to this defect.
  `targeting-readings.csv` reports `mean_jump_bound_share = mean_visit_bound_share = 0` in both
  cells, so no fit's initial pass bounded any jump.
* **Probe** (`probe2/probe.py`). It wraps `node_curves` on main and counts cells at every call,
  including every walk trial and every bin quotient:

| fit | node_curves calls | rows read | rows with S(u_M) < 1e-250 | non-certain deep cells | certain cells | smallest positive S | bin deep cells | seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `day_cf` r0 | 699 | 158,907 | 0 | 0 | 0 | 4.2e-4 | 0 | 23 |
| `day_cf` r1 | 488 | 148,022 | 0 | 0 | 0 | 6.3e-3 | 0 | 22 |
| `day_cf` r2 | 620 | 146,367 | 0 | 0 | 0 | 1.1e-2 | 0 | 22 |
| `cont_cf` r0 | 2,467 | 93,904 | 0 | 0 | 0 | 4.1e-3 | 0 | 118 |

The smallest survival is about 246 orders of magnitude above the threshold. Neither law has
scheduled visits. **Expected: no committed key moves, and no study is regenerated.** CLAUDE.md
regenerates only studies whose results the change can move, and the replay below is the
evidence that it moves none. No hash is rewritten. `provenance-revisions.md` is not involved,
because the container and R-runner hashes do not move and Python module hashes are not gated.

**The A/B replay.** Add `tests/studies/continuous_longitudinal_underflow_replay.py`, modelled on
`continuous_survival_underflow_replay.py`, with `run --write A|B --jobs` and `compare` at
`rtol 0`. It reuses `continuous_survival_jump_bound_replay.compare` and `COLUMNS`, which are
generic over (study, scenario, replicate, estimand). Its keys are:

* the spread: 40 replicates spread over each primary cell (`day_cf`, `cont_cf`) through the
  study's own `draw_scenario`/`fit`, so `cont_cf` r936 shows as "failing on both";
* the secondary fits of this engine (`mechanism_correct`, `outcome_correct`, `both_wrong`) inside
  10 of those `day_cf` replicates, through `_secondary`. `ltmle_daily` is the X70 engine and is
  left out;
* on each side, per fit, the smallest node survival and the count of non-certain deep cells,
  read by the probe's wrapper (exploratory code, so a monkeypatch is acceptable). This turns
  "no fit came near" into a recorded distribution.

Expected: every fit identical, and 0 deep cells on both sides. Cost per side: about
40 · 22 + 40 · 118 + 10 · (6 + 13 + 13) s ≈ 1.7 core-hours, roughly 30 min on 4 cores. **If any key
changes**, that study leaves the result-neutral route. Name the moved keys, then either make
a targeted rerun on the precedent of `continuous_survival_underflow_rerun.py` (plan, fit,
replay witnesses, splice, `install-check`) or rerun the study in full, as `band_rerun.py` rules.
A complete screen of every key costs about as much as a full rerun (about 145 core-hours for the
primary cells at the committed medians of 21 s and 141 s). It is not proposed; see Open
questions 1.

## 7. Tests

The new tests go in a new module, `tests/unit/test_continuous_longitudinal_underflow.py`. It is
library behaviour, so it runs on every interpreter: it is not listed in `tests/tiers.py`
`ONCE`, and it imports no study code. Its source is already covered by the docs_map area
"continuous-time treatment plans" (`tests/docs_map.py:611-621`). Exact references use
`Fraction` over the same doubles, as `_exact_quotient` does in `test_continuous_survival.py`.

**Witnesses that fail on main:**

* **W1 `node_curves`, underflow to 0.** A synthetic `NodeProblem`/`NodeState` with E = 3 (two
  death causes plus the visit), c = 5, M = 80 and P = 3, one target with τ < M − 1. Each exit is
  drawn independently and varies by cell. Row 0 has 35 cells, interleaved with ordinary ones,
  whose death jumps sum to 1 − 1e-8 (the bounded value), so S reaches exactly 0 near m = 33
  while later cells carry g > 0 and f ≠ 1. Check against the exact Z at `rtol 1e-12`. On main,
  row 0 reads `visit_value` (0 or `F^ν`) where the truth is O(0.1).
* **W1s, subnormal S.** Row 1 is tuned so that S at one cell is about 1e-319 with every factor
  positive, and so that Z there is O(0.1). Main's z is off by about 1e-4 relative, against
  `rtol 1e-12`.
* **W1c, certain-cell control.** Row 2 has a scheduled column (`dV = 1`, f exactly 0), and row 3
  is the same row after one `tilt_jumps` step, with residue f = +ε. Both must equal main's output
  **byte for byte** at every cell. A frozen copy of main's `node_curves` sits in the test module
  as the reference. Row 4 is ordinary.
* **W2 `node_scores` and `node_direction` (exits).** On W1's arrays, rows 0 and 1 are at risk and
  following at their deep cells. The score parts and the exit direction equal the exact values,
  and main's differ at O(0.1).
* **W1b, bins.** `node_direction` with `n_bins = 24`, U = 2, and bin hazards whose total is
  1 − 2⁻⁴⁶ in 22 bins with varying causes, so `bin_survival` underflows with every factor
  positive. `rest` equals the exact value. On main it reads 0.
* **W3, an exact law (engine level).** A variant of `point_law`
  (`tests/discrete_law_continuous_longitudinal.py`) with a death intensity near 1 at many grid
  times for one stratum, so the saturated fit's segment survival underflows while some units are
  at risk. `exact_errors` (`tests/unit/_continuous_longitudinal_support.py`) must give
  `psi` and `ic` errors below 1e-10 against the g-formula and the Gateaux derivative. Main fails.
  If no exact law reaches 1e-250 at a feasible size (Open questions 4), the fallback is a
  wrapped hazard learner with the probe's counting assertion, plus the W2 identities on the
  engine's own `_Parts`.

**Deliberate-mutation controls**, each of which must make a named test fail:

* M1a: factor f replaced by 1 in the recurrence. W1 fails.
* M1b: off by one (`Z(u_k) = G(u_k)`, no shift). W1 fails.
* M1c: factor from the deaths only, without the visit exit. W1 fails, since W1's visit exits
  are nonzero at deep cells.
* M1d: x without the mask `1{u ≤ τ}`. W1 fails on the target with τ < M − 1.
* M1e: deep rows taken from `S[:, 0]`. The deep path never runs, so W1 and W1s fail.
* M2a: the certain mask is `f == 0` (or `f <= 0`) in place of `f <= CERTAIN_EXIT`. W1c row 3
  fails byte identity.
* M2b: certain cells sent to the recurrence (no certain mask). W1c fails, and so do
  `test_survival_guard` and `test_x70_agreement_on_law_m` (`test_continuous_longitudinal_exact.py:192, 779`).
* M2c: the mask is not cumulative (only the certain cell itself). W1c fails on the cells after
  the scheduled column.
* M3a and M3b on the bins: factor 1, and off by one. W1b fails.
* M4: chained indexing (`values[p][idx][deep] = …`). W1 fails, because the write lands on a copy.

**Exactness on ordinary fits:**

* E1: a property test over random ordinary inputs (S ≥ 1e-200), with and without certain
  columns, exact and tilted. The new `node_curves` and `node_direction` equal the frozen main
  copies by `tobytes()`, and a monkeypatched sentinel on `tail_ratio` shows the deep path never
  ran.
* E2: the deep path, forced on ordinary non-certain rows through a private switch, agrees with
  main at `rtol 1e-12`, and its factor equals `1 − exits.sum(axis=0)` bit for bit.
* E3: `test_continuous_longitudinal_exact.py`, `test_continuous_longitudinal.py`,
  `test_continuous_longitudinal_design.py`, `test_planned_fits_refit.py` and the longitudinal
  memory tests pass unmodified.

Gates before handoff: `pytest -q -n auto --dist loadgroup`, ruff and mypy, `nox -s docs`, and
`python -m tests.docs_impact --worktree --body-file <body>`.

## 8. Documentation

* `L:19-26` module docstring: the guard paragraph becomes two cases, a certain exit (the
  guard, kept) and an underflowed survival (the recurrence, with its identity). Add one sentence
  on why no refusal is needed. `L:217` (`_Parts.values` comment) changes to match.
* `docs/technical-reference/continuous-time-longitudinal.md:99-105`: the same two cases, the
  recurrence, the `CERTAIN_EXIT` rule, and "no division by S remains, so the engine refuses
  nothing on underflow". Name the witness module.
* `docs/technical-reference/index.md:56`: append "and the survival-underflow witnesses in
  `tests/unit/test_continuous_longitudinal_underflow.py`".
* `_targeting.py:74-79`: the `SURVIVAL_UNDERFLOW` comment names both engines.
  `_targeting.py:235-245`: `tail_ratio`'s docstring names its second caller.
* `continuous-time-survival.md` §"Survivals that underflow" (`:140-185`): `docs_impact` lists it
  through the `survival/*` glob (`tests/docs_map.py:601`). Add one cross-reference sentence, or
  waive it with the reason that the point-treatment engine is unchanged.
* `method-evidence/continuous-time-longitudinal.md`: no change, unless the replay moves a key.

## 9. Order of work and cost

1. Witnesses W1-W3 and the mutation controls, failing on main.
2. Implementation (§4), then E1-E3, the fast suite and `nox -s docs`. About 1 day.
3. A/B replay: the base side from an export of `628f41347`, the B side from the branch. About
   1.7 core-hours per side. Results go in the PR body.
4. Only if the replay moves a key: a targeted or complete rerun (§6).

## 10. Open questions

1. **Complete screen or spread replay?** This plan treats the change as result-neutral for the
   study on four grounds. The deep path needs S < 1e-250, a cumulative exit hazard above about
   575 inside one segment. The probed fits sit at S ≥ 4e-4. No fit bounded a jump. The 80-fit
   replay will be identical at `rtol 0`. Screening all 6,399 primary keys plus the secondary fits
   would cost about as much as a full rerun (about 145 core-hours or more). Does the owner accept
   the spread? The recommendation is yes, with field §4(e) recording the margin at the next
   regeneration.
2. **The `CERTAIN_EXIT` corner.** A death cell bounded at 1 − 1e-8 together with a visit clipped
   at 1 − 1e-8 has f ≈ 1e-16. That is below the threshold, so it is read as certain and keeps
   today's expression. Accept this (it is no regression; both bounds acting in one cell is
   extreme), or use a structural certain flag carried from `_node_base` (`dV == 1` kept) through
   `NodeState`? A carried flag is exact but adds a `(c, M)` boolean to the state and to `tilt`.
3. **Add `survival_underflow_share` to `ContinuousLongitudinalRecord`?** It gives parity with
   #986 and costs one integer per node. It is a public record field, so the API docs and
   `test_documentation_api.py` list it. The recommendation is yes.
4. **Can an exact law reach the threshold?** W3 needs a `point_law` variant whose saturated
   segment survival underflows while a unit is still at risk. That takes about 32 cells with a
   death jump near 1 − 1e-8, so it may need a grid larger than the exact laws use today. If the
   exact g-formula machinery cannot do this at a feasible size, the fallback in §7 applies.
5. **A post-condition, as in #986 §2(e)?** With the fix, `values` is finite whenever the exits
   are finite. A NaN learner output still walks to an unconverged NaN fit silently: the trial
   check at `L:643` halves, and the initial pass is never checked. This predates the defect and
   is out of scope here. Should it become its own row?
