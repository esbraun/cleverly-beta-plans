# X130 Part B plan review B1 (rev B1)

**Verdict: amend then implement.** Part B is shaped correctly: refits fixed before any check reads
them, Zhao's coverage tests in place of the global PIT test, a balance identity that holds on
either route, refusals with their texts, and a study whose controls mostly can show their
failures. Two defects block it. Both are in the statistics, and both are confirmed by probes on
the plan's own law D1:

- **B1.** As specified, the coverage test and the balance check read the *mechanism*
  covariates. They are blind to exactly the case Part B was written for: a density or ratio
  fitted on a reduction of `W`. Q-drop is built that way (`treatment_covariates`), and so B1-sep
  and B2-sep fail as written.
- **B2.** The default balance test does not hold its level at the true ratio at `n = 1000`, so
  B2-level's stated pass probability of 0.995 is about 0.92.

One major finding corrects a refit defect that does not exist (F3). Three more majors cover
fold-average policies, the ladder rules' power, and the gate arithmetic. All of these are
amendments, not a redesign. The balance gate needs a re-review once B2 is fixed, because its
replacement statistic has to be measured.

Reviewer: Opus plan review, 2026-12-02.

Counts: **2 blocking, 4 major, 9 minor, 5 nits.**

## What I read and ran

- `plan-B.md` rev B1 in full, with the thread decisions. `plan.md` rev 32: sec. 2.3, 2.5.2, 2.6
  and the Part B paragraph of sec. 1. Also `progress.md`, `sources.md`, `guide/studies.md`,
  `plan-review-23.md` and `study-review.md` (for format).
- cleverly-tmle at `d502d02d`. It differs from `f87df5c7` only in
  `docs/user-guide/methods-learners.md` (`git diff f87df5c7 --stat`). I checked every file:line
  claim that matters (listed under "Checked and holds" below).
- **Zhao et al., arXiv 2102.10473v6, read first-hand.** The full 16-page PDF, fetched from
  arxiv.org/pdf/2102.10473v6 (v6 stamp: "23 Jul 2021"). I read sections 2 and 3.1, Algorithms 1
  and 3, and the proofs of Thm. 1, Thm. 2 and Cor. 1 (Supp. A). The sources entry draft is at the
  end of this review.
- Probes, in `/tmp/claude-0/b-review/probe/`. Each script is named in the finding it supports.
  They used about 12 CPU-minutes.
  - `cov.py`: coverage test on fitted densities, 40 data sets per arm.
  - `bal.py`: balance on fitted ratios, 40 data sets per arm.
  - `oracle.py`, `oracle2.py`, `oracle3.py`: oracle levels, from 600 to 4,000 data sets.
  - `ties.py`: tie rates of the Monte Carlo test.
  - `d1.py`: the law and a route probe.

## Blocking

### B1. The coverage test and the balance check condition on the mechanism covariates, so they cannot see a reduction of `W`

Location: sec. 2.2.1 ("`x_i` is the density's conditioning design: the mechanism covariates"),
sec. 2.2.2 (the basis `B(x)` and the local points), sec. 2.3 ("`W~` (the mechanism
covariates)"), and the Q-drop and Q-ratio-mis pipelines of sec. 5.2.

**Evidence.**

- `CausalData.mechanism_covariates` is `W_g`, the declared subset, when a fit passes
  `treatment_covariates=` (`data/treatment_covariates.py:1-21`, table: "treatment mechanism:
  `W_g`"). Q-drop is declared as "Q-ok's learner on `W` without `W2`
  (`treatment_covariates`)".
- Zhao's Thm. 1 is a statement about regressing on `X`. The proof needs only
  `f_hat(y|x) = f(y|g(x))`. A regression on `g(x)` alone recovers `r_alpha = alpha` exactly
  (proof of Thm. 1, Supp. A). So a coverage test whose regressor sees only the density's own
  inputs inherits Thm. 1's blindness: the very failure it was brought in to fix.
- Probe `cov.py`: D1 at `n = 1000`, density route, 40 data sets per arm, the plan's additive
  spline basis and 199 null draws.

  | pipeline | basis on all of `W` | basis on `W_g` (the plan's) | intercept only |
  | --- | --- | --- | --- |
  | Q-drop (`treatment_covariates` drops `W2`) | 40/40 | 5/40 | 0/40 |
  | Q-ok-like (logistic hazard, all of `W`) | 10/40 | 9/40 | 2/40 |

  With the plan's regressor, Q-drop rejects at about the Q-ok rate. B1-sep (at least 172 of 200
  and disjoint intervals) fails. Its mutation control (intercept only) would then fail
  B1-sep for the wrong reason.
- The ratio has an exact analogue, which the plan does not state. If `A | W_g` is Gaussian with
  a linear mean (D1 without `W2` gives `N(mu_g, 1.25)`), the reduced-law ratio
  `r_g = g_g(a - delta | w_g) / g_g(a | w_g)` is log-linear in `(a, w_g)`. A logistic classifier
  on `(a, w_g)` therefore converges to `r_g`, and by the same change of variables `r_g`
  balances **every** `h(A, W_g)` exactly. Only moments that involve `W2` can fail.
- Probe `bal.py`: D1 plus a `W3 B1` column, classifier route, `C = 1e4`, 40 data sets per arm,
  the plan's default `H`, row sandwich, Bonferroni.

  | pipeline | `H` on all of `W` | `H` on `W_g` (the plan's) |
  | --- | --- | --- |
  | Q-ratio-mis (classifier, `treatment_covariates` drops `W2`) | 40/40 | **0/40** |
  | Q-ratio-mis on the density route | 40/40 | 24/40 |
  | Q-ratio-ok (classifier, all of `W`) | 0/40 | 0/40 |

  If Q-ratio-mis is built the way Q-drop is, B2-sep fails. Sec. 2.3's claim that "a classifier
  that omits a confounder fails it" is true only when `H` contains the omitted confounder.

**Fix.**

1. The coverage test regresses on the full adjustment set (`data.covariate_names`, categorical
   columns one-hot). On a vector fit it also regresses on the other treatment components. This
   is Zhao's `X`.
2. The default balance functions use the same set, plus the categorical treatment components
   (see m5).
3. The local points are taken on that design too.
4. State in 2.2 and 2.3, and in each reading, that on a fit with `treatment_covariates` a
   rejection can mean the declared restriction fails. The fit needs that restriction for its
   interval (`RESTRICTION_TEMPLATE`), so this is a reading the user wants, not a false alarm.
5. Add the ratio analogue of Thm. 1 to 2.3 as a **[derivation]**, with the Gaussian example.
6. Tests:
   - T6(c) runs through `learners()` on a fit with `treatment_covariates`, not only through the
     pure function.
   - A T7 mutation fits a classifier on `W_g` and asserts that the `W_g`-only moments pass while
     the moments on the dropped column fail. That is the nonzero witness for this blind spot.
7. Sec. 5.2: say how Q-ratio-mis drops `W2` (as Q-drop does, via `treatment_covariates`).
   Then B2-sep reads the case above.

### B2. The default balance test rejects the true ratio above 5% at `n = 1000`, so B2-level is not a 0.995 gate

Location: sec. 2.3 ("Test"), cell B2 (B2-level: "Bonferroni is conservative, so a low count is
expected. Pass probability at least 0.995"), cell B4 (the balance half of B4-level), and the
family pass probability.

**Evidence.**

- Probe `oracle.py` / `oracle2.py`: D1, the true ratio `exp(0.5(A - mu) - 0.125)`, the plan's
  default `H` (13 moments), row sandwich, `max |z| > z_{1 - 0.025/13}`.

  | setting | data sets | family rejection rate |
  | --- | --- | --- |
  | `n = 1000` | 1,000 | 72/1000 |
  | `n = 1000` | 4,000 | 0.058 (95% CI about 0.051 to 0.066) |
  | `n = 250` | 3,000 | 0.082 |

- The excess comes from the skewed moments. `r A~^2` rejects at 0.021 against its Bonferroni
  share of 0.0019, with mean `z` of -0.21 and SD 1.13. The `r A~ W~_j` moments come next. The
  normal approximation at the 0.998 quantile is poor for a mean of `r` times a polynomial.
- At a true rate of 0.058, P(at most 69 of 1000) is about 0.92, not 0.995. On D1-C (`G = 200`)
  the cluster sandwich rejected 35 of 600 (0.058), so B4-level's balance half is in the same
  place.
- Probe `oracle3.py`: bounded default functions (`tanh` of the standardized `A` and `W`, the same
  13-moment layout) reject at 0.047 at `n = 1000`, on 4,000 data sets.
- Not stated anywhere: the sandwich needs `E[r^2 h^2] < infinity`. `Scale(1.5)` on a Gaussian
  dose has `E[r^2] = infinity`, because `r` is about `exp(0.28 a^2)`.

**Fix.**

1. Replace the default `H` with bounded functions: bounded transforms of the standardized dose
   and covariates, or B-spline or indicator functions.
2. Calibrate the family by a multiplier (wild) bootstrap of `max |z|` instead of Bonferroni.
   The bootstrap also uses the correlation between moments, which Bonferroni ignores.
3. Measure the replacement's oracle level in the design test, before the declaration, at
   `n = 250` and `n = 1000` and on D1-C. Gate B2-level and B4-level as two-sided 99% ranges once
   it is near-exact, or one-sided at a pass probability recomputed from that measurement.
4. State the finite-second-moment condition in 2.3 and in `validation-methods.md`. Refuse or
   warn on balance where the fit's own ratio diagnostics show an extreme tail. The fit's
   influence curve has the same moment condition.
5. Keep T7's large-`n` exactness check. Add T7(d): at `n = 1000`, the default test's level on
   2,000 oracle data sets lies in its binomial 99% range.

## Major

### M1. F3 is already handled: the result's estimator carries the resolved route

Location: sec. 2.1 F3, the "route pinned" notes in the refit table, T2's route-pin mutation, and
sec. 3's `_learner_assessment.py` row.

**Evidence.**

- `TMLE.fit` fits through `self._resolved(prepared)` (`estimators/tmle.py:2376-2379`).
  `_resolved` returns a copy with `ratio` set to the resolved route and `_resolved_reason`
  recorded (`:3575-3588`). Its docstring says: "The copy is the estimator the result records,
  so a refit of the result reads the same route."
- `ratio_route()` returns that pinned route without re-resolving it (`:3561-3563`).
- Drift, the overfit gap and the swaps all copy `result.estimator`:
  - `_shared_estimator`, `validation/_learner_assessment.py:379`;
  - `_overfit_gap_check`, `:639`;
  - `_swapped_estimator`, `:1023`;
  - all through `_bandless`, `refute.py:5117-5133`.
- Probe `d1.py`: a `ratio=None` fit's `result.estimator.ratio` is `'classifier'`, with reason
  "default: a policy on a continuous or vector dose".

**Consequences.**

1. T2's mutation "with the route pin removed, the `bin_design` case under `ratio=None` changes
   route and fails" cannot fail: there is no pin in `_learner_assessment.py` to remove.
2. The plan's "a swap whose alternative the pinned route refuses ... reports that alternative as
   refused" does not happen today. With a resolved reason, `ratio_route` returns before
   `resolve_ratio` runs, so `refuse_classifier_settings` (`_ratio_route.py:158-161`) never sees
   the swapped learner. A `bin_design` learner swapped onto a classifier-resolved fit runs
   silently on the classifier route, and its `bin_design` is ignored.
3. A dose-MSM fit has `config.ratio_route = None` (`estimators/base.py:183-184`), so
   `result.config.ratio_route.route` would raise.

**Fix.**

1. Restate F3 as an existing invariant. Test it instead of building it: T2 asserts that each
   refit's `config.ratio_route.route` equals the fit's.
2. For a mutation that can fail, set `ratio = None` on the copied estimator and show that the
   `bin_design` case changes route.
3. Decide the swap case explicitly. Either refuse an alternative whose declarations contradict
   the fit's route (with your own text, since the estimator will not produce one), or run it and
   say in the reading that the route was kept. Test whichever you choose.
4. Drop the `ratio` pin from sec. 3's change list.

### M2. Fold-average policies: the balance moments must be restricted to each component's rows

Location: sec. 2.3 ("Moments"), which says it covers "fold-tuned and fitted policies" (sec. 1.1).

**Evidence.** A fold-average policy has one component per outer fold, and "its ratio is zero on
the other rows" (`PolicySet.component_rows`, `interventions/policy.py:4328-4335`). Over all
rows, `phi = 0 · h - h(d_c)` on those rows. The `1` moment has mean
`-(1 - 1/K)`, which flags every fold-average fit.

Also, the plan's citation `policy.py:4341-4345` for "`shifted` already holds each fold's map"
describes `fold_policies`, not `shifted`.

**Fix.**

1. Compute each component's moments on `component_rows[:, c]` only, with that component's rows
   as the sandwich's sample.
2. State the identity conditionally on the training folds, which is where it holds for a fold's
   map.
3. Add T7(e): a fold-average shift on an exact law with the true ratio passes. A mutation that
   uses all rows fails.

### M3. The three ladder rules are powered from Part A's arm-coded rates, with no dose pilot

Location: cells B3, B4, B5 ("pass probability about 1 if Q-ins rejects in 0.95 or more") and
sec. 5.4's pilot list.

**Evidence.**

- `guide/studies.md`, "Power cells": compute each rejection cell's power and reach the floor
  before the declaration commit.
- The only evidence offered is Part A's arm-coded P-ins at 1.0 and P-ok at 0.40. The dose
  pipelines differ in kind:
  - B4 reads the top rung only, at `G = 200` clusters;
  - B5 is in sample with missing outcomes;
  - Q-ok's ladder rejection rate on a density-route fit is unknown.
- The plan's pilot covers timing, Q-drop, Q-ratio-mis and Q-slow, not the ladder.

**Fix.** Add the ladder to the pilot: about 30 data sets each of Q-ok/Q-ins, Q-ok-C/Q-ins-C and
Q-ok-M/Q-ins-M at the declared rungs. That is roughly 4 to 6 CPU-h at the plan's per-fit times.
Compute each rule's pass probability from it in the design test. Declare in advance what
happens if one falls below 0.9: printed only, with the reason, and never retuned after the run.

### M4. The family pass probability counts the wrong gates and assumes an exact balance level

Location: "Family pass probability" (sec. 5.3).

**Evidence.** The plan names "seven gated rules" and multiplies `0.993^2 x 0.995^2 x 1^3`.
The cells declare eight gated rules:

1. B1-level
2. B1-sep
3. B2-level
4. B2-sep
5. B3-ladder
6. B4-ladder
7. B4-level, which has two parts: coverage `[33, 69]` and balance at most 69
8. B5-ladder

That makes nine gates, plus two controls gated to fail (B1's intercept-only control and B2(a)).
The formula has four level terms and three unit terms, which drops two of the sep and ladder
gates. The balance level terms are not 0.995 (B2).

**Fix.** List every gate and every gated-to-fail control with its probability, taken from the
pilot (M3) and from B2's measured level. Recompute the product in the design test, as the plan
already promises.

## Minor

### m1. "Level exactly 0.05 ... ties have probability zero" is false for a discrete basis, and the `+1` p-value is not Zhao's

- `S` depends on `u` only through which of the 10 `alpha` intervals each `u_i` falls in, so it
  is discrete. On a basis of indicators alone (all covariates categorical), or the intercept,
  `S` and `S*` can tie. With `>=` the test is then conservative.
- Probe `ties.py`, intercept only, `n = 1000`, 20,000 data sets: 0.4% of data sets have a tie,
  and the level is 0.0488. Ties are more frequent at `G` near 100 with a few categorical columns.
- Zhao's Alg. 1 and Alg. 3 return `p = B^-1 sum I(S < S^(b))`, with no `+1`, which is slightly
  anti-conservative.

**Fix.** Break ties at random, with `p = (1 + #{S* > S} + V #{S* = S}) / (M + 1)` and `V`
uniform from the check's seed; the level is then exact. Or say "at most 0.05". Mark the `+1`
form as the plan's own **[derivation]** (the standard Monte Carlo test), not as L11's.

### m2. The PIT on a `MixedDensity` is not `mass_between(lower, A)`; vector doses with atoms need their atom probabilities

- `MixedDensity.mass_between` is "the probability that the dose has no atom and lies in
  `[lower, upper]`" (`learners/density.py`, `MixedDensity.mass_between`), so it leaves out the
  atom mass.
- The correct reading is `F_hat(t) = mass_between(edge_0, t) + sum_{a_k < t} p_k`, and at an
  atom `F_hat(a-) + V p_hat(a)`.
- On a vector fit, the dose factor with atoms is fitted on non-atom rows
  (`interventions/joint_density.py:1710`, `fit_mask=train & continuous if atoms`). The
  `densities` dict holds only that continuous part. "One PIT per dose factor from
  `joint.densities`" is therefore wrong at atom rows.

**Fix.** State the formula. Read the vector factor's atom probabilities, or refuse the coverage
test on a vector dose with atoms. T6(d) runs on a real `MixedDensity` object, and its
`V = 1/2` mutation stays.

### m3. The unit-key draw does not make an atom fit and a hazard fit train on one unit subset

- Keeping the `ceil(share * m)` smallest keys of a subset is not the intersection of the kept
  set of the superset with that subset.
- In a probe with 800 units and 30% atoms, the hazard kept 279 units, while the atom fit's kept
  set restricted to non-atom units had 281.
- The PCG64 prefix property itself holds (checked).

**Fix.**

1. Keep unit `u` if and only if `keys[u] < share`. This Bernoulli thinning is consistent across
   every subset by construction, at the cost of a random count. Alternatively, draw the kept set
   once per training fold and pass it down.
2. T4 adds the mixed-density case and a screened learner. `units` must reach a pipeline's final
   step through `_qualified`, as `groups` does (`learners/_fitting.py:218-228`, `:508-509`).
   Otherwise a screened dose learner falls back to the record draw.

### m4. Reuse the estimator's refit refusal

`TMLE._refit_configuration_refusal(data)` (`tmle.py:5049-5088`) already runs
`_configured_for_refit` and then `_preflight_fit_configuration`, and maps each error to a
`Refusal`. It is the chain that `refit()` and `replayability` read. The overfit gap already
refuses before refitting for the outcome scale (`_learner_assessment.py:654-661`). R-B9 should
call `_refit_configuration_refusal` on the switched estimator, not `_preflight_fit_configuration`
directly.

### m5. Vector fits: `H` and the coverage basis must contain the categorical treatment components; T5 depends on it

- Sec. 2.3's `H` uses "each continuous component" and `W`. A policy that moves `F` would be
  balanced on no function of `F`.
- T5 asserts that the vector fit and its scalar reading agree to `1e-10`. In the scalar reading
  `F` is a covariate (`test_point_vector_treatment.py:699-701`), so its default `H` and basis
  include `F`, while the vector's do not.

**Fix.** Build `H` and the basis from the full `W` plus the other treatment components, one-hot
for categorical ones, so both readings build the same functions. T5 states it.

### m6. Say which ratio is balanced on the vector density route

Targeting bounds the categorical factor by `g_bounds` (`PolicySet.design_at`,
`policy.py:5035-5066`). `PolicySet.ratio` is unbounded. Balancing the unbounded ratio checks the
estimated ratio, which is right, but the reading should say that the estimate uses the bounded
one.

### m7. A declared (known) dose mechanism is not covered

A dose fit can declare its treatment mechanism (`tmle.py:3565-3566`, "a declared treatment
mechanism fixes the ratio's denominator"). On such a fit:

- the coverage test is exact without cross-fitting, so R-B3 should not fire;
- drift and the swaps do not refit that density.

State this in 1.3 and give it a T1 case.

### m8. Missing nonzero witnesses for terms that vanish at the truth

- **Categorical-factor calibration slopes.** Add a fit whose cell model is miscalibrated, and
  assert that its slope is flagged.
- **Drift's new movement entries** (log density, ratio, `treatment_observation`,
  `intermediate`). T8 checks only that the names are present. Assert that each moves at share
  0.5 and is zero at share 1.
- **The weighted balance identity.** Add an exact law with known weights, and a mutation that
  uses unweighted means and fails.
- **T6(c).** Give the dropped covariate's coefficient, so its power is computed rather than
  hoped for. The probe's 0.45 conditional SD rejected 40 of 40.

### m9. R-B6's justification does not match the fallback

The basis falls back adaptively to `floor(n/20) - 1` principal components, so at any `G >= 40`
the regression has 20 rows per column. "Below it the regression of 2.2.2 has under 20 rows per
column at its smallest basis" is not the reason for 100. Say plainly that 100 is a power floor,
and that it is declared.

## Nits

- **N1.** The local tests use Bonferroni over three points, while Zhao advocates
  Benjamini-Hochberg (sec. 3.1). Either is valid. Say which you use and why.
- **N2.** R-B2 keeps the scalar `subset` on sampling designs, although the same objection
  applies to it (a row subsample changes the phase-two fraction). Say why it stays. T1 should
  name the plotting-matrix case `learners-point_tmle_two_phase`, whose expectation changes.
- **N3.** T3's scan for `getattr(<learner>, "<name>"` misses class-level markers read through
  constants (`getattr(cls, LEARNER_FAMILY_MARKER)`, `_support.py:954-957`). These feed support
  keys only. List them as not declarations, with that reason.
- **N4.** The "RMS change" of a ratio is dominated by its largest values. A change in log ratio,
  or a median absolute change, reads better.
- **N5.** Unread item 1 can close. I read L11 sec. 3.1 (entry below). It says that power tracks
  the regression's MSE, and recommends choosing the regressor with the smallest validation MSE.
  That choice is data-dependent, and the Monte Carlo null stays exact only if each null draw
  repeats it. The plan's fixed basis avoids the issue. A user `coverage_basis` must depend on
  `x` alone; say so in the keyword's docstring.

## Checked and holds

- **D1.**
  - `E[mu] = 0.2` and `E[mu^2] = 0.815`.
  - `E[(A + 0.5)(1 + 0.4 W1)] = 0.94` and `E[(A + 0.5)^2] = 2.265`.
  - **`psi = 1.60025`.**
  - True log ratio `0.5(A - mu) - 0.125`. A logistic classifier on
    `[a, W1..W4, B1, W3 B1]` represents it exactly.
- **D1-C.**
  - `E[mu_C^2] = 0.975` and `Var(A | W) = 1.25`.
  - **`psi_C = 1.53875`.**
  - `v_g` independent of `(A, W)`, so `E[Y | A, W]` is unchanged.
  - The oracle's density and ratio are those of `N(mu_C, 1.25)`.
- **Binomial numbers.**
  - `[33, 69]` is the 99% range of `Bin(1000, 0.05)`. Pass probability 0.9929, and 0.890 / 0.895
    at true levels of 0.04 / 0.06.
  - `[76, 126]` of 2,000 (0.991).
  - The Clopper-Pearson lower bound at 172/200 is 0.804.
  - B1-sep passes with probability 0.973, 0.837 and 0.391 at Q-drop rates of 0.90, 0.88 and
    0.85.
  - P(at most 69 of 1000) is 0.9965 at 0.05.
- **Coverage test on the oracle.** Probe `oracle.py`: on D1, which has no clusters, the coverage test
  with the plan's basis rejects 43 of 1000. On D1-C (600 data sets) the one-row rule rejected 27 (0.045) and the
  all-rows i.i.d. null rejected 80 (0.133). So B4's coverage control can show its failure. The
  row sandwich rejected 64 (0.107) against the cluster sandwich's 35, so B4's balance control
  can show its failure too (subject to B2).
- **Learned density.** A Q-ok-like learned density rejects at about 0.25 at `n = 1000`
  (10/40). That is inside the plan's assumption that Q-ok rejects at no more than 0.5.
- **F1.** `_TrainingShare._rows` is as described (`_training_share.py:68-98`). The density
  route passes `groups` only when clustered (`density.py:2112-2113`). The classifier route
  passes `groups=unit` (`density_ratio.py:237`).
- **F2.**
  - `getattr` reads at `density_ratio.py:81`, `density.py:1441` and `_ratio_route.py:90`.
  - `isinstance(learner, ScreenedLearner)` at `screeners.py:629`.
  - `screened_learner` wraps after `_shared_estimator` (`_nuisance.py:2707`).
  - `ScreenedLearner.__getattr__` already forwards these flags (`screeners.py:559-567`), a
    precedent for the forwarding design.
- **Refusal sites.**
  - `_learner_refusals.py:126-132` (dose gap, text as quoted);
  - DRTMLE `:1730-1731`, `:1760-1761`; CTMLE `:4334-4344`;
  - fixed-dose refusal `tmle.py:6410-6434`; vector joint-only `:6381-6393`;
  - X53 `tmle.py:5110-5129`;
  - missing-treatment refusal at data construction `causal_data.py:2527-2535`.
- **Other file:line claims.**
  - `resolve_n_folds(..., cluster=)` (`crossfit.py:1136-1142`) and the uncapped call at
    `_learner_assessment.py:643-644`;
  - `_predictions` (`:544-559`) reads no dose mechanism;
  - `_subsample_request` uses the cluster count;
  - the cluster subsample at `refute.py:5643-5651`;
  - the tests named at `test_learner_assessment.py:567-586` and `:472-516`;
  - `_NoStepsLogit` at `test_point_vector_treatment.py:664-667`, h1 at `:737`;
  - the capability sweep argument at `_capability_sweep_support.py:4272`;
  - `docs_map.py:620-623`.
- **Study size.** The CPU estimate is plausible within its stated plus or minus half. B3's drift
  is more likely about 11 CPU-h than 8, since Q-slow carries Q-ok's density.
- **Zhao locators.** The plan's L11 locators are accurate (entry below), except that the `+1`
  p-value is the plan's own (m1).

## Sources entry draft (for `sources.md`)

```markdown
## [L11] Zhao, Dalmasso, Izbicki and Lee (2021), diagnostics for conditional density models

"Diagnostics for Conditional Density Models and Bayesian Inference Algorithms", Proceedings of
the 37th Conference on Uncertainty in Artificial Intelligence (UAI 2021). Read first-hand in the
cloud on 2026-12-02: arXiv 2102.10473v6 [stat.ME], 23 Jul 2021, 16 pages (main text and
supplementary materials A to C). Locators below are arXiv v6.

- Section 2, Notation: the test data `D` is an i.i.d. hold-out set not used to train `f_hat`.
  Definition 1 (global consistency): `H0: f_hat(y|x) = f(y|x)` for every `x, y`. Definition 2:
  `PIT(y; x) = int_{-inf}^{y} f_hat(y'|x) dy'`. Definition 3: local consistency at a fixed `x`.
- Theorem 1 (insensitivity to covariate transformations): if `f_hat(y|x) = f(y|g(x))` for some
  `g`, then `PIT(Y; X) ~ Unif(0, 1)`. So a global PIT uniformity test can pass a misspecified
  model at any `n`. Examples given: a linear model (`g(x) = beta' x`) and variable selection
  (`g(x) = x_S`). Proof in Supp. A.
- Theorem 2: `H0(x)` holds iff the law of `PIT(Y; x)` given `x` is `Unif(0, 1)`. Corollary 1:
  `r_alpha(x) := P(PIT(Y; x) < alpha | x) = alpha` for every `alpha` in `(0, 1)` iff
  `f_hat(.|x) = f(.|x)`. Equation 5 defines `r_alpha` as the regression of
  `I(PIT(Y; X) < alpha)` on `X`. Proofs in Supp. A.
- Section 3.1: regress the indicators on `X` with any regression method ("kernel smoothers to
  random forests to neural networks"), on an i.i.d. test sample not used to construct `f_hat`.
  Local statistic `T(x) = |G|^-1 sum_{alpha in G} (r_hat_alpha(x) - alpha)^2`. Global statistic
  `S = n^-1 sum_i T(X_i)`. For several local tests the authors advocate Benjamini-Hochberg.
  Empirically, power tracks the regression's MSE (citing Kim et al. 2019, Thms. 3.3 and 4.1), and
  they recommend choosing the regressor with the smallest validation MSE. Run the global test
  first, then local tests where it rejects.
- Algorithm 1 (local coverage test p-values) and Algorithm 3 (Supp. B, global coverage test): the
  null is simulated by drawing `U_1..U_n ~ Unif[0, 1]` independently of `X`, forming
  `I(U_i < alpha)`, and refitting the same regression for each of `B` draws. The p-value is
  `B^-1 sum_b I(stat < stat^(b))`, with no `+1`. The grid `G` is left to the user.
- Section 3.3 and Theorem 3: for multivariate `Y` the paper uses HPD values instead of the PIT.
  Theorem 4 (Supp. A): HPD values are also insensitive to covariate transformations.

What X130 Part B takes from it: Theorem 1 (why the global PIT test is dropped), Theorem 2 and
Corollary 1 (the regression target `r_alpha`), and Algorithms 1 and 3 (the statistics `T` and `S`
and the Monte Carlo null by redrawn uniforms and a refitted regression, on held-out PITs). Not
from it: the `(1 + #) / (M + 1)` p-value, the fixed linear-smoother regressor, the per-factor
PITs of a vector dose, the randomized PIT at atoms, and the one-row-per-cluster rule. These are
Part B's own.
```

## Remediation (rev B2, 2026-12-02)

Every finding is adopted; none is rebutted. Section numbers are `plan-B.md` rev B2's.

| finding | change | where |
| --- | --- | --- |
| B1 | The coverage regression runs on the full adjustment set (`data.covariate_names`) plus the treatment components the factor conditions on, whatever `treatment_covariates=` declared. The balance functions use the full adjustment set plus every other treatment component. The reduced-ratio blind spot is derived as the balance analogue of L11 Thm. 1. C2 and C4 (the `W_g`-only basis and `H`) are gated to fail. T6(c) and T7(c) are the witnesses. | 2.2.2, 2.3, 5.3 (G2, G4, C2, C4), T6(c), T7(c) |
| B2 | The default `H` is bounded (`tanh` of standardized columns). The family critical value is Bonferroni on `t` with `k - 1` degrees of freedom, using the row sandwich, or the cluster sandwich on a clustered fit. The condition `E[r^2] < infinity` is stated: `Scale(1.5)` on a Gaussian dose violates it, and a tail-share warning fires at 0.05. Levels were measured on the true ratio before declaring: 0.0415 (D1, `n = 1000`, 4,000 sets), 0.041 (`n = 250`) and 0.045 (D1-C cluster sandwich). The Gaussian, Mammen and Rademacher multiplier bootstraps measured 0.056 to 0.065 at `n = 250` and on D1-C, so they were rejected. | 2.3, 5.3 (G3, G8, C6), 5.5 balance table, T7(d), T7(h) |
| M1 | F3 and its mutation control are withdrawn. The route is stated as an invariant (`tmle.py:2376-2379`, `3560-3562`, `3575-3588`) and tested in T2. The swap case is decided: a swap runs on the fit's resolved route and names any declaration it did not read; on a user-requested route the estimator's refusal is reported. A dose-MSM fit has no route. | 1.1, 2.1, T2 |
| M2 | Each policy component's balance moments read only its `component_rows` (`policy.py:4328-4333`). A fold-average witness is added, with a mutation that reads all rows. | 2.3, 3, T7(e) |
| M3 | A dose ladder pilot ran (58 CPU-minutes, cleverly-tmle `d502d02d`): top rung 0.7, 120 refits, 20 data sets per pipeline. `rho > 1` rejections were Q-ins 9/20, Q-ins-C 11/20 and Q-ins-M 14/20, against 0/20, 0/20 and 1/20 for the correct pipelines. The 0.80 floor is not reachable at `n = 1000`, so G5, G6 and G9 become separation rules (CP intervals disjoint, 200 data sets each), with power printed and quoted in the docs. Pass probability is about 1 at the pilot's rates, and 0.847 / 0.999 / 1.000 at its conservative ends. The ladder cells keep 200 data sets. | 5.2, 5.3 ("Ladder rules after the pilot"), 5.4, 5.5 |
| M4 | The gates are recounted: G1 to G9 (G5, G6 and G9 as separation rules) and G5' (the exact arithmetic check), plus the gated-to-fail controls C1 to C6. Each has a measured or computed probability. The product is about 0.975 at the pilots' point values, and about 0.80 if G2, G5 and G8 all sit at their conservative ends at once. | 5.3 "Family pass probability" |
| m1 | The tie-broken p-value is `p = (1 + #{S* > S} + V #{S* = S}) / (M + 1)`, with `V` uniform from the check's seed, which gives an exact level. It is marked as the plan's own derivation, not L11's. An indicator-only basis is tested with `>=` as a mutation. | 2.2.2, T6(a) |
| m2 | The mixed-density CDF adds the atom masses: `F(t) = mass_between(e_0, t) + sum_{a_k < t} p_k`. The randomized PIT at an atom is `F(a-) + V p(a)`, the plan's own derivation (Czado et al. 2007 manuscript cited for the construction only, eq. (1)-(2), Sec. 2.1, p. 4; (B.1), App. B). A vector factor with atoms is refused (R-B10). T6(d) runs on a real `MixedDensity`, with mutations `V = 1/2` and no atom masses. | 0, 1.4 (R-B10), 2.2.1, T6(d), T6(g) |
| m3 | Bernoulli unit thinning: keep unit `u` iff `keys[u] < share`, one global kept set. `units` reaches a pipeline's final step through `_qualified`. T4 adds the mixed-density case and a screened learner, with the smallest-`k` rule as a mutation. | 2.1 (F1), 3, T4 |
| m4 | R-B9 calls `TMLE._refit_configuration_refusal(data)` on the switched estimator. | 1.4 (R-B9), 2.4, T8 |
| m5 | `H` and the coverage basis include the categorical treatment components (one-hot) and the other continuous components, so the vector and scalar readings build the same columns. T5 asserts this and adds a nonzero witness. | 2.2.2, 2.3, T5 |
| m6 | The vector density route's reading says that the unbounded `PolicySet.ratio` is balanced, while targeting uses the `g_bounds`-bounded one (`policy.py:5035-5066`). | 2.3 |
| m7 | A declared dose mechanism is covered. The coverage test runs in sample (R-B3 does not fire), and drift and the swaps refit only the outcome. T1 and T6(e) cases are added. | 1.1, 1.2, 1.3, T1, T6(e) |
| m8 | Nonzero witnesses are added for each item. The categorical-factor slope is checked with a miscalibrated cell model (T9). Drift's movement entries are zero at share 1 and nonzero at 0.5 (T8). The weighted identity has an unweighted-means mutation (T7(f)). T6(c) gives the dropped coefficient (-0.5, 0.45 of the conditional SD). | T6(c), T7(f), T8, T9 |
| m9 | R-B6's 100 is stated as a declared power floor, not a theorem. | 1.4 (R-B6) |
| N1 | Local tests use Bonferroni over the three points (family-wise, small difference at three points). The reason is stated, and Benjamini-Hochberg is named. | 2.2.2 |
| N2 | The reason the scalar `subset` keeps running on designs is stated. R-B2 covers the new tools. Learner tools for sampling designs are Part D. T1 names `point_tmle_two_phase` (`test_plotting_result_matrix.py:663`). | 1.4 (R-B2), T1 |
| N3 | T3 lists the class-level markers (`LEARNER_FAMILY_MARKER`, `DENSITY_MARKER`, `_support.py:954-957`) as not declarations, with the reason. | T3 |
| N4 | Drift's movement of the density and ratio is the RMS change on the log scale (`log g_hat`, `log r_hat`), so the largest ratios do not dominate. | 2.1 (refit table), T8 |
| N5 | Unread item 1 is closed by this review's L11 reading (`sources.md` [L11]). `coverage_basis` must depend on `x` alone, and its docstring says so. | 0, 2.2.2 |

The Czado, Gneiting and Held locators come from `sources-local.md` sec. 7 (plans main, #1232).
The thread decisions Q1 to Q5 appended to rev B1 are kept at the end of rev B2.
