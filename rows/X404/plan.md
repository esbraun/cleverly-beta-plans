# X404 Give a restricted mean difference the same interval in any time unit
Rev 1, 2027-01-01

## 0. Sources read

Library ab7b9df6ae9d323ca24831803b1a2ad1e06a211b. E, F and I below abbreviate
src/cleverly/longitudinal/estimator.py, src/cleverly/inference/results.py and
src/cleverly/inference/influence.py. Other source paths start at src/cleverly.
Plans c0033762af8be4a051284bddd2967cfa9b2ed17f.

- scope.md and scale.py give the two-grid witness. BASE refuses the example's
  single two-fold split (E:13897, learners/crossfit.py:1680). Use five.
- docs/technical-reference/longitudinal-tmle.md:3123 gives the linear TMLE.
  E:3641 gives the sign and cause convention. I:3247 and I:3381 give the
  current policy, correlation and variance safeguards. No external paper
  inspected or needed for the change of units. No new coverage claim.
- CLAUDE.md:23, docs/architecture-invariants.md:33, docs/roadmap.md:229,368,
  guide/science.md and guide/cautions.md §§4–5 govern compatibility,
  natural extensions and evidence. Follow guide/early-challenge.md before build.

## 1. Scope

Repair grid RMST and RMTL, computed and stored, including one-cause loss in
competing risks. Keep the unit-spacing interval in all units, including its
test, standard error, withholding and existing supplements. No option, refusal,
new caution, changed floor or label work. Carry existing reasons including
not_solved for an unsolved equation and thin_data/few_events when applicable
under X413. Leave today's grid-specific qualification at E:3556–3633 intact.

S3 retained. In probes/frequency.py, 30 consecutive fresh panels at each n,
two static policies, five folds, all 60 showed MOVER vs identity. Median/max
absolute worst endpoint gap in days was .055197/.246012 at 140 and
.002168/.005567 at 1000. Zero inclusion changed 0/60. This is conditional on
requesting the first nonconstant difference. No usage denominator exists here.

Audit of adjacent routes (search linear_functional, smooth_contrast,
with_components, bounds and _linear across src/cleverly):

- The other grid sum at E:3991 is a level. Continuous-time areas build directly
  (survival/result.py:1202–1254). Costs with Gaussian outcomes have no binary
  bounds even when scaled (I:274). Dose curves report levels
  (estimators/dose_response.py:2321), MSM slopes too (targets/builtin.py:1006).
  None of these native builders infers this pair from grid coefficients.
- A user callback d*(risk0-risk1) at E:3076 also switches, as probes/attack.py
  shows. F:1441 is shared with estimators/base.py:1357 and survival/result.py:1506.
  A callback gives no declaration that it is globally linear. Even its exact
  derivative and value at one point cannot distinguish addition of a squared
  deviation from that point. Do not infer a time unit from such a callback.
  Scope here is the library-defined functional with known coefficients.
  Document the callback limitation and test explicit downstream contrasts of
  stored results. No change to the general callback contract or fitted risk ATE.

## 2. Theory

For fixed grid g, h_k=g_(k+1)-g_k>0 and restriction g_m, write F_ajk for
the identified cumulative incidence under plan a. Assume consistency, no
interference, sequential exchangeability and positivity for treatment and
observation, and the fitted risks' regularity and nuisance-rate conditions.
Then loss to j is sum over k<m of h_k F_ajk. Survival time is g_m minus
the sum of losses. Subtract the reference, cancelling the constant.
The path derivative of c+sum w_i F_i is sum w_i E[D_i S] for every score S,
so the centered curve is sum w_i D_i. Its empirical equation and remainder
are the same weighted sums by subtraction. Fixed finite weights preserve
second order. No new regression on an estimated index or linear remainder,
hence no new H1/H2 exception. Preserve source restrictions.

With one spacing d and two risks the target is d Z, Z=F_b-F_a for RMST,
F_a-F_b for loss. For any positive d the curve, score and SE multiply by d,
covariance with an unchanged coordinate by d, variance by d squared.
For an interval [L,U], dZ belongs to [dL,dU] iff Z belongs to [L,U].
The same equivalence for each null and confidence level proves inversion.
All arm decisions are made before multiplication. The unit calculation
therefore transfers even at a correlation cutoff. No new limit theorem.

## 2a. Early challenge

1. Before route testing, probes/truth.py enumerated 40 equal masses, half
   in each randomized arm, risks 10/20 and 5/20, known allocation, IC twice
   the within-arm residual on followers. Z=.25, dZ=1.75. Required removal
   of .2850378324 days of maximum endpoint error. Even with true risks BASE
   gives [-.30502852,3.80502852] vs [-.43102164,3.51999069]. Computing
   once with the same guards and multiplying removes the full gap. The
   independent algebra above specifies the target, not nominal calibration.
   probes/unit.py also gave zero gap on separately fitted grids.
2. Route dispositions and required tests are in §§3–4. Folds, repeated draws,
   clusters, weights, refit, replay, saved copies and contrasts are covered.
   Empty or unsolved inputs keep their original status or preflight refusal.
3. Hardest inputs from probes/attack.py, n=140, same two risk curves:
   - d=1+1e-10 keeps MOVER, 1+1e-7 gives identity. Normalized upper
     limits .1844057 and .1679255. Equality of fitted arrays cannot decide.
   - d=1e-180 gives zero variance and [.018982,.018982] after division.
   - d=1e140 raises OverflowError even with representable final variance.
     At 1e180 variance is infinite and limits NaN. The prototype's normalized
     limits stay [-.1257896,.1844057] throughout. These are functional probes.
4. Stop for a branch chosen in physical units, loss of an ordinary interval,
   failed scaling after canonical calculation or any weakened status. Return
   the counterexample for decision. Never fall back to a tolerance.

## 3. Implementation

1. E:1444,3635–3674 keep exact grid lookup, weights, constants, keys and
   physical metadata. Factor a private restricted calculation shared by
   E:1496,3533,12863. Pass the structured key and physical weights.
   A single nonzero spacing with two distinct opposite risk terms means
   node 2, versus present, one cause in the sum. Use the key and sign,
   including a reversed reference. One collapsed same-name zero sum stays
   zero. Multiple causes for RMST or several visits never acquire a pair.
2. Compute in units of the largest spacing d, from grid differences before
   combining names. For one spacing emit literal signed ones. Otherwise
   divide each spacing by d before expansion, and the level constant by d.
   Use existing _linear with these coefficients, and linear_functional
   directly for draw rebuilds. A unit grid takes d=1. For the exact pair
   use positive term first, negative second for arm attachment only.
   In F:1441,1572–1597 separate the declared restricted difference from
   generic recognition. Thread a private ordered pair of input indices from
   F:2932–2953 through a private smooth_contrast implementation. Preserve
   public signatures. Use the same eligibility guards at F:1583–1590,
   attach those exact risk inputs and (-1,1) bounds by construction.
   Skip both permutations and the tolerance in I:5113–5133 on this path.
   Do not special-case equal fitted values. Keep the unit object's existing
   integrity guards I:3265 and later incidence check F:1442.
3. Add a private frozen time-scale record (positive d, canonical estimate
   without another record) to ParameterEstimate I:2828. Return the original
   when d=1. Otherwise materialize a physical copy once at the boundary.
   In I:2995 handle this record before computing moments. Reuse canonical
   df, acceleration, status and additions. Never square physical curves
   to select a rule. Keep normalized arms on the canonical object only,
   never advertise unscaled components as a physical difference.
   Include the record in cache and replay equality (I:3924, E:17119).
4. Scale psi, bounds, IC, first-order and omitted curves, score offset,
   omission error, unseen shifts, regret and linear loadings (incidence,
   deciding, cluster, replicate, fold, node and policy gradients) by d.
   Scale variance contributions including _added, _hidden, _contrast,
   split variance and scalar covariance projections twice, leaving base
   covariance matrices, proportions, masks, leverage multipliers, counts,
   ratios, df and design records unchanged. Use two successive products,
   never form d*d first. For squared quantities outside float range expose
   the IEEE rounded value, retaining the canonical value for inference.
   Apply the same mapping to levels so they cannot fail before a difference.
5. Delegate interval_scale, reads_skew_t, effective_df, curve and plug-in
   SE, bootstrap SE, _wald_interval, _interval_limits, _plugin_wald_test
   and interval_reference to the canonical estimate (I:3108,3198,3301,
   3592–3667,3801,3986,5208). Divide physical null, endpoint, spread,
   curve and margin overrides by d, multiply returned dimensional fields
   by d, including null fields and half widths. Keep test statistic and p.
   Use canonical score for default widening. Apply regret and policy union
   once. Keep public status guards and physical names. Preserve endpoint
   transport I:5330–5369. Never use a rounded variance to reconstruct SE.
6. E:3691–3733 pool canonical per-draw functionals via F:1835 and I:6246
   before scaling. No pair on the pooled median. Attach derived bootstrap
   in canonical units then scale draws, limits and SE once. Keep stored
   bootstrap draws physical at E:12927, using the same order of arithmetic.
   Qualify with original weights. For E:12882–12923,16903,17075 mirror
   support, component support and status replacements into the canonical
   record. Rebuild from current risks on every refit and bound replay.
   A copy changing the curve, point or variance must be rebuilt from its
   normalized inputs or drop the record for a new estimand. In particular
   clear it on transformation (F:1642) and never inherit it in a new
   smooth contrast. Same-version serialization carries the record as data.
   No migration. Review component readers for warnings and stored copies
   through a private canonical-arm accessor, including dropped levels.

## 4. Tests for the build

Extend tests/unit/test_restricted_mean_estimand.py (uneven grid and replay
at :560) and test_interval_reference.py:252. Use probes/check.py inputs.
Compare methods, eligibility, reasons and status exactly. Check physical
values divided by d with rtol 2e-12 and atol 2e-14, never use these to
route. Require finite normalized limits when the unit limits are finite.

- Pin the exact law above, both signs, reversed arms and swapped causes.
  Kill a sign flip, omitted spacing, double scaling and stale arm order.
  Test grid (3,10), unit and all attack factors. Refit and compute on
  demand, stored, renamed and deserialized. Compare IC, SE, score, CI,
  nonzero null, p, changed alpha, transported endpoints, summary and plot.
- Two nonzero spacings 1 and 3 and two unequal competing incidences:
  verify the full sum and cross covariance, no accidental pair. Same arm
  zero, distinct identical curves and cancellation below 1e-9 must differ
  in provenance. Check shared policies, identical records, and disjoint
  centered curves u,v orthogonal with equal norm, second arm
  r*u+sqrt(1-r*r)*v at r=.29 and .31. Compare to unit decisions including
  skew and hidden additions. Mutate shared to disjoint and remove the
  supplement on a positive-bound fixture. Check policy union and leverage.
- Probes/attack.py observed 28 zero weights (SE .0882747), 70 pairs of
  clustered rows (SE .0750426), three repeats (SE .0785447), same-arm
  [0,0], two visits below restriction [-.2344358,.4329627], all-zero
  outcome out_of_range_plugin and fitted-bound replay True. Repeat at d=7.
  Exercise one and five folds, SDR, hazard and iterated fits, refit
  E:13009, bounds (.2,.8), bootstrap percentile and replicate variance.
  Force a nonzero residual and check widening by d times its absolute value.
  Force empty followers, constant incidence and a withheld parent. Match
  unit refusals or diagnostics, including NaNs. Remove a necessary mask
  or skip the replay rebuild to demonstrate failure. SurvivalDRTMLE stays
  refused (longitudinal/drift.py:1374). Check a contrast of stored levels
  against its physical delta curve, without assuming it has named arms.

## 5. Studies

probes/studies.py read 253 registered records and 430648 committed rows
(421129 properties, 4260 summaries, 4260 performance, 999 equivalence).
Audit of named rows plus source search for calls and restricted_horizons:

- point_survival, 3 property hits, four risk times, horizon 5
  (tests/studies/point_survival_properties.py:125,313).
- full_refit_bootstrap, 5 property hits, same horizon
  (tests/studies/full_refit_bootstrap_properties.py:66,324 and
  tests/studies/survival_grid_law.py:61). Both use unit grids, d=1.
- continuous_survival_functionals, 9 summary, 9 performance and 3 property
  hits, separate builder. continuous_survival_early_interval.py:249 also
  requests exact-time targets. Neither enters E.

Zero moved, zero Recorded before, zero reruns, 0 CPU-hours. Neither fix
of a study nor invalidation under docs/development/method-benchmarking.md:680.
Excluded replicate files preclude counting individual changed draws directly.
No new default formula, deciding rows or dependence. This restores the same
tested unit calculation for another representation. Under cautions §4 use
equivalence tests. No screen, calibration cells, comparator, power budget
or red-cell declaration. Reopen if the unit rule or variance formula changes.

## 6. Plots and assessment

No new class of result, fitted method, engine, target, estimand, kind,
support key or option. No capability or matrix additions. Existing interval
consumers receive corrected limits, tests and references. Exercise the
existing plot matrix, serialization, refutation refit and sensitivity
reference tests. No new operation or refusal.

## 7. Documentation

Update docs/user-guide/survival.md:225 and
docs/technical-reference/longitudinal-tmle.md:3137,3197 for the signed
one-spacing exception, canonical arm readers, callback limitation and a
weeks/days example. Update rmst, rmtl and interval docstrings at E:3514,
3735 and I:4036. No X404 entry in docs/roadmap.md at BASE.

## 8. Order

X334 is in BASE. Independent challenge first. Build failing tests, canonical
construction, conversion and copy paths, then docs. Run targeted modules,
lint, typing and docs impact, full suite in a full checkout and static tier
before push per docs/development/contributing.md:152. Independent finished
review. No X413 dependency.

## 9. Questions and recommendations

Keep MOVER where the unit calculation selects it. A blanket identity rule
would discard the arm information and could bypass I:3032–3048. Keep the
named grid operation distinct from opaque callbacks. Require a nonfinite
variance stress test even when the interval itself is representable.
