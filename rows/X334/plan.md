# X334 plan: the interval of a contrast between two strongly correlated means

Rev 1, 2026-12-28

Code is cited at cleverly-tmle `0c2e4d0b`. Scripts and their data are in [evidence/](evidence/). "Correlation", or r, is the correlation of the two estimated means, as `implied_correlation` reads it.

## 0. Sources

| source | read | gives |
| --- | --- | --- |
| Library docs, `docs/technical-reference/inference.md`, "Small-sample scale" | yes | the shipped MOVER and skew-widened t rules, and the note that MOVER's limits can fail to widen above r of about .87 |
| `docs/technical-reference/method-evidence/asymmetric-wald-intervals.md` and its committed draws | yes | the study behind both rules. Its MOVER cells all have r near 0 |
| Tang (2021), arXiv:2110.12636, display (1); DiCiccio and Efron (1996), display (6.6) | **not read by this row** | cited as the library's references page already cites them. This plan adds no claim that rests on them |

No source is claimed for MOVER at a high correlation. Section 2 derives what is needed.

## 1. Scope

**Ships.** A bounded, unclustered difference of two means of one fit takes its interval by one of two rules that the library already has:

- r at most .3: correlated MOVER, as today;
- r above .3: the skew-widened t of the difference's own influence curve (`skew_widened_ci`).

The p-value inverts the same interval, as it does now for both rules. Point estimates, standard errors, influence curves and support labels do not change.

**Reaches** every builder that records `components`: point TMLE contrasts (`ate`, strata, policies, tilts), longitudinal contrasts, two-phase fits, and `result.contrast()`.

**Out of scope.** Ratios, transformed contrasts, clustered estimates, estimates with their own t reference and contrasts without components never reach MOVER. Simultaneous bands do not read it. No composition is newly refused.

**Not repaired.** MOVER at r at most .3 stays.

## 2. Theory

**The estimand and the remainder are untouched.** Only the map from a curve to limits changes. The linear-remainder question does not arise, because no nuisance and no index changes.

**What a second-order correct limit needs.** Let D = I1 - I0 be the curve of the difference and sd its SE. The first correction to a normal limit is proportional to `sd` times the standardized third moment of D, and

`E D^3 = E I1^3 - 3 E I1^2 I0 + 3 E I1 I0^2 - E I0^3`.

**MOVER cannot supply it.** Its inputs are two arm intervals and r. The arm intervals carry no cross moment. Two laws with the same arm intervals and the same r can have different cross moments, so no function of these inputs can be right for both. This answers question 2 of the [scope](scope.md): another combination of the same arm limits cannot repair it.

- **Curves that do not overlap** (static arms, weak covariates): the cross moments are small, and MOVER is right to this order.
- **Curves that nearly coincide:** what should cancel does not. Each lower half-width is, to second order,

  `z sd sqrt((1 - rho^2) + (rho - kappa)^2)`, with `rho = (s1 - s0) / sd` and `kappa = z s^2 (1 - 2p) / (p (1 - p) sd)`,

  and the upper one has `rho + kappa`. Here s is the arms' SE and p the mean. With sd much smaller than s, kappa is large. For rho near 0 both sides are too long. For rho near 1 and kappa near rho the lower side shrinks toward 0 while the upper one grows.

**An identity that MOVER breaks.** With a known constant treatment chance g and no covariates, the curve of a tilt contrast is `(m - g)` times the curve of the average effect, for a known constant m. An interval should scale by the same constant. MOVER's does not. The rule below does, because it reads D alone.

**The rule above .3.** Each half-width is `sd max(t, t + c)`, with `c = -a (2 z^2 + 1)` below and `+a (2 z^2 + 1)` above, where a is the acceleration of D. Three facts follow.

1. It contains the normal interval on every sample, so it covers at least as often as Wald.
2. Both limits widen with the level, because t and `|a| (2 z^2 + 1)` do. That settles question 3 of the scope above r of .3.
3. It agrees with Wald to first order whatever the ratio of sd to s, because a vanishes as rows grow. MOVER does so only while kappa vanishes.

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
| saved results | the choice is a stored field. No migration, by the compatibility rule |
| an arm with one outcome value, an estimate on its bound | untouched: the interval is withheld first |
| SE of 0 | untouched: there is no acceleration, so the identity interval stays |
| unconverged fits | the same rule reads the same curve; status and warnings do not change |

### 3. Which input would break the rule?

- **Sparse arms.** With 8 and 7 expected events the new rule covers .979 and Wald .924.
- **A strong covariate** ([strat.py](evidence/strat.py), 1,692 laws with r above .3, 6,000 draws each). The lowest coverage is .9305, and the largest one-sided miss .065. Wald reads .907 at the worst law. MOVER's lowest is .912, with a one-sided miss of .075. The hardest static contrast has 500 rows, 20% treated and about 21 events in the smaller arm: .936 against .912 for MOVER and .909 for Wald.
- **Estimates on both sides of .3.** An ATE whose r has median .334 and runs from .22 to .45 over the draws covers .9545 over 4,000 fits ([pilot.py](evidence/pilot.py)). Choosing by the sample's r does no visible harm.
- **Two longitudinal policies,** median r of .83, 3,000 rows: .958 over 4,000 fits. The misses are .012 below and .030 above. Wald has .044 above and MOVER .035.
- **Limits that do not widen with the level.** Over 400,000 random inputs with r at most .3, MOVER failed to widen on 4%, but on none of the 195,004 whose two logit SEs are under .5 ([mono.py](evidence/mono.py)). The docs keep the caveat for the rest.
- **Limits outside (-1, 1).** The new rule can pass a bound, as Wald can. MOVER cannot. It needs a contrast near a bound together with r above .3, and no law here tests that. The limit is not clipped, and the docs say so.

### 4. What ends the row?

- The study's rare-outcome cells or its small-tilt cell are red: no merge, and a new plan. The limit .3 is not moved after the run.
- Only the longitudinal or the static cell is red: contrasts of that route above the limit read `experimental` until a new row repairs them.
- The implementation finds a committed cell whose verdict turns red under the new rule: diagnose it before the study is declared.

## 3. Code

All in `src/cleverly/inference/influence.py` unless named.

1. **Constant** `MOVER_MAX_CORRELATION: Final = 0.3`, with the reason of section 2.
2. **Field** `correlated_components: bool = False` on `ParameterEstimate`. `with_components` (4432) sets it when it records the arms and the correlation that `_mover_interval` would read exceeds the constant. A correlation that is not finite leaves it `False`. One stored choice serves every level, null and bound end, so an interval and its test cannot read different rules. `skew_interval` is not reused: `smooth_contrast` passes that flag on to functions of several estimates (`results.py:1137`), which would widen the change.
3. **Readers.** `_mover_arms` (2860) returns `None` when the field is set. `_takes_skew` and `_unclustered_df` accept the field beside `skew_interval`. `interval_scale` then reads `"skew_t"` with no further change.
4. **`interval_reference` (4583).** A bound end replaces the components. With the field set, the end keeps the skew-widened t and reads its own curve when one is passed. The check that raises unless the end reads `"mover"` must accept such an estimate. `sensitivity/_limits.py:41` clears the field where it clears `skew_interval`.
5. **Words.** `_summaries.py` and `_summary/_estimates.py` choose the cause of the skew note. Add one for this case: the two means share most of their data. The MOVER note stays for the contrasts that keep it.
6. **Docstrings** of `components`, `interval_scale`, `effective_df`, `with_components`, `mover_ci` and `ci`.

## 4. Tests

New file `tests/unit/test_correlated_contrast_interval.py`, in the tier that runs on every interpreter.

| test | witness | fails when |
| --- | --- | --- |
| T1 scale identity | tilt contrast with a known constant g and no covariates: the interval equals `(m - g)` times `skew_widened_ci` of the ATE curve, to 1e-12, and `mover_ci` misses it by over 5% | MOVER is read at high r |
| T2 both faults | two fixed fits, one rare with x2 and one with x1.05: each half-width is at least Wald's in the first, and the length is under 1.05 of Wald's in the second | either fault returns |
| T3 routes | tilt, policy, regimen, stratum, weighted, stacked and `contrast()` fits: the scale is `skew_t` above .3 and `mover` at or below it | a builder skips the choice |
| T4 options | leverage, stopping margin, policy union, clusters, reference df: each against a hand formula | a branch drops a term or takes the rule by mistake |
| T5 bound ends | at strength 0 the omitted-variable limits equal `ci`; at another end with its curve they equal `skew_widened_ci` there; tilt sensitivity at tilt 0 equals `ci` | the end falls back to the identity interval |
| T6 inversion and widening | p below alpha exactly when the null is outside, on a grid of levels and nulls; the limits widen with the level | the test and the interval read different rules |
| T7 sign | reversing the contrast mirrors the interval, and a positive acceleration widens the upper side | the skew sign is flipped (mutation) |
| T8 the choice | built curves with r of .29 and .31, and mutations that delete the comparison, reverse it, or read one arm's variance twice | the guard is wrong |

`test_asymmetric_default.py::test_a_p_value_below_alpha_always_means_outside` needs MOVER limits that turn. Check whether its arms pass the limit, and if so rebuild its witness on `mover_ci`. Other shared tests that pin `"mover"` change only where r exceeds .3, and the PR lists each one.

## 5. Study

**`correlated-contrast-interval`**, gated. New laws and seeds, each cell its own stream.

| cell | law | rows | role |
| --- | --- | ---: | --- |
| primary and `rare_tilt` | A by a known chance of .5, risks .045 and .0045, odds x2 against the natural course | 4,000 | the short side |
| `rare_tilt_down` | as above, risks .0091 and .00091, odds x.5 | 20,000 | the other side |
| `small_tilt` | risks .4 and .3, odds x1.05 | 1,000 | the excess length |
| `policy_pair` | two-node law of [pilot.py](evidence/pilot.py): always treat against treat at node 2 when L2 exceeds -.4, `LTMLE` in sample | 3,000 | another estimator, r of .83 |
| `static_pair` | the ATE law of [pilot.py](evidence/pilot.py), one strong covariate | 2,000 | estimates on both sides of the limit |

**Nuisances.** Correct parametric models, except that `policy_pair` fits a linear model to the bounded node 1 regression, with a correct treatment model. The rule reads the reported curve and no learner, so no adaptive arm is claimed.

**Gates,** on 4,000 fits per cell, and on 4,000 for the primary. A lost or withheld fit is a miss.

- Coverage: the 99% Clopper-Pearson interval lies within [.92, .98]. The count passes from .931 to .97375.
- Tails: each side's 99% lower end is at most .040. A side passes up to .04825.
- Controls, read on the same draws: MOVER fails its lower tail at `rare_tilt` and its upper tail at `rare_tilt_down`, and MOVER is over 1.5 times as long as the new rule at `small_tilt`.

| cell | predicted coverage | below, above | chance to pass | control |
| --- | ---: | --- | ---: | --- |
| `rare_tilt`, primary | .955 | .019, .026 | over .999 each | MOVER .859, .139 below: fails with chance over .999 |
| `rare_tilt_down` | .957 | .025, .018 | over .999 | MOVER .912, .083 above: fails with chance over .999 |
| `small_tilt` | .951 | .024, .025 | over .999 | length ratio 1.87 |
| `policy_pair` | .958 | .012, .030 | over .999 | none |
| `static_pair` | .955 | .024, .022 | over .999 | none |

The first three rows come from 200,000 numpy draws ([size.py](evidence/size.py)), whose estimate and SE equal the package's to four decimals on the fits compared. The other two come from 4,000 package fits each. All gates together pass with a chance above .99.

**Comparator.** None is known for this rule on a TMLE curve. The truths are exact or by quadrature.

**Budget.** Under 2 core-hours. For the reading of a red cell, see section 2a.4.

**Registered studies.** One stored or refitted fit was read for each of 1,237 contrast groups that record components. In 326 of them r exceeds .3, over 30 studies ([list](evidence/committed-correlations.csv)).

- Classification: *stands*. The new interval contains Wald on every sample, so a study recorded with Wald limits keeps its coverage floor.
- The ceilings, the length gates, and any study recorded with MOVER limits need a check. The implementation recomputes the new limits from the committed estimate, SE, acceleration and df, and reads each verdict again. Where a study stored no acceleration, it says so and argues from containment.
- Each study that moves gets its row in `recorded-before.md`. A verdict that turns red goes to section 2a.4.

## 6. Plots and assessment

No estimator, engine, target family, estimand, support-key value or result class is added, so `KINDS` and the plot result matrix gain no entry. The new field is internal to an interval that already exists.

| operation | answer |
| --- | --- |
| every plot that draws `ci` | unchanged: it reads the property, and no plot branches on `"mover"` |
| influence and support plots | unchanged: the curve does not change |
| bootstrap, refuters | unchanged: they read the estimate, or the test through `_z_clause` (`refute.py`), which handles both rules |
| omitted-variable, tilt and marginal bounds | supported, T5 |
| simultaneous bands | unchanged: symmetric on their own scale. The nesting table in the docs gains the case |
| coverage studies (`CoverageStudy`) | unchanged: they read `ci` |

## 7. Docs

- `docs/technical-reference/inference.md`: "Small-sample scale" (the two rules and why), the widening caveat, and the band nesting table.
- `docs/user-guide/inference.md`: the `interval_scale` words.
- `docs/technical-reference/point-treatment-tmle.md`, `cv-tmle.md` and `collaborative-tmle.md`, where they say a difference takes MOVER; `validation-methods.md`, where it describes the bound ends; `docs/references.md`, where it says what MOVER is used for.
- A method-evidence page for the study, a **Recorded before** note per moved study, and a changelog entry that says which intervals change and why.
- `docs/roadmap.md`: check the line that mentions MOVER (about 2791).

## 8. Order of work

1. Plan review, then the independent challenge, then its check. No library code before that.
2. Code and tests of sections 3 and 4.
3. The recomputation of the committed cells.
4. Implementation review, then the independent review of the finished change.
5. The study, its design review first; registration, docs, PR.

It waits for no row. [X331](../X331/row.md) and [X332](../X332/row.md) also edit `influence.py`. Whichever merges later resolves the text conflict.

## 9. Open questions

1. **Use the skew-widened t everywhere and drop MOVER?** Recommended: no. With r near 0 MOVER is right to second order, has its own study, and has more power with sparse arms.
2. **Withhold `supported` above r of .3 until the study passes?** Recommended: no separate step. The repair is small, and its PR waits for the study anyway.
