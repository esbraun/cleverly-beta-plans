# X404 Give a restricted mean difference the same interval in any time unit
Rev 2, 2027-01-01

## 0. Sources read

Library ab7b9df6ae9d323ca24831803b1a2ad1e06a211b. Paths relative to src/cleverly
unless specified. E = longitudinal/estimator.py, I = inference/influence.py,
F = inference/results.py. Plans 281d74590678eee1fc7c63b21f066eeef807c91f.
Read scope.md, scale.py, independent-plan-review.md and review/* for the
witness and proposed patch. E:3641 supplies the signs and cause sum,
docs/technical-reference/longitudinal-tmle.md:3123 the linear TMLE,
I:3247,3381 the arm decisions. No paper or new coverage claim needed.
Apply CLAUDE.md:23, docs/architecture-invariants.md:33, docs/roadmap.md:229,368
and guide/{early-challenge,science,studies,cautions}.md.

## 1. Scope

Repair stored and computed grid RMST and RMTL differences, including
cause-specific loss. Preserve the unit interval, test, statuses and supplements.
No new option, refusal, caution or label work. Keep E:3556 qualification and
existing floors, including few_events and unsolved-equation reasons for X413.

S3. probes/frequency.py found MOVER versus identity in all 30 five-fold
two-plan fits at each n. Median/max endpoint discrepancy in days .055197/.246012
at 140 and .002168/.005567 at 1000. Zero inclusion changed 0/60. Conditional
on the first nonconstant difference, no usage estimate. BASE rejects the
original single two-fold split (E:13897, learners/crossfit.py:1680).

E:3991 sums levels. Exact-time areas use survival/result.py:1202–1254.
Gaussian costs lack binary bounds (I:274). Dose curves and MSM slopes are
levels (estimators/dose_response.py:2321, targets/builtin.py:1006).
None takes this pair route. Leave arbitrary callbacks E:3076, F:1441 alone.
Opposite derivatives at equal risks also occur for a log ratio.

## 2. Theory

Assume consistency, no interference, sequential exchangeability, treatment
and observation positivity and the source risks' regularity and nuisance rates.
For grid g and restriction g_m, loss to cause j under a is the sum over k<m
of (g_(k+1)-g_k) F_ajk for identified cumulative incidence F. RMST is g_m
minus total loss. The constant cancels between plans. Differentiating
c+sum w_i F_i along score S gives sum w_i E[D_i S]. Thus the centered IC,
empirical equation and remainder are the corresponding sums. Fixed finite
weights preserve second order. No added index regression, linear remainder
or H1/H2 exception. Keep all source restrictions.

For one spacing d>0 the target is d times F_b-F_a for survival or F_a-F_b
for loss. IC, score and SE scale by d, variance by d squared. Z in [L,U]
iff dZ in [dL,dU] at every level proves the test inversion too. Arm choices
belong to the unscaled calculation. No new theorem.

## 2a. Early challenge

1. probes/truth.py before design, 40 equal masses randomized in halves,
   risks 10/20 and 5/20, twice the arm residual on followers. Gain .25,
   or 1.75 days. BASE [-.30502852,3.80502852] versus scaled unit limits
   [-.43102164,3.51999069]. Required and achieved error removal .28503783
   days using true risks and the same guards. probes/unit.py fitted gap zero.
2. Copy and rebuild audit below. Empty, constant and unsolved inputs keep
   existing refusals or status. Five folds, one fold, repeats, 28 zero
   weights, 20 clusters and bootstrap exercised by review/units.py.
3. Hard inputs on the probe patch: equal first plans at d=7 give zero SE
   after subtraction first. Shared rows at d=7 require .000658382874 times
   49 once (§8). At correlation .3 the patch alone changes method at d=5:
   .30000000000000004 gives skew-t [-.17652948,.57652948] at one,
   .2999999999999999 gives MOVER [-.23524291,.50580831] after division.
   probes/cutoff.py finds 9 switches among 46 scale checks at .3. Taking
   the decision variance directly from the unit difference passes all 138
   checks at .29, .3 and .31 on both sources.
4. Stop for any remaining unit-dependent decision, lost ordinary interval
   or weakened status. No tolerance around .3.

## 3. Implementation

Use review/one-factor.patch as a probe with the cutoff correction below.
Change F and I plus the stored bootstrap sum at E:12927. No stored second estimate.

1. F:2880–2953 recognizes exactly two named inputs, zero constant and
   finite nonzero opposite weights by exact equality. Set d=abs(first
   weight). Pass d privately to F:1199,1441,1572, default 1 elsewhere.
   Keep the signed analytic gradient. At F:1304 subtract positive minus
   negative risk and full stacked curves before multiplying by d. Keep
   physical slopes for all downstream gradients. Apply the same subtraction
   order in the derived draw function F:2868 and stored draws E:12927.
   Leave general sums, levels, collapsed same-name zero and callbacks alone.
2. Add one keyword-only private float _unit=1.0 at I:2892. F:1583 retains
   existing eligibility. For a recognized difference use the sign order,
   set bounds (-d,d) and _unit=d with original unscaled risk components.
   Keep generic recognition unchanged. I:5113 checks point and IC divided
   by d against the two risks. I:3028,3275 use scaled bounds and I:3296
   checks psi/d. Existing consistency tolerances never infer d or order.
3. At I:3247 keep identical and shared policy precedence. For a fitted
   scaled pair decide both the near-zero guard and correlation gate with
   the unit difference variance, never by rounding a scaled variance back.
   Specifically use the default variance of F:2880 on the two components
   in sign order with weights +1,-1, same n, alpha, difference scale,
   restricted_mean_difference and own_target=True. Use distinct internal
   keys. The d=1 path reads its own variance directly, ending recursion.
   Discard the temporary result. This retains covariance, node, fold and
   leverage rules. Do not substitute the raw IC variance. Use the unit
   arm variances as before. For an explicit replacement endpoint with
   components at I:5336 use the supplied spread in risk units instead
   (divide SE by d before squaring). Keep that endpoint local by forming
   it in risk units with _unit=1, bounds (-1,1), point, curve, margin,
   score and regret divided by d, then return dimensional outputs times d.
   Without replacement arms preserve the existing transport I:5367.
4. I:3392,3503 read physical default variance divided by d squared for
   MOVER arithmetic. Multiply both risk limits and inversion-grid widths
   by d before physical margins and policy union. I:3046 multiply the
   unscaled hidden bound by d squared before _apply_bound. Never rescale
   the already weighted F:1195 policy bound. Skew-t uses physical inputs.

### Copy and rebuild audit at BASE

Searched replace, ParameterEstimate, make_estimate, components, transforms,
linear_functional, median and refit callers. Results grouped by operation.
probes/factor.py checked d=7, 1/7, 1e-17 and 1e17 on both patched copies.

- E:3531,3631 rename/qualify, E:2363–2402,5754–5788,5929–6024,7241,7697,
  12916–12919,16981,17037,17108–17116 support/status and component copies
  preserve init fields. Earlier risk stamps have no factor yet. E:17175
  strips arms for replay comparison only. study.py:9958–9979 selects
  existing objects even when dropping risks. No accessor needed.
- I:1189,1337–1441,1514–1588,4166,4594,5053,6092–6189 and F:1794–1832,
  2818,3152 preserve factor on replace. inference/{replicate.py:920,
  cluster_jackknife.py:855,unseen_history.py:270} likewise. Clustered
  differences fail F:1585 before attachment. sensitivity/_limits.py:42
  clears components for a withheld diagnostic so the factor is inactive.
- E:3533,3694,3712,12863 and draw/replay E:1496,12899,16903 rebuild once
  from weights. E:13009 refit and E:16705 retarget at fitted and (.3,.7)
  bounds passed. estimators/tmle.py:10003 retarget is point treatment.
- F:1642–1779 makes a new transformed estimate from the physical curve,
  F:1835 and I:6393 pool physical draws including additions. Both omit
  components and default to one deliberately. Draws retain d. I:2894 and
  estimators/serialize.py:251,289,322,347 preserve d on disk and in bytes.
  No migration. I:5352 copies d for the patch's endpoint, subject to §3.3.

## 4. Tests

Extend tests/unit/test_restricted_mean_estimand.py:560 and
test_interval_reference.py:252. Compare rule and status exactly and divided
limits, points, SE and scaled-null p-values with rtol 2e-11, atol 2e-13.
Use the exact law, RMST and RMTL signs and reversed arms, two spacings 1
and 3, cutoff fixture §2a, shared rows with positive addition, plans equal
at visit one (zero curve and SE), three repeats, fitted and changed-bound
replay, save/load and moved 90% endpoint with and without arms. Use §3's
spacings. Two mutations must fail: omit division by d squared in MOVER
correlation arithmetic, omit multiplication by d squared in hidden variance.

## 5. Studies

probes/studies.py counted 253 registrations, 430648 committed rows
(421129 properties, 4260 summaries, 4260 performance, 999 equivalence).
point_survival has 3 property hits at horizon 5 and full_refit_bootstrap
5 at horizon 5, four visits on unit grids (tests/studies/
point_survival_properties.py:125,313, full_refit_bootstrap_properties.py:66,324,
survival_grid_law.py:61). continuous_survival_functionals has 9 summary,
9 performance and 3 property hits on the separate exact-time engine, as is
continuous_survival_early_interval.py:249. No changed study, Recorded before
or rerun under docs/development/method-benchmarking.md:680. No targeted
study fix or invalidated verdict. Lean checkout excludes raw replicate counts.
Same formula and deciding rows, equivalence tests under cautions §4. No
screen, calibration, comparator or red cells. 0 CPU-hours.

## 6. Plots and assessment

No added result class, method, engine, target, estimand, support key, kind
or option. Plot and assessment capabilities unchanged. Existing readers
consume corrected limits and references. No matrix addition or exemption.

## 7. Documentation

I:2538 and with_components I:5056 must say components are unscaled risks,
psi=d*(first-second), IC=d*(IC_first-IC_second), d=1 ordinarily. Align
I:3265,5269, F:1575 and E:3514,3735. Explain the one-spacing exception
and weeks/days in docs/technical-reference/longitudinal-tmle.md:3137,3197.
In docs/user-guide/survival.md:225 show review/units.py's percentage points:
100 * (p1 - p0) as a callback gives [-16.79,13.00]. Take the risk difference
first and multiply both limits by 100 to get [-18.44,12.58]. No X404 entry
in docs/roadmap.md at BASE.

## 8. Order and interaction

X334 is in BASE. Get the amendment cleared. Merge interval-reference
c285abc5 first, then X404. The probe applies in either order. Relative to
584db511 the branch changes I:5281,5311 (branch lines) and
tests/unit/test_policy_ratio_interval.py:218. Preserve the pooled-component
refusal before endpoint handling and clear _contrast when folding _added
into endpoint variance. probes/reference.py at .33 and SE .08 found
.001316765748 added on patched BASE versus .000658382874 on the combined
source, once as required. At d=7 the same holds after division by 49.
The branch fixes double counting but does not supply d. Run all three
test modules, static checks and docs impact, then full suite in full
checkout and independent finished review. No X413 dependency.

## 9. Questions and recommendations

Keep the unit rule and exact coefficient recognition. Keep the branch
fix separate and require it before shipping. Test ordinary time conversions
through 1e-17 to 1e17. No new out-of-range variance contract.
