# X131 longitudinal underflow plan: review 1 (rev 1)

**Verdict: amend, then implement.**

Read: plans commit `360b9bbe` (`rows/X131/plan-fix-underflow-longitudinal.md` rev 1), code at
cleverly-tmle `origin/main` `628f41347`, from a throwaway worktree (since removed). The standard is
#986's plan (`plan-fix-underflow.md` rev 3) and its reviews. The row owner's five settlements are in
force: (1) the spread replay plus the instrumentation, with no full-key screen; (2) the accumulated
`CERTAIN_EXIT = 2^-48`; (3) add `survival_underflow_share`; (4) the W3 fallback if no exact law
reaches the threshold; (5) fold the non-finite initial-pass check into this PR. Plan lines are cited
as `plan:N`. `L` is `src/cleverly/survival/_longitudinal_targeting.py`.

Counts: **0 blocker, 4 major, 8 minor, 4 nit.**

The mathematics and the scope hold. The majors are test-design numbers: three witnesses or controls
that, as written, cannot fail where the plan says they fail. The fourth is settlement 5, which the
plan does not yet design. Each can be fixed in the plan text.

## What was checked and holds

* **Identities and shift.** With f_s = S(u_s)/S(u_{s−1}) and
  G(u_k) = Σ_{s≥k} x_s S(u_{s−1})/S(u_{k−1}), G(u_k) = x_k + f_k G(u_{k+1}), which is
  `tail_ratio`'s loop (`_targeting.py:259-267`). Then Z(u_k) = G(u_{k+1}), and
  Z(u_{M−1}) = 0. The plan's form Z(u_k) = g_{k+1} + f_{k+1} Z(u_{k+1}) (plan:60) is the same
  recurrence. The bins' rest_b = G(b+1) with x_b = λ_j(b)·1{b ≤ τ_bin} is right. The bound 0 ≤ g ≤ 1 − f
  holds because v_v ∈ [0, 1] and the exits are ≥ 0. The overlapping shift
  `G[:, :-1] = G[:, 1:]` is safe in numpy, as `conditional_risk` already relies on
  (`_targeting.py:304-307`).
* **Factor bits.** `tail_ratio` gathers `jumps[l][index]` and adds them cause by cause. `exits.sum(axis=0)`
  (`L:249`) and `lam.sum(axis=0)` (`L:202`, `L:428`) reduce a non-innermost axis, so numpy adds the
  slices in order with no pairwise blocking. The factor therefore has the survival's bits. E2 checks it.
  See also nit 1.
* **The divide-by-S inventory is complete.** I searched `longitudinal.py`, `_longitudinal_nuisance.py`,
  `_longitudinal_data.py`, `longitudinal_result.py`, `longitudinal_diagnostics.py` and `L` for
  divisions and `cumprod`. Beyond the plan's table there are only the risk-ratio curve
  `ic1/psi1 − ic0/psi0` (`longitudinal_result.py:1076`), which divides by a risk and not by a
  survival, and the `_prefix` censoring retention (`longitudinal.py:1112`), which is already in the
  table's censoring row. Only `L:267-269` and `L:370-371` divide by a product-limit event survival.
* **No refusal is needed (plan §3).** The score's weight is the floored slot weight
  (`longitudinal.py:309-324`). `start` (`L:266`) and `soft_outcome` (`L:406-439`) are values. Once Z
  comes from the recurrence, no consumer divides by S_k. I agree that no refusal, own-time check or
  walk floor is needed.
* **Dispatch.** Rows with S(u_M) ≥ 1e-250 are ≥ 1e-250 everywhere, because |f| ≤ 1. A negative S,
  from a negative residue, is < 1e-250 and sits behind a certain cell, so step (b)2 returns it
  untouched. A NaN S is not deep, as today. The bins can be deep only with B ≥ 16:
  (2^-53)^15 ≈ 1.6e-240, and 16 factors give about 1e-255. The §4(c) error bound for S ≥ 1e-250 is right.
* **Settlement 1 is supported.** I re-read `probe2/probe.py`. It wraps `LT.node_curves`, which
  `node_rows` (`L:457`) and `node_direction` (`L:340`) both call through the module global, so every
  trial, every direction and the cross-fit `walk=False` passes are counted. The smallest positive S is
  4.2e-4. A node's S runs over one segment (visit to visit), not the whole follow-up, so the
  margin is structural, not luck. The bins have B = 3 and cannot be deep. The 80-fit replay at
  `rtol 0` is enough. I do not ask for a full-key screen.
* **Settlement 2 stands.** I found no case where the 2^-48 classification changes a result
  materially. See minor 1 for the reasoning, and for two claims around it that must be corrected.
* **Tiers and docs_map.** The new unit module imports `tests.discrete_law_continuous_longitudinal` and
  `tests.unit._continuous_longitudinal_support`, not `tests.studies`, so it runs on every interpreter
  and needs no `tests/tiers.py` entry. `tests/docs_map.py` maps `src/` only. `L` and `longitudinal.py`
  fall under both "continuous-time survival" (`survival/*`, `docs_map.py:600`) and "continuous-time
  treatment plans" (`:613-614`). The replay module follows #986's precedent: neither
  `continuous_survival_underflow_replay.py` nor `continuous_survival_jump_bound_replay.py` is
  registered anywhere.

## Majors

**1. W1 does not fail on main as specified (plan:231-236).** A death sum of 1 − 1e-8 together with a
visit exit (1 − Σd)·dV gives f ≈ 1e-8·(1 − dV), about 5e-9 per cell. Over 35 such cells S is about
1e-293 (computed: 33 cells give 4e-281, 35 give 9e-294, and S first reaches 0 at 40 cells with
dV ~ U(0, 1)). That S is a normal double, so main's `z` is exact to rounding, and W1 passes on main.
"S reaches exactly 0 near m = 33" is false. M1a-M1e, M4 and W2 inherit the problem, because they
all read W1's row 0. Fix: use at least 42 bounded cells, or smaller factors, so that S reaches
exactly 0 at a named column with every factor positive and non-certain. Make each witness **assert
its own precondition** in the test: the column where S == 0 (or where S is subnormal, for W1s), all
factors in (2^-48, 1], and a frozen-main output that differs from the exact value by more than
0.01. The frozen main copy that W1c already puts in the module (plan:242) makes "fails on main" a
permanent assertion, not a one-off claim. Also state that W1 has deep cells on both sides of τ,
with later cause-j jumps after τ, so that M1d is visible (plan:265).

**2. W1b does not fail on main as specified (plan:247-249).** Twenty-two bins of factor 2^-46 give
`bin_survival` = 2^-1012 ≈ 2.3e-305, a normal double. `later / bin_survival` is then exact, and
main does not "read 0". Twenty-three bins give 3.2e-319 (subnormal) and twenty-four give 0. Fix:
make S_bin exactly 0 at a bin b₀ < τ_bin, with positive λ_j in bins b₀+1 … τ_bin, for example 22 bins
of factor 2^-50 (2^-1100 = 0), with `n_bins` large enough to hold the later bins. Add a precondition
assertion as in major 1. M3a and M3b depend on this witness.

**3. W1c row 3 cannot see M2a (plan:240-243, 267-268).** Under M2a (`f == 0` or `f <= 0` as the
certain rule), a cell with one tilt residue f = +ε is non-certain. After it, S ≈ ε·S_prev ≈ 1e-16,
far above 1e-250. No cell becomes deep, every cell keeps `z`, and row 3 stays byte-identical under
the mutation. M2a matters only where the residues compound below 1e-250: at least 16 to 17 columns
of positive residue (plan:103-105 says so itself). Fix: build row 3 with at least 18 scheduled
columns, each carrying a positive residue in (0, 2^-48]. Construct the exits directly, for example
with the visit exit set one ulp below 1 − s, rather than through one `tilt_jumps` call, and assert
that S(u_M) < 1e-250 with every factor positive. Then M2a sends those cells to the recurrence and
breaks byte identity, as the plan intends.

**4. Settlement 5, the non-finite initial-pass check, has no design (plan:337-340).** The plan
marks it out of scope. The owner has folded it in, so the plan needs a §4(f) at #986 §2(e)'s level of
detail:
* **Where.** In `_run` right after `initial = self._pass(..., walk=False, bases=bases)` and
  `_influence(initial)` (`longitudinal.py:1595-1596`), before the covariance is formed from
  `curve0`.
* **Condition.** Refuse when no initial exit and no continuation hazard is NaN (read
  `initial.walks[k].state`) and some node's parts or start is non-finite. A NaN-jump fit keeps
  walking as today. This matches #986's `nan_jump` exemption (`_chunked.py:879-886`) and the roadmap's
  sentence "A NaN initial hazard jump … is walked, not refused" (`docs/roadmap.md:805`). Count units by node rows, not by `curve0`: one NaN makes ψ NaN, so every unit's curve is NaN.
* **Message.** A `DataError` that names the hazard, visit, censoring, treatment and continuation
  learners. Today a NaN censoring or propensity prediction gives a NaN slot weight
  (`floored_weight`: `np.maximum(NaN, δ)` is NaN), and an infinite cumulative hazard gives an
  infinite exit (no longitudinal infinite-jump refusal exists). Both lead here.
* **Tests.** A witness: a censoring or treatment learner that returns NaN, or an infinite
  cumulative hazard, with finite event hazards. Show that it returns a silent NaN on main and
  raises with the fix. A control: a NaN death hazard still walks and does not raise. A mutation:
  delete the check, and the witness fails.
* **Evidence.** This changes behaviour (silent NaN becomes a refusal). §6 already shows 0 non-finite
  `estimate` or `std_error` in `replicates.parquet`. Check `secondary-rows.csv.gz` too and state both.
* **Docs.** Add the refusal to the technical reference's refusal list.

## Minors

**1. The `CERTAIN_EXIT` rationale needs two corrections (plan:97-110, 166-168).** First, the X70
agreement fits take no step: `test_x70_agreement_on_law_m` and `_on_a_draw_with_no_step` assert
`step == 0` (`test_continuous_longitudinal_exact.py:802, 820`). No tilt residue arises there, and
`f <= 0` would classify them exactly as 2^-48 does. The measured residue matters only for *walked*
fits with scheduled visits. Second, the residue grows with steps. I reimplemented `tilt_jumps` and
ran 10⁵ scheduled cells (J = 3) through successive random tilts (increment sd 0.05). The largest
|f| was 4.4e-16 after 1 step, 2.0e-15 after 10, 8.3e-15 after 100 and 5.8e-14 after 500. The share
of cells with f > 2^-48 was 0 after 10 steps, 0.7% after 100 and 13% after 500. So §5's "certain-visit
fits stay identical" holds for unwalked or short walks only. **Why this changes no result.** Every
cell after a certain column is unreachable: Y = 0 for every row, because all rows at risk exit at
the scheduled time. At the scheduled cell itself the total residual is dN − ΣdE = f. The cells
after it feed `soft_outcome` only with weight S(u⁻) ≈ |f|·S_prev. Whichever convention a cell gets,
the estimate moves by O(|f|) ≤ 1e-13. The opposite misclassification behaves the same way: a learner
cell with 0 < f ≤ 2^-48 that is not structural, such as a logistic hazard expit(x > 33), leaves only
*later deep* cells on the guard, and that needs about 230 more orders of magnitude of survival loss
after it. Keep the threshold (settlement 2). Rewrite plan:103-106 and §5's third bullet with these
facts, and put the multi-step measurement in the constant's comment.

**2. M2b's claim about `test_x70_agreement_on_law_m` is probably false (plan:269-270).** The guard
cannot be seen in the estimate or the curve: "The total of a row that exits at u is the same for
any Z there, so the estimate and its curve cannot see the guard; the visit term alone can"
(`test_continuous_longitudinal_exact.py:193-197`). Under M2b the cells where S = 0 get a finite
recurrence value, not NaN, so the agreement test should still pass. Only
`test_x70_agreement_needs_the_guard` uses NaN. Drop the claim, or verify it. W1c (once major 3 is
fixed) and `test_survival_guard` carry M2b.

**3. Index spaces in §4(b) (plan:116-125).** `deep` is built over `rows`, a subset, while `idx`
indexes the full block, yet the plan writes `deep[idx]` against `values[p][idx]`. Spell it out:
`sub = np.flatnonzero(deep.any(axis=1))`, `idx = rows[sub]`, `x = gain[idx]`,
`values[p][idx] = np.where(deep[sub], G, values[p][idx])`. The same applies to the bins' `(c, U)`
index from `np.nonzero`.

**4. W3 (settlement 4): no exact law reaches the threshold with a check that fails on main, so the
fallback applies (plan:250-257, 333-336).** Four reasons:
* **The rows are too light.** Main errs only where S is subnormal or 0, and a positive factor is at
  least 2^-53. A following row at risk at such a cell therefore carries path mass of at most about
  S(u⁻) ≤ 2^-969. ψ cannot see it, because `start` is mass-weighted and correct (`L:266`).
* **The Gateaux reference breaks.** `Law.gateaux` uses a fixed complex step h = 1e-30
  (`tests/discrete_law_continuous_longitudinal.py:383-388`). At masses of 1e-292 and below, h far
  exceeds the masses, so the complex step is no longer a derivative.
* **The fit is not exact there.** Saturated jumps are differences of cumulative hazards
  (`longitudinal.py:1089-1095`), so f = 1 − dΛ carries ulp(Λ) absolute error, about 1e-7 relative
  at f ≈ 1e-8. That alone exceeds 1e-10.
* **The direction is invisible.** At the truth the saturated fit takes no step. Under `nol` with a
  correct mechanism, any solved score gives the exact truth, so errors through the direction
  (non-following rows, cells after `stop`) cannot show.

Specify the fallback concretely. Fit `ContinuousLongitudinalTMLE` with a wrapped hazard learner
that puts non-certain deep cells, where S reaches 0, at **following, at-risk** rows. Assert
`record.survival_underflow_share > 0`. Recompute the node score parts from the engine's own `_Parts`
and exact `Fraction` Z at `rtol 1e-12`. Check that the frozen main copy fails, as #986's engine-level
tests did (`test_continuous_survival_underflow.py:585, 617`).

**5. `survival_underflow_share` (settlement 3): plumbing, parity and the "recorded at the next
regeneration" claim (plan:149-154, 323-324).**
* **Plumbing.** Compute the share in `longitudinal.py` from `bases` (`base.exits` is the
  initial state; the targeted `bases` loop at `:1623-1626` already counts per node row), through a
  shared helper in `L` that `node_curves` also uses. Do not thread a count through
  `node_curves` → `node_rows` → `_evaluate` → `walk_node` and across the block threads. State
  whether bin-deep rows count.
* **Parity.** #986 added the field to `to_dict` (`result.py:2070`). Add it to
  `ContinuousLongitudinalResult.to_dict`'s record (`longitudinal_result.py:743-764`).
* **The claim.** The study copies record fields into its rows explicitly
  (`tests/studies/continuous_time_longitudinal.py:431-438`, `EXTRA_COLUMNS` `:708-716`,
  `continuous_time_longitudinal_readings.py:65-82`). A record field alone is never recorded at a
  regeneration. Either wire it in, after checking that the tests which read committed artifacts
  tolerate a column the committed rows lack, or drop the claim. Settlement 1 does not depend on it:
  the replay's per-fit minimum survival is the recorded margin.

**6. Replay details (plan:198-212).**
* **Keys.** `jump_bound.compare` groups by `(study, scenario, replicate)` and compares
  `estimate` and `std_error` (`continuous_survival_jump_bound_replay.py:157-189`). Secondary fits
  need their own scenario key (for example `day_cf/mechanism_correct`), or they collide with the
  primary `day_cf` replicate of the same number.
* **Probe output.** Write the probe's per-fit minimum S and deep count to a separate file, not to
  `rows.csv`.
* **The same mask on both sides.** Count with the mask the fix uses (accumulated
  `f <= 2^-48`), not with `probe.py`'s `f <= 0` (`probe.py:20`).
* **The base side.** Run it as #986 did, from an export of `628f41347` with the module copied in
  and `PYTHONPATH` set.

**7. The documentation list (plan:291-306) misses four items.**
* **The record field.** Say `result.record.survival_underflow_share` on
  `continuous-time-longitudinal.md` (parity with `continuous-time-survival.md:169`).
* **The new refusal.** Document the refusal from major 4.
* **The user guide.** `docs_impact` will also list `docs/user-guide/survival-exact-times.md`
  through the `survival/*` area (`docs_map.py:608`). Waive it with that reason.
* **An unverified claim.** `test_documentation_api.py` does not list record fields. A grep finds no
  `ContinuousLongitudinalRecord` field list there, so drop the claim at plan:331-332, or name the
  check that does.

**8. Test mechanics (plan:278-283) and the CI budget.**
* **No test-only switch.** E2's "private switch" would add a test-only branch to library code.
  Force the deep path by monkeypatching the `SURVIVAL_UNDERFLOW` name that `L` imports, or by
  calling the helper directly.
* **Patch the imported name.** E1's sentinel must patch `_longitudinal_targeting.tail_ratio`,
  the name `L` imports, not `_targeting.tail_ratio`.
* **Runtime.** Give the new module's measured runtime (the E1 property examples and the engine-level
  W3 fallback) against `tests/ci-budget.json` (`unit_seconds` 1500).

## Nits

1. Plan:69-74 and the brief ask for factor bits equal to the survival's so that non-deep cells stay
   bit-identical. Non-deep cells never reach `tail_ratio`, so their bit identity comes from the
   early returns and the unchanged `z`. The factor's bits matter for accuracy and for E2. Say so.
2. Cost (plan:142-147): call `tail_ratio` once for all P targets, stacking x as `(P·d, M)` with the
   index tiled, rather than once per target. That runs one Python loop over M instead of P loops.
3. The §6 table's counts used `f <= 0` (`probe.py:20`), not the proposed rule. The result is 0 either
   way. Note it.
4. M4 (plan:274) is correct as written: `values[p]` is a view, `values[p][idx]` is a copy, and a write
   into it is lost. Keep it.

## Owner settlements: reviewer's reading

| # | settlement | reading |
| --- | --- | --- |
| 1 | spread replay, no screen | supported: the margin is structural (a segment's S is at least 4.2e-4 over 4,274 calls) and the replay is at `rtol 0` with both sides. Fix minor 6 |
| 2 | `CERTAIN_EXIT = 2^-48` accumulated | accepted: no material misclassification found. Correct the two claims in minor 1 and fix major 3 |
| 3 | add `survival_underflow_share` | adopt with minor 5 (plumbing, `to_dict`, the regeneration claim) |
| 4 | W3 fallback | **no exact law reaches it with a failing check**, so the fallback applies (minor 4) |
| 5 | non-finite check in this PR | not yet designed: major 4 |
