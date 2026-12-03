# Fix plan: survival underflow in the continuous longitudinal engine (X131, PR 2)

**Rev 3** (2026-12-03). Rev 3 adopts plan review 2
(`rows/X131/plan-fix-underflow-longitudinal-review-2.md`, verdict "amend, then implement"). It adds
the infinite-jump refusal of §4(g), and the coordinator's fix to `cox._clone` in §4(h). Rev 2
adopted review 1 and the owner's settlements of rev 1's five open questions. Both remediation
tables are at the end. Rev 1 is plans commit `360b9bbe`, and rev 2 is `c40b8126`.

This is the follow-on scoped in `plan-fix-underflow.md` (rev 3) §10 item 3. Base: `origin/main` at
`628f41347` (the merge of #986). Every `file:line` is on that commit, and this plan writes no
library code. `L` is `src/cleverly/survival/_longitudinal_targeting.py`. Two sets of scratch probes
back the claims, all monkeypatches and none of them a patch:

* `/tmp/claude-0/-home-user/bb385749-af2c-5981-9eb2-5fbb5f6f7e19/scratchpad/probe2/probe.py`
  counts cells during study fits.
* `/tmp/claude-0/-home-user/bb385749-af2c-5981-9eb2-5fbb5f6f7e19/scratchpad/probe3/` holds
  `pre.py`, the witness preconditions against main, and `nan.py`, the non-finite witness on main.

## 1. The defect

**Where it is.** `L:249` forms `S = cumprod(1 − Σ_e dE_e)` over the exits: the deaths by cause,
then the visit (`L:8-12`). For each target p, `L:262-267` computes
`z = _after(S(u⁻) · g) / S`, where `g = dE_j · 1{u ≤ τ_p} + v^p_v · dE_v`. That is
`Z^p_k(u_k) = Σ_{s>k} g_s S(u_{s−1}) / S(u_k)`. `L:269` then sets
`values[p] = where(S > 0, z, visit_value[p])`.

**What the guard is for.** It was written for a *certain* exit, a scheduled visit with `dV = 1`
(`longitudinal.py:1191-1199`). There the "none" outcome has probability zero, and the guard makes
the visit term vanish row by row. `test_survival_guard`
(`tests/unit/test_continuous_longitudinal_exact.py:192-210`) and
`test_x70_agreement_needs_the_guard` (`:834-854`) hold this convention, and it stays.

**What goes wrong.** The guard cannot tell a certain exit from underflow:

* **S reaches 0 with every factor positive.** The guard substitutes `v_v`, which is 0 or
  `F^ν_j(τ | u)`. The true value is a conditional risk in [0, 1]. The result is silently wrong,
  never NaN.
* **S is subnormal.** z keeps its finite value but loses digits: at S = 1e-319, main's error is
  4.8e-4 relative (`pre.py`).

**The bins.** `L:364-373` has the same shape for the continuation's bins:
`rest = where(bin_survival > 0, later / bin_survival, 0)` (`L:371`).

**Every other division was checked.** I searched `L`, `longitudinal.py`,
`_longitudinal_nuisance.py`, `_longitudinal_data.py`, `longitudinal_result.py` and
`longitudinal_diagnostics.py` for divisions and `cumprod`:

| site | verdict |
| --- | --- |
| `L:187-203` `continuation_curves`; `L:266` `start`; `L:406-439` `soft_outcome` | values, not quotients. No change |
| `L:273-314` `node_scores`; `L:340-356` the exit part of `node_direction` | **consumers** of `values`. Neither divides by S |
| `L:568-655` `walk_node` | no survival floor, and none is needed (§3) |
| `longitudinal.py:309-324, 1112, 1207, 1731-1734` | the floored censoring and treatment weight. Not the event survival |
| `_longitudinal_nuisance.py:637-646` `ContinuationModel.fit` | `ρ = 1 − cumsum(labels)` is formed by subtraction and guarded at 1e-15 on purpose. It cannot underflow |
| `longitudinal_result.py:1076` | the risk ratio divides by a risk, not by a survival |

So only `L:267-269` and `L:370-371` divide by a product-limit event survival.

## 2. The identities

Write `f_s = 1 − Σ_e dE_e(u_s) = S(u_s)/S(u_{s−1})`, with `|f| ≤ 1`.

**The exits.**

    Z(u_k) = g_{k+1} + f_{k+1} · Z(u_{k+1}),    Z(u_{M−1}) = 0.

`tail_ratio` (`_targeting.py:235-268`) computes `G(u_k) = x_k + f_k · G(u_{k+1})`. So
`Z(u_k) = G(u_{k+1})` with `x = g`, which is the shift `conditional_risk` makes
(`_targeting.py:304-307`). Because `0 ≤ g ≤ 1 − f`, Z stays in [0, 1].

**The bins.** `rest_b = G(b+1)` with `x_b = λ_j(b) · 1{b ≤ τ_bin}` and `f_b = 1 − Σ_l λ_l(b)`.

**Reuse.** `tail_ratio` is reused unchanged. For the exits, call it with `jumps = exits`
`(E, c, M)`. For the bins, call it with `jumps = lam` `(J, c, U, B)` and the `np.nonzero` index
over `(c, U)`. It adds `jumps[l][index]` in order, as `exits.sum(axis=0)` and `lam.sum(axis=0)`
reduce their leading axis, so its factor has the survival's own bits.

Those factor bits matter for the *accuracy* of the deep cells and for E2. They are not what keeps
non-deep cells bit-identical: non-deep cells never reach `tail_ratio`. Their identity comes from
§4's early returns and the unchanged `z` (nit 1).

## 3. No survival refusal is needed

In #986 a guard remained because the point-treatment score divides a nonzero residual by S. The
longitudinal score has no such factor. Its clever covariate is `v_e − Z`, and its weight is the
floored slot weight `1/max(π S_c, δ)` (`longitudinal.py:309-324`). Once Z comes from the
recurrence, nothing divides by a product-limit survival. So there is no survival refusal, no
own-time check and no walk floor. The non-finite check of §4(f) is a separate post-condition
(settlement 5).

Where the defect bites:

* **The result.** `node_scores` reads Z at cells where a following row is at risk (`L:299, 305`).
  A wrong Z there means the walk solves a wrong score equation.
* **The direction only.** Elsewhere, Z only tilts exits whose mass is below 1e-250 (`L:356`).

## 4. Approach

**(a) Certain cells (settlement 2).** A cell is *certain* when `f ≤ CERTAIN_EXIT = 2⁻⁴⁸` at it or
at any earlier cell of the row:

    certain = np.maximum.accumulate(f <= CERTAIN_EXIT, axis=-1)

`CERTAIN_EXIT` is a private constant in `L`. Its comment records the following facts.

* **No residue before a step.** A scheduled visit cell has f exactly 0 (`s + fl(1 − s) = 1`). An
  unwalked fit therefore has no residue. That includes the X70 agreement fits, which assert
  `step == 0` (`test_continuous_longitudinal_exact.py:802, 820`), so `f <= 0` would classify them
  exactly as 2⁻⁴⁸ does.
* **The residue grows with walked steps.**
  * After one `tilt_jumps` step (10⁶ cells, J = 3), f is 0 in 53% of cells, positive in 30% and
    negative in 17%, with |f| ≤ 8.9e-16.
  * Under repeated tilts (review 1, 10⁵ cells, increment sd 0.05), the largest |f| is 2.0e-15
    after 10 steps, 8.3e-15 after 100 and 5.8e-14 after 500.
  * The share of cells with f > 2⁻⁴⁸ is 0 after 10 steps, 0.7% after 100 and 13% after 500.
* **Why either classification changes no result materially.**
  * After a certain column, every cell has Y = 0: all rows at risk exit there.
  * At the certain cell itself, the total residual is f.
  * Later cells reach `soft_outcome` only with weight ≈ |f| · S_prev.
  * So a convention at a certain cell moves the estimate by O(|f|) ≤ 1e-13.
* **The reverse misclassification.** A non-structural learner cell with 0 < f ≤ 2⁻⁴⁸ leaves only
  *later deep* cells on the guard. Reaching those needs about 230 more orders of magnitude of
  survival loss.
* **Bounded cells stay non-certain.** 2⁻⁴⁸ is far below `JUMP_BOUND = 1e-8` (`_chunked.py:68`),
  so a bounded death cell is not certain.
* **One corner.** A cell where a bounded death and a clipped visit act together has f ≈ 1e-16.
  It reads as certain and keeps today's expression. That is no regression.

**(b) Dispatch.** A shared helper in `L` finds the deep cells from S and the exits:

    def underflow_cells(survival, jumps) -> (rows, deep)

1. **Candidate rows.** `rows = np.flatnonzero(survival[..., -1] < SURVIVAL_UNDERFLOW)`, as
   `_targeting.deep_rows` does (`_targeting.py:219-232`). A row at or above the threshold there is
   at or above it everywhere. If `rows` is empty, the helper returns nothing, and `node_curves`
   returns today's arrays untouched.
2. **Deep cells.** For those rows only, form `f = 1 − jumps[:, rows].sum(axis=0)` and the certain
   mask. Then `deep = (survival[rows] < SURVIVAL_UNDERFLOW) & ~certain`. If no cell is deep,
   return today's arrays. That covers every row whose survival reached 0 only through certain
   exits.
3. **Recurrence (`node_curves`).** The index spaces are spelled out (minor 3):

       sub = np.flatnonzero(deep.any(axis=1))   # positions within rows
       idx = rows[sub]                          # rows of the block

   * Stack `x` as `(P·|idx|, M)` from each target's `gain[idx]`, and tile the index.
   * Make **one** `tail_ratio` call for all targets (nit 2), then shift it
     (`G[:, :-1] = G[:, 1:]`, `G[:, -1] = 0`).
   * Per p, write `values[p][idx] = np.where(deep[sub], G_p, values[p][idx])`. `values[p]` is a
     view, and the index-set write lands on it; chained indexing would write to a copy (M4).
   * Non-deep cells keep `z`. Certain cells keep today's `where(S > 0, z, v_v)`.

**The bins.** `node_direction` (`L:367-373`) applies the same helper over `(c, U)`, using
`bin_survival` and `lam`, with `x = lam[cause] · inside`. A non-certain factor is above 2⁻⁴⁸,
and (2⁻⁴⁸)¹⁷ ≈ 1e-245 is still above the threshold. So bins can be deep only with B ≥ 18 target
times. The study has B = 3.

**(c) Threshold.** At S ≥ 1e-250, today's z is exact to double precision: the subnormal rounding
of its terms is at most M · 2⁻¹⁰⁷⁵ / 1e-250 < 1e-70. Reusing #986's constant keeps one meaning in
both engines. The comment at `_targeting.py:74-79` and `tail_ratio`'s docstring name the second
caller.

**(d) Cost.** The deep path runs only on blocks with a non-certain deep cell. It is one Python
loop over M per block call, about 3 µs × M ≈ 6 ms at M = 2,000. Its memory is `x` and the factor,
2 · P · d · M floats. The working term `6 · block_cells` (`_memory.py:692-693`) has
`block_cells ≥ P · E · c · M`, so it holds them. No coefficient changes.

**(e) `survival_underflow_share` (settlement 3, minor 5).**

* **What it is.** A new float on `ContinuousLongitudinalRecord` (`longitudinal.py:137-216`): the
  share of node rows whose *initial* exits hold a non-certain deep cell.
* **How it is computed.** In `_run`, from each `base.exits` through `underflow_cells`, in the
  existing per-node loop over `targeted.bases` (`:1623-1626`). It shares the loop's
  `total_rows`, and it threads no count through `node_curves`, `walk_node` or the block threads.
* **The bins do not count.** The continuation is not part of `base` and needs B ≥ 18. The field
  docstring says so.
* **Where it shows.** It is built at `:1646-1670` and added to
  `ContinuousLongitudinalResult.to_dict`'s record (`longitudinal_result.py:743-764`), matching
  `result.py:2070`. No label or warning reads it.
* **Not wired into the study.** The study copies record fields explicitly
  (`continuous_time_longitudinal.py:431-438`, `EXTRA_COLUMNS` `:708-716`), so a record field alone
  is never recorded at a regeneration. Rev 1's claim that it would be is dropped. The replay's
  per-fit minimum survival (§6) is the recorded margin (settlement 1).

**(f) Non-finite initial-pass check (settlement 5, major 4).**

* **Witness on main** (`nan.py`). `simulate_ct(300, 1)` is fitted cross-fitted (2 folds) with a
  treatment learner that returns NaN probabilities for three rows. It returns finite ψ, **every
  standard error NaN**, `converged=False` and 0 steps, with no exception. The NaN `p1` gives a NaN
  slot weight (`floored_weight`: `np.maximum(NaN, δ)` is NaN), so the score parts are NaN while
  `start` stays finite. An infinite censoring hazard ends here too: `np.clip` maps `inf` to 1,
  and the `inf − inf` tail of the jumps is NaN, so the slot weight is NaN while the exits stay
  finite. An infinite *cause or visit* cumulative hazard does **not** end here. Its jump tail is
  `inf − inf = NaN`, which this check exempts, so §4(g) refuses it first (review 2, major A).
* **Where.** In `_run`, right after `initial = self._pass(..., walk=False, bases=bases)` and
  `_influence(initial)` (`longitudinal.py:1595-1596`), before the covariance is formed from
  `curve0`.
* **Condition.** Exempt the fit when some `initial.walks[k].state` has a NaN exit or a NaN
  continuation hazard. A NaN-jump fit keeps walking, matching #986's `nan_jump` exemption
  (`_chunked.py:879-886`) and `docs/roadmap.md:805`. Otherwise, refuse when some node's
  `walks[k].parts` or `walks[k].start` is not finite. Count the offending node rows, not the units
  of `curve0`: one NaN makes ψ NaN, and with it every unit's curve.
* **Message.** `DataError`:

  > The initial fit of regime {r!r} gives a non-finite score at {k} node row(s) while no hazard
  > jump or continuation hazard is NaN. A learner returned a non-finite prediction: check the
  > predictions of the censoring hazard learner, the treatment learner and the continuation
  > learner.

* **Tests.**
  * The witness above, which on main returns silent NaN standard errors and with the fix raises.
  * A second witness with a censoring hazard learner whose cumulative hazard is infinite after
    a time.
  * A control: a NaN death hazard still walks and does not raise.
  * Mutation M6 deletes the check, and both witnesses fail.
  * The treatment witness subclasses `LogisticRegression`, and `sklearn.clone` keeps the
    subclass, so the override survives the fit (review 2, nit 2). Contrast `CoxHazard` in §4(h).
* **Evidence.** This turns silent NaN into a refusal. No committed result moves:
  * `replicates.parquet` and `longitudinal-rows.csv.gz` (153,582 rows each) hold 0 non-finite
    `estimate` or `std_error` values.
  * `secondary-rows.csv.gz` holds 254 non-finite `std_error` values. All 254 are `ltmle_daily`
    rows with `interval_refused = 1`, that is the X70 engine withholding an interval, not this
    engine.
  * The `mechanism_correct`, `outcome_correct` and `both_wrong` rows hold 0 non-finite values.

**(g) Infinite-jump refusal (review 2, major A).**

* **The gap.** `_jumps` differences the cumulative hazard (`longitudinal.py:1089-1095`). Where it
  turns infinite, the first jump is `inf` and every later one is `inf − inf = NaN`. `bound_jumps`
  leaves non-finite sums alone (`_chunked.py:1216-1218`). The visit exit `(1 − Σd)·dV` adds NaN
  wherever dV = 0. §4(f)'s NaN exemption would then fire, and the fit would walk to a silent
  NaN. Review 2 measured this: a cause hazard of `inf` after t = 12 on `simulate_ct(300, 1)`
  returned NaN ψ and NaN standard errors with no exception.
* **The fix.** The point engine's refusal (`engine.py:1608, 1633-1639`) moves into `_node_base`:
  * **Deaths.** After `bound_jumps` (`longitudinal.py:1164-1165`), `deaths.sum(axis=0) >= 1.0`
    can only be an infinite sum, because the bound has scaled every finite one below 1.
  * **Visit.** Check `np.isinf(dV)` on the raw visit jumps, before `dV >= 1` clips an infinite
    jump to 1 or `1 − δ` (`:1194-1198`) and leaves only its NaN tail.
  * Either raises the point engine's `DataError`, adapted: "An initial hazard fit puts an
    infinite hazard jump at some time, so the product-limit survival is not defined there and no
    bound can keep a share of each cause. Check the cause and visit hazard learners'
    `cumulative_hazard` for overflow, or choose earlier target times."
  * It is raised in `_node_base`, so before §4(f) reads any NaN.
* **Tests.**
  * Witnesses: a cause hazard wrapper (`InfCox`, a clonable `BaseEstimator` as in §7 W3) that
    returns `inf` after t = 12, and a visit hazard wrapper that does the same. Each returns
    silent NaN on main and raises with the fix.
  * M7 deletes the death check, and the cause witness returns NaN. M7b deletes the visit check,
    and the visit witness returns NaN.
  * A docs row in "What is refused".
* **Committed results.** None move. The study records hold no non-finite value from this engine
  (§4(f)), and an infinite jump yields NaN.

**(h) `cox._clone` keeps the learner's type (review 2, major B; coordinator).**

* **The bug.** `cox._clone` (`cox.py:724-729`) rebuilds a `CoxHazard` as
  `CoxHazard(learner.terms, learner.penalty)`, and a `StratifiedNelsonAalen` as
  `StratifiedNelsonAalen(learner.by)`. A user's subclass is silently replaced by the base class,
  and its overrides never run. Both `select_hazard` (`cox.py:782-785`) and the longitudinal
  weight seam (`_longitudinal_nuisance.py:396`) fit through it.
  `test_planned_fits_longitudinal.py:518-520` already patches `_clone` with `keep_type` to work
  around it.
* **The fix.** Return an unfitted copy of the same type: `copy.copy(learner)`, then delete every
  attribute whose name starts or ends with an underscore. That removes the fitted state
  (`coef_`, `baseline_jumps_`, `_zs_beta`, `cells_`, …) and keeps the constructor parameters,
  whatever a subclass's `__init__` takes. The `keep_type` patch then becomes unnecessary and is
  removed.
* **Tests** (in `tests/unit/test_cox.py` or the nearest cox module).
  * A witness: a `CoxHazard` subclass that doubles `cumulative_hazard`, fitted through
    `select_hazard`, returns an instance of the subclass and doubled predictions. On main it
    returns a plain `CoxHazard`.
  * The same check for a `StratifiedNelsonAalen` subclass, and through the weight seam
    (`fit_hazard` with `weight=`).
  * A clone of a *fitted* learner has no fitted attribute.
  * M8 restores the old rebuild, and the witnesses fail. M9 keeps the fitted state, and the
    fitted-clone check fails.
* **Committed results.** None can move. No study or library code subclasses `CoxHazard` or
  `StratifiedNelsonAalen`: the study wrappers `CoxWithout` and `ConcreteCoxHazard` are
  `BaseEstimator`s, which `sklearn.clone` already handles. For a plain learner, the copy carries
  the same `terms`, `penalty` or `by`, so the fit is the same. The only subclasses are the unit
  tests' `_Spy` (`test_continuous_survival_memory.py:572`, refused before any fit) and
  `_AdaptiveNelsonAalen` (`test_continuous_survival_variance.py:426`, the same fit, whose family
  the engine reads from the library member). The continuous-survival studies therefore stay
  bit-identical by construction, and the longitudinal replay (§6) covers this change too.
* **Docs.** The `CoxHazard` and `StratifiedNelsonAalen` pages, wherever they discuss custom
  learners, say that a subclass is fitted as itself. `_clone` is private, so no API entry
  changes.

## 5. Bit-identity claim (amended per minor 1)

* **The rule.** A fit is bit-identical if no node row has a non-certain cell with S < 1e-250 at
  any state its passes evaluate. Steps (b)1 and (b)2 return today's arrays there, and the
  expressions are unchanged.
* **Unwalked certain-visit fits** meet that rule: f is exactly 0, so every cell after a certain
  column is certain. These are `test_survival_guard`, `test_visit_term`'s control and the X70
  agreement fits, all at 0 steps.
* **Walked fits with scheduled visits** meet it too, until at least about 18 positive residues
  above 2⁻⁴⁸ compound in one row. That needs far more than 100 steps (0.7% of cells exceed 2⁻⁴⁸
  at 100 steps). If it happens, those cells change by O(|f|) in the estimate (§4(a)). The claim
  is stated only this far.
* **A fit with a genuine non-certain deep cell** changes on it by construction. Through the
  direction it can also change normal cells near the boundary: their z sums over deep s too. That
  change is the fix.

## 6. Committed results

Only `continuous_time_longitudinal` fits this engine.

* **Refusals or NaN caused by the defect: 0, by construction.** The guard masks it.
* **The records** (§4(f)): no non-finite value from this engine, and one failure, `cont_cf`
  r936, a scikit-learn one-class error. `targeting-readings.csv` reports both jump-bound shares
  as 0.

The probe (`probe2/probe.py`) wraps every `node_curves` call, including every trial, every
direction and the cross-fit `walk=False` passes:

| fit | calls | rows read | deep rows | deep cells | smallest positive S | bin deep cells | seconds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `day_cf` r0 | 699 | 158,907 | 0 | 0 | 4.2e-4 | 0 | 23 |
| `day_cf` r1 | 488 | 148,022 | 0 | 0 | 6.3e-3 | 0 | 22 |
| `day_cf` r2 | 620 | 146,367 | 0 | 0 | 1.1e-2 | 0 | 22 |
| `cont_cf` r0 | 2,467 | 93,904 | 0 | 0 | 4.1e-3 | 0 | 118 |

The probe used `f <= 0` as the certain mask, not the proposed rule. The count is 0 either way: no
cell came within 246 orders of magnitude of the threshold (nit 3). A node's S runs over one
segment, from visit to visit, so this margin is structural.

**Expected outcome:** no key moves, and nothing is regenerated or re-hashed.

**A/B replay (settlement 1, minor 6).** A new module,
`tests/studies/continuous_longitudinal_underflow_replay.py`, is modelled on
`continuous_survival_underflow_replay.py`. It has `run --write A|B --jobs` and `compare` at
`rtol 0`, through `continuous_survival_jump_bound_replay.compare` and `COLUMNS`.

* **Keys.**
  * 40 replicates spread over each of `day_cf` and `cont_cf`, fitted by the study's own
    `draw_scenario` and `fit`. r936 compares as "failing on both".
  * This engine's secondary fits inside 10 of those `day_cf` replicates, through `_secondary`,
    each under its own scenario key (`day_cf/mechanism_correct`, `day_cf/outcome_correct`,
    `day_cf/both_wrong`) so it does not collide with the primary fit of that replicate.
    `ltmle_daily` (X70) is left out.
* **Instrumentation.** Per fit, the smallest node survival and the count of deep cells, both
  using the fix's own mask (accumulated `f <= 2⁻⁴⁸`). They are written to `probe.csv`, not to
  `rows.csv`.
* **Base side.** As in #986: an export of `628f41347` with the module copied in and `PYTHONPATH`
  set.
* **Expected.** Every fit identical, and 0 deep cells on both sides.
* **Cost.** About 1.7 core-hours per side.
* **If a key changes.** That study leaves the result-neutral route. Name its keys, then make a
  targeted rerun on the precedent of `continuous_survival_underflow_rerun.py`, or rerun the
  study in full. No full screen of every key (settlement 1).

## 7. Tests

**The module.** `tests/unit/test_continuous_longitudinal_underflow.py`. It imports
`tests.discrete_law_continuous_longitudinal` and `tests.unit._continuous_longitudinal_support`,
not `tests.studies`, so it runs on every interpreter with no `tests/tiers.py` entry. The docs_map
areas "continuous-time survival" and "continuous-time treatment plans" already cover its sources.

**References.** Exact values come from `Fraction` arithmetic over the same doubles.
`_main_node_curves` and `_main_node_direction`, frozen copies of main's functions, sit in the
module. Each witness asserts its own precondition, and asserts that the frozen main copy is off
by more than 0.01 (or more than 1e-6 relative for W1s). So "fails on main" is a permanent check
(major 1).

**Witnesses** (sizes checked against main in `pre.py`):

* **W1 `node_curves`, S reaches 0.** E = 3 (two death causes and the visit), c = 5, M = 120,
  P = 3, with one target at τ = M − 20.
  * Row 0 has **42** cells whose death jumps sum to 1 − 1e-8, interleaved with ordinary cells
    whose exits vary by cell and include nonzero visit exits. A bounded cell with no visit exit
    has f = 1e-8. One with a visit exit has f = 1e-8 · (1 − dV), so those cells keep
    dV < 1 − 2⁻⁴⁸/1e-8 and stay non-certain (review 2, minor 3 and nit 1).
  * Preconditions: S first equals 0 at a named column, every factor lies in (2⁻⁴⁸, 1], and the
    visit exits at deep cells are nonzero, so M1c shows. `pre.py` checked the reduced layout
    (E = 2, P = 1): column 85; 40 cells reach only subnormal, and 35 only 1e-286. The test's own
    assertions cover the full layout.
  * There are deep cells on both sides of τ, with cause-j jumps after τ, so M1d shows.
  * Main errs by 0.52 at the first zero column, and by up to 0.69 with 44 cells.
* **W1s, subnormal S.** Row 1 has S = 1.0e-319 at one column, with every factor in (2⁻⁴⁸, 1],
  and Z = 0.48 there. Main's relative error is 4.8e-4, against `rtol 1e-12`.
* **W1c, certain cells keep main's bytes.**
  * Row 2 has a scheduled column with f exactly 0.
  * Row 3 has **22** scheduled columns, each with a positive residue built directly: the visit
    exit is stepped down by ulps from `1 − s` until `1 − exits.sum` > 0. The residues lie in
    [1.1e-16, 2.2e-16] ⊂ (0, 2⁻⁴⁸], and S falls below 1e-250 at the 16th column and reaches 0 by
    the end (preconditions asserted).
  * Both rows must equal `_main_node_curves` byte for byte. Row 4 is ordinary.
  * Under M2a, row 3 has 95 deep cells, and 86 of them differ from main, by up to 0.35
    (`pre.py`). So M2a is caught (major 3).
* **W2.** On W1's arrays, rows 0 and 1 are at risk and following at their deep cells. The parts
  from `node_scores` and the exit direction from `node_direction` equal the exact values, and
  main's differ.
* **W1b, bins.** `n_bins = 30` and U = 1, with **24** bins whose total is 1 − 2⁻⁴⁶ (f = 1.4e-14,
  non-certain) and varying causes, followed by bins with positive λ_j up to τ_bin = 27.
  `bin_survival` first reaches 0 at bin 23, and main's `rest` reads 0 where the truth is O(0.5).
  * Review 1 proposed factors of 2⁻⁵⁰. That size is not used, because 2⁻⁵⁰ is below
    `CERTAIN_EXIT`: those bins would read as certain, the fix would keep main's 0, and the
    witness could never pass (see the remediation table).
  * `pre.py` also confirms that 23 bins at 2⁻⁴⁷ reach 0 at bin 22, and 22 bins at 2⁻⁵⁰ at bin 21.
* **W3, engine level (settlement 4: the fallback, as minor 4 specifies).** No exact law can carry
  this witness. The rows involved carry mass at most 2⁻⁹⁶⁹. `Law.gateaux`'s complex step of
  1e-30 exceeds such masses. The saturated jumps carry ulp(Λ) error. And the direction cannot be
  seen at the truth.
  * **The fit.** `ContinuousLongitudinalTMLE` on `simulate_ct(300, 1)`, cross-fitted with
    `n_folds=2` (an in-sample fit refuses a user learner). The cause-1 hazard is a **clonable
    wrapper** (review 2, major B): a `sklearn.base.BaseEstimator` whose `fit` builds an inner
    `CoxHazard` and whose `cumulative_hazard` adds 30 per grid time after day 5 for rows with
    L = 1. It exposes `fit(X, time, event, entry=None, **kw)` and `cumulative_hazard`, and nothing
    else is needed by a one-member library. A `CoxHazard` subclass is not used: on main, `_clone`
    would drop it, and §4(h) is tested on its own.
  * **What it achieves.** At **following, at-risk** rows, the death bound holds 42 or more cells
    at 1 − 1e-8, so S reaches 0 there.
  * **Assertions.**
    * `record.survival_underflow_share > 0`.
    * The fit is finite.
    * A wrapped `walk_node` captures each node's initial `(problem, state)`. The exact
      `Fraction` Z is computed only on the rows with a deep cell, plus one non-deep control row,
      and the values match it at `rtol 1e-12`. Every other row is compared by bytes with
      `_main_node_curves`. A whole node in `Fraction` arithmetic would take minutes (review 2,
      minor 1).
    * `_main_node_curves` on the same state is off by more than 0.01. This is the pattern of
      `test_continuous_survival_underflow.py:585, 617`.

**Mutation controls.** Each one makes a named test fail:

| control | mutation | caught by |
| --- | --- | --- |
| M1a | factor set to 1 | W1 |
| M1b | no shift: `Z(u_k) = G(u_k)` | W1 |
| M1c | factor from the deaths only | W1: visit exits are nonzero at deep cells |
| M1d | x without `1{u ≤ τ}` | W1 |
| M1e | deep rows from `S[:, 0]` | W1, W1s |
| M2a | certain = `f <= 0` | W1c row 3 |
| M2b | no certain mask | W1c rows 2 and 3, `test_survival_guard` |
| M2c | certain mask not accumulated | W1c, on the cells after a scheduled column |
| M3a, M3b | bins: factor 1; no shift | W1b |
| M4 | chained indexing | W1 |
| M5 | stacked targets mis-tiled (target p reads target p+1's G) | W1: P = 3, different τ and causes |
| M6 | the §4(f) check deleted | both §4(f) witnesses |
| M7, M7b | the §4(g) death check deleted; the visit check deleted | the cause and the visit witness of §4(g) |
| M8 | `_clone` rebuilds the base class again | the §4(h) subclass witnesses |
| M9 | `_clone` keeps the fitted state | the §4(h) fitted-clone check |

Rev 1 said `test_x70_agreement_on_law_m` also catches M2b. That is dropped (minor 2): the guard is
invisible in the estimate and the curve.

**Exactness.**

* **E1.** A property test over random ordinary inputs (S ≥ 1e-200), with and without certain
  columns, exact and with residues. `node_curves` and `node_direction` equal the frozen main
  copies by `tobytes()`. A sentinel monkeypatched on `L.tail_ratio`, the name `L` imports, shows
  that the deep path never ran.
* **E2.** The deep path is forced on ordinary non-certain rows by monkeypatching the
  `SURVIVAL_UNDERFLOW` name `L` imports to 2.0, with no test-only switch (minor 8).
  `underflow_cells` compares inline against `L`'s imported constant and does not call
  `_targeting.deep_rows`, whose global the patch would miss. E2 also asserts that its
  `tail_ratio` sentinel *did* run, so it cannot pass vacuously (review 2, minor 2). It agrees
  with main at `rtol 1e-12`. A direct `underflow_cells` call shows the factor equals
  `1 − exits.sum(axis=0)` bit for bit.
* **E3.** The existing tests pass unmodified: `test_continuous_longitudinal_exact.py`,
  `test_continuous_longitudinal.py`, `test_continuous_longitudinal_design.py`,
  `test_planned_fits_refit.py` and the longitudinal memory tests.

**Runtime (minor 8).** The synthetic witnesses, E1 and E2 should take under 5 s. One in-sample
default fit of `simulate_ct(300, 1)` measured 3.6 s here. W3, the two §4(f) fits and the two
§4(g) fits, all cross-fitted with 2 folds, are estimated at about 10 s each. W3's exact check
runs on the deep rows only. That is about 55 s in all, against
`tests/ci-budget.json` `unit_seconds` 1500. The PR measures it and states it.

**Gates.** `pytest -q -n auto --dist loadgroup`, ruff, mypy, `nox -s docs`, and
`python -m tests.docs_impact --worktree --body-file <body>`.

## 8. Documentation

* `L:19-26` and `L:217`: the guard paragraph becomes two cases. A certain exit (by the
  `CERTAIN_EXIT` rule) keeps the guard; an underflowed survival takes the recurrence. Add why no
  survival refusal is needed.
* `docs/technical-reference/continuous-time-longitudinal.md:99-105`: the same, plus
  `result.record.survival_underflow_share` (as `continuous-time-survival.md:169` does) and the
  witness module.
* The same page, "What is refused" (`:232-246`): a row for §4(f)'s `DataError` and a row for
  §4(g)'s infinite-jump `DataError`.
* §4(h): the `CoxHazard`/`StratifiedNelsonAalen` docs where custom learners are discussed.
* `docs/technical-reference/index.md:56`: name the underflow witnesses and the non-finite check.
* `_targeting.py:74-79` and `:235-245`: name the second caller.
* `docs_impact` waivers: `continuous-time-survival.md` and
  `docs/user-guide/survival-exact-times.md` are listed through `survival/*`
  (`docs_map.py:600, 608`). Waive both: the point-treatment engine is unchanged. Optionally add
  one cross-reference sentence to the first.
* Rev 1's claim that `test_documentation_api.py` lists record fields is dropped (minor 7): it
  lists none.

## 9. Order of work and cost

1. Write W1–W3, the §4(f) witnesses and the controls, with their preconditions, failing on main.
2. Implement §4(a)–(f), then E1–E3, the fast suite and `nox -s docs`. About 1 to 1.5 days.
3. Run the A/B replay, about 1.7 core-hours per side, and put the results in the PR body.
4. Only if a key moves: a targeted or full rerun (§6).

## 10. Open questions

None remain. The owner settled rev 1's five on 2026-12-03:

1. The spread replay, with no full screen.
2. `CERTAIN_EXIT = 2⁻⁴⁸`, with the corrected rationale.
3. Add `survival_underflow_share`, following minor 5.
4. W3 uses the fallback.
5. The non-finite check is in this PR.

## Remediation of review 1

| finding | action |
| --- | --- |
| Major 1: W1 does not reach underflow | W1 row 0 now has **42** bounded cells (f = 1e-8). `pre.py` on main: S first equals 0 at column 85, 40 cells reach only subnormal, main errs by 0.52. Every witness asserts its precondition and that the frozen main copy is off by more than 0.01. Deep cells on both sides of τ (M1d) |
| Major 2: W1b does not reach underflow | **Adopted in intent; the 2⁻⁵⁰ size is rejected.** 2⁻⁵⁰ < `CERTAIN_EXIT` = 2⁻⁴⁸ (settlement 2), so those bins read as certain, the fix keeps main's 0, and W1b could not pass. Instead: 24 bins of 2⁻⁴⁶, where S_bin = 0 at bin 23 (`pre.py`), with positive λ_j up to τ_bin = 27. Precondition asserted. The bins' reach moves from B ≥ 16 to B ≥ 18, because non-certain factors exceed 2⁻⁴⁸ |
| Major 3: W1c row 3 cannot see M2a | Row 3 has 22 directly built positive-residue columns in [1.1e-16, 2.2e-16]. S < 1e-250 from the 16th column. Under M2a, 86 of 95 deep cells differ from main, by up to 0.35 (`pre.py`) |
| Major 4: the non-finite check has no design | §4(f): placement, NaN-jump exemption, row count, message, two witnesses, a control and M6. Silent NaN on main confirmed (`nan.py`). Committed records checked, including `secondary-rows.csv.gz` (254 non-finite, all X70 `interval_refused`). A refusal row in the docs |
| Minor 1: the `CERTAIN_EXIT` rationale | §4(a) rewritten: X70 takes 0 steps, so f is exactly 0 there; the residue grows with steps (review's measurements); why no result moves materially; the reverse misclassification. §5 states the claim only where it holds |
| Minor 2: the M2b claim about `test_x70_agreement_on_law_m` | dropped. M2b is carried by W1c and `test_survival_guard` |
| Minor 3: index spaces | §4(b)3 uses `sub` and `idx`, and the same for the bins |
| Minor 4: W3 | the fallback, specified concretely in §7 W3 |
| Minor 5: `survival_underflow_share` | computed from `bases` through `underflow_cells`; bins excluded; added to `to_dict`; the regeneration claim dropped |
| Minor 6: replay details | scenario keys per secondary cell; `probe.csv` kept apart from `rows.csv`; the fix's mask on both sides; base side from an export |
| Minor 7: documentation | the record field, the refusal row, the user-guide waiver; the `test_documentation_api.py` claim dropped |
| Minor 8: test mechanics and budget | E2 by patching `L.SURVIVAL_UNDERFLOW`; E1's sentinel on `L.tail_ratio`; a runtime estimate of about 35 s against 1500 s, measured in the PR |
| Nit 1: what the factor bits are for | §2: they matter for accuracy and E2; non-deep cells stay identical through the early returns |
| Nit 2: one `tail_ratio` call | §4(b)3 stacks `(P·d, M)`, so one loop over M. M5 added |
| Nit 3: the probe's mask | §6 notes that the counts used `f <= 0`; they are 0 either way |
| Nit 4: M4 | kept as written |

## Remediation of review 2

| finding | action |
| --- | --- |
| Major A: §4(f) exempts an infinite hazard | §4(g): the point engine's infinite-jump refusal in `_node_base`, checked after `bound_jumps` for the deaths and on the raw visit jumps before they are clipped, raised before §4(f) reads any NaN. Cause and visit witnesses, M7 and M7b, and a docs row. §4(f)'s message no longer names an infinite hazard. Its second witness is an infinite *censoring* hazard, which does reach it |
| Major B: W3's `CoxHazard` subclass is cloned away | W3 uses a clonable `BaseEstimator` wrapper (§7). The cloning itself is fixed as a library bug (§4(h), the coordinator's instruction): `_clone` keeps `type(self)` through an unfitted copy. Witnesses fail on main; M8 and M9; no committed result can move (no study subclasses either learner); `keep_type` removed |
| Minor 1: W3's exact reference cost | `Fraction` only on the deep rows plus one control row; bytes against the frozen main copy elsewhere |
| Minor 2: E2's patch could be vacuous | `underflow_cells` compares inline against `L`'s imported constant; E2 asserts that its sentinel ran |
| Minor 3: `pre.py`'s W1 layout | W1 asserts nonzero visit exits at deep cells and keeps dV < 1 − 2⁻⁴⁸/1e-8 at bounded cells; the reduced layout of `pre.py` is stated |
| Nit 1: "f = 1e-8" | stated for bounded cells without a visit exit, and 1e-8·(1 − dV) with one |
| Nit 2: the `LogisticRegression` witness | noted in §4(f): `sklearn.clone` keeps the subclass, unlike `cox._clone` before §4(h) |
