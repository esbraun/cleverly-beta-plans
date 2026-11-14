# X101 plan review (rev 1)

**Verdict: amend then implement.** Counts: 0 blocker, 5 major, 10 minor, 4 nit.

Three majors touch PR 1: M1, M3 and M4. Amend them before implementation starts. M2 and M5 touch
PR 2 only. Fix them in the plan now, so the pre-queue design review starts from a design whose
power cells can be powered.

Reviewer: adversarial statistical and code review, 2026-11-14. I read the plan at
`rows/X101/plan.md` rev 1 (uncommitted), `guide/step-prompts.md` sections 0 and 2,
`guide/science.md`, `guide/studies.md` and `guide/decisions.md`. Code is cleverly-tmle
`origin/main` `7da99c5`, read with `git show`, and the working tree was not touched. Scratch
scripts are in `/tmp/claude-0/-home-user/246f8841-7383-5160-b5d4-ee4f1dd47e9e/scratchpad/law/`.

## Verified plan claims

| claim (plan locator) | verdict |
| --- | --- |
| The floor enters only through `1 / max(pi S_c, b)` (`engine.py:605-607`), and the walk never writes the initial jumps in place (`_targeting.py:353`) (section 0) | true. `current = np.asarray(dlam)` is replaced, never written, so one `dlam` can seed several walks |
| `fit` 436-480, `fit_data` 482-499 and `_fit_arrays` 501-713 split into `_initial` (512-604) and `_target` (605-671) with no numeric change (3.1) | feasible, with one gap: one `rng` (`engine.py:538`) feeds the outer folds, the inner folds of every fold (555) and the off-grid draws (649). See m1 |
| The memory discipline of `engine.py:613-630` is kept (3.1) | true for the fit if `_target` pops `dlam` out of `_Initial`. False for the curve, which must keep the initial `dlam` alive through every walk. See m1 |
| Seeds reach the folds, the lasso members (`engine.py:201-203`) and the off-grid draws (3.1) | incomplete. A user `treatment_learner` (`engine.py:224`), sklearn hazard members (`cox.py:419-426`) and the band (`engine.py:700`) are left out. See M4 |
| `resolve_assessment_seed` reads `result.estimator.random_state` (`utils/random.py:12-23`) | true |
| The placebo and noise refits draw the fit's folds, because folds stratify on the event code (3.2) | true (`_stratified_folds(D, ...)`, `engine.py:243-249`, 540, 555) |
| The point subset rule is "`round(subset_fraction * n)`" (3.2) | false. The point rule is `min(n, max(20, int(fraction * n)))` (`refute.py:4840`). See m4 |
| The point and structural subset refits redraw folds (implicit in 3.2) | false. Both freeze each drawn unit's original fold label (`refute.py:4889-4912`, `_sliced_folds`), so that "a new source of fold noise" stays out of the scatter. See M1 |
| `_CHILD_SEED_TAGS` (`refute.py:855-860`), `_on_draw` (4660), records at 5216-5470, `refute_refusal` 2003-2006 and `refute` 5058-5059 | true at those lines |
| Markov and noise_nodes sentences at `refute.py:1201-1204` and `1239-1242` | true. Both say "a point-treatment fit", see n3 |
| The X82 rule: 200 trials pass at 17 or fewer rejections, and 50 power trials pass at 38 or more (`refuter_calibration_longitudinal.py:1-120`) | true. P(pass at size 0.05) = 0.988 and P(pass at 0.15) = 0.0043 (command 1) |
| Family pass 0.988^8 = 0.91 if independent (5) | true: 0.907 (command 1). Its sensitivity to the true size is not computed, see m10 |
| `fit_configuration` 252-275; `FitConfiguration` fields | true. 3.2 omits `treatment_kind` (m5) |
| `learner_fingerprint` of each library member (3.2) | a `CoxHazard` has no `get_params`, so each member prints as `"CoxHazard"` (`_interpretation.py:101-104`). See m5 |
| Capability rows `assessment.py:718-735`, the longitudinal refute row 520-533, `replayability` 1847-1853, field order of `Replayability(True, False, False, ok, False, missing, rerun_configuration=ok)` | true. Argument 4 is `refit_nuisances` |
| The longitudinal replay contract: reproduce at the fitted bound first, refuse on mismatch (`longitudinal/estimator.py:10056-10069`) | true, and it uses exact equality (`_fitted_replay_matches`, 9756-9786). See m2 |
| The point curve columns (`positivity.py:1608-1638`); `plotting/_sensitivity.py:168` keys on `bound` and `truncated_fraction` | true. The point `truncated_fraction` is the share of units with any binding denominator over both arms (`positivity.py:1787-1803`). See M3 |
| `g_bounds` off `"auto"` reads experimental (`result.py:48-59`, `159-164`) | true. It also makes the fitted-floor row experimental when the fit used `"auto"`, see m3 |
| The sweep fit (`_capability_sweep_support.py:1110-1136`) runs well under a second; the kind sits at line 1326 | true. In sample it takes 0.086 s and cross-fitted 0.57 s at n = 300 (command 4) |
| The binding-floor law at `test_continuous_survival_assessment.py:280` | true (`_arm_censored`, 282-294) |
| A fit at n = 1,000 takes about 5 s (`tests/studies/continuous_survival.py:15`) | true. A cross-fitted default fit took 4.1 to 5.1 s on one thread (command 3). The 14 core-hour budget follows |
| The continuous rows in `docs/technical-reference/continuous-time-survival.md:113-147` and the anchors 202, 1472 and 3005 in `validation-methods.md` | true |

## Theory checks (the focus questions)

**Is the placebo null exact for the risk difference and the log ratio? Yes for the identified
functional, and the plan's argument holds.** The argument can be stronger in two places. Treat
censoring as cause 0. Then `P(T~ >= u | a, L) = S(u- | a, L) S_c(u- | a, L)` holds for the
observed cause-specific hazards whether or not `C` is independent of `T` given `(A, L)`. So the
functional `Psi` and its efficient influence curve are functions of the observed law alone, and
the TMLE is a regular estimator of `Psi(P*)` on the placebo law without CAR. The plan's sentence
"the null is a property of the arm-symmetric observed law" is right. The missing step is why the
estimator, and not only the functional, reads 0:

- Under the permutation law the hazard of `T` given `L`, marginal over the real `A`, is a mixture.
  So every main-terms Cox model is misspecified on the placebo law, even on a law where it is
  correct, and so is the censoring Cox model whenever censoring depends on `A`. Double robustness
  does not rescue the null.
- What rescues it is symmetry. `A*` is independent of `(L, T~, Delta)`. At `beta_A = 0` the
  risk-set mean of `A*` equals its marginal mean, so the Cox score for `beta_A` is 0 there for any
  `beta_L`. The same holds for the logistic propensity. The working models' limits are therefore
  arm-symmetric, and the limiting difference is 0 exactly under any misspecification.
- The placebo `t` is self-normalized: `mean / (sd / sqrt R)` over refits (`_readings.py:114-135`).
  It never uses the influence-curve SE except as the degenerate floor. So the reading does not
  need the IC variance to be valid on the misspecified placebo law.

One caveat belongs in section 2 (m6). The reading tests the permutation-conditional mean
`E_perm[psi* | data] = 0`. The engine is label-equivariant up to arm coding, so that mean is 0
exactly when `n1 = n0` and carries a bias of order `1/n` otherwise. Under cross-fitting the
placebo refits share the fit's folds, which is harmless: folds read only `D`.

**Arm risk.** The refusal is right, and its reason code matches the point refusal of an outcome
level (`refute.py:1695-1718`, invalid declaration). The text's condition "censoring is independent
given the covariates alone" is the right one (`C` independent of `T` given `L`).

**Subset.** The reference `SE^2 (n/m - 1) n/(n - 1)` holds for an asymptotically linear
estimator whose refits keep the fit's split. The plan redraws the split on every subset, so the
scatter gains fold-assignment noise that the reference omits (M1).

**Random common cause.** Correct, and descriptive as on every family.

**Truncation curve.** The facts are right, given one precision. "The cells the walk reads" are
all `(2, n, M)` cells. `evaluate` masks the score to the received arm, but `_direction`
multiplies `problem.weight[a]` into every unit's tilt in both arms (`_targeting.py:194-195`). So
a floor that binds only counterfactual cells moves `psi`. On the sweep fit, `bounded_share = 0.0`
while `last_time_floor_share = 0.02` at the auto floor 0.0506 (command 4). This drives M3.

**Refit reproduces the fit exactly? Yes, within one process, once m1 and M4 are fixed.** The
default Cox learners are a deterministic Newton fit (`cox.py`), and the default logistic members
are lbfgs or seeded saga. The fit is not exact across BLAS thread counts or library versions (m2).

**Storage: the right design.** Storing `copy.copy(estimator)` with the resolved seed, and a
`ContinuousSurvivalData`, adds `n x (p + 3)` values to an artifact that already holds the
`(2, n, K)` retention array and the fitted selections. Save size and memory do not change
materially, and joblib with cloudpickle round-trips both (`architecture-invariants.md:465-470`).
The alternative of storing the initial `dlam` (about 400 MB at n = 4,000, `engine.py:619-628`)
would be wrong. One nit on the copy is n2.

**Simulated confounding in this row? Yes.** Part (b) is in the roadmap's X101 acceptance
(`roadmap.md:839-845`). PR 3 with a design note and its own review first is the right sequence.

## Findings

### Majors

#### M1. Subset refits redraw the cross-fitting split, so `rho` measures fold noise the reference omits

Evidence: `refute.py:4889-4895`. "A subset refit that redrew its folds would mix a new source of
fold noise into the scatter it measures. Each drawn unit keeps its original label." The point,
longitudinal and structural subsets all freeze folds (`_sliced_folds`, `structural_frozen_folds`).
Plan 3.2 refits each subset with `refit(replacement, random_state=seed)`, and the engine then draws
new folds for the subset (`engine.py:538-541`). The `rho` reference
`SE sqrt((n/m - 1) n/(n-1))` (`_readings.py:166-193`) has no term for that noise.

The size of the effect matters even when the excess is small. A true spread 5% above the
reference raises the two-sided chi-squared size from 0.050 to 0.069. That lowers the 200-trial
pass probability of one cell from 0.988 to about 0.84 (commands 1 and 2). Four such cells then
fail the family. The PR 2 study would measure a different rule from the one the point and
longitudinal rows license.

Remediation:

- Add a private fold override to the engine, for example `_initial(data, seed, folds=None)`, and
  pass it through `refit(..., _frozen_folds=labels)`.
- The subset passes each drawn unit's original outer label, compacted as `_sliced_folds` does. An
  in-sample fit keeps one fold.
- Record the fit's outer fold labels on the stored estimator, or in the record.
- Add a witness to T6: the subset refit's fold labels equal the fit's labels at the drawn rows.
  The mutation is a redrawn split, which fails that equality.
- Section 2, Subset, then states that the refits keep the fit's split.

#### M2. The PR 2 stale-row power cells cannot reach per-trial power 0.95 on the declared law

Evidence: the true risk differences on `continuous_survival_law` at the gated times are about 1 SE
for cause 1 and about 2 to 2.7 SE for cause 2.

| cause, time | RD | RD / SE |
| --- | --- | --- |
| cause 1, t = 1.12 | -0.0307 | -0.88 and -0.97 |
| cause 1, t = 2.32 | -0.0248 | -0.73 and -0.72 |
| cause 2, t = 1.12 | -0.0597 | -1.84 and -2.70 |
| cause 2, t = 2.32 | -0.0824 | -2.49 and -2.70 |

The RD column is `TRUTH`. The RD / SE column comes from two cross-fitted default fits at
n = 1,000 (command 3).

A stale-row placebo's mean is roughly `s psi_hat`, where `psi_hat` is that trial's own estimate.
Its permutation spread is roughly `sqrt(1 - s) SE`, so `t ~ sqrt(20) s psi_hat / (sqrt(1 - s) SE)`.
With `psi_hat / SE ~ N(-0.8, 1)` on cause 1, a sizable share of trials have `psi_hat` near 0, and
no stale share detects anything there. Per-trial power 0.95 needs `|psi_hat| / SE > 0.08` to be
the binding condition, which forces `s / sqrt(1 - s)` of about 10, that is `s` of about 0.99. That
defect is the original data, not a stale-row defect. X82's longitudinal law had a contrast of
1.2, far above its SE, which is why the rule worked there.

Remediation: pick one of these in rev 2, before the design review.

- (a) Add a power law with a material effect on every calibrated difference, for example the
  arm-specific term raised so that each RD is at least 4 SE at n = 1,000, and keep the size cells
  on the registered law.
- (b) Give the placebo power cells a defect whose detectability does not depend on the sample's
  effect, for example stale rows on a law with a fixed large effect.

Either way, compute per-trial power from the probe in the design test, as `studies.md` "Power
cells" requires. Do not size "on the weakest of the 4 differences" of the null-ish law.

#### M3. The curve's `truncated_fraction` misses the counterfactual cells, which the floor changes

Evidence: `_direction` applies the bounded weight to both arms of every unit
(`_targeting.py:194-195`). The sweep fit has `bounded_share = 0.0` and
`last_time_floor_share = 0.02` (command 4). Plan 3.3 step 5 defines `truncated_fraction` as "the
bounded share of received-arm followed cells at `b`". On such a fit the curve's second panel
(`plotting/_sensitivity.py`, labelled "the share of units capped") reads 0 while `psi` moves. The
point column is the share of units with any binding denominator, over both arms
(`positivity.py:1787-1803`). T11's "two floors below `min pi S_c` give `truncated_fraction = 0`"
is true, but it hides the case the curve exists for.

Remediation:

- Define `truncated_fraction` as the share of units with any `(arm, u <= t_K)` cell of
  `pi S_c(u-)` below `b`. That matches the point unit share.
- Keep `bounded_share` (received arm, followed cells) and `last_time_floor_share` as extra
  columns.
- State in 2 that "the cells the walk reads" are all `(2, n, M)` cells.
- Add to T11 a nonzero witness on the sweep fit: a floor between the global minimum and the
  received-arm minimum moves some `psi`, while `bounded_share` stays 0. The mutation is a curve
  that floors received-arm cells only, which leaves `psi` flat and fails the witness.

#### M4. A user learner is not seeded, so the replay and refits of such a fit are not reproducible

Evidence: `_fit_propensity` fits `clone(learner)` with no seed (`engine.py:224`). `_clone` falls
back to `sklearn.clone` for a non-Cox hazard member (`cox.py:419-426`). Neither goes through
`seed_unset`. `docs/architecture-invariants.md:76-95` ("A seeded fit is a function of its data
and seed") requires that "a user learner fitted outside those two routes takes the seed in scope
through `seed_unset`". With a SAGA or forest `treatment_learner` left at `random_state=None`, the
truncation replay refuses every time, and the random-common-cause shift absorbs learner noise
that `paired_shift` attributes to the noise column. Plan 3.1's seed list also omits the band
(`engine.py:700`), which reads `self.random_state`. An unseeded fit's band then differs from a
refit's band at the stored seed.

Remediation:

- Route the user treatment learner and each sklearn hazard member through
  `seed_unset(learner, seed)` with the resolved seed.
- Pass the resolved seed to `simultaneous_bands`.
- Add to T2 a refit of a fit with an unseeded SAGA `treatment_learner`. It must reproduce bit for
  bit, and the mutation without `seed_unset` fails.

This is a defect found along the way. It moves no registered study, because the study uses the
default learners, so fix it in this row.

#### M5. Scoping the PR 2 verdict by the estimate's support label lets the verdict widen without a measurement (open question 2)

Evidence: `CalibrationScope` "records the configurations the cells covered"
(`_interpretation.py:21-25`). `continuous_survival_support` belongs to the estimator's study. If
X6 part (a) lifts the early-time label, or a study adds a cause count, the event-share band at
`result.py:27` moves, and the refuter verdict extends to times and designs its cells never ran.
The plan's reason, "cannot drift from it", is the defect: the verdict drifts with it
automatically. The support label also cannot see dependent censoring or imbalanced arms (m6).

Remediation:

- Add explicit axes read off the fit: `event_share` (a range, from the estimand's time), `causes`
  (`{2}`), and the existing `n_min`. Set them to the measured cells' range.
- The support label may stay as an additional restriction, so a ratio stays descriptive, but not
  as the sole scope.
- Answer open question 2 with "explicit axes".

### Minors

**m1. The split must carry the generator, and the curve's memory claim is wrong.** The off-grid
draws (`engine.py:649`) consume `rng` after the nuisance phase. `_Initial` must therefore carry the
generator state, and `_target` must take a fresh copy of it at each floor. Otherwise the replay's
`off_grid_share` differs and T1 or T2 catch it late. The curve keeps the initial `dlam` alive
during every walk, which is one extra `(2, J, n, M)` array (about 400 MB at n = 4,000) over the
fit's peak. State that, and state that the fit path pops `dlam` from `_Initial`, so the fit's
discipline holds.

**m2. The replay tolerance is inconsistent (open question 3).** Step 3 allows
`1e-9 + 1e-6 se` on `psi`, but it demands exact equality of `initial_psi` and the shares. Any
drift that moves `psi` moves `initial_psi` first, so the tolerance never applies. Use exact
equality throughout, as `_fitted_replay_matches` does. The refusal text should say that a refit
reproduces the fit bit for bit only under the same library versions and BLAS thread settings,
and should name `cleverly.load`'s `VersionMismatchWarning`. Answer open question 3 with "exact,
refuse otherwise".

**m3. The fitted-floor row reads experimental.** Step 4 sets `settings["g_bounds"] = b` on every
row. At `b = record.weight_floor` on an `"auto"` fit, that labels the fit's own row experimental,
which differs from the fit. Keep the fit's settings at the fitted floor, and assert in T12 that the
row's `support` equals the fit's.

**m4. The subset draw rule, and refusals after many refits.** Use the point rule
`min(n, max(20, int(fraction * n)))` (`refute.py:4840`), or state why it differs. The engine
refuses a subset whose arm lacks an event of some cause by the first target time, or whose arm's
follow-up ends before the last target time (`engine.py:516-534`). Raising that through `_on_draw`
after k refits wastes those refits. Check every draw against those two guards before the first
subset refit, as `structural_subset_refusal` does (`refute.py:5435-5439`).

**m5. Configuration axes.** `learner_fingerprint(CoxHazard(...))` returns `"CoxHazard"`. It cannot
tell `CoxHazard("main", penalty=5)` from the default, because the class has no `get_params`. Use
`repr(member)` for hazard members, the names `HazardSelection` already records. Add
`treatment_kind="discrete"` to the 3.2 axis list.

**m6. State the placebo's limits and the symmetry argument in section 2.** Add the argument above:
the Cox and logistic limits are arm-symmetric under the permutation law, and the `t` is
self-normalized. Add the permutation-conditional-mean caveat, which bites when `n1 != n0`. The
PR 2 law is balanced (about 50% treated, 477 to 501 of 1,000 in command 3) and has independent
censoring. Neither imbalance nor arm-dependent censoring is exercised. Add a reporting cell on
`sample(..., dependent_censoring=True)` and one with an imbalanced treatment, or write both into
the scope sentence as unmeasured.

**m7. T11's mutation can be vacuous, and an exact witness is missing.** "Flooring `pi` alone fails
step 3's exact match of `bounded_share`" detects nothing on a fit whose `bounded_share` is 0 at
both floors, and the sweep fit is one (command 4). Run it on `_arm_censored`. Add the strongest
exact check the design allows: the curve row at `b` equals
`result.estimator.refit(result.data, random_state=seed)` built with `g_bounds=b`, in `psi`, `se`
and the record's shares. This follows because the floor enters only through the weight.

**m8. T1's stored bit-for-bit snapshot breaks the library-version policy.** CLAUDE.md requires that
a test "tolerate rounding changes from library versions". A committed snapshot of saga or lbfgs
floats fails on the next scikit-learn or numpy bump. During development, compare the split path
against main's `_fit_arrays` once. Commit an in-process equivalence instead, either fit against
`_initial + _target` or `fit` against `fit_data`, plus T2's refit identity.

**m9. X105 overlaps X6 part (d).** The `bootstrap_stability` and `bootstrap_measurement_error`
refusals rest on "a unit drawn twice must share a cross-fitting fold". That is the same mechanism
the full-refit bootstrap of X6 (d) needs (`roadmap.md:821`). Either route those two refusals to
X6 with a note, or have X105 name X6 (d) as its dependency, so the mechanism is built once.

**m10. PR 2's family pass is computed only at exact size.** The per-cell pass probability drops
fast with the true size: 0.988 at 0.05, 0.943 at 0.06 and 0.835 at 0.07 (command 1). A placebo
conditional bias of 0.1 sd gives size 0.071 (command 2). Before the declaration, the design test
should compute the family pass from the pilot's measured per-cell rejection rates and their
uncertainty, not only from 0.05 and the correlation. This is the predictive rule of `studies.md`
"Sizing" applied to rejection cells.

### Nits

- **n1.** CI cost: PR 1's tests run about 150 to 250 refits, not 25. T4 runs 20 placebo refits
  plus 20 stale ones, then T6 runs 20, T7 runs 20, T8 runs 40 and the sweep runs 40. At 0.086 s
  each in sample (command 4) that is still well under a minute. Correct the count.
- **n2.** `copy.copy(self)` shares the `arms` and `causes` dicts with the caller's estimator. Copy
  those two.
- **n3.** The `placebo_mode="markov"` and `noise_nodes=True` sentences say "a point-treatment fit".
  Give the continuous fit its own text, for example "a continuous-time survival fit has one
  baseline treatment, which the placebo permutes ('permute') or draws ('draw')".
- **n4.** Docs: add `docs/api/plotting.md:100` (the curve now draws) to section 7. In the
  technical reference, state that a refute at n = 4,000 costs about 40 refits of 60 to 120 s
  each (`continuous_survival.py:15`). Specify T4's law, since the sweep law gives a risk
  difference of about 0.17 and `t` of about 4 at n = 300 (command 4).

The separate adapter `continuous_survival_refute` would copy about 250 lines of record
construction from `refute.py:5216-5470`. Factor the record builders, or hook the continuous refits
into the shared loop as the structural adapter does. Treat this as part of m4's change, not a
separate finding.

## Open questions, answered

1. Open X105? Yes, roadmap only, but name X6 (d) for the resampling refits (m9).
2. Support label or explicit axes? Explicit axes, with the label as an extra restriction at most
   (M5).
3. Replay tolerance? Exact equality on every compared field, as the longitudinal replay does
   (m2).
4. Accept `"draw"`? Yes. It stays descriptive under `placebo_draws={"permute"}`.
5. Subset `rho` on arm risks in PR 2? No, agreed.
6. Simulated common cause here? Yes, PR 3 after a reviewed design note. Part (b) is in the row's
   acceptance.
7. The default grid `f x (1/4, 1/2, 1, 2, 4)`? Yes. The `1x` point must be exactly
   `record.weight_floor`.

Scope against other rows: no finding. F16 keeps the bounds, X6 (c) keeps the E-value, and X104 only
reuses the storage pattern. The linear-remainder verdict "not applicable" is right, because no
estimator, mechanism or reduced regression changes.

## Commands

All commands ran from the scratch directory with `/home/user/cleverly-tmle/.venv/bin/python`.

1. Binomial pass probabilities:
   `binom.cdf(17, 200, p)` gives 0.9879 at p = 0.05, 0.9429 at 0.06, 0.8351 at 0.07, 0.6634 at
   0.08 and 0.0043 at 0.15. The family of 8 at 0.05 gives 0.9073. `binom.sf(37, 50, p)` gives
   1.0000 at 0.95 and 0.8139 at 0.80.
2. Two-sided sizes:
   - chi-squared on 19 df, size at true ratio `rho`: 0.0533 at 0.95, 0.0500 at 1.00, 0.0686 at
     1.05, 0.1092 at 1.10.
   - `t_19` with noncentrality `sqrt(20) b`, size at bias over sd `b`: 0.0552 at 0.05, 0.0709 at
     0.10, 0.0977 at 0.15, 0.1360 at 0.20.
3. `se.py`: a cross-fitted default `ContinuousSurvivalTMLE` on `continuous_survival_law.sample`
   at n = 1,000 and `TIMES[1:]`, seeds 1 and 2 (the RD / SE column of M2). n1 was 501 and 477.
   The fits took 4.1 s and 5.1 s.
4. `t300.py`: the sweep law and fit at n = 300. In sample took 0.086 s per fit and cross-fitted
   0.57 s. The floor was 0.0506, `bounded_share` 0.0, `last_time_floor_share` 0.02, and
   `p1` ranged from 0.020 to 0.972. Cause 1 RD at t = 1 was -0.167 with SE 0.042.

The commands imported `cleverly` from the working tree, at `e71aeeb`, a merge of main into a
thread branch. `git diff --stat HEAD origin/main -- src/cleverly/survival` is empty, so the
engine matches `origin/main`.
