# X6 PR E1 implementation review: the continuous-time longitudinal TMLE

Reviewed: `claude/x6-part-e` at `1eaa644d`, diff `a5d13ce6...HEAD` (39 files, +8,511/-332), in
`/home/user/x6-e`, read-only. Against plan rev 7.1, §2.5, §3.5.1 to 3.5.12, §4.5 (T-e1 to T-e24),
§7.5 and decisions 8.10 to 8.12, and `plan-review-e.md`. Reviewer: independent implementation
review, 2026-11-25. No code was edited. Scratch experiments ran from the reviewer's scratchpad
against the worktree's `src/`.

## Verdict

**READY WITH FIXES.** There is no blocking finding. The estimator is right where it matters:

- The slot weight drives the tilt, and the follow indicator enters only the score.
- The S = 0 guard, the multinomial exit cell with death before visit, and the covariate term at
  h_k(s_{k+1}^-) are all as planned.
- The continuation is read at counterfactual visit times. Folds are drawn per unit. The influence
  curve is the plug-in term plus the node parts, and its variance is P_n D^2.
- Every estimate is experimental, and no code path can label one supported.

The exact-law tests pass, and the mutations I re-read fail for the right reason. One mutation
(T-e6) is impure but still catches its defect. I also ran a check beyond the suite. On a
20,000-unit draw of law (M), so at fitted nuisances rather than the truth, E1 and X70 agree with
no walk taken: plug-ins to 1e-15 and per-unit influence curves to 2e-14. The bridge to X70
therefore holds off the truth too.

The should-fix items are listed below. Two are user-visible:

- the package's own `Rule` object is refused by a text that says rules are supported (S1);
- spurious `ConvergenceWarning`s come from `CoxHazard(entry=)` (S2).

Three are documentation accuracy:

- the continuation labels under cross-fitting (S3);
- a censoring restriction past the cap that the target statement omits (S4);
- the T-e3 evidence row (S5).

One is a latent false-supported path that E2 would inherit (S6).

## Checks run

| check | result |
| --- | --- |
| `test_continuous_longitudinal_exact.py`, `test_continuous_longitudinal.py`, `test_cox_entry.py` | 82 passed (430 s on a machine shared with another session's `pytest -n 4`, so the wall time is inflated) |
| `ruff check` on `survival/` and the new tests; `mypy` on the five new or edited engine modules | pass; no issues |
| `python -m tests.prose` | no gated finding on the new or edited pages |
| `cox.py` with `entry=None` against `a5d13ce6`'s `cox.py`, loaded side by side: 40 random designs with tied times, n 20 to 3,000; `CoxHazard` with all three term sets (coefficients, Breslow jumps, cumulative hazards, partial likelihood); `select_hazard` with the default library and folds (losses, choice); `StratifiedNelsonAalen` with one and two strata (cells, jumps, curves) | 0 mismatches: bit-identical |
| `CoxHazard(entry=)` on CT segment rows, n = 1,000, seeds 0 to 5, each intensity, inside `select_hazard` folds | reproduces item 8 (seeds 1 and 3, `CoxHazard('treatment')`); diagnosis below |
| E1 against X70 on draws of law (M) passed by multinomial counts, `g_bounds=1e-3`, saturated, in sample | n = 20,000 with no walk (`tol=1e6`): Δψ 1.1e-15, ΔIC 2.1e-14. n = 2,000 with no walk: Δψ 2.3e-5, ΔIC 3.0e-3, and E1 bounded no jump. Targeted: Δψ 2.3e-3 at 2,000 and 1.2e-4 at 20,000. Only the deepest node walks (steps `(0, 0, 9 to 16)`) |
| T-e6 mutation per regime (PL, `nol`) | the "always" regime alone misses by 2.1e-3, so the test catches the defect, but the mutation is impure for "never" (m3) |
| `Rule(..., rule_kind="known")` passed as a regime | refused by C7 with "estimates ... deterministic rules ...; a Rule intervention is not built" (S1) |

## Findings

### Blocking

None.

### Should fix

**S1. The package's own deterministic `Rule` is refused by a self-contradicting C7.**
`src/cleverly/survival/longitudinal.py:381`. `isinstance(value, Intervention)` matches
`cleverly.interventions.Rule` before the `callable(value)` branch at `:383`. A user who passes
`Rule(f, name=..., rule_kind="known")` therefore gets this refusal: "estimates static regimes and
deterministic rules at every decision visit; a Rule intervention is not built in continuous
time". A bare callable is also accepted with no `rule_kind="known"` declaration, which the rest
of the package demands (`Rule` docstring; `refuse_regime_densities`).

Fix:
- Before the generic `Intervention` branch, accept `Rule` with `rule_kind == "known"` by
  unwrapping `.rule`. Keep the package's refusal for `None` or `"estimated"`.
- Decide whether bare callables need the same declaration, and say so in the docstring.
- Add a test of each case.

**S2. `CoxHazard(entry=)` warns `ConvergenceWarning` on ordinary fits, and E1 should fix it.**
The cause is at `src/cleverly/survival/cox.py:343` (`value >= target - 1e-12`).

Reproduced on the CT draw with n = 1,000 and seed 1, `CoxHazard('treatment')`, cause-1 hazard
with entry, both in a fold of `select_hazard` and on all rows:
- the final gradient is 2.8e-10 to 8.2e-10, above `_SCORE_TOL` 1e-10;
- the Newton step is 1.6e-12, just above `_STEP_TOL·(1+|β|)` = 1.2e-12;
- the predicted gain is about 1e-22;
- the evaluated Δℓ of the step and of each halving is −2.5e-12 to −1.2e-11, at |ℓ| ≈ 1,000 to 1,400.

The line search rejects every halving, and the loop breaks unconverged. The same rows fitted
without `entry` converge. The implementer's diagnosis is right in substance: the slack is below
the rounding noise of ℓ. With entry that noise is larger, because `_at_risk` forms each risk-set
sum as a difference of two running sums. The coefficients are at the optimum to rounding, so the
estimates are unaffected. The warning still tells the user something false on default-library
fits, and E2's study would record it.

Fix: in the halving loop, declare convergence when the predicted gain `0.5 * grad @ step` is
below the rounding level of ℓ, for example `1e-13 * max(1, |loglik|)`. Alternatively use a
relative slack of that size. Gate the change on `sets.entry_order is not None`, so that
`entry=None` stays bit-identical to main (T-e13 and the baseline golden and block tests).

No registered study can move, for three reasons:
- the gated variant does not touch any `entry=None` fit;
- the shipped studies' verdicts are recomputed from committed artifacts;
- Python module hashes are not gated.

Applied ungated, the change could move rare stalled `entry=None` fits by about 1e-12 in β.
That would not move a verdict, but it would break bit-identity, so keep it gated. Add a test:
one of the reproducing CT fits raises no warning, with a mutation that restores the absolute
slack.

**S3. The technical reference misstates the continuation labels under cross-fitting, the
default.** `docs/technical-reference/continuous-time-longitudinal.md:125` says "label: node
k + 1's targeted binned sub-distribution". That holds only in sample, where the targeted pass
refits each continuation on the walked node's soft outcome (`source = "fit"`,
`longitudinal.py:1379`). Under `cross_fit=True`, each fold's continuation is fit in an untargeted
training pass (`walk=False`, `:1372`) and stitched, as X70 does (plan 3.5.3). The pooled pass then
tilts it but never refits it on targeted labels. Both are valid, but the page describes only the
in-sample path.

Fix: state both paths in the table row and in the Targeting section.

**S4. The cap's target statement omits a restriction on censoring past the cap.**
- `docs/technical-reference/continuous-time-longitudinal.md:58-70`
- `_longitudinal_nuisance.py:61` (`HISTORY_RESTRICTION`)
- `longitudinal_result.py` (`LONGITUDINAL_LIMITS`)

In the merged segment K*, the death and censoring hazards read x_{K*}, the window of visit K*.
They do not read the window of the unit's actual last visit, so the stated window restriction
does not cover these paths. The death term stays coherent: in the coarsened filtration,
Y − Z_{K*} is a martingale integral against the death hazard given x_{K*}, so node K*'s terms
are the EIF of ψ^{(K*)}. The fit identifies ψ^{(K*)}, though, only when censoring after visit
K*+1 does not depend on the later L or A given x_{K*}. Otherwise the inverse-censoring weight on
those paths is wrong. The error sits on the paths with N^v(τ) > K*, but the coupling bound
P^{G_r}(N^v(τ) > K*) alone does not bound it.

Fix: add one sentence to the page, to `HISTORY_RESTRICTION` and to the cap item of
`LONGITUDINAL_LIMITS`: "past the cap, censoring and the hazards read the window of visit K*".
Also say that K* is chosen on the full sample (m4).

**S5. T-e3 evidence: say what was compared, and add the off-truth bridge.**
- `docs/technical-reference/continuous-time-longitudinal.md:227`
- `tests/unit/test_continuous_longitudinal_exact.py:722`

The row and the test describe agreement "on law (M)". The test runs on the exact weighted law,
where both engines sit at the truth and take no step. It does not run on the 2,000-unit draw of
the plan. That checks the EIF identity term by term at the truth, which is a real check. It
cannot see a difference in how the two engines combine nuisances away from the truth.

My draw experiment closes that gap. At n = 20,000, where every window cell is populated, with
`tol=1e6` so neither engine walks, plug-ins agree to 1e-15 and influence curves to 2e-14. The
run takes about a second.

Fix:
- Add that test, with a multinomial draw passed by counts, `tol=1e6` on both engines and
  tolerance 1e-12.
- Reword the row: exact law, no step taken, and the off-truth untargeted check.
- Record the deviation from the plan in the PR description, with the reason below (check 1).

**S6. `default_nuisances` conflates "a shipped learner class" with "the default libraries".**
`longitudinal_result.py:828` passes `est._default_nuisances_only()` to
`continuous_longitudinal_support(default_nuisances=...)`. That flag is True for any library of
`CoxHazard` or `StratifiedNelsonAalen` members, such as the docstring's one-member
`[CoxHazard("main")]`. So such a fit omits `USER_LEARNER_REASON`. Plan 3.5.9 conditions support on
"cross-fitted, default libraries", and `self._defaults` (`longitudinal.py:595`) computes exactly
that but is never read. Today nothing is wrong, because every label is experimental. E2, building
the supported path on this helper, would inherit a false "default" for non-default Cox libraries.

Fix: pass `est._defaults` for the label. Keep `_default_nuisances_only()` for the C13 in-sample
gate only. Add a one-line test that a one-member Cox library names the user-learner reason.

### Minor

**m1. The walk tolerance is bounded by `MIN_STEP`.** `_longitudinal_targeting.py:629, 637`. The
direction is unit-normalized, so the smallest step, 1e-8, floors how far the score can shrink.
`nol` fits reach about 1e-9, and the tests check 1e-8 (`ATOL`) against mutations above 1e-6. That
is stated in the test docstring and on the page. It is still weaker than the plan's 1e-10 (S9).

Optional fix: scale the trial step by the current score length relative to the first, or end
each node walk with one secant step.

**m2. T-e9 is weaker than the plan, without saying so.** `test_continuous_longitudinal_exact.py:294`.
- Mutation (b) replaces u by s_k in both the features and the live-bin mask, at every node at
  once, and only under `gnol`. The plan asked for node 1, a numeric miss, and node 0, an error,
  separately.
- Mutation (c), the first bin started at s_k while the features keep u, is not separate.

Fix: split (b) by node, and add (c) as a mutation of `ContinuationModel.stack`'s `live` mask
alone.

**m3. The T-e6 mutation is impure.** `test_continuous_longitudinal_exact.py:219`. Setting `p1 = 1`
at later visits makes π(0) = 0 for "never", whose weight is then the floor. That is a different
defect from "the baseline factor only". The always regime still misses by 2.1e-3, so the test
detects what it should.

Fix: mark later visits non-decision inside `_prefix` and `_node_base` (π = 1 for either slot).
Assert on the always regime, or on both.

**m4. Fold dependence of K*.** `_longitudinal_nuisance.py:258-312`. K* is the minimum over folds
of training counts, so it depends on each fold's held-out units too. It also reshapes their
segments. This is a discrete tuning choice that is stable except when a held-out unit is pivotal,
so it is negligible in practice. It is not strictly out of fold.

Fix: one sentence in the docs (with S4).

**m5. T-e23's mutation accepts any `ValueError`.** `test_continuous_longitudinal.py:541`. Match
the message that actually fires, or assert C15 or a non-finite score, as the plan says.

**m6. T-e22 cross-fit mutation assertion.** `test_continuous_longitudinal.py:648`. The assertion
`visit_bound_share == 0.0` is computed from the patched function itself, so it cannot fail. The
witness at `:633`, a held-out stitched jump at one where the row does not visit, carries the
real check. The plan's "non-finite score" consequence does not hold, because the S = 0 guard keeps
the score finite (check 4).

Fix: either drop the tautological line, or assert something downstream, such as a row at risk
after S_k = 0 that holds positive score weight.

**m7. T-e14 departs from the plan's learners.** It uses one-member Cox libraries in sample with
`max_iter=0`, not "the default learners". Monotonicity comes from the binned continuation, which
does use its default learner, so the claim holds. The test also dominates the file's cost, with
20 fits.

Fix: say so in the docstring. Consider fewer seeds or a smaller n.

**m8. Plan §3.5.8 was not followed: `_chunked.py` is untouched.** E1 has its own walk,
`walk_node`, instead of the `Plan`/`_Walker` generalization. This is lower risk to the shipped
engine, and the golden and block tests stay unchanged. The plan's file table (3.5.10) is now
stale.

Fix: record the deviation in the PR description.

**m9. Page text.**
- `continuous-time-longitudinal.md:114` claims Gateaux agreement "to 10^{-14}", but the test
  asserts 1e-10. Quote the asserted bound.
- `:224` says every mutation has "a control where the term vanishes". T-e9b, T-e16b, T-e10 and
  T-e11 have none. Say "with a control where the plan names one".

**m10. The private seam is a constructor keyword.** `ContinuousLongitudinalData` is a public
dataclass, so `_weight=` is accepted by its constructor and by `dataclasses.replace`. Under the
seam, standard errors use n = the number of support points. This is acceptable for a private
seam, but keep it out of every docstring and example, which it currently is.

**m11. Deviation from the plan on `assess()` and `validate()`.** They run, with per-item
refusals, where the plan said "refused". Recorded in the roadmap and on the page; also record it
in the PR description (check 2).

## The eight checks

**1. T-e3 on the exact law (M), not a 2,000-unit draw.**
This is a legitimate design difference, not a hidden bug. On a draw the targeted estimates
cannot agree to 1e-9, so the plan's T-e3 was mis-specified. The window x_k is coarser than the
history that the slot weight's prefix reads. At node 2 the prefix contains π_1(W, L_1, A_0), and
L_1 is not in node 2's window. So the window-saturated initial fit does not solve the weighted
score there. Each engine walks, on a different submodel, to a different point. Those points
differ at second order: 2.3e-3 at n = 2,000 and 1.2e-4 at n = 20,000, roughly O(1/n). My runs show
exactly this: only the deepest node takes steps.

The implementer's other explanation, X70 keeping full cells where E1 bounds jumps, is not what I
see on my draw. E1 bounded no jump. The untargeted gap at n = 2,000 (2.3e-5) comes from window
cells absent from the draw, where the two suites' test learners predict different defaults:
E1's `CellRegressor` and `CellHazard` predict 0, and X70's `CellMeans` predicts the overall mean.
At n = 20,000 that gap vanishes to 1e-15.

The exact-law test carries the bridge claim at the truth: the term-by-term EIF identity,
including the shift map and the guard. It does not carry it at fitted nuisances. The off-truth
check of S5 restores that cheaply.

**2. `assess()` and `validate()` run with per-item refusals.**
This is acceptable, and it mirrors the shipped continuous-survival family (`assessment.py`
`_continuous_longitudinal_item`; capability rows for refute, truncation_curve and corrections).
`refute()`, `continuous_truncation_curve`, `evalue` and the sensitivity facade raise.
`validate().passed` reflects the score, support and nuisance checks, and goes False on an
unconverged walk. Record it as a deviation (m11).

**3. The overlap, weights, balance, calibration and repeats plots refuse.**
Correct: the record keeps no per-row π, weight or repeat. The plot-matrix entry pins each text,
and `curve`, `forest`, `influence` and `learners` draw. The two-arm plotting path is unchanged,
because `dodge=(0,1)`, the pad and the contrast selection all reduce to main's for two arms.

**4. T-e22's "clip to one ⇒ non-finite score" does not hold.**
Confirmed by reasoning. A row whose kept jump of one is followed by a non-visit has S_k = 0. It
stays at risk later, and the guard sets Z = v_v. Every coefficient and residual stays finite, and
the walk reads the score, not the likelihood, so nothing overflows. Catching the mutation through
the bound share works only via the witness (m6).

**5. Visit cap K\*.**

*Design.* Sound. The coupling bound |ψ^{(K*)} − ψ| ≤ P^{G_r}(N^v(τ) > K*) holds, because the two
interventions agree on every path up to L(s_{K*+1}).

By construction, fewer than m units of some training fold reach visit K*+1 before the last
target time. Under random folds that means about m·V/(V−1) ≈ 5.6 units in the full sample with
10 folds, or fewer than 5 in sample. So the bias is O(max weight / n). W2 can fire only when those
few units carry large weights, which is the case it should flag.

*Implementation.* `visit_cap` (`_longitudinal_nuisance.py:258`) counts the followers through
visit K−1 with a K-th visit before the last target time, per training fold. That is the plan's
rule, and it ensures at least m soft labels for every continuation k < K* in every fold. T-e23
checks K* against a hand count on a cross-fitted 200-unit draw.

C15 fires only when some follower visits but a fold falls short. A regime whose followers never
visit gets K* = 0 without refusing, which is right: there is nothing to model.

The W2 share (`longitudinal.py` `_past_cap`) is the IPW estimate with the treatment and censoring
product through visit K*, and S_c(u^-) of segment K* at the slot, all within the window. It equals
the g-formula on PL2 (`test_past_cap_share_is_the_g_formula`, with a mutation).

*Fold leakage.* None in the fitted nuisances. K* itself depends on all units (m4).

*EIF coherence of the merge.* Coherent for the death terms. Censoring past the cap needs the
extra restriction of S4.

*Target statement.* Honest that the fit targets ψ^{(K*)} and bounds the gap. It needs S4's
sentence on censoring. T-e24 confirms exactness at K* = 1 on PL2 to 1e-10, with a merge mutation.

**6. Walk tolerance about 1e-9 rather than 1e-10.**
Confirmed. It follows from the unit-normalized direction and `MIN_STEP = 1e-8`. It is stated, and
the 100× margin to the 1e-6 mutation misses is adequate. An optional improvement is in m1.

**7. Test seams.** Acceptable.
- C13 is lifted by patching `longitudinal._user_learners_in_sample`, a module global read in
  `__init__`. The real refusal is tested separately.
- `_weight` reaches the hazard fit (one-member libraries, `weight=` to the learner, which only
  the test learners accept), the treatment fit (`sample_weight`), the continuation weights and
  the unit weights of P_n. No public argument sets it (m10).
- The three engine seams, `by_unit`, `scheduled_visits` and `floored_weight`, are small pure
  module functions that the mutations patch. Each mutation I read fails its assertion for the
  intended reason.

**8. `CoxHazard(entry=)` ConvergenceWarnings.**
Verified, with numbers, under S2. E1 should fix it, gated to entry fits. The gated fix cannot move
a registered study. `entry=None` is bit-identical to main (40-case side-by-side check above).
T-e13 compares `entry=None` with `entry=0` on the branch only, so my comparison is the evidence
against main.

## Other review points

**Estimator against the EIF.**

| element | where | verdict |
| --- | --- | --- |
| slot weight in the direction, follow indicator in the score only | `node_direction` uses `slot_weight`; `node_scores` uses `slot_weight * follow`; `next_value` filled for followers only | right; T-e16 and T-e16b catch either swap |
| S = 0 guard | `node_curves`: `values = where(survival > 0, z, visit_value)` | right; T-e2d and the T-e3 NaN mutation |
| continuation regression | soft-label hazard on the bin fractions, all of node k+1's rows (deviating at k+1 or not) as labels at the slot | right (B1) |
| order rule | death before visit in `visit_exit`; visit model with deaths shifted by −δ; censoring model with deaths and visits shifted by −δ and entry s_k − δ; S_c(u^-) for the score; jumps at s_k included for censoring after a visit | right; T-e4 and T-e7 |
| shift map | `law_m_data` | right; T-e3 exact, plus my off-truth check |
| unit-level folds | outer by unit; inner labels by unit for the hazards, treatment and continuation | right; T-e21 |
| IC variance | Z_0(0) − ψ plus the node parts; `make_estimate` with n units | right; T-e1 and T-e5 |
| stopping | per-node s_n/N with σ held at the initial pass | right; T-e12 on PL2 and on the stub |

**Refusals and warnings.** C7 (except S1), C9, C10, C11, C12, C13, C14 and C15 (per outer fold),
W1, W2 and the dropped-visit warning are each tested with their text.

**Labels.** `continuous_longitudinal_support`, `RATIO_SUPPORT`, `CONTRAST_SUPPORT` and
`BAND_SUPPORT` return experimental unconditionally. Contrasts and ratios combine to experimental.
The band's support is replaced. No new source line yields "supported". S6 is the latent risk for
E2.

**Regressions to shipped code.**
- `cox.py` with `entry=None`: bit-identical (verified).
- The `_TargetedRisks` refactor: a move of `curve`, `contrast`, `ratio`, `_derive` and `to_frame`.
  The only change is the difference rows looping over `arms[1:]`, identical for two arms.
  `ContinuousSurvivalResult` overrides `_predictable` to return `self.predictable`, so the
  switched path is unchanged.
- `_memory.py`: additions only.
- Plotting: identical for two arms.

**Fast-tier cost.** The implementer reports 62 s and 21 s serial. My shared-machine run cannot
confirm it. The heavy items are T-e23 (cross-fitted, 10 folds) and T-e14 (20 fits); see m7.

**Docs.**
- `continuous-time-longitudinal.md` matches the code except S3, S4, S5 and m9.
- The `survival.md` section leads with the main path, defines its terms, and states the window
  assumption in plain words.
- No em dashes, and no gated prose finding.

**Smoke (item 9).** This is informational for E2 and 8.12. Each node holds dense (E, c, M) arrays
over the full grid, so peak memory grows roughly as n·M, and M grows with n. The figure of
2.75 GB at n = 1,000 fits E2's design. A 30-node X70 comparator at over 3,000 s per fit is the
budget question for E2's declaration, not for E1.
