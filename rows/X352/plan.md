# X352 plan: the interval of a ratio of two policies that share rows

Rev 1, 2026-12-28

Code is cited at cleverly-tmle `581e1a3a`. Scripts and their output are in [evidence/](evidence/). "Correlation", or r, is the correlation of the two estimated means. It is the same number on the difference, log and logit scales.

## 0. Sources

| source | read | gives |
| --- | --- | --- |
| [X334's plan](../X334/plan.md), rev 6 | yes | the skew-widened t for a difference, the added variance of rows that decide a contrast and show one outcome value or none (its section 2, "groups" and "reach"), and the record of each policy that it needs |
| `src/cleverly/inference/delta.py:453` (`skew_widened_ci`), `influence.py:2895` (`_takes_skew`), `results.py:1923` (`ratio_contrast`) | yes | the interval rule and the one function that builds every ratio of two means of a result |
| `src/cleverly/inference/node_variance.py` | yes | the exact binomial limit behind the added variance |
| DiCiccio and Efron (1996), display (6.6); Fay and Graubard's Appendix A | **not read by this row** | cited by the library's docs for the acceleration and the df. This plan adds no claim that rests on them |

## 1. Scope

**Ships.** A ratio of two means of one fit whose policies share rows takes the skew-widened t on the log scale, with the added variance of X334 carried to that scale. "Share rows" means that at least one row with positive weight counts in both means. The rule holds at every correlation. The p-value inverts the same interval. Estimates and influence curves do not change. The standard error grows only by the added variance.

**Reaches** every ratio that `ratio_contrast` builds: `result.ratio()` of point, longitudinal and mediation fits, for `rr`, `or` and the survival view, and the indirect effect of a mediation fit with `scale="ratio"`. A two-mean `result.contrast()` with `scale="ratio"` or `transform=` takes the same rule through `smooth_contrast`.

**Keeps today's interval.** Two static arms never share a row, so `rr` and `or` of arms, `always` against `never`, and the direct and total mediation effects do not change. Section 2 gives the reason.

**Out of scope.** Clustered estimates, replicate weights and any estimate with its own t reference keep it, as in X334. A function of three or more means keeps its interval and its `experimental` label. The indirect mediation effect as a difference has the same fault in a mild form (.931 to .943 at the six laws tried) and stays with X334, which has been told. Nothing is newly refused or withheld.

**Labels.** No support row changes. A ratio of two policies stays `experimental`: no registered row declares it. The indirect mediation ratio of a yes/no outcome with a mediator-outcome confounder reads `supported` today and keeps that label with a corrected interval.

**Assumed of X334**, whose plan is not final. The code of this row starts after X334 is on main.

1. Each mean of a point or longitudinal fit carries a private record: its policy's chance of each level at each node, with the treatments, the outcome, the mechanism and the followed rows (its section 3, item 6).
2. `hidden_variance(record1, record0, alpha)` turns two records into the added variance. This row gives it two slopes (section 3, item 1).
3. An estimate holds the curve's variance and the added variance as two parts. The skew-widened t and the standard error read the sum. The acceleration and the df read the curve.

4. X334 decides "share a row" from the same records: some row has a positive weight in both means. This row uses that one function.

This row does not read X334's limit of .3. If a later revision of X334 changes the added variance, section 2a.1 is run again with the new one before any code.

## 2. Theory

**What does not change.** The estimand, the influence curve and the remainder. The linear-remainder question does not arise, because no nuisance and no index changes.

**The curve.** Write `U_j` for the average of `I_j / psi_j`, the relative error of mean j. The log ratio's error is `L - (U1^2 - U0^2) / 2 + ...` with `L = U1 - U0`. The first term is the average of the curve that the package already stores. Its skewness is the skewness of the rows where the two policies differ, and the Wald interval does not correct it.

**The curved term is small when the policies share rows.** Its mean is `-(var U1 - var U0) / 2 = -cov(L, U1 + U0) / 2`. By Cauchy-Schwarz its size is at most `sd(L)` times the larger relative standard error of the two means. So, in units of the interval's own standard error, the bias it adds is at most the relative standard error of a mean. That is small when each mean rests on many events, however few decide the ratio. An interval that has no curved term at all, Fieller's with the same skew-widened t, covers the same: section 2a.1.

**The rule.** With `e` the log ratio, `sd` its standard error, a and df the acceleration and moment df of its own curve and `K = 2 z^2 + 1`, the limits are `exp(e - sd max(t, t - aK))` and `exp(e + sd max(t, t + aK))`. It holds today's interval on every sample, because the variance and the critical value only grow. So its coverage is never lower, and to first order it agrees with today's.

**The added variance on the log scale.** Let `p1` and `p0` be the two policies' chances of a level. X334 forms a group from a level and a sign of the gap `p1 - p0`. Unit i of a group has the mass `M_i`, which is its share of the contrast, and the weight `c_i = M_i / g_i`. The units are ordered by weight. A cut is the set of units at or above a weight, and it is hidden when its m followers show one outcome value, or m is 0. Its reach is `R = q sum M_i / n`, with q the largest risk that m rows without another value leave possible. The group adds `max(0, (R_max / z)^2 - V)`, with V the variance that the curve already shows for the group.

The contrast here is `l1 psi1 - l0 psi0`, with slopes `1 / psi_j` for a risk ratio and `1 / (psi_j (1 - psi_j))` for an odds ratio. So the mass of a unit is `|l1 p1 - l0 p0|` in place of `|p1 - p0|`, times its observation weight. The mass enters R and the order, and the residuals in V take the same slopes. Two points differ from the difference.

1. **The groups come from the sign of the gap `p1 - p0`, not from the sign of `l1 p1 - l0 p0`.** On the log scale a shared row has a small mass that is not 0. Grouped by the other sign, shared rows would join a deciding side and hide that it holds no event.
2. **The shared rows are a group of their own at each level.** Their mass is `p |l1 - l0|`. It is 0 for a difference and near 0 for two similar means. When one policy's mean is many times the other's and the shared rows hold almost no event, it carries much of the variance. A fit of that kind covers .885 without this group and .981 with it (`shared_rare` below).

With several nodes, X334 writes the difference as a sum over the nodes, with the share `s_k` that both policies still have in common before node k. The same sum holds here. A group before the last node takes the slope of the policy with the larger chance. The last node has the mass `s_K |l1 p1 - l0 p0|` and its three groups. The second set of cuts, by the full weight to the end, takes the same slopes. At equal slopes all of this is X334's sum.

**No curve at all.** If S has no event at either level, the two estimates agree and the curve is 0, while the policies differ. Today the interval is the single point 1. The added variance is then the whole variance, with a = 0 and the normal reference. If the policies agree on every row, nothing is added and today's behaviour stays.

**Why static arms keep the log Wald interval.** Over 646 exact laws of two arms with 5 or more expected outcomes of the rarer kind ([static_arms.py](evidence/static_arms.py)), it covers .9347 or more. The new rule would be 1.17 to 1.19 times as long in the median law with 5 to 10 such outcomes, and would reject a ratio of 1 in .72 to .73 of samples against .77. In the random search, where strata can hold a handful of treated rows, 116 of 2,200 static laws are under .93 today (lowest .688) and 9 would be with the new rule (lowest .765). In those laws a few treated rows of one stratum carry most of the variance. The interval of the difference has the same fault, and no pair of similar policies is involved. Five of these laws were fitted through the package ([static_sparse.py](evidence/static_sparse.py)): the ratio covers .72 to .91 and every fit reads `experimental`. That is a finding for its own row (section 9, question 2).

**Why no limit on r.** X334 changes the rule of a difference at r of .3, because MOVER is better below it. A ratio has no such rival. Of the 652 policy pairs with r at most .3, today's ratio covers under .93 at 96, down to .505, and the new rule at none (lowest .938).

## 2a. Early challenge

### 1. Can it work at all?

Yes. All intervals were compared on the same draws ([search.py](evidence/search.py), 11,000 random laws, 3,000 draws each, output in [search.txt](evidence/search.txt)). The counts are in [search_read.txt](evidence/search_read.txt). 8,489 laws compare two policies that share rows: they differ one way, both ways, by an odds tilt, or from the natural course. Laws have 1,000 to 20,000 rows, three strata, one treatment chance (half of the laws) or a chance of .05 to .9 per stratum, and risks of .007 to .95. Left out are the samples where a mean is 0 or 1 or a whole arm shows one outcome value, which the package withholds, and the laws that lose over half their samples to this.

| interval of the ratio | laws under .93, risk ratio | lowest | laws under .93, odds ratio |
| --- | ---: | ---: | ---: |
| log Wald (today) | 1,445 | .196 | 1,356 |
| log Wald with the added variance | 395 | .720 | 349 |
| skew-widened t, nothing added | 665 | .197 | not kept |
| skew-widened t, added variance without the shared group | 31 | .752 | not kept |
| **skew-widened t with the added variance (chosen)** | **19** | **.752** | **16** |
| Fieller with the same two parts | 10 | .758 | none exists |

Both parts are needed. At 17 of the 19 laws left the smaller arm expects 50 to 200 rows. In the other two, one side of the deciding rows expects 1 and 2 rows. At the 7,286 laws with more than 200 rows in the smaller arm, today's interval is under .93 at 877 and the chosen one at 2. The median length is 1.04 times today's, and 2.22 at the 95% point. The mean chance to reject a ratio of 1 goes from .844 to .797. Fieller's interval gains little, needs a search for its limits and has no form for the odds ratio.

**Package fits** ([pilot.py](evidence/pilot.py), [pilot.txt](evidence/pilot.txt); [mediation.py](evidence/mediation.py), [mediation.txt](evidence/mediation.txt)). "Today" is `ratio().ci`, leverage correction included.

| cell | fits | today | skew-widened t, nothing added | chosen rule | misses below, above | label today |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| `mediation_rare` | 1,500 | .753 | .775 | .990 | .000, .010 | `supported` |
| `skewed` | 4,000 | .912 | .969 | .982 | .010, .009 | `experimental` |
| `skewed_or` | 4,000 | .909 | .966 | .979 | .010, .011 | `experimental` |
| `hidden_side` | 4,000 | .851 | .858 | .993 | .000, .007 | `experimental` |
| `empty_side` | 2,000 | .716 | .727 | .975 | .018, .007 | `experimental` |
| `two_parts` | 4,000 | .864 | .871 | .997 | .000, .003 | `experimental` |
| `shared_rare` | 4,000 | .854 | .885 | .981 | .019, .000 | `experimental` |
| `natural` (r of .27) | 4,000 | .887 | .931 | .994 | .006, .000 | `experimental` |
| `tilt` | 4,000 | .927 | .977 | .977 | .018, .006 | `experimental` |
| `regimens`, `LTMLE` | 4,000 | .951 | .963 | .978 | .008, .015 | `experimental` |
| `two_ways` | 4,000 | .950 | .951 | .953 | .020, .027 | `experimental` |
| `large` | 4,000 | .950 | .950 | .950 | .028, .022 | `experimental` |

At `natural` the library withholds 97 fits, which the table leaves out of the misses. Section 5 gives the laws. The first row makes the fault S1: a `supported` interval covers .753. At the five other mediation laws of that script, all `supported`, today's interval covers .896 to .943 and the chosen rule .944 to .981.

### 2. Which routes reach the code?

| route | state |
| --- | --- |
| `result.ratio()` of a point fit: rules, stochastic policies, tilts, modified policies | covered, T3 |
| longitudinal `ratio()`, `rr` and `or`, risk and survival view | covered, T3. The survival view maps each mean to 1 minus itself, which flips the sign of both slopes and not the groups |
| mediation: indirect effect with `scale="ratio"`, and `ratio()` of two blocks of one arm | covered, T3. X334 plans no record for these means, so this row adds one (section 3, item 5) |
| `contrast(..., scale="ratio")` and `contrast(..., transform=)` of two means; `transform_estimate` of a difference | covered, T3 and T8. The slopes are the function's gradient times the scale's slope |
| two static arms, `rr` and `or` targets, tilt sensitivity's arm ratios, continuous-time survival's two arms | untouched: no shared row. T2 pins them bit for bit |
| case-control ratios of two arms | untouched for the same reason, T2 |
| in sample, stacked, cross-fitted, fold-evaluated | covered: the rule reads the reported curve, T3 |
| repeated splits | covered. Each split's ratio carries the rule and its summed variance, and `median_estimates` already keeps `skew_interval` when every split has it (`influence.py:5569`). The median reads the averaged curve. The leverage correction taken off and put back by `ratio()` (`base.py:1500`) must leave the added part alone, T5 |
| observation weights, missing outcomes | covered: the record holds the observed rows of positive weight, T3 |
| two-phase fits | covered where X334 passes the record on, else no record |
| clusters, replicate weights, any `reference_df`, `curve_t_reference` | untouched, T4 |
| arm leverage correction | covered: it multiplies the curve's part only and caps the df, as today, T4 |
| a stopping rule's margin, `variance="policy_weighted"` | covered: both are read on the log scale, as today, T4 |
| boundary-node supplement | covered. As in X334, the estimate takes the larger of the two and not their sum, T5 |
| `interval_reference`, E-value, omitted-variable bounds of a ratio | covered: they read the estimate's rule, T6 |
| bootstrap summary of a ratio | untouched. It takes the note that X334 words for a contrast with an added part |
| saved results | the choice is stored on a derived estimate that is built when asked for. A saved ratio keeps the interval that it was saved with |
| a mean on its bound, or an arm with one outcome value | untouched: the interval is withheld first |
| a mean without a record | overlap is unknown. The ratio keeps today's interval. It reads `experimental` with that reason unless both means are static arms or regimens that part at the first node. The implementation lists such routes, and none may be `supported` |
| unconverged fits | the same rule reads the same curve; status and warnings do not change |

### 3. Which input would break the rule?

- **An arm of 50 to 200 rows spread over several strata.** These are 17 of the 19 laws left, and 7 of the 19 are tilts. A stratum with a few treated rows shows one outcome value while its group does not, so nothing is added. In 13 of them the strata have one known treatment chance, so their weights tie; a fitted mechanism breaks such ties. The ratio of static arms has the same weakness. The docs name this limit.
- **Deciding rows with unlike treatment chances.** Few rows of high weight show one value, and many rows of low weight show both. The order by weight finds them: `two_parts`, and half of the search. Read as a whole group, or ordered by the gap, they stay hidden (X334, section 2a.3).
- **One side of the deciding rows has no event, or no row**: `hidden_side`, `empty_side`, `mediation_rare`. In `hidden_side`, the 542 samples with a constant side cover .998, against .000 today.
- **Two means of very different size**: `shared_rare`, whose risks differ about eightfold.
- **A low correlation**: `natural`, r of .27. A rule that starts at r of .3 leaves it unrepaired in most samples.
- **Policies that swap on many rows**: `two_ways`. The rule must cost almost nothing: 1.01 times today's length.
- **A curve that is 0 while the policies differ**: in up to 24% of samples at a law of the search. These samples are in every table above.
- **A continuous mediator or dose.** A group is a sign of the gap over the observed rows, and an empty side cannot be seen. The docs say so.
- **A continuous outcome.** The skew-widened t applies. Nothing is added, because no binomial bound exists.

### 4. What ends the row?

A red cell is diagnosed first, on its committed draws. After a confirmed shortfall:

- `mediation_rare`, `skewed`, `skewed_or`, `hidden_side`, `empty_side`, `two_parts` or `tilt`: no merge, and a new plan.
- `shared_rare`, `natural` or `regimens`: no merge until the route is repaired or taken out of scope with its label and docs.
- `large` or `two_ways` too long: the added variance reads the wrong rows. Repair it before any merge.
- X334 closes without its record of weights: this row builds the record itself, after a new plan review.

## 3. Code

1. **The added variance with slopes.** `hidden_variance` takes `slopes=(1.0, 1.0)`. At the last node a unit's mass is `w s_K |l1 p1 - l0 p0|`, and the units with `p1 = p0 > 0` form a third group per level. Before the last node a group's mass is multiplied by the slope of the policy with the larger chance. V reads the residuals times the same slopes. At equal slopes the third group has mass 0, so a difference does not change.
2. **Sharing rows** is read by X334's function from the two records. Without records the answer is unknown.
3. **`ratio_contrast` (`results.py:1923`)** and **`smooth_contrast`**, for two level inputs of one unclustered result: when the policies share rows, set `skew_interval=True` and pass the added part, computed with the slopes that `ratio_contrast` already forms (its variable `slopes`). `smooth_contrast` does so for `scale="ratio"` and `transform=` only. `transform_estimate` multiplies the added part by the square of its slope.
4. **`ParameterEstimate`** (`influence.py`).
   - `_takes_skew` (2895): an estimate that declares `skew_interval` may have the `"ratio"` scale or a transform. A continuous outcome alone still may not.
   - `_asymmetric_interval` (2981), `_grid_limits` (3037) and `_policy_union` read `inference_value` in place of `psi` and return limits on the inference scale. The two agree for every estimate that reaches them today.
   - `_interval_limits` (3193) maps the limits back through `exp`, or the transform's inverse with its sort. `_inverted_test` already gets the null on the inference scale.
   - A curve that is 0 up to 1e-12 of the larger mean's variance, with an added part, reads the normal reference and no acceleration.
   - `interval_scale` reads `"log_skew_t"` for such a ratio and the transform's name with `"_skew_t"` for a transform. One property, `reads_skew_t`, serves the readers that compare with `"skew_t"` now: `inference/_summaries.py:120,319,343`, `_summary/_estimates.py:389,515`, `influence.py:3651,4742` and the vocabulary.
   - The comparison with `"log"` in `_point_ratio` (`base.py:1595`) stays. It concerns two static arms.
5. **Mediation** (`estimators/mediation.py:1346`). Each static block takes a record of its weight on each observed row, read from the targeting step. This is X334's case without discrete levels: a group is a sign of the difference of the two weights over the observed rows, only the cuts by full weight are read, with `|l1 H1 - l0 H0|` as weight and mass, and an empty group cannot be seen. The weight is the clever covariate of the `b` tilt, `h_y` in `_weighted_tilts` (`_mediation_targeting.py:401`). The incremental blocks have no ratio scale and take no record.
6. **Repeated splits**: `median_estimates` reads each split's summed variance and keeps no parts.
7. **Words.** `summary()` says why the interval is asymmetric: few outcomes decide the ratio, because the two policies share most rows. When a part is added it says so, with X334's words.
8. **Docstrings** of `ratio_contrast`, `ratio()` in its three classes, `skew_interval`, `interval_scale`, `ci` and `interval_reference`.

## 4. Tests

New file `tests/unit/test_policy_ratio_interval.py`, in the tier that runs on every interpreter.

| test | witness | fails when |
| --- | --- | --- |
| T1 formula | a fixed fit with a constant side: limits equal `exp` of `skew_widened_ci` at the hand-summed variance, for `rr`, `or` and the survival view | a slope, a map or a part is wrong |
| T2 static arms | `rr`, `or`, reciprocals, regimens `always` and `never`, survival arms: limits, p-value, `interval_scale` and label equal the values of today's code, recomputed in the test from the curve | the overlap test is dropped or reversed |
| T3 routes | one fit per covered route of section 2a.2: the scale is `log_skew_t`, and the added part equals a hand sum | a builder skips the rule |
| T4 options | leverage, margin, policy union, clusters, reference df, each against a hand formula | a branch drops a term or takes the rule by mistake |
| T5 parts | a boundary node and a constant side at once take the larger part; three splits with leverage on and off | a part is added twice, scaled by leverage, or lost |
| T6 readers | `interval_reference` at the estimate's own point equals `ci`; the E-value's limit reads `ci`; a refuter's test agrees with the interval | a reader rebuilds a Wald interval |
| T7 inversion | p below alpha exactly when 1, or another null, lies outside, on a grid of levels; limits widen with the level; swapping the means inverts the interval | the test and the interval read different scales |
| T8 one idea | `scale="ratio"`, `transform=Transform.log()` and `ratio()` give the same standard error, interval and p-value on two policies. So does `transform_estimate` of a contrast | one of the mechanisms is left out |
| T9 groups | built records: a constant side beside shared rows of both values; constant shared rows with unequal means; an empty side; two parts with unlike treatment chances, one constant; a curve of 0. Mutations: order by the mass and not by the weight, group by the sign of `l1 p1 - l0 p0`, drop the shared group, drop one side, swap the slopes, flip the sign of a | a group is wrong |
| T10 containment | over 2,000 built estimates the limits hold today's | a part or the t can shrink a side |
| T11 no record | two means without one: today's interval, and `experimental` unless both are static arms | the missing check goes unseen |

`TestTransforms` in `tests/unit/test_contrast_conveniences.py` reads static arms and stays. The PR lists any shared test that changes.

## 5. Study

**`policy-ratio-interval`**, gated, 4,000 fits a cell, new seeds, each cell its own stream.

Except where the table says so, A has a known chance and an estimated mechanism, and the pair is "treat all except in S" against "treat all". The outcome model is a logistic model with the product of A and S.

| cell | law | rows | role |
| --- | --- | ---: | --- |
| `mediation_rare`, primary | interventional indirect risk ratio, cross-fitted in 5 folds; A .3, one yes/no mediator at .3 or .5, risk .005 or .02 by the mediator | 2,000 | the `supported` route |
| `skewed` | S 5%, A .1; risk .2 outside S; in S .05 untreated and .2 treated: 4 expected treated events in S | 4,000 | the skewness |
| `skewed_or` | the same, odds ratio | 4,000 | the other slopes |
| `hidden_side` | S 5%, A .1, risk .1 in S: 2 expected treated events | 4,000 | a constant side |
| `empty_side` | S 1%, A .1, risks .1 and .4 in S | 4,000 | an empty side |
| `two_parts` | S has a part of 1% with A .5 and risk .3, and a part of 2% with A .05 and risks .2 untreated and .1 treated; outside S A .1 and risk .2 | 6,000 | the order by weight |
| `shared_rare` | S 10.6%, A .1, risks .0254 and .0072 outside S, .0527 and .8737 in S | 3,000 | the shared group |
| `natural` | "treat all except in S" against the known chance .9, S 30%, risks .0124 and .0172 outside S, .0106 and .2774 in S | 3,000 | r under .3 |
| `tilt` | odds x2 against the natural course, known chance .5, risks .0045 and .045 | 4,000 | a route without S, only skewness |
| `regimens` | `LTMLE`, always treat against treat at node 2 only outside S; S 10%, A2 .3 | 4,000 | a longitudinal route |
| `two_ways` | treat when X is under .4 against treat when X is over .98, A .5, risks .1 and .13 | 2,000 | must cost almost nothing |
| `large` | S 30%, A .5, risks .1 and .2 in S: 60 or more events a side | 4,000 | must equal Wald |

**Nuisances.** Correct parametric models. The rule reads the reported curve and no learner, so no learner is certified.

**Gates.** A lost or withheld fit is a miss.

- Coverage, every cell: the 99% lower end is at least .92. That passes from .9310.
- Tails, every cell: each side's 99% lower end is at most .04. That passes up to .04825.
- `large` and `two_ways`: also a 99% upper end of at most .98, and a mean length of at most 1.03 and 1.05 times today's. The other cells have no ceiling, because the bound makes them wide by design. Their mean length is reported.
- Controls on the same draws. Today's interval fails the floor at `mediation_rare`, `skewed`, `skewed_or`, `hidden_side`, `empty_side`, `two_parts` and `natural`. The rule without the shared group fails it at `shared_rare`. At `tilt`, the misses below exceed the new rule's by over .03 for today's interval and by over .015 for the rule with the sign of a reversed, each by the 99% lower end.

**Sizes** ([size.py](evidence/size.py), [size.txt](evidence/size.txt), from the pilot's rates). Every cell passes its own gates with chance .999 or more. Every floor control fails with chance above .999. The two paired controls pass with chance .998 and .999. All together: at least .99. A withheld fit counts as a miss there, which takes `natural` to .970.

**Comparator.** None is known for this rule on a TMLE curve. The truths are exact sums. `lmtp_contrast(type = "rr")` gives today's interval, so it is no comparator for the new one.

**Budget.** About 2 core-hours, measured from the pilot.

**Red cells.** Section 2a.4.

**Registered studies.** The declared ratios of all 24 registered targets compare two static arms or regimens, so they do not move. Two groups need a check: the calibration rows of the indirect ratio `iie_rr` in the mediation studies (`_mediation_static_law.py:226`), and any stored ratio of two policies that the implementation finds. The new interval holds the old one, so coverage floors stand. Ceilings, length and power readings are computed again from the committed curves' summaries, or from refits where no acceleration is stored. A study that moves gets its row in `recorded-before.md`. A verdict that turns red goes to section 2a.4.

## 6. Plots and assessment

No estimator, engine, target family, estimand, support-key value or result class is added, so `KINDS` and the plot result matrix gain no entry.

| operation | answer |
| --- | --- |
| forest and contrast plots | unchanged: they draw `ci`. No plot compares with `"log"` or `"skew_t"` (`plotting/_diagnostics.py:1394` reads `"range_logit"` alone) |
| E-value and its plot | supported, T6: it reads the limit nearest 1, which moves toward 1 |
| omitted-variable, tilt and marginal bounds | tilt bounds exist for static arms only and do not change. The others read `interval_reference`, T6 |
| refuters | supported, T6. `_z_clause` (`validation/refute.py:5790`) reads `_skew_reference` |
| influence and support plots | unchanged: the curve does not change |
| simultaneous bands | unchanged: a derived ratio joins no band |
| bootstrap | the note of section 2a.2 |
| `CoverageStudy` | unchanged: it reads `ci` |

## 7. Docs

- `docs/technical-reference/inference.md`: "Small-sample scale" (the rule for ratios, the shared rows, static arms, the limit of section 2a.3) and the table row "a ratio: it keeps its log scale" (2754).
- `docs/user-guide/inference.md`: the table of `ratio()` and `contrast()`, and why a ratio of two similar policies can have a wide interval.
- `docs/user-guide/reading-output.md`: the new `interval_scale` words.
- `docs/technical-reference/longitudinal-tmle.md:2391` and the mediation page: the interval of `ratio()`.
- `docs/technical-reference/validation-methods.md`: the E-value's limit.
- A method-evidence page for the study, a **Recorded before** note per moved study, and a changelog entry.
- `python -m tests.docs_impact` settles what is left.

## 8. Order of work

1. Plan review, then the independent challenge and its check. No library code before that.
2. X334 on main.
3. Code and tests of sections 3 and 4, then the check of the registered studies.
4. Implementation review, then the independent review of the finished change.
5. The study, its design review first; registration, docs, PR.

## 9. Open questions

1. **Ship before X334?** Recommended: no. The supported fault is S1, but the repair needs X334's record and its added variance, and X334 is itself S1 and ahead.
2. **Should static arms take the rule too?** Recommended: not in this row. Where the arms are not sparse it costs length and power for nothing. Where a few rows of one stratum decide the contrast, ratios and differences fail alike under an `experimental` label, and a new row should read both.
3. **Should a ratio of two policies become `supported` after the study?** Recommended: not in this row. It needs declared targets per row, which is a feature.
