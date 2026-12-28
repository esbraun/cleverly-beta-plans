# X334 plan: the interval of a contrast between two strongly correlated means

Rev 4, 2026-12-28

Code is cited at cleverly-tmle `0c2e4d0b`. Scripts and their data are in [evidence/](evidence/). "Correlation", or r, is the correlation of the two estimated means, as `implied_correlation` reads it.

## 0. Sources

| source | read | gives |
| --- | --- | --- |
| Library docs, `docs/technical-reference/inference.md`, "Small-sample scale" | yes | the shipped MOVER and skew-widened t rules, and the note that MOVER's limits can fail to widen above r of about .87 |
| `docs/technical-reference/method-evidence/asymmetric-wald-intervals.md` and its committed draws | yes | the study behind both rules. Its MOVER cells all have r near 0 |
| Library code and docs of the node-variance supplement: `src/cleverly/inference/node_variance.py`, `longitudinal-tmle.md`, "A node with no event", and its registered study `boundary-node-ltmle` | yes | the variance that a node without events leaves out of the curve, bounded by the exact binomial limit for zero events |
| Tang (2021), arXiv:2110.12636, display (1); DiCiccio and Efron (1996), display (6.6) | **not read by this row** | cited as the library's references page already cites them. This plan adds no claim that rests on them |

No source is claimed for MOVER at a high correlation. Section 2 derives what is needed.

## 1. Scope

**Ships.** A bounded, unclustered difference of two means of one fit takes its interval by one of two rules that the library already has:

- r at most .3: correlated MOVER, as today;
- r above .3: the skew-widened t of the difference's own influence curve (`skew_widened_ci`).

The p-value inverts the same interval, as it does now for both rules. Point estimates, standard errors and influence curves do not change.

**An added variance.** The rows where two policies differ decide their contrast. When all those rows at one treatment level show the same outcome, or there are none, the curve leaves out that side's variance. The library meets the same fault at a longitudinal node without events, and adds a bound on the missing variance there. The second rule now adds the same kind of bound (section 2). No interval is withheld for it, and no support row changes.

**Reaches** every builder that records `components`: point TMLE contrasts (`ate`, strata, policies, tilts), longitudinal contrasts, two-phase fits, and `result.contrast()`.

**Out of scope.** Ratios, transformed contrasts, clustered estimates, estimates with their own t reference and contrasts without components never reach MOVER. Simultaneous bands do not read it. No composition is newly refused, and no interval is newly withheld. The ratio of two policies has the same missing variance and goes to [X352](../X352/scope.md). A contrast of two contrasts records no components. It keeps the identity interval and its `experimental` label, and the docs say that it carries no added variance.

**Not repaired.** MOVER at r at most .3 stays.

## 2. Theory

**The estimand and the remainder are untouched.** Only the map from a curve to limits changes. The linear-remainder question does not arise, because no nuisance and no index changes.

**What a second-order correct limit needs.** Let D = I1 - I0 be the curve of the difference and sd its SE. The first correction to a normal limit is proportional to `sd` times the standardized third moment of D, and

`E D^3 = E I1^3 - 3 E I1^2 I0 + 3 E I1 I0^2 - E I0^3`.

**MOVER cannot supply it.** Its inputs are two arm intervals and r. The arm intervals carry no cross moment. Two laws with the same arm intervals and the same r can have different cross moments, so no function of these inputs can be right for both. This answers question 2 of the [scope](scope.md): another combination of the same arm limits cannot repair it.

- **Curves that do not overlap** (static arms, weak covariates): the cross moments are small. MOVER then removes most of the skewness error, and overshoots. Its shift is `z^2 / 2` times the arm's skewness factor where `(2 z^2 + 1) / 6` is right. On exact binomial sums at a risk of .1 ([second_order.py](evidence/second_order.py)) the tail imbalance is .45 for Wald, -.15 for the logit limits and .00 for a corrected shift. MOVER stays below r of .3 because of what was measured there, not because it is exact.
- **Curves that nearly coincide:** what should cancel does not. Each lower half-width is, to second order,

  `z sd sqrt((1 - rho^2) + (rho - kappa)^2)`, with `rho = (s1 - s0) / sd` and `kappa = z s^2 (1 - 2p) / (p (1 - p) sd)`,

  and the upper one has `rho + kappa`. Here s is the arms' SE and p the mean. With sd much smaller than s, kappa is large. For rho near 0 both sides are too long. For rho near 1 and kappa near rho the lower side shrinks toward 0 while the upper one grows.

**An identity that MOVER breaks.** With a known constant treatment chance g and no covariates, the curve of a tilt contrast is `(m - g)` times the curve of the average effect, for a known constant m. An interval should scale by the same constant. MOVER's does not. The rule below does, because it reads D alone.

**The rule above .3.** Each half-width is `sd max(t, t + c)`, with `c = -a (2 z^2 + 1)` below and `+a (2 z^2 + 1)` above, where a is the acceleration of D. Three facts follow.

1. It contains the normal interval on every sample, so it covers at least as often as Wald.
2. Both limits widen with the level, because t and `|a| (2 z^2 + 1)` do. That settles question 3 of the scope above r of .3.
3. At a fixed law it agrees with Wald to first order whatever the ratio of sd to s, because a vanishes as rows grow. MOVER does so only while kappa vanishes. The rows that count are those where the two curves differ. When one side of them shows a single outcome value, the curve holds no trace of that side's variance, so the variance needs a term from outside it.

**The added variance.** For treatment level a and unit i let `h_a(i)` be the gap between the two policies' weights at that level, that is, the difference of their probabilities of a over the mechanism `g_a(i)`, times any weight from earlier nodes. A group is a level a and a sign of `h_a`. The group's part of the difference's variance is `n^-2 sum_i h_a(i)^2 g_a(i) v`, with v the outcome's residual variance there. The curve estimates it as 0 when the m observed outcomes of the group take one value. The rule then adds that sum with

- `v = p (1 - p)`, `p = min(1/2, 1 - (alpha/2)^(1/m))`, the exact upper limit for a risk with no event in m rows, when m is 1 or more. All events is the mirror case. The minimum matters for m of 5 or less, where the limit passes 1/2 and `p (1 - p)` would fall again;
- `v = 1` when m is 0. The outcome model then extrapolates, and 1 bounds the squared error of any prediction in [0, 1].

A group that shows both values adds nothing. The bound is a variance and carries no skewness. At a fixed law with risks inside (0, 1) and groups that grow with n, a group is constant or empty with a probability that falls exponentially, so the limit theory does not change. The size of each addition follows the group's own weights, so a small group in a large contrast adds almost nothing, and no threshold is needed.

**The limit .3 is a choice, not a theorem.** Below it MOVER keeps the study that supports it, and more power with sparse arms than the skew-widened t (section 2a.1). Limits of .3, .5 and .7 were compared ([strat.py](evidence/strat.py)): the lowest coverage is .9305, .9305 and .924.

## 2a. Early challenge

### 1. Can it work at all?

Yes. Seven intervals were compared on one set of draws, and the chosen one reaches the target with estimated SEs, so no version that knows the truth is needed.

1,184 laws with r above .3 ([grid.py](evidence/grid.py), [grid_reachable.py](evidence/grid_reachable.py)), 20,000 draws each. Draws in which the package withholds the interval are left out: at most 23% at a law.

| interval | lowest coverage | laws under .93 | largest one-sided miss | median length over Wald | longest | mean chance to reject no effect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Wald | .912 | 85 | .073 | 1.00 | 1.00 | .513 |
| MOVER (today) | .823 | 42 | .176 | 1.32 | 29.3 | .381 |
| MOVER joined with Wald | .921 | 7 | .056 | 1.33 | 29.3 | .380 |
| Cornish-Fisher shift | .918 | 33 | .057 | 1.00 | 1.00 | .526 |
| shift by `3 z^2 a` | .876 | 76 | .124 | 1.00 | 1.00 | .531 |
| skew-widened, normal | .942 | 0 | .037 | 1.02 | 1.21 | .506 |
| **skew-widened t (chosen)** | **.945** | **0** | **.031** | **1.03** | **1.46** | **.499** |

These laws have events in the rows that decide the contrast. Section 2a.3 covers those that do not.

At the 296 laws of two static arms (r at most .3), MOVER covers .947 or more with a mean rejection chance of .515, against .498 for the skew-widened t. On the committed draws of the shipped study ([stored.py](evidence/stored.py)), law D1, MOVER covers .955 at 1.055 times Wald's length and the skew-widened t .962 at 1.147. That is why MOVER stays there.

**Through the package** ([package.py](evidence/package.py)):

| contrast with the natural course | fits | MOVER | new rule | length over Wald, MOVER and new | rejects no effect, MOVER and new |
| --- | ---: | ---: | ---: | --- | --- |
| odds x2, 20,000 rows, risks .0091 and .00091, known mechanism | 400 | .862 | .958 | 1.08 and 1.04 | 1.00 and 1.00 |
| odds x2, 4,000 rows, risks .045 and .0045, known mechanism | 600 | .875 | .970 | 1.08 and 1.03 | 1.00 and 1.00 |
| the same, fitted mechanism | 500 | .870 | .960 | 1.09 and 1.04 | 1.00 and 1.00 |
| odds x1.05, 1,000 rows, risks .4 and .3, known mechanism | 800 | .999 | .954 | 1.87 and 1.00 | .44 and .93 |
| the same, fitted mechanism, cross-fitted | 300 | 1.000 | .940 | 1.90 and 1.00 | .36 and .85 |

The test agreed with the interval on every fit.

### 2. Which routes reach the code?

| route | state |
| --- | --- |
| tilts, policies, regimens, strata, static arms | covered, T2 and T3 |
| `result.contrast()` | covered, T3 |
| in sample, stacked, cross-fitted | covered: the rule reads the reported curve, T3 |
| fold-evaluated value | covered where the fit records components, and untouched elsewhere |
| median over repeated splits | untouched: it records no components |
| clusters, replicate weights, any `reference_df`, `curve_t_reference` | untouched: MOVER already leaves them. T4 pins it |
| observation weights | covered: the curve holds them, T3 |
| two-phase fits, stratum embedding, tilt sensitivity | each rebuilds the difference through `with_components`, so the choice is made again from the new curves, T5 |
| arm leverage correction | covered. The choice reads the arm variances that MOVER itself reads (`_arm_variance`). A fit's own arms share the difference's multiplier, so r does not move. The means of a user contrast can carry their own, T4 |
| a stopping rule's margin, `variance="policy_weighted"` | covered: both are added in the skew branch as in MOVER's, T4 |
| sensitivity bounds (`interval_reference`) | covered. **It needs a change** (section 3, item 4), T5 |
| saved results | the choice is computed when the interval is read, so a loaded result takes the new rule. The means of an older artifact carry no record of weights, and need none: no compatibility is kept |
| an arm with one outcome value, an estimate on its bound | untouched: the interval is withheld first |
| a constant or empty side of the rows that decide a contrast | covered: the added variance, T11 |
| SE of 0 (two policies that coincide on the sample) | the choice keeps MOVER there, as today: r is 1, but the curve of the difference is 0 and gives no df or acceleration. The identity interval would be (0, 0) with no p-value. A spread that is only rounding counts as 0 (section 3, item 2), T9 |
| unconverged fits | the same rule reads the same curve; status and warnings do not change |

### 3. Which input would break the rule?

- **Two policies that differ on few rows.** This is the hardest input. "Treat all" is compared with "treat all except in S". Each mean rests on many events, and the difference on the outcomes in S alone. Without the added variance the new interval fails there. Package fits ([pilot_added_variance.py](evidence/pilot_added_variance.py)), risk .20 outside S:

  | law | fits | MOVER (today) | second rule, nothing added | second rule with the added variance | samples with a constant or empty side | coverage there, nothing added and added |
  | --- | ---: | ---: | ---: | ---: | ---: | --- |
  | 6,000 rows, S 10%, 10% treated, risks in S .03 and .05 | 4,000 | .986 | .851 | .999 | .160 | .074 and 1.000 |
  | 1,000 rows, S 5%, 30% treated, risks .10 and .05 | 1,500 | .994 | .793 | .999 | .354 | .414 and .998 |
  | 6,000 rows, S .8%, 5% treated, risks .40 and .10; one side has no row in .10 of samples | 1,500 | .999 | .475 | .993 | .534 | .019 and .988 |
  | 1,000 rows, S 10%, 50% treated, risks .15 and .10 | 4,000 | .959 | .958 | .962 | .007 | .429 and .893 |
  | two rules that differ on 40% of 2,000 rows one way and on 2% the other way | 1,500 | .952 | .951 | .953 | .198 | .939 and .949, SE x1.02 |
  | two `LTMLE` regimens that differ at node 2 in S, 6,000 rows | 1,000 | .994 | .751 | .989 | .411 | .421 and 1.000 |

  The misses sit in the samples where one side of S has no event or no row. MOVER's cover there is luck: it reads the shared rows, which say nothing about the difference.

  **The search** ([hidden.py](evidence/hidden.py) with arguments 4500 and 11): 4,019 random laws with r above .3 and 4,000 draws each, with 1,000 to 20,000 rows, treated from 5% to 90%, and risks from .007 to .95. The policies differ one way on .5% to 40% of rows, or also the other way on another .5% to 30%, or one of them is the natural course. Samples with no spread in the difference or in a mean are left out. Samples with an empty side are in.

  | second rule | laws under .93 | lowest coverage |
  | --- | ---: | ---: |
  | nothing added | 550 | .216 |
  | added, with `v = 1/4` for an empty side | 13 | .894 |
  | **added, with `v = 1` for an empty side (chosen)** | **2** | **.929** |

  At laws with a constant side in over 20% of samples the added variance multiplies the SE by 1.05 in the median law and by 4.1 at the 95% point.

  **Other answers do worse.** A label or a refusal when the df of the difference's curve is low misses the failures, because a hidden side leaves the df high. Withholding the interval whenever a side is constant also takes it away where the side carries 1% of the variance: 2,234 of 4,667 sound laws lose it in over 10% of samples (`hidden.py` with arguments 6000 and 1). Asking for 2 or more events on each side selects on the outcome and lowers the coverage of the samples that pass.
- **Sparse arms.** With 8 and 7 expected events the new rule covers .979 and Wald .924.
- **A strong covariate** ([strat.py](evidence/strat.py), 1,692 laws with r above .3, 6,000 draws each). The lowest coverage is .9305, and the largest one-sided miss .065. Wald reads .907 at the worst law. MOVER's lowest is .912, with a one-sided miss of .075. The hardest static contrast has 500 rows, 20% treated and about 21 events in the smaller arm: .936 against .912 for MOVER and .909 for Wald.
- **Estimates on both sides of .3.** An ATE whose r has median .334 and runs from .22 to .45 over the draws covers .9545 over 4,000 fits ([pilot.py](evidence/pilot.py)). Choosing by the sample's r does no visible harm.
- **Two longitudinal policies,** median r of .83, 3,000 rows: .958 over 4,000 fits. The misses are .012 below and .030 above. Wald has .044 above and MOVER .035.
- **Limits that do not widen with the level.** Over 400,000 random inputs with r at most .3, MOVER failed to widen on 4%, but on none of the 195,004 whose two logit SEs are under .5 ([mono.py](evidence/mono.py)). The docs keep the caveat for the rest.
- **Limits outside (-1, 1).** The new rule can pass a bound, as Wald can. MOVER cannot. It needs a contrast near a bound together with r above .3, and no law here tests that. The limit is not clipped, and the docs say so.

### 4. What ends the row?

A red cell is diagnosed first, on its committed draws: lost fits, bias, SE against SD, and which side misses. With a correct rule the chance of any red gate is under .02. After a confirmed shortfall:

- `rare_tilt`, `rare_tilt_down`, `small_tilt`, `thin_tilt` or `subset_pair`: no merge, and a new plan. The limit .3 is not moved after the run.
- `policy_pair` or `static_pair` only: contrasts of that route above the limit read `experimental` until a new row repairs them.
- `hidden_side`, `empty_side` or `two_ways`: the added variance does not do its work, so no merge and a new plan for it.
- The implementation finds a committed cell whose verdict turns red under the new rule: diagnose it before the study is declared.

## 3. Code

All in `src/cleverly/inference/influence.py` unless named.

1. **Constant** `MOVER_MAX_CORRELATION: Final = 0.3`, with the reason of section 2.
2. **The choice is computed, not stored.** Split `_mover_arms` (2860). A private `_difference_arms` keeps all its present checks. `_mover_arms` returns those arms unless the variance of the difference is over 1e-12 times the larger arm variance and the correlation that `_mover_interval` reads is finite and above the constant. The correlation uses `_default_variance` and `_arm_variance`, so it depends on no level and no null, and an interval and its test cannot read different rules. A stored field could go stale on a copy with other components.
3. **Readers.** `_takes_skew` and `_unclustered_df` accept an estimate whose `_difference_arms` exist while `_mover_arms` is `None`, beside `skew_interval`. `interval_scale` then reads `"skew_t"` with no further change.
4. **`interval_reference` (4583).** When the estimate reads the new rule, build the end point with `components=None` and `skew_interval=True`, whether or not `components` are passed. The end then keeps the rule and reads its own curve when one is given. For any other estimate, the check that raises unless the end reads `"mover"` asks instead whether the end has valid `_difference_arms`. An end with valid means is never `transported`: with its own r above the limit it reads the new rule from its own curve. `sensitivity/_limits.py` needs no change.
5. **Words.** `_summaries.py` and `_summary/_estimates.py` choose the cause of the skew note. Add one for this case: the two means share most of their data. The MOVER note stays for the contrasts that keep it.
6. **The added variance.** Reuse `hazard_bound` (`inference/node_variance.py:69`) and follow the record of `NodeVariance` beside it.
   - Each mean of a fit carries a private record of its weights `H_a(i)` at each treatment level, with one shared copy of the outcome, the treatment, the mechanism and the rows with an observed outcome and positive weight. The difference's gap is `h_a = H1_a - H0_a`, and a gap under 1e-12 of the larger weight is 0. A longitudinal fit reads the last node at which a unit's outcome is settled. Without discrete levels a group is a sign of the gap over the observed rows, the sum runs over them, and an empty group cannot be seen. The docs say so.
   - `with_components` computes the sum when it records the arms, so every route that rebuilds a difference recomputes it. The two-phase rebuild, the stratum embedding and tilt sensitivity pass the record of each mean on.
   - The difference holds the curve's variance and the added variance as two parts. r, MOVER, the acceleration and the df read the curve alone. The second rule reads the sum, times the leverage multiplier on the curve's part only. `std_error`, `interval_reference` and the simultaneous band read the same sum whenever the estimate reads the second rule. `variance_source` names it, and `to_dict` gives both parts, as for a boundary node.
   - A bootstrap cannot see this variance. A contrast with an added part takes the note that `BOUNDARY_NODE_BOOTSTRAP_NOTE` gives today, reworded for both cases.
   - A contrast with r above .3 whose means carry no record reads `experimental` through `experimental_for`, with the reason that the check could not be made. The implementation lists such routes, and none may be a `supported` one.
7. **Docstrings** of `components`, `interval_scale`, `effective_df`, `with_components`, `mover_ci` and `ci`.

## 4. Tests

New file `tests/unit/test_correlated_contrast_interval.py`, in the tier that runs on every interpreter.

| test | witness | fails when |
| --- | --- | --- |
| T1 scale identity | tilt contrast with a known constant g and no covariates: the interval equals `(m - g)` times `skew_widened_ci` of the ATE curve, to 1e-12, and `mover_ci` misses it by over 5% | MOVER is read at high r |
| T2 both faults | two fixed fits, one rare with x2 and one with x1.05: each half-width is at least Wald's in the first, and the length is under 1.05 of Wald's in the second | either fault returns |
| T3 routes | tilt, policy, regimen, stratum, weighted, stacked and `contrast()` fits: the scale is `skew_t` above .3 and `mover` at or below it | a builder skips the choice |
| T4 options | leverage, stopping margin, policy union, clusters, reference df: each against a hand formula | a branch drops a term or takes the rule by mistake |
| T5 bound ends | at strength 0 the omitted-variable limits equal `ci`; at another end with its curve they equal `skew_widened_ci` there; tilt sensitivity at tilt 0 equals `ci`; an estimate with r of .28 takes an end with means of r .32, whose limits equal `skew_widened_ci` there | the end falls back to the identity interval |
| T6 inversion and widening | p below alpha exactly when the null is outside, on a grid of levels and nulls; the limits widen with the level | the test and the interval read different rules |
| T7 sign | reversing the contrast mirrors the interval, and a positive acceleration widens the upper side | the skew sign is flipped (mutation) |
| T8 the choice | built curves with r of .29 and .31, and mutations that delete the comparison, reverse it, or read one arm's variance twice | the guard is wrong |
| T9 zero spread | two known policies that agree on every row: MOVER's limits and a p-value of 1. The same with a tilt of odds 1 + 1e-12 | the choice reads r of 1 as the new rule |
| T10 live choice | `replace(e, components=None)` restores the identity interval, and replaced components are read again | the choice is stored |
| T11 added variance | the sum against a hand formula, on each route of item 6: a constant side, its mirror with only events, an empty side, m of 1 to 6, two directions, three levels, and weights. One more event of the other kind removes it. `ci`, `pvalue`, `std_error` and a band agree with it, and r does not move. Mutations: drop one sign, read all rows, use the observed level only, drop the minimum at 1/2, add it below r of .3 | a route skips the term, or reads the wrong rows |

`test_asymmetric_default.py::test_a_p_value_below_alpha_always_means_outside` asserts that some MOVER limits turn. Its 40 fixtures have r of .968 to .987, so they will read the new rule, whose limits never turn. Rebuild that witness on `mover_ci`. Other shared tests that pin `"mover"` change only where r exceeds .3, and the PR lists each one.

## 5. Study

**`correlated-contrast-interval`**, gated. New laws and seeds, each cell its own stream.

| cell | law | rows | role |
| --- | --- | ---: | --- |
| primary and `rare_tilt` | A by a known chance of .5, risks .045 and .0045, odds x2 against the natural course | 4,000 | the short side |
| `rare_tilt_down` | as above, risks .0091 and .00091, odds x.5 | 20,000 | the other side |
| `small_tilt` | risks .4 and .3, odds x1.05 | 1,000 | the excess length |
| `policy_pair` | two-node law of [pilot.py](evidence/pilot.py): always treat against treat at node 2 when L2 exceeds -.4, `LTMLE` in sample | 3,000 | another estimator, r of .83 |
| `static_pair` | the ATE law of [pilot.py](evidence/pilot.py), one strong covariate | 2,000 | estimates on both sides of the limit |
| `thin_tilt` | A by a known chance of .05, risks .07 and .021 (14 expected treated events), odds x1.25 against the natural course | 4,000 | the skew widening: Wald misses above |
| `subset_pair` | treat all against treat all except in S, S 10% of rows, A by chance .5, risks .15 and .10 in S and .20 elsewhere, fitted mechanism | 1,000 | two policies that differ on few rows, 5 expected events |
| `hidden_side` | the same with S 10%, chance .10, risks .03 and .05 | 6,000 | the added variance for a constant side: 1.8 expected treated events in S |
| `empty_side` | the same with S .8%, chance .05, risks .40 and .10 | 6,000 | the added variance for an empty side |
| `two_ways` | treat when X is under .4 against treat when X is over .98, X uniform, chance .5, risks .13 and .10 | 2,000 | a small constant side that must cost almost nothing |

**Nuisances.** Correct parametric models, except that `policy_pair` fits a linear model to the bounded node 1 regression, with a correct treatment model. The rule reads the reported curve and no learner, so no adaptive arm is claimed.

**Gates,** on 4,000 fits per cell, and on 4,000 for the primary. A lost or withheld fit is a miss.

- Coverage: the 99% Clopper-Pearson interval lies within [.92, .98]. The count passes from .931 to .97375.
- Tails: each side's 99% lower end is at most .040. A side passes up to .04825.
- `hidden_side` and `empty_side`: the coverage floor alone, a 99% lower end of at least .92. The bound makes these intervals too wide by design, so a ceiling or a tail gate says nothing there. Control on the same draws: the rule with nothing added fails the floor.
- `two_ways`, beside the coverage and tail gates: the mean length is at most 1.05 times that of the rule with nothing added. A rule that widens or withholds without need fails it.
- The skew part, paired on the draws of `thin_tilt`: the upper misses of Wald exceed those of the new rule by more than .015, and the upper misses of the rule with the sign of a reversed exceed them by more than .010, each by the 99% lower end. Without these two the study would pass with plain Wald.
- Controls, read on the same draws: MOVER fails its lower tail at `rare_tilt` and its upper tail at `rare_tilt_down`, and MOVER is over 1.5 times as long as the new rule at `small_tilt`.

| cell | predicted coverage | below, above | chance to pass | control |
| --- | ---: | --- | ---: | --- |
| `rare_tilt`, primary | .955 | .019, .026 | over .999 each | MOVER .859, .139 below: fails with chance over .999 |
| `rare_tilt_down` | .957 | .025, .018 | over .999 | MOVER .912, .083 above: fails with chance over .999 |
| `small_tilt` | .951 | .024, .025 | over .999 | length ratio 1.87 |
| `policy_pair` | .958 | .012, .030 | over .999 | none |
| `static_pair` | .955 | .024, .022 | over .999 | none |
| `thin_tilt` | .964 | .016, .021 | over .99 | above: Wald .052 and the reversed sign .043, against .021. Each paired gate passes with chance over .99 |
| `subset_pair` | .962 | .021, .017 | over .999 | none: MOVER covers .959 too |
| `hidden_side` | .999 | .000, .002 | over .999 | nothing added .851: fails with chance over .999 |
| `empty_side` | .993 | .000, .007 | over .999 | nothing added .475: fails with chance over .999 |
| `two_ways` | .953 | .025, .022 | over .99. Length ratio about 1.004 | none |

The first three rows come from 200,000 numpy draws ([size.py](evidence/size.py)), whose estimate and SE equal the package's to four decimals on the fits compared. The others come from package fits, 4,000 each and 1,500 for `empty_side` and `two_ways` ([pilot.py](evidence/pilot.py), [pilot_added_cells.py](evidence/pilot_added_cells.py) for `thin_tilt`, [pilot_added_variance.py](evidence/pilot_added_variance.py)). All gates together pass with a chance above .95.

**Comparator.** None is known for this rule on a TMLE curve. The truths are exact or by quadrature.

**Budget.** Under 2 core-hours. For the reading of a red cell, see section 2a.4.

**Registered studies.** One stored or refitted fit was read for each of 1,237 contrast groups that record components. In 326 of them r exceeds .3, over 30 studies ([list](evidence/committed-correlations.csv)).

- Classification: *stands*. The new interval contains Wald on every sample, so a study recorded with Wald limits keeps its coverage floor.
- The ceilings, the length gates, the power and rejection gates, and any study recorded with MOVER limits need a check. 22 power or rejection groups in six studies have r above .3 (`deterministic-regimes`, `hazard-mtp`, `incremental-interventions`, `longitudinal-mtp`, `policy-point-mtp`, `stochastic-regimes`). The implementation extends `tests/studies/evidence/asymmetric_audit.py` and `asymmetric_refit.py`, which recompute MOVER today, to the new rule. It then recomputes the limits from the committed estimate, SE, acceleration and df, and reads each verdict again. `tests/unit/_inference_status_support.py:267` rebuilds the expected interval by scale and changes too.
- The added variance only widens, so coverage floors stand. Where a cell's deciding rows expect under 10 outcomes of the rarer kind on a side, refits show how often it is added, and the ceilings and length gates are read again.
- Where a study stored no acceleration, it says so and argues from containment.
- Each study that moves gets its row in `recorded-before.md`. A verdict that turns red goes to section 2a.4.

## 6. Plots and assessment

No estimator, engine, target family, estimand, support-key value or result class is added, so `KINDS` and the plot result matrix gain no entry. The added variance follows the boundary-node supplement, which every operation already answers for.

| operation | answer |
| --- | --- |
| every plot that draws `ci` | unchanged: it reads the property, and no plot branches on `"mover"` |
| influence and support plots | unchanged: the curve does not change |
| bootstrap | a contrast with an added part takes the note of section 3, item 6 |
| refuters | unchanged: they read the estimate, or the test through `_z_clause` (`refute.py`), which handles both rules |
| omitted-variable, tilt and marginal bounds | supported, T5 |
| simultaneous bands | symmetric on their own scale, as today. They read the summed variance where one is added, T11. The nesting table in the docs gains the case |
| coverage studies (`CoverageStudy`) | unchanged: they read `ci` |

## 7. Docs

- `docs/technical-reference/inference.md`: "Small-sample scale" (the two rules and why), the widening caveat, and the band nesting table.
- The same page: line 172, which says the arms of a difference are nearly uncorrelated on the registered laws, and the added variance, with its link to the boundary-node supplement.
- `docs/user-guide/inference.md`: the `interval_scale` words, and why a contrast of two policies can have a wide interval when few of the rows where they differ had the event.
- `method-evidence/asymmetric-wald-intervals.md`: the limits table, on MOVER's scope and on a correlation near 1.
- `longitudinal-tmle.md:2523`, and the study pages that say a policy contrast takes MOVER: `stochastic-categorical-longitudinal-tmle.md`, `cross-fitted-weighted-end-of-study-longitudinal-tmle.md` and `mtp-density-tails.md`. The shared **Recorded before** text on MOVER as well.
- `docs/technical-reference/point-treatment-tmle.md`, `cv-tmle.md` and `collaborative-tmle.md`, where they say a difference takes MOVER; `validation-methods.md`, where it describes the bound ends; `docs/references.md`, where it says what MOVER is used for.
- A method-evidence page for the study, a **Recorded before** note per moved study, and a changelog entry that says which intervals change and why.
- `docs/roadmap.md`: check the line that mentions MOVER (about 2791). `python -m tests.docs_impact` settles what is left.

## 8. Order of work

1. Plan review, then the independent challenge, then its check. No library code before that.
2. Code and tests of sections 3 and 4.
3. The recomputation of the committed cells.
4. Implementation review, then the independent review of the finished change.
5. The study, its design review first; registration, docs, PR.

It waits for no row. [X331](../X331/row.md) and [X332](../X332/row.md) also edit `influence.py`. Whichever merges later resolves the text conflict.

## 9. Open questions

1. **Use the skew-widened t everywhere and drop MOVER?** Recommended: no. Below r of .3 MOVER covers .947 or more at the 296 static laws, rejects no effect more often there (.515 against .498), and has its own study.
2. **Withhold `supported` above r of .3 until the study passes?** Recommended: no separate step for the general case, because the repair is small and its PR waits for the study anyway. The sparse case carries its added variance in this row.
