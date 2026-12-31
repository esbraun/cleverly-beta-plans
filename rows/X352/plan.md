# X352 plan: the interval of a ratio of two policies that share rows

Rev 12, 2026-12-30

Code is cited at cleverly-tmle `581e1a3a`, and X334's code at its build `61b1a14a` (PR 1361, not merged). Scripts and their output are in [evidence/](evidence/). "Correlation", or r, is the correlation of the two estimated means. It is the same number on the difference, log and logit scales.

## 0. Sources

| source | read | gives |
| --- | --- | --- |
| X334's plan (`8269e88d63:rows/X334/plan.md`), rev 19, final (plans `d3e7d101`), and its build: `inference/_hidden.py` and the records that the fits carry | yes | the skew-widened t for a difference, the added variance of rows that decide a contrast and show one outcome value or none (its section 2, "groups" and "reach"), the flag with several treatment decisions, the groups for separable effects, and the record of each policy |
| `src/cleverly/inference/delta.py:453` (`skew_widened_ci`), `influence.py:2895` (`_takes_skew`), `results.py:1923` (`ratio_contrast`) | yes | the interval rule and the function that builds a ratio of two means of a result; `targets/builtin.py:667` (`_paf`) |
| `src/cleverly/inference/node_variance.py` | yes | the binomial limit behind the added variance: exact for rows of equal weight, a chosen measure otherwise (X334, section 2) |
| DiCiccio and Efron (1996), display (6.6); Fay and Graubard's Appendix A | **not read by this row** | cited by the library's docs for the acceleration and the df. This plan adds no claim that rests on them |

## 1. Scope

**Ships.** Three things, all with X334's skew-widened t and added variance. First, a ratio of two means of one fit whose policies share rows takes the skew-widened t on the log scale, with the added variance carried to that scale. Second, the attributable fraction `paf` and the attributable risk `par` take the same rule on their own scales. Third, so do the indirect effect of a static mediation fit as a difference and the three effects of an incremental one. X334 leaves the last two to this row, because their means carry no components. "Share rows" has X334's meaning: some row has a positive weight in both means at some node. The rule holds at every correlation, and the p-value inverts the same interval. Estimates and influence curves do not change. The standard error grows only by the added variance.

**Reaches** every ratio that `ratio_contrast` builds: `result.ratio()` of point, longitudinal and mediation fits, for `rr`, `or` and the survival view, and the indirect effect of a mediation fit with `scale="ratio"`. A two-mean `result.contrast()` with `scale="ratio"` or `transform=` takes the same rule through `smooth_contrast`.

**The attributable fraction and risk.** `paf` is `1 - E[Y^a0] / E[Y]` and `par` is `E[Y] - E[Y^a0]`. Their two means share the rows of the reference arm. `paf` is a ratio of this kind under another name, and `par` is a difference that X334's rule does not reach. Each keeps its identity scale. `paf` and `par` have supported routes. Individual fits retain their existing support classification, subject to the withholding rule for tilted bounds.

**The indirect mediation effect as a difference** compares the same two means as its ratio. It takes X334's rule for a difference with the record of section 3, item 5. It reads `supported` too.

**The effects of an incremental mediation fit** are differences of means that share every row, and read `supported`. They take the same rule and the same record. The largest fault is in the direct effect.

**Keeps today's interval.** Two static arms, and two regimens that part at the first node for everybody, never share a row. So `rr` and `or` of arms, `always` against `never`, and the direct and total mediation effects do not change. Section 2 gives the reason.

**Out of scope.** Clustered estimates, replicate weights and any estimate with its own t reference keep it, as in X334. A function of three or more means keeps its interval and its `experimental` label. A ratio of one regimen's risks at two times, or of means over two populations, takes the skew-widened t with nothing added. It reads `experimental` as today, with X334's reason that the check could not be made. Nothing in these out-of-scope routes is newly withheld.

**Labels.** No support row changes. A `ratio()` or `contrast()` of two policies stays `experimental`: no registered row declares it. So the flag changes the reason of a longitudinal ratio and never its label. The indirect mediation ratio of a yes/no outcome with a mediator-outcome confounder reads `supported` today and keeps that label with a corrected interval.

**Taken from X334.** The code of this row starts after X334 is on main. [ratio_hidden.py](evidence/ratio_hidden.py) reads the records of its build, so the first three points are run and not assumed.

1. Each mean of a point or longitudinal fit carries a private record: its policy's chance of each level at each node, with the treatments, the outcome, the mechanism before and after its bound, the predictions and the residuals.
2. `hidden_variance(record1, record0, alpha)` turns two records into the added variance T. This row gives it two signed slopes (section 3, item 1).
3. **The flag.** With one treatment decision T is added to every fit and no label changes. With several, T is added only where it raises the reported standard error by a factor over 1.3. That fit reads `experimental` with X334's reason, and any other fit adds nothing. The limit 1.3 and the count of decisions are X334's. Eric accepted the limit on 2026-12-29 with its failed test. The longitudinal flag retains X334's 1.3 limit, because a ratio and a difference of the same two policies must follow one rule. Tilted bounds have the separate 1.1 rule of section 2.
4. An estimate holds the curve's variance and the added variance as two parts. The skew-widened t and the standard error read the sum. The acceleration and the df read the curve.
5. "Share a row" is decided from the same records (`PolicyRecord.shared`). The regimens (1, 1) and (1, 0) share rows at node 1, so their ratio takes the rule.

This row does not read X334's limit of .3 on r. If X334's added variance or flag changes before it merges, the fits of section 2a.1 are run again before any code.

## 2. Theory

**What does not change.** The estimand, the influence curve and the remainder. The linear-remainder question does not arise, because no nuisance and no index changes.

**The curve.** Write `U_j` for the average of `I_j / psi_j`, the relative error of mean j. The log ratio's error is `L - (U1^2 - U0^2) / 2 + ...` with `L = U1 - U0`. The first term is the average of the curve that the package already stores. Its skewness is the skewness of the rows where the two policies differ, and the Wald interval does not correct it.

**The curved term is small when the policies share rows.** Its mean is `-(var U1 - var U0) / 2 = -cov(L, U1 + U0) / 2`. By Cauchy-Schwarz its size is at most `sd(L)` times the larger relative standard error of the two means. So, in units of the interval's own standard error, the bias it adds is at most the relative standard error of a mean. That is small when each mean rests on many events, however few decide the ratio. An interval that has no curved term at all, Fieller's with the same skew-widened t, covers the same: section 2a.1.

**The rule.** With `e` the log ratio, `sd` its standard error, a and df the acceleration and moment df of its own curve and `K = 2 z^2 + 1`, the limits are `exp(e - sd max(t, t - aK))` and `exp(e + sd max(t, t + aK))`. It holds today's interval on every sample, because the variance and the critical value only grow. So its coverage is never lower, and to first order it agrees with today's.

**The added variance on the log scale.** Let `p1` and `p0` be the two policies' chances of a level. X334 forms a group from a level and a sign of the gap `p1 - p0`. Unit i of a group has the mass `M_i`, which is its share of the contrast, and the weight `c_i = M_i / g_i`. The weight only orders the units. They are ordered twice, with the chance `g_i` after the bound of the mechanism and before it, and the group keeps the larger reach. Either order alone can hide the deciding rows behind a few others: in X334's check one law falls from .942 to .755 when only the chance before the bound is read. The mass, the full weights and V keep the bounded chance. Where no chance lies under the bound the two orders are the same. The second order can only add, so no interval of this plan gets shorter. A gap and a tie are read with X334's relative tolerances. A cut is the set of units at or above a weight, and it is hidden when its m followers show one outcome value, or m is 0. The units are also cut by the fit's initial outcome prediction: the units at or below a prediction whose followers show no event, and those at or above one whose followers show only events. Its reach is `R = q sum M_i / n`, with q the largest risk that m rows without another value leave possible. The group adds `max(0, (R_max / z)^2 - V)`, with V the variance that the curve already shows for the group.

**Signed slopes.** To first order the contrast is `b1 psi1 + b0 psi0`, where b is the gradient of the reported function, signs included: (1, -1) for a difference, `(1 / psi1, -1 / psi0)` for a log risk ratio, `1 / (psi_j (1 - psi_j))` with the same signs for a log odds ratio. The code carries b and never a pair of positive slopes. The mass of a unit is `|b1 p1 + b0 p0|` in place of `|p1 - p0|`, times its observation weight. In the text below `l1 = |b1|` and `l0 = |b0|`, for the usual case of opposite signs. The mass enters R and the order by weight, the predictions do not change, and the residuals in V take the same slopes. Two points differ from the difference.

1. **The groups come from the sign of the gap `p1 - p0`, not from the sign of `b1 p1 + b0 p0`.** On the log scale a shared row has a small mass that is not 0. Grouped by the other sign, shared rows would join a deciding side and hide that it holds no event.
2. **The shared rows are a group of their own at each level.** Their mass is `p |l1 - l0|`. It is 0 for a difference and near 0 for two similar means. When one policy's mean is many times the other's and the shared rows hold almost no event, it carries much of the variance. A fit of that kind covers .885 without this group and .981 with it (`shared_rare` below).

**Several nodes.** X334 writes the difference as a sum over the nodes, with the share `s_k` that both policies still have in common before node k. On the log scale the sum has three kinds of group.

- **A gap group before the last node** has the mass `w s_k |p1 - p0|` times the slope of the policy with the larger chance of the level, because its rows follow that policy afterwards.
- **A gap group at the last node** has the mass `w s_K |l1 p1 - l0 p0|`.
- **The shared rows are one group, read in two ways, and the larger part counts.** These are the rows that both policies follow to the end or to an event, and that have no gap at the last node if they reach it. *Over the whole follow-up* the group is read by full weight and by the prediction at the last node that a row reached. A follower's weight and mass is `w |l1 - l0|` times the product, over the nodes that it reached, of the policies' smaller chance over the bounded mechanism and the chance to be observed. Its outcome is the final one, so an event at an early time counts. A group per node would add a part for every interval without an event. A shared row with an early event is at risk at no later node, so it would belong to no level there. *At the last node* the same rows are read per level: the units at risk with one chance p > 0 of the level under both policies, with the mass `w s_K p |b1 + b0|` and the two orders and the predictions of any group. This reading keeps a level that nobody took: its mass is hidden with m of 0. The first reading loses it when shared rows of another level show both outcomes. The levels hold different followers and add as variances. Then the larger of the two readings is the part of the group. Both describe the uncertainty of the same rows, so they are never added up. The larger one is a rule of thumb and no bound: the reading is linear in the unseen risk, which is true to first order only. With few shared followers that shows. In an exact law with risks of .50 for the shared rows and .10 and .80 for the two sides, the rule covers .922 and today's interval .750. On a grid of 1,392 exact laws the rule is under .93 at 162 with 1 to 5 shared followers (lowest .759, with one), at 2 with 8, and at none with 12 or 20. Today's interval is under .93 at 632 ([exact.txt](evidence-review/repeat/exact.txt)). Section 2a.3 carries this limit.

**One unit in two groups.** With several nodes a unit can sit in a group at each node, and on the log scale also in the group of the shared rows. Two consequences follow, and this row takes X334's answer to both.

- *V must credit no more than the curve holds.* Let `e_ig` be all that group g adds to the log ratio's curve for unit i, and `t_i` the signed sum of the `e_ig`. In V each `e_ig^2` is multiplied by `min(1, t_i^2 / sum_g e_ig^2)`. Without the factor, weights of opposite sign cancel in the curve and still count in V.
- *The hidden errors of one unit add as errors.* The parts within a node are summed as variances. The totals of different nodes are then added as standard errors, `(sum_k sqrt(T_k))^2`, because one unit's outcome can be hidden at two nodes. No law of our searches needs this sum for its coverage (section 2a.1). It is kept because independence across nodes would be a false claim, and because X334 has it. The group of the shared rows counts with the last node, because its rows are followed to the end.

With one node nothing changes, and a mediation fit has one group per unit. Section 2a.1 gives the measurements.

With one node only the reading per level exists, as above. At slopes (1, -1) the shared mass is 0 and all of this is X334's sum: the reference equals `hidden_variance` of the build to the last digit on the fits tried ([ratio_records.py](evidence/ratio_records.py)). The signed weights of all groups add up to the contrast's weight on every path, to 2e-15 over 1,600 random pairs of policies on two and three nodes ([ratio_nodes_search.py](evidence/ratio_nodes_search.py)).

An empty level at an **earlier** node stays unseen when both policies share it, for ratios and differences alike: X334 states this limit, and the docs carry it.

**Separable effects.** A ratio of two plans with separable effects takes X334's groups per hazard factor and level. The slopes multiply the two plans' numerators first, so the gap of a trial is `b1 N1 + b0 N0`, and its sign forms the group. There is no group of shared rows. A factor that both plans read at one level has a small gap on every trial, and the mass says how small. A baseline treatment is one decision, so T is added to every fit.

**No curve at all.** If S has no event at either level, the two estimates agree and the curve is 0, while the policies differ. Today the interval is the single point 1. The added variance is then the whole variance, with a = 0 and n - 1 df, as in X334. If the policies agree on every row, the records show no gap and nothing is added. The interval stays (1, 1), and the ratio reads `experimental` with X334's reason that no row of the sample tells the policies apart.

**The attributable fraction and risk.** With `r = psi0 / psi_obs`, the curve of `paf` is `-r` times the curve of `log r`. So the rule above applies with the sign of the acceleration reversed, and the added variance is `r^2` times the one on the log scale. In signed slopes on (`ey0`, `ey_obs`) that is `(-1 / psi_obs, psi0 / psi_obs^2)`, and (-1, 1) for `par`.

`ey_obs` needs a record of its own. It is the mean under the natural course and not under a targeted policy, and it has a targeting step of its own. So an observed row has two residuals: `e1` from the regression that the reference arm was targeted with, and `e0` from the regression of the natural course. Three chances are kept apart for each level a:

- `g_a`, the fitted treatment chance **before** its bound, which sums to 1 over the levels;
- `G_a`, what the arm's weight divides by: the bounded treatment chance times the chance to be observed;
- `pi_a`, the chance to be observed that the natural course divides by. It is 1 when no outcome is missing.

The chance stored on X334's point record is already multiplied by the chance to be observed. Over the levels it sums to .59 and .77 in one fit, so it cannot stand for `g_a`. With the signed slopes b1 on `ey0` and b0 on `ey_obs`, each level is one group:

- *Mass.* `w |b1 1{a = reference} + b0 g_a|`.
- *Loads.* `l1 = w b1 1{a = reference} / G_a` on `e1`, and `l0 = w b0 / pi_a` on `e0`.
- *Order.* The units are ordered by `|l1 + l0|`, by the mass over the chances before the bounds, and by the prediction.
- *Credit.* V sums `(l1 e1 + l0 e0)^2` over the observed followers of the level. The two products are added before they are squared.

At a reference chance of .8, a chance to be observed of .5, regressions of .2 (arm) and .4 (natural course) and an event, the row contributes -.8 to `par`. One residual for both means gives -.4. The reference is `observed_mean` in [ratio_hidden.py](evidence/ratio_hidden.py). Without missing outcomes and with one residual it equals the earlier form to 5e-15 on 800 parts, with an active bound in 80 ([observed_mean.txt](evidence/observed_mean.txt)). The chance of the natural course must be the one before the bound: with `g_a` over its bounded value as the weight, a row with a chance of .02 under a bound of .05 would get credit for .16 of its squared residual and not for all of it.

**Tilted bounds.** `missingness_tilt` tilts the chance of an event of the rows without an outcome, so it always concerns missing outcomes. The tilted mean of a row is `m = pi Q + (1 - pi) h` with `h = expit(logit Q + gamma)`. Its slope in Q is `kappa = pi + (1 - pi) h (1 - h) / (Q (1 - Q))`. The group of level a is the one above, with three changes.

- The mass and both loads are multiplied by `kappa_a`, at the gamma of that level. The slopes b1 and b0 are those of the tilted means.
- `e1` and `e0` are the residuals `Y - Q` of the two solves of the tilt. V counts these outcome residuals alone. The curve of a tilted mean has a second term, in the response less its chance. It holds no outcome and gets no credit.
- `kappa_a`, `G_a` and `pi_a` come from the solve of the arm means for both means and for every unit. For the credit this is an approximation: each solve has its own slope. At a law with five levels it covers .946, and .944 with each solve's own ([closing read](independent-plan-read-rev10.md)). The solve of the natural course holds only the arm that a unit took and .5 elsewhere. A kappa that depends on the arm taken, in its last digits already, puts the units without followers in a stretch of their own and makes the interval 3 to 18 times as long on average (a trial of 100 fits a law).

`finish` in `_tilt_targeting.py` gets means and curves today. It must get both solves and the chances as well. A tilted or fold-local report computes T again from its own estimates and residuals and never copies the part of the untilted fit. A tilt that moves the observed risk moves the slopes of `paf` too. Section 2a.1 has the package fits. The tilted `par` of a fit in sample can read `targeted` today, the library's word for a supported bound, and keeps it where the bound is shown. The tilted `paf`, and `par` in any other construction, read `targeted_descriptive` and keep that.

**Where a tilted bound is withheld.** The slope kappa measures a small change of Q. The unseen risk of a cut whose few followers all show one value can be far from that value. Then the exact change of the tilted mean counts, and it can be several times the change by the slope. The slope is too small when gamma is above 0 and all followers had the event, and when gamma is below 0 and none had. For such a cut with k followers let `q = 1 - .025^(1/k)`, as in X334's reach. The exact change of a unit is `m(q) - m(0)` without an event, `m(1) - m(1 - q)` with events only, and 1 without followers. Here `m(u)` is the tilted mean above, at the unit's own `pi`. The reach of the cut is the sum of these changes, each times `w |b1 1{a = reference} + b0 g_a|`, over n.

- Every constant or empty cut is evaluated, whatever the sign of gamma. The two directions above explain why the rule matters. They are not a separate test.
- Form T twice, over the same cuts, order and credit. A is the added variance with the slope. B is the one with the larger of the maximum slope-based reach and the maximum exact reach, separately at each level, with the same credit.
- **With V0 the variance that the estimate has before anything is added, the bound is withheld when `sqrt((V0 + B) / (V0 + A))` is over 1.1.** At exactly 1.1 it is shown. The interval at that gamma is not reported, the point is, and the reason names few responders with one outcome value. The other gammas are judged for themselves.
- The rule reads the solves, the outcomes and gamma, and nothing that needs a study. It holds for `par` and `paf`, whatever their label. It never touches the reported, untilted estimate, whose mean is linear in Q.

The limit was fixed and committed before the draws that test it (section 2a.1). The interval that uses the exact change in place of withholding is a row of its own, [X399](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X399/scope.md). The reference is `tilt_check` in [ratio_hidden.py](evidence/ratio_hidden.py).

The scale stays the identity, as documented for `paf`. On the log scale the coverage was the same to within .01 at six laws (`paf.txt` at plan rev 8, plans `92c416e3`), so there is no reason to change the scale of a supported interval.

**Why static arms keep the log Wald interval.** This is a choice of scope. Over 301 exact risk-ratio laws of two arms with both risks at most .5 and 5 or more expected outcomes of the rarer kind ([static_arms.py](evidence/static_arms.py)), it covers .9276 or more, with one law under .93. The new rule would be 1.18 to 1.19 times as long in the median law with 5 to 10 such outcomes, and would reject a ratio of 1 in .64 to .65 of samples against .70 to .71. **It is not right everywhere.** Where a risk is .9 or more, a risk ratio covers down to .899 in the grid (11 of 433 laws under .93, all with fewer than 30 rows without the outcome), and .889 at 50 treated and 4,000 untreated rows with risks of .90 and .98. The misses are on one side: this is binomial skewness near 1, and the skew-widened t covers .950 or more there. No pair of similar policies is involved, so it goes to a row of its own (section 9, question 2). In the random search, where strata can hold a handful of treated rows, 116 of 2,200 static laws are under .93 today (lowest .688) and 5 would be with the new rule (lowest .827). In those laws a few treated rows of one stratum carry most of the variance. The interval of the difference has the same fault, and no pair of similar policies is involved. Five of these laws were fitted through the package ([static_sparse.py](evidence/static_sparse.py)): the ratio covers .72 to .91 and every fit reads `experimental`. That is a finding for its own row (section 9, question 2).

**Why no limit on r.** X334 changes the rule of a difference at r of .3, because MOVER is better below it. A ratio has no such rival. Of the 652 policy pairs with r at most .3, today's ratio covers under .93 at 96, down to .505, and the new rule at none (lowest .938).

## 2a. Early challenge

### 1. Can it work at all?

Yes. All intervals were compared on the same draws ([search.py](evidence/search.py), 11,000 random laws, 3,000 draws each, output in [search.txt](evidence/search.txt)). The counts are in [search_read.txt](evidence/search_read.txt). 8,489 laws compare two policies that share rows: they differ one way, both ways, by an odds tilt, or from the natural course. Laws have 1,000 to 20,000 rows, three strata, one treatment chance (half of the laws) or a chance of .05 to .9 per stratum, and risks of .007 to .95. Left out are the samples where a mean is 0 or 1 or a whole arm shows one outcome value, which the package withholds, and the laws that lose over half their samples to this.

| interval of the ratio | laws under .93, risk ratio | lowest | laws under .93, odds ratio |
| --- | ---: | ---: | ---: |
| log Wald (today) | 1,445 | .196 | 1,356 |
| log Wald with the added variance | 346 | .720 | 321 |
| skew-widened t, nothing added | 665 | .197 | not kept |
| skew-widened t, added variance without the shared group | 24 | .802 | not kept |
| **skew-widened t with the added variance (chosen)** | **12** | **.802** | **13** |
| Fieller with the same two parts | 3 | .863 | none exists |

Both parts are needed. All 12 laws left rest on few rows: one side of a deciding stratum expects at most 14 rows, in most of them under 3. At the 7,286 laws with more than 200 rows in the smaller arm, today's interval is under .93 at 877 and the chosen one at 2. The median length is 1.04 times today's, and 2.23 at the 95% point. The mean chance to reject a ratio of 1 goes from .844 to .797. Fieller's interval gains little, needs a search for its limits and has no form for the odds ratio.

**Several nodes** ([ratio_nodes_search.txt](evidence/ratio_nodes_search.txt)). Random laws with known chances and no covariate, 1,000 draws each, 1,000 to 8,000 rows. "Summed as variances" is the rule without the two answers of section 2 and without the flag. "T on every fit" is the rule without the flag. Cells give laws under .93 and the lowest coverage. The search drops samples with an empty path that a policy needs, or a mean of 0 or 1, and laws that lose over 20% of their samples this way.

| policies | laws | today | nothing added | summed as variances | T on every fit | **with the flag (chosen)** | fits flagged |
| --- | ---: | --- | --- | --- | --- | --- | ---: |
| 2 nodes, any two stochastic policies | 2,952 | 1,209, .113 | 629, .136 | 6, .684 | 0, .931 | 0, .931 | 20% |
| 2 nodes, one path has equal chance under both | 1,500 | 270, .307 | 115, .307 | 4, .861 | 0, .931 | 0, .931 | 13% |
| 3 nodes, any two stochastic policies, two seeds | 1,498 | 538, .226 | 243, .334 | 0, .930 | 0, .934 | 0, .931 | 25% |
| 3 nodes, one policy treats more at every node | 400 | 148, .163 | 58, .334 | 0, .934 | 0, .934 | 0, .934 | 25% |
| 2 nodes, "always" against a policy that treats less at one node | 1,392 | 514, .039 | 298, .043 | 49, .876 | 49, .876 | 49, .876 | 7% |
| the same, both means expect 10 outcomes of each kind | 827 | 286, .043 | 149, .043 | 1, .928 | 1, .928 | 1, .928 | - |
| 3 nodes, the same policies | 203 | 101, .035 | 70, .035 | 5, .893 | 5, .893 | 5, .893 | 18% |
| the same, both means expect 10 outcomes of each kind | 94 | 39, .044 | 24, .044 | 0, .939 | 0, .939 | 0, .939 | - |
| 2 nodes, two static plans | 505 | 2, .919 | 1, .926 | 1, .926 | 1, .926 | 1, .926 | 0% |

**What the flag costs a ratio.** It never costs coverage against today's interval, which the rule holds on every sample. Against T on every fit it does. The worst laws of each set of the search agree to .004, but that compares sets and not one law. Law by law the loss is .007 at `empty_shared` (.9785 and .9715) and .0095 in an exact law of the second round. On the grid of section 2 it is over .004 at 268 of 1,392 laws and at most .058, at a law with one shared follower. The limit stays, because a ratio and a difference must follow one rule. Among the unflagged fits alone, 21 of 5,994 laws with two stochastic policies and at least 10% of such fits are under .93, with .873 the lowest. Those are laws where most fits are flagged. Where at least half of the fits are unflagged none of these laws is under .92, and at most 6.9% of all fits miss without a flag. X334 found the same for differences (its section 2a.3) and Eric accepted it there. This search was not made to choose a limit, and 1.3 was not tuned on it.

**The sum of standard errors** changes no law's verdict in this search: the factor on V alone gives the same counts. So this plan claims no measured gain for it (section 2).

The further laws of the fifth and seventh rows expect fewer than 10 outcomes of one kind for a mean. The curve of such a mean is itself uncertain, which section 2a.3 names as a limit. The [fourth review](plan-review-4.md) kept the samples with an empty path. Two nodes gave the same result, but at three nodes coverage within such samples fell to .74 in one law and to .19 in another. The docs name an empty path as part of the limit.

**Separable effects** ([separable_ratio.py](evidence/separable_ratio.py), [separable_ratio.txt](evidence/separable_ratio.txt)), the 80 laws of X334's search, 300 draws each, risk ratios of the three pairs of plans for both causes, 456 pairs in all. Under .93 are 174 today (lowest .238), 65 with nothing added (.246) and none with the rule (.933). A second set of 60 laws gives 120, 44 and 1 of 334, the last at .928, inside the noise of 300 draws. Package fits of one law cover .842 today, .873 with nothing added and .982 with the rule (`separable_ratio` below). At slopes (1, -1) the reference gave X334's number on every fit.

**Package fits** ([pilot.py](evidence/pilot.py), [pilot.txt](evidence/pilot.txt), [pilot_records.txt](evidence/pilot_records.txt); [mediation.py](evidence/mediation.py), [mediation.txt](evidence/mediation.txt); [nodes.py](evidence/nodes.py), [nodes.txt](evidence/nodes.txt); [ratio_nodes_package.py](evidence/ratio_nodes_package.py), [ratio_nodes_package.txt](evidence/ratio_nodes_package.txt); [paf.py](evidence/paf.py), [paf.txt](evidence/paf.txt); [paf_median.py](evidence/paf_median.py), [paf_median.txt](evidence/paf_median.txt), for `par` [median2.txt](evidence-review/repeat/median2.txt); [separable_package.py](evidence/separable_package.py), [separable_package.txt](evidence/separable_package.txt)). The longitudinal, separable and attributable cells read T from the records that X334's build puts on each fit, with its own regressions, mechanism and follow-up, and longitudinal cells apply the flag. The point cells of `pilot.txt` formed T from cell means. Ten of them were run again with the records: the SE factor agrees to .0003 on every fit at seven and moves by .004 (`two_ways`), .015 (`two_parts`) and .17 (`empty_side`) on average at the others, whose rows below come from the records ([pilot_records.txt](evidence/pilot_records.txt)). "Today" is `ratio().ci`, leverage correction included.

| cell | fits | today | skew-widened t, nothing added | chosen rule | misses below, above | length over today on the log scale, median and mean | label today |
| --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| `mediation_rare` | 1,500 | .753 | .775 | .990 | .000, .010 | 2.72, - | `supported` |
| `skewed` | 4,000 | .912 | .969 | .982 | .010, .009 | 1.22, 1.39 | `experimental` |
| `skewed_or` | 4,000 | .909 | .966 | .979 | .010, .011 | 1.22, 1.39 | `experimental` |
| `hidden_side` | 4,000 | .851 | .858 | .993 | .000, .007 | 1.44, 1.83 | `experimental` |
| `empty_side` | 2,000 | .720 | .731 | .995 | .000, .005 | 1.35, 11.4 | `experimental` |
| `two_parts` | 4,000 | .864 | .871 | .998 | .000, .003 | 2.64, 2.76 | `experimental` |
| `shared_rare` | 4,000 | .854 | .885 | .981 | .019, .000 | 1.52, 1.93 | `experimental` |
| `natural` (r of .27) | 4,000 | .887 | .931 | .994 | .006, .000 | 1.56, 2.28 | `experimental` |
| `tilt` | 4,000 | .927 | .977 | .986 | .009, .006 | 1.17, 1.20 | `experimental` |
| `regimens` | 4,000 | .952 | .961 | .978 | .007, .016 | -, 1.22 | `experimental` |
| `two_ways` | 4,000 | .950 | .951 | .956 | .020, .024 | 1.02, 1.03 | `experimental` |
| `large` | 4,000 | .950 | .950 | .950 | .028, .022 | 1.00, 1.00 | `experimental` |
| `part_first` | 12,000 | .847 | .854 | .961 | .000, .039 | -, 2.03 | `experimental` |
| `early_event` | 4,000 | .873 | .932 | .970 | .000, .031 | -, 2.25 | `experimental` |
| `two_stochastic` | 4,000 | .658 | .735 | .999 | .000, .001 | -, 4.59 | `experimental` |
| `shared_event` | 4,000 | .860 | .904 | .985 | .016, .000 | -, 3.30 | `experimental` |
| `empty_shared` | 4,000 | .912 | .933 | .972 | .001, .028 | -, 1.23 | `experimental` |
| `separable_ratio` | 600 | .842 | .873 | .982 | .018, .000 | -, 2.40 | `experimental` |
| `paf_rare` | 4,000 | .928 | .968 | .968 | .008, .025 | -, 1.15 | `supported` |
| `paf_hidden` | 4,000 | .861 | .865 | 1.000 | .001, .000 | -, 2.37 | `supported` |
| `paf_median` | 1,000 | .878 | .878 | 1.000 | .000, .000 | - | `supported` in 613 |
| `paf_missing`, `paf` | 2,000 | .879 | .960 | .995 | .004, .001 | 1.39, 1.80 | `experimental` |
| `paf_missing`, `par` | 2,000 | .881 | .962 | .996 | .002, .002 | 1.38, 1.70 | `experimental` |
| `paf_missing`, `par` at gamma 2 | 2,000 | .856 | .929 | .994 | .007, .000 | 1.45, 2.25 | `targeted_descriptive` |
| `incremental_rare`, direct effect | 1,000 | .903 | .915 | 1.000 | .000, .000 | -, 2.40 | `supported` |

The row of `par` at gamma 2 is an all-fit result from before the withholding of section 2. At `natural` the library withholds 97 fits and at `empty_side` 8, which the table leaves out of the misses. Section 5 gives the laws. The first row makes the fault S1: a `supported` interval covers .753. At the five other mediation laws of that script, all `supported`, today's interval covers .896 to .943 and the chosen rule .944 to .981. The three incremental effects cover .903 to .970 today at the six mediation laws and .939 to 1.000 with the rule ([mediation_incremental.txt](evidence/mediation_incremental.txt)). The four other attributable laws with a rare treatment are `supported` too: `paf` covers .928 to .936 and `par` .927 to .939 today, with the misses on one side, and both .967 to .981 with the rule. At two ordinary laws both cover .949 to .952 today and .952 to .954 with the rule, at 1.00 to 1.02 times the length. At `paf_median` the 613 `supported` fits cover .801 today.

**Missing outcomes and tilts** ([paf_tilt.py](evidence/paf_tilt.py), [paf_tilt.txt](evidence/paf_tilt.txt)). Package fits in sample at four laws, 2,000 each, none lost. The cells give the lowest and highest coverage over `paf`, `par` and gamma of -1, 0, 1 and 2, where 0 is the reported estimate. These are the earlier all-fit results using the slope addition without withholding. Coverage conditional on showing the bound is reported below.

| rows, chance of treatment, risks, observed (untreated, treated) | today | nothing added | the rule | mean length over today |
| --- | --- | --- | --- | --- |
| 3,000, .04, .05 and .05, .9 and .7 (`paf_missing`) | .856 to .885 | .929 to .965 | .993 to .996 | 1.63 to 2.38 |
| 4,000, .04, .03 and .08, .95 and .5 | .883 to .906 | .934 to .975 | .984 to .991 | 1.47 to 2.03 |
| 4,000, .03, .05 and .15, .9 and .7 | .926 to .941 | .970 to .979 | .971 to .983 | 1.13 to 1.18 |
| 3,000, .3, .1 and .2, .9 and .7 | .948 to .957 | .952 to .958 | .952 to .958 | 1.00 to 1.02 |

**Labels.** In the checked fits, the product-model stress cell had experimental untilted estimates and descriptive tilted `par`: 80 of 80 for each estimate and 240 of 240 bounds in the closing read. The fourth law had supported untilted estimates and targeted tilted `par`. Tilted `paf` remained descriptive. At the third law 456 of 2,000 tilted `par` bounds read `targeted`. The missing-outcome fault is on a supported route all the same: without products in the models all 2,000 fits of the first law read `supported` (.893 and .896 today, .997 with the rule; [missing.txt](evidence-review/repeat/missing.txt)). Cross-fitted in 10 folds, 1,500 fits a law, the reported `paf` and `par` cover .877 to .898 today at the first two laws and .991 to .997 with the rule. At the other two they cover .929 to .957 and .959 to .977 ([paf_missing_cv.txt](evidence/paf_missing_cv.txt)). At the first law 661 of the 1,500 read `supported`, at the last all do. All these laws have one yes/no covariate. The record of rev 9 as a whole misses .033 above at the first law for `paf` and `par`, and the rule .001 and .002. The tilted bounds of cross-fitted fits read `targeted_descriptive` and were not measured.

**Few responders with one outcome value** ([tilt_withhold.py](evidence/tilt_withhold.py), [tilt_withhold.txt](evidence/tilt_withhold.txt)). The closing read found a law where the rule without the condition covers .894 of `targeted` bounds. Its fault and its mirror image are confirmed here, on new draws, 2,000 fits a law, with the condition fixed before. The treated have a chance of .4, and one stratum has few treated responders. The sparse stratum has a quarter of the rows, except at the second law, where it has .30. The laws vary the expected number of responders and their risk to examine how often unanimous cuts arise. The table reads the tilted `par`.

| expected treated responders of the stratum, risk there, gamma | today | the rule, nothing withheld | withheld | the bounds that are shown | the withheld ones, had they been shown |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2, .22, 2 | .353 | .906 | .212 | .977 | .645 |
| 1.4, .27, 2 | .400 | .896 | .332 | .989 | .711 |
| 2, .22, 1 | .268 | .913 | .099 | .993 | .178 |
| 2, .78, -1 (mirror) | .271 | .917 | .098 | .996 | .190 |
| 2, .78, -2 (mirror) | .358 | .904 | .216 | .978 | .631 |
| 4, .47, 1 and 2, and mirror at -1 | .697 to .792 | .958 to .969 | .098 to .110 | .981 to .991 | .741 to .765 |
| 8, .69, the same | .931 to .957 | .970 to .982 | .055 to .078 | .974 to .987 | .880 to .929 |
| 16, .83, the same | .950 to .954 | .956 to .959 | .001 to .010 | .955 to .959 | all covered |
| 30, .90, the same | .959 to .962 | .959 to .964 | 0 | .959 to .964 | - |

The last four rows examine laws with 4 to 30 expected responders. The bounds that are shown cover .955 or more at every law of the table. At the four laws of the table before, on the same new draws, the condition withholds no `par` bound but 5 of 2,000 at the second law with gamma -1, and the shown ones cover .950 to .990. It can withhold a bound that would have covered: at 2 expected responders and risk .22, at gamma -1, .628 were withheld. All shown bounds covered, and all withheld bounds would also have covered. The tilted `paf`, which is descriptive, covers .941 to .997 where it is shown.

Two limits stay. In samples with a few responders of whom not all agree, that mixed-outcome cut is not hidden, and the bound can still miss. Other eligible cuts may still be hidden. The shown bounds of the first law cover .977 with such samples included. With 40 levels and trees, rev 10 tilted `par` coverage was .828 at gamma 2, .866 at gamma 3 and .958 at gamma -3. Such fits read `targeted_descriptive` and keep that.

### 2. Which routes reach the code?

| route | state |
| --- | --- |
| `result.ratio()` of a point fit: rules, stochastic policies, tilts, modified policies | covered, T3 |
| `paf` and `par` of every point estimator that reports them, in sample, cross-fitted and with missing outcomes | covered, T3 and T12. They share `_paf` and `_par` or copy their flag |
| tilted `par` and `paf` (`sensitivity/_tilt_targeting.py:867`) | covered: the groups are formed again from the two solves of the tilt, T12 and the cells `paf_missing` and `paf_missing_plain`. A tilted bound is withheld only when the section 2 standard-error ratio exceeds 1.1, T15 and the cell `tilt_few` |
| a contrast of derived estimates (`paf` and `par`, or a policy difference and a mean) | not covered. It keeps its interval and `experimental`, and gets a reason (section 3, item 6), T11 |
| longitudinal `ratio()`, `rr` and `or`, risk and survival view | covered, T3. The survival view maps each mean to 1 minus itself, which flips the sign of both slopes and not the groups |
| mediation: static indirect effect on both scales, the three incremental effects, and `ratio()` of two blocks of one arm | covered, T3. X334 plans no record for these means, so this row adds one (section 3, item 5) |
| `contrast(..., scale="ratio")` and `contrast(..., transform=)` of two means; `transform_estimate` of a difference | covered, T3 and T8. The slopes are the function's gradient times the scale's slope. An untransformed contrast keeps what the rule needs, so a later transform finds it (section 3, item 3) |
| two static arms, `rr` and `or` targets, tilt sensitivity's arm ratios, continuous-time survival's two arms | untouched: no shared row. T2 pins them bit for bit |
| case-control ratios of two arms | untouched for the same reason, T2 |
| in sample, stacked, cross-fitted, fold-evaluated | covered: the rule reads the reported curve, T3 |
| repeated splits | **one treatment decision:** covered. Each split transforms its own two means, forms its ratio and its complete variance (curve plus T) on the inference scale, and only then `median_estimates` combines them. The median is taken over complete variances, so no split's T is combined apart or transformed after the median. `median_covariance` reads the same complete variances, T13. It keeps `skew_interval` when every split has it, and reads the median's curve. **Several decisions:** as in X334, the median adds nothing and takes the flag's label ([X384](../X384/scope.md)). T5 |
| observation weights, missing outcomes | covered: the record holds the observed rows of positive weight, T3. `paf` and `par` need the two residuals of section 2, T12 |
| separable effects, `ratio()` of two plans or of a plan and a static level | covered: groups per factor and level (section 2), T3 and the cell `separable_ratio` |
| several treatment decisions | X334's flag, T14 |
| the other callers of `smooth_contrast` (`longitudinal/blip.py`, `longitudinal/structural.py`, `estimators/atmle_result.py`, `survival/result.py`) | the rule applies when exactly two inputs are means with records of one fit, and nowhere else. Coefficients of a blip or a structural model have no record and keep their interval. The implementation lists what each caller passes, and T3 holds one case of each |
| `ratio()` of two blocks of two different incremental interventions | covered: both blocks carry the record of section 3, item 5, T3 |
| two-phase fits | covered where X334 passes the record on, else no record |
| clusters, replicate weights, any `reference_df`, `curve_t_reference` | untouched, T4 |
| arm leverage correction | covered: on one split it multiplies the curve's part only and caps the df, as today, T4 |
| a stopping rule's margin, `variance="policy_weighted"` | covered: both are read on the log scale, as today, T4 |
| boundary-node supplement | covered. As in X334, the estimate takes the larger of the two and not their sum, T5 |
| `interval_reference`, E-value, omitted-variable bounds of a ratio | covered: they read the estimate's rule, T6 |
| bootstrap summary of a ratio | untouched. It takes the note that X334 words for a contrast with an added part |
| saved results | the choice is stored on a derived estimate that is built when asked for. A saved ratio keeps the interval that it was saved with |
| a mean on its bound, or an arm with one outcome value | untouched: the interval is withheld first |
| a mean without a record | overlap is unknown. The ratio keeps today's interval. It reads `experimental` with that reason unless both means are static arms, or static regimens that part at the first node. The implementation lists such routes, and none may be `supported` |
| unconverged fits | the same rule reads the same curve; status and warnings do not change |

### 3. Which input would break the rule?

- **Few shared followers.** With under about 12 of them at a level the rule can cover under .93 (section 2). The docs name this with the limit on few deciding rows.
- **Few deciding rows.** These are the 12 laws left. Seven differ on two strata in two directions. A side that expects one row or none is often empty in one stratum while its group is not, and neither its weight nor its prediction shows that. The other five have one deciding stratum with 1 to 14 expected rows on its smaller side, whose number is itself uncertain. X334 states both limits for a difference, and the docs name them for ratios: a contrast that rests on fewer than about 25 rows should not be trusted.
- **Deciding rows with unlike treatment chances.** Few rows of high weight show one value, and many rows of low weight show both. The order by weight finds them: `two_parts`, and half of the search. Where the weights tie, the order by prediction does: it takes 7 laws off the list of the search. Read as a whole group, or ordered by the gap, they stay hidden (X334, section 2a.3).
- **One side of the deciding rows has no event, or no row**: `hidden_side`, `empty_side`, `mediation_rare`. In `hidden_side`, the 542 samples with a constant side cover .998, against .000 today.
- **Two means of very different size**: `shared_rare`, whose risks differ about eightfold.
- **Two stochastic policies that differ at both nodes**: `two_stochastic`. One row sits in a group at each node with weights of opposite sign. Without the factor on V the rule covers STP there, and with it STA. The cell tests the factor and not the sum of standard errors, which T9 alone tests.
- **A shared level that nobody took at the last node, beside shared rows with events**: `empty_shared`. Read over the follow-up only, the group misses its mass. The fits are not withheld: in 43 of 240 trial fits of a first law nobody had taken the level, and all of them gave an interval. At the study's law the rule misses .001 below, and .030 with the reading over the follow-up only.
- **The unflagged fits of a law where most fits are flagged**: under .93 at 21 laws of the search. X334's limits of the flag hold for ratios too, and the docs say so once for both.
- **A mean whose weight rests on few outcomes or few rows, whatever its total.** In the search over two nodes these are the laws where a mean expects fewer than 10 outcomes of one kind: the chosen rule is under .93 at 48 of 565, down to .876, and today's interval at 228. With two stochastic policies the total can mislead. In one law of the fourth review each mean expects 68 outcomes, but most of the weight lies on a path that expects 1.3. The chosen rule covers .910 there, and today's interval .647. The mean's own interval covers .71, so the fault is not one of the ratio. We know no rule on this curve that repairs it. The docs name the limit in these words.
- **Policies that part at the first of two nodes, with means over 3 times apart**: `part_first` and `early_event`. Each early group must take the slope of its own policy. These two test the early groups only: without the shared group they cover the same. An error of the slopes shows below, where the hidden side sits.
- **Shared rows with hardly an event over the whole follow-up**: `shared_event`. It covers .985, and .904 without the shared group.
- **A rare treatment and the attributable fraction**: `paf_rare` for the skewness, and `paf_hidden` for a treated side without events, both `supported`. `paf_rare` adds a part in almost no fit, so it cannot test the record of the natural course. `paf_hidden` adds one in 4 of 10 fits. Of the pilot's nine laws one had rows with a chance under the bound, .1% of them, and the wrong weight changed no verdict there. So T12 is what tests that weight.
- **A repeated fit of `paf` or `par`**: `paf_median`. Most of its fits read `supported`, and today's median covers .878 over 1,000 fits. With complete variances it covers 1.000. So does the first split reported alone. The cell shows that the part reaches repeated fits, and T5 that the median is taken.
- **Missing outcomes and the attributable fraction**: `paf_missing`, with the tilted `par`. The record of rev 9 as a whole leaves the hidden side almost unrepaired there. One residual alone does not: in 500 fits it covers as the rule does, so T12 is what tests the residuals. `paf_missing_plain` is the same at the fourth law, where the checked fits had supported untilted estimates and targeted tilted `par`. Tilted `paf` remained descriptive.
- **A strong tilt with few responders of one outcome value**: `tilt_few`. The slope of the tilted mean can understate the change there. A tilted bound is withheld only when the section 2 standard-error ratio exceeds 1.1.
- **Two separable plans**: `separable_ratio`.
- **Two static arms with a risk near 1**: not repaired (section 2).
- **A low correlation**: `natural`, r of .27. A rule that starts at r of .3 leaves it unrepaired in most samples.
- **Policies that swap on many rows**: `two_ways`. The rule must cost almost nothing: 1.02 times today's length.
- **A curve that is 0 while the policies differ**: in up to 24% of samples at a law of the search. These samples are in every table above.
- **Many treatment chances under the bound of the mechanism.** The mean of such rows rests on fewer of them than the bounded weights say, and the interval cannot be trusted. X334's check finds coverage down to .70 at the default bound with over 25% of the rows there, where today's interval covers less. The docs carry X334's sentence for ratios too.
- **A continuous mediator or dose.** A group is a sign of the gap over the observed rows, and an empty side cannot be seen. The docs say so.
- **A continuous outcome.** The skew-widened t applies. Nothing is added, because no binomial bound exists.

### 4. What ends the row?

A red cell is diagnosed first, on its committed draws. No chance of a red gate under a correct rule is promised beyond section 5's sizes. After a confirmed shortfall:

| what is red | what follows |
| --- | --- |
| coverage or a tail of a `supported` read: `mediation_rare` (ratio or difference), `incremental_rare` (direct, indirect or total), `paf_rare`, `paf_hidden`, `paf_median` or `paf_missing_plain` (`paf`, `par`, or the tilted `par`) | no merge, and a new plan |
| coverage or a tail of `paf_missing`, or of the bounds that `tilt_few` shows | no merge until the route is repaired. The tilted reads alone: withhold them, or label them descriptive, and say why |
| coverage or a tail of `skewed`, `skewed_or`, `hidden_side`, `empty_side`, `two_parts` or `tilt` | no merge, and a new plan |
| coverage or a tail of `shared_rare`, `natural`, `regimens`, `part_first`, `early_event`, `shared_event`, `empty_shared`, `two_stochastic` or `separable_ratio` | no merge until the route is repaired, or taken out of scope with its label and docs |
| length or upper coverage of `large` or `two_ways`, or the length band of `hidden_side` | the added variance reads the wrong rows or has the wrong size: repair it before any merge |
| a control passes its floor, or a paired control does not exceed its margin | the cell does not test what it names. Its claim is taken out of the docs and the evidence page, and the merge needs either a test of T1 to T15 that kills the same mutation, named in the report, or a new cell reviewed before it runs |
| a red verdict of a registered cell at a `supported` row (section 5) | no merge, and the row goes back to Eric |

No seed, law, gate or limit is changed and run again.

If X334 closes without its record of weights, this row builds the record itself, after a new plan review.

## 3. Code

1. **The added variance with slopes.** `hidden_variance` takes the signed gradient `slopes=(1.0, -1.0)`, and `_groups` multiplies by it: `|b1 p1 + b0 p0|` at the last node, the slope of the policy with the larger chance before it, and the third group with its two readings. `_factor_groups` multiplies the numerators. The credit reads the signed amounts, the third group's too, and that group counts with the last node. At (1, -1) every number of X334 stays bit for bit. The reference is [ratio_hidden.py](evidence/ratio_hidden.py) (`groups`, `hidden`, `separable`). The caller passes its gradient as it is: `ratio_contrast`'s variable `slopes` already has a negative second entry, and taking its size would make the mass of a shared row 12 in place of 4 at means of .2 and .1 and a chance of .8.
2. **Sharing rows** is read by X334's function from the two records. Without records the answer is unknown.
3. **`ratio_contrast` (`results.py:1923`)** and **`smooth_contrast`**, for two level inputs of one unclustered result: when the policies share rows, set `skew_interval=True` and pass the added part, computed with the signed slopes that `ratio_contrast` already forms (item 1). X334's flag is read from this T and the variance on the log scale. `smooth_contrast` does so for `scale="ratio"` and `transform=`. An untransformed two-mean contrast of an unclustered fit keeps its own interval and holds one private field: the shared mark and T at the slopes of its gradient, before the flag. `transform_estimate` multiplies that part by the square of its slope, decides the flag and sets `skew_interval`. A repeated fit does this within each split and combines afterwards, as `median_derived(transform=)` already does. An estimate that is itself a median holds no private field. Transforming it later changes its one variance by the delta rule, adds nothing, and the docstring says that the result differs from the median of transformed splits (.050 against .040 in a three-split example).
   `_paf` and `_par` set `skew_interval` and their added part with the slopes and the natural-course record of section 2, and `_takes_skew` accepts the `"fraction"` scale. The record of `ey_obs` holds its own residuals, the treatment chance before the bound and its own chance to be observed. `finish` in `_tilt_targeting.py` gets both solves of the tilt and forms the tilted groups from them. The same function forms both added variances A and B of section 2 and withholds the bound when `sqrt((V0 + B) / (V0 + A))` is over 1.1, with a status of its own in `interval_status` and its reason in `summary()`.
4. **`ParameterEstimate`** (`influence.py`).
   - `_takes_skew` (2895): an estimate that declares `skew_interval` may have the `"ratio"` scale or a transform. A continuous outcome alone still may not.
   - `_asymmetric_interval` (2981), `_grid_limits` (3037), `_policy_union`, `_policy_grid` and the sign at the end of `_inverted_test` read `inference_value` in place of `psi` and return limits on the inference scale. The two agree for every estimate that reaches them today.
   - `_interval_limits` (3193) maps the limits back through `exp`, or the transform's inverse with its sort. `_inverted_test` gets the null on the inference scale. Its size is read on the inference scale. Its sign is that of the reported estimate less the reported null, so a decreasing transform such as `-x` keeps it.
   - A curve that is 0 up to 1e-12 of the larger mean's variance, with an added part, reads n - 1 df and no acceleration.
   - `interval_scale` reads `"log_skew_t"` for such a ratio and the transform's name with `"_skew_t"` for a transform. One property, `reads_skew_t`, serves the readers that compare with `"skew_t"` now: `inference/_summaries.py:120,319,343`, `_summary/_estimates.py:389,515`, `influence.py:3651,4742` and the vocabulary. `_summaries.py:167` words every `skew_interval` as a dose response; it gets a cause for two policies that share rows.
   - The added part is a field of the estimate and is copied wherever `skew_interval` is: `survival/result.py:1335,2068`, `_strata.py:944`, `tmle.py:11494,12268`, `iptw.py:2069`, `two_phase.py:1432`, `_tilt_targeting.py:765,785`. `paf` reaches the point ones, and a survival ratio the first two. `_strata.py` sums the parts of its strata with the squares of their weights. The implementation checks each with T3.
   - The comparison with `"log"` in `_point_ratio` (`base.py:1595`) stays. It concerns two static arms.
5. **Mediation** (`estimators/mediation.py:1346`). Each static block takes a record of its weight on each observed row, read from the targeting step. This is X334's case without discrete levels: a group is a sign of the difference of the two weights over the observed rows, only the cuts over followers are read, by weight and by prediction, with `|l1 H1 - l0 H0|` as weight and mass, and an empty group cannot be seen. The weight is `h_y`, which the block loop of `_mediation_targeting.py` computes for either submodel beside `final["b[k]"]`. The record holds the outcome rows only. Few mediator events among the controls are not read; a law with 3 of them covers .966 ([review](plan-review.md), verified claims). The docs say so. The difference form of the indirect effect sets `skew_interval` with the same record at slopes (1, -1). The blocks of an incremental fit take the same record, with the outcome weight of the last pass of the targeting loop, and its three effects set `skew_interval` at slopes (1, -1). They have no ratio scale. The residuals of the treatment, the mediator and the confounder hold no outcome that a constant group could hide.
6. **Repeated splits.** With one decision each split's complete variance enters `_median_adjusted_variance`, on the inference scale. One helper gives a split's complete variance, and both readers of the median rule call it: `median_estimates` and `median_covariance`, which has a call of its own. In a worked case with three splits the variance of `paf` is .07, and a matrix that reads the curves alone shows .05 ([routes.txt](evidence-review/repeat/routes.txt)). T is not kept as a separate part of the median, and `variance_source` says that the splits' variances hold it. With several decisions nothing is added, and the median of the factors decides the label, as in X334.
   **Contrasts of derived estimates.** A contrast of `paf` and `par`, or of a policy difference with a mean, has inputs that are themselves functions of two means. It is accepted with one split and with several, reads `experimental`, and gets no added part. That stays. The estimate gets the reason that hidden outcomes were not checked for a contrast of derived estimates, and the docs name the limit.
7. **Words.** `summary()` says why the interval is asymmetric: few outcomes decide the ratio, because the two policies share most rows. When a part is added it says so, with X334's words, and a flagged ratio carries X334's reason.
8. **Docstrings** of `ratio_contrast`, `ratio()` in its three classes, `skew_interval`, `interval_scale`, `ci` and `interval_reference`.

## 4. Tests

New file `tests/unit/test_policy_ratio_interval.py`, in the tier that runs on every interpreter.

| test | witness | fails when |
| --- | --- | --- |
| T1 formula | a fixed fit with a constant side: limits equal `exp` of `skew_widened_ci` at the hand-summed variance, for `rr`, `or` and the survival view. The three callers (`ratio_contrast`, `smooth_contrast`, `transform_estimate`) and a numerical gradient give one T. Equal means under equal policies: T of 0. Mutation: take the size of the second slope | a slope, a sign, a map or a part is wrong |
| T2 static arms | `rr`, `or`, reciprocals, regimens `always` and `never`, survival arms: limits, p-value, `interval_scale` and label equal the values of today's code, recomputed in the test from the curve | the overlap test is dropped or reversed |
| T3 routes | one fit per covered route of section 2a.2: the scale is the one of its route, and the added part equals a hand sum. `ratio()` reads `log_skew_t`, a transform its name with `_skew_t`, and `par`, `paf` and the mediation differences `skew_t`. The regimens (1, 1) and (1, 0) are one of the routes, and a ratio of risks at two times has no added part | a builder skips the rule |
| T4 options | leverage, margin, policy union, clusters, reference df, each against a hand formula | a branch drops a term or takes the rule by mistake |
| T5 parts | a boundary node and a constant side at once take the larger part; one split with leverage: the multiplier leaves the part alone; three splits: the median rule over complete variances, against a hand formula, with splits whose parts differ. Mutations: the median of T apart from the median of the curve's variance; transform after the median; report the first split alone, on splits with unequal estimates and variances. With two decisions the median adds nothing and takes the label | a part is added twice or lost, or the order of transform and median is wrong |
| T6 readers | `interval_reference` at the estimate's own point equals `ci`; the E-value's limit reads `ci`; a refuter's test agrees with the interval | a reader rebuilds a Wald interval |
| T7 inversion | p below alpha exactly when 1, or another null, lies outside, on a grid of levels; limits widen with the level; swapping the means inverts the interval. The statistic is negative for a ratio below the null and positive above it, at the nulls 1 and .5, and for `-x` at an estimate of .8 and a null of .5 | the test and the interval read different scales |
| T8 one idea | `scale="ratio"`, `transform=Transform.log()` and `ratio()` give the same standard error, interval and p-value on two policies, on one split and on three, to a relative 1e-12. Bitwise equality is asked only of routes that share one arithmetic. So does `transform_estimate` of the plain contrasts `p1 / p0` and `p1 - p0` | one of the mechanisms is left out |
| T9 groups | built records: a constant side beside shared rows of both values; constant shared rows with unequal means; an empty side; two parts with unlike treatment chances, one constant; a curve of 0. One record has chances under the bound, with X334's example (a reach of .01424736 at slopes (1, -1)). Mutations: read one order of the weights alone, each in turn; order by the mass and not by the weight, leave out the cuts by prediction, group by the sign of `l1 p1 - l0 p0`, drop the shared group, drop its reading per level, drop its reading over the follow-up, add the two readings, drop one side, swap the slopes, flip the sign of a. An empty shared level: 200, 2,000 and 7,800 rows in three strata, the first treated by both policies at node 2 and followed by nobody, the second with 10 events of 500 (the reach of the empty level is .757). Two-node records that part at node 1 with means 3 times apart, one of them with shared events at time 1. Mutations: swap the early slopes, drop the shared rows with an early event, leave out the factor on V, add the nodes as variances (the only check of that sum). One record has two stochastic policies with weights that cancel, against a value worked out from the path weights. Two policies that agree on every row: (1, 1), nothing added, and `experimental` with X334's reason, beside two that differ and have a curve of 0. Mutation: drop that label | a group is wrong |
| T13 bands and `covariance()` | a fit with `ey0`, `ey_obs`, `par` and `paf`, the last two with an added part: the critical value equals that of the four curves alone, the limits of the two means do not move, each half-width is the critical value times `std_error`, and the diagonal equals each `std_error` squared. The same fit with three splits whose parts differ: the one-name matrix equals `std_error` squared too. Mutation: `median_covariance` reads the curves alone. The diagonal is also read on a static and an incremental mediation fit | the band standardizes by the sum, or the matrix loses the part |
| T12 `paf`, `par`, the indirect difference and the incremental effects | a hand formula for limits and part of each; `paf` and `ratio(ey0, ey_obs)` reject no effect on the same side; the mutation with the acceleration's sign kept. The natural course under an active bound (chance .02, bound .05): the weight of an observed residual is 1. Mutation: chance over bounded chance (.4). Missing outcomes, with unequal residuals: at the row of section 2 the contribution is -.8 to `par`, and -4.16 to `paf` at means of .2 and .25. Mutations: one residual for both means (-.4 and -2.88); the stored chance, which includes the chance to be observed, in the mass; square before adding. A tilt that moves the observed risk from .1 to .2: T is that of the tilted fit and a copied T fails. The slope kappa against a numerical derivative of the tilted mean (the treatment chance comes from the treatment fit and not from the stored product over the bounded chance to be observed, which gives .012 for .4 in a stratum without responders), a value of T by hand, and a T that does not change when the unused entries of the natural-course solve change. Mutations: leave out kappa; take kappa from the natural-course solve; give credit for the term in the response | the slope, the sign or the record is wrong |
| T15 a withheld tilt | built solves, each constructed to give the stated ratio: two responders with two events at gamma 2, with a ratio over 1.1, is withheld, and so is its mirror, none of two at gamma -2, with the same ratio. A ratio just under 1.1, exactly 1.1 and just over it: only the last is withheld. An empty cut, with nobody followed, has the exact change 1. Two responders with one event, and all events at gamma -1, with no other cut hidden, are shown. The exact change against the tilted mean at both ends. The limits are missing and the point is not, the reason is in the table and in `summary()`, and the untilted estimate does not move. Mutations: leave out the mirror; read the slope alone; judge all gammas together | a bound is shown that the slope makes too short, or another is lost |
| T10 containment | over 2,000 built estimates the limits hold today's, flagged or not | a part or the t can shrink a side |
| T11 no record | two means without one: today's interval, and `experimental` unless both are static arms or static regimens that part at the first node. A contrast of `paf` and `par`, on one split and on three: today's interval, `experimental` and the reason | the missing check goes unseen |
| T14 the flag | a two-node ratio with a factor just over and just under 1.3: T and the reason, or nothing. A point ratio, a held treatment and a separable ratio have T at any factor. The label of a ratio does not change | a ratio and a difference follow different rules |

`skewed_or` cannot tell the odds slopes from the risk slopes at its gate, so T1 is what tests them. `tests/unit/_inference_status_support.py:267` rebuilds intervals by scale and gets the new names. `TestTransforms` in `tests/unit/test_contrast_conveniences.py` reads static arms and stays. The PR lists any shared test that changes.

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
| `regimens` | `LTMLE`, always treat against treat at node 2 only outside S; S 10%, A2 .3 | 4,000 | parting at the last node; no control, because today's interval covers .952 |
| `part_first` | `LTMLE`, always treat at two nodes against no treatment at node 1 in S; S 10%, A1 .5 outside S and .05 in S, A2 .5; risks .01 outside S, .70 untreated and .15 treated in S | 6,000 | the slopes of early groups |
| `early_event` | the same with an event at time 1 or 2: outside S .007 and .003; in S .40 and .50 untreated, .07 and .08 treated | 6,000 | early groups with a survival outcome |
| `two_stochastic` | `LTMLE`, no covariate but noise; A .2 then .5; policies that treat with chances .4 and .4 against .9 and .2; risks .0009, .0007, .0012 and .2371 for the paths 00, 01, 10 and 11 | 8,000 | one row in two groups |
| `shared_event` | as `early_event` with S 10.6% and A1 .1; event risks at each time .0036 outside S, .0267 untreated in S, .60 and .68 treated in S | 4,000 | the shared rows over the whole follow-up |
| `incremental_rare`, primary | the direct effect of an incremental mediation fit, odds times 2, at the law of `mediation_rare`; the indirect and total effects are read too | 2,000 | the third `supported` route |
| `paf_rare`, primary | `paf` and `par`, A .02, risks .05 untreated and .15 treated, one yes/no covariate | 4,000 | the second `supported` route |
| `two_ways` | treat when X is under .4 against treat when X is over .98, A .5, risks .1 and .13 | 2,000 | must cost almost nothing |
| `empty_shared` | `LTMLE`, two nodes, three strata of 20%, 2% and 78%; both policies treat at node 1. At node 2 both leave the first untreated and treat the second, and they part in the third; A2 chances .5, .04 and .5, outcome model without products; risks .02, .02 and .03 untreated, .02, .80 and .08 treated. The second expects 1.4 followers | 3,500 | a shared level with few or no followers |
| `separable_ratio` | relapse by visit 3, relapse at level 1 and death at level 0 against level 0 for both, hazard `LTMLE`; S 10%, A .5 outside S and .05 in S; relapse hazards .004 outside S, .10 untreated and .04 treated in S; death .02 and .03 | 3,000 | groups per factor |
| `paf_hidden`, primary | `paf` and `par`, A .02, risk .05 for all | 2,000 | the natural-course record with a hidden side |
| `paf_median`, primary | the same with 5 folds and 3 splits | 2,000 | the median rule |
| `paf_missing`, primary | `paf` and `par` in sample with missing outcomes, and the tilted `par` at gamma -1, 1 and 2; A .04, one yes/no covariate W, risk .035 or .065 by W in both arms, chance to be observed .9 untreated and .7 treated, .2 less at W of 1; outcome and response models with products | 3,000 | the missing-outcome record, and the tilted groups; a stress cell, its labels are counted |
| `paf_missing_plain`, primary | the same with A .3 and risks of .1 untreated and .2 treated, times .7 or 1.3 by W | 3,000 | the same reads at a law whose checked fits had supported untilted estimates and targeted tilted `par` |
| `tilt_few` | the tilted `par` at gamma 2; A .4, W 1 in a quarter; risk .05 and chance to be observed .9, but .22 and .01 for the treated at W of 1; models with products | 2,000 | a bound that must be withheld in part |
| `large` | S 30%, A .5, risks .1 and .2 in S: 60 or more events a side | 4,000 | must equal Wald |

**Nuisances.** Correct parametric models, but for the outcome model of `empty_shared`: it has no products while the treatment odds ratios differ by stratum. That is on purpose. The treatment model is right, so the truths stay the targets. The rule reads the reported curve and no learner, so no learner is certified.

**Gates.** A lost or withheld fit counts as a miss except for section 2 withholding in `tilt_few`.

- Coverage, every cell: the 99% lower end is at least .92. At 4,000 fits that passes from .9310.
- Tails, every cell: each side's 99% lower end is at most .04. At 4,000 fits that passes up to .04825. For `tilt_few`, recompute the exact binomial cutoffs using the actual eligible denominator. At 3,152 shown bounds they are .93242 and .04918.
- Reads: `mediation_rare` has the ratio and the difference, `incremental_rare` its three effects, the `paf` cells `paf` and `par` each, and `paf_missing` and `paf_missing_plain` also `par` at each gamma. The tilted `paf` is reported and has no gate, because it reads `targeted_descriptive`.
- `tilt_few`: the coverage and tail gates read the bounds that are shown. A bound withheld by the condition of section 2 is not a miss there, because that is what the cell tests; one lost for another reason is. Report the eligible count and withheld share. A run that shows no bound fails the cell. In the other two cells a withheld bound is a miss.
- Every `paf` cell reports the count of each label. Each gated read has its own coverage and tail gates.
- `large` and `two_ways`: also a 99% upper end of at most .98, and a mean length of at most 1.03 and 1.05 times today's. All lengths are on the log scale, over today's own interval with its own reference quantile. The other cells have no ceiling, because the bound makes them wide by design. Their mean length is reported.
- `hidden_side`: the mean length over the same interval with nothing added lies in [1.34, 1.51]. The pilot's mean is 1.426 with an SD of 1.15 ([pilot.txt](evidence/pilot.txt)), so a reach that is a third too large or too small fails. One that is a fifth off lands on the limits ([second review](plan-review-2.md), finding 5).
- Longitudinal cells report the share of flagged fits and the coverage among the others. No gate reads that, because the flag selects on the outcome.
- **Floor controls**, on the same draws. Today's interval fails the floor at `mediation_rare` (ratio), `skewed`, `skewed_or`, `hidden_side`, `empty_side`, `two_parts`, `natural`, `part_first`, `early_event`, `shared_event`, `incremental_rare` (direct effect), `paf_hidden` (`paf` and `par`), `paf_median` (`paf` and `par`), `paf_missing` (`paf`, `par` and `par` at each gamma) and `separable_ratio`. At `tilt_few` the rule with nothing withheld fails it over all fits. `paf_missing_plain` has no control: today's interval is right there. The early slopes swapped fail it at `part_first`. The rule without the shared group fails it at `shared_rare` and `shared_event`. The rule without the factor on V fails it at `two_stochastic`. The indirect difference, the other incremental effects, `regimens`, `large` and `two_ways` have no control.
- **Paired controls**, by the 99% lower end of the difference of two miss rates. At `tilt`, the misses below exceed the new rule's by over .03 for today's interval and by over .01 for the rule with the sign of a reversed. At `paf_rare`, today's misses above exceed the new rule's by over .02, for `paf` and for `par`. At `empty_shared`, the misses below of the rule that reads the shared rows over the follow-up only exceed the new rule's by over .01. At `paf_missing`, the misses above of the full rev 9 record exceed the new rule's by over .01, for `paf` and for `par`, and those of the rule with nothing added by over .03 for `par` at gamma 2. The full rev 9 record is `hidden(natural=True)` of [paf_tilt.py](evidence/paf_tilt.py): it takes the stored chance, which includes the chance to be observed, as the chance of the policy, gives an observed row of the natural course the weight 1, and reads one residual, from the initial prediction. One residual alone, with the right chances, is no control here: its gap was 0 in 500 fits ([gate.txt](evidence-review/rev10/gate.txt)).

**Sizes** ([size.py](evidence/size.py), [size.txt](evidence/size.txt)), from the pilots, with the pilots' own error counted. The cell gates pass with chance .999 or more, but for `part_first` at .994, whose misses above are .039. The floor controls fail with chance .998 or more, and the paired and length gates pass with chance .99 or more. The joint forecast is .974, assuming about .788 of `tilt_few` fits yield shown bounds. It is no guarantee.

**Comparator.** None is known for this rule on a TMLE curve. The truths are exact sums. `lmtp_contrast(type = "rr")` gives today's interval, so it is no comparator for the new one.

**Budget.** About 10 core-hours, estimated from the pilots: 6 for the cells of rev 8, and the rest for `separable_ratio`, `paf_median` and the others. The three cells with missing outcomes cost under two core-hours.

**Red cells.** Section 2a.4.

**Registered studies.** The declared ratios of all 24 registered targets compare two static arms or regimens, so they do not move unless two regimens part after the first node, which the implementation checks. With several treatment decisions the flag leaves most fits as they are. Four groups need a check: the effects of the `mediation_incremental` studies; the band cells of studies with `par` or `paf`; the `paf` and `par` cells of `canonical_adaptive_iptw`, its pairing study, the four `canonical_ctmle_oat_per_arm` studies, `canonical_mar_attributable`, `mar_attributable_properties`, `canonical_tmle`, `canonical_cvtmle` and `missingness_tilt_inference`; the calibration rows of the indirect effect on both scales in the static mediation studies (`_mediation_static_law.py:226`), and any stored ratio of two policies that the implementation finds. Containment preserves coverage floors for intervals always reported on the same fits. For affected tilted studies, recompute withholding counts and coverage under their registered scoring rules, including previously covered fits that may now be withheld. That is `missingness_tilt_inference`, for the tilted `par` at each gamma, and any other registered cell that reads a tilted `par` or `paf`. Ceilings, length and power readings are computed again from the committed curves' summaries, or from refits where no acceleration is stored. Before code, the implementation lists every registered cell whose interval takes the new rule and has a ceiling, length, power or rejection gate. X334's `audit_groups.py` finds the groups whose verdict a wider interval can turn. After the code it refits what can turn, unless its design shows that no cut can be hidden: every cut by weight or by prediction expects 10 or more outcomes of the rarer kind. This is X334's amended audit. The added part only widens, about one estimate, so only some replicates can turn. A coverage gate needs every replicate that still misses under the rule without the added part, computed from the committed columns. A power or rejection gate needs those that still reject, and a length or SE gate needs all. If a column is missing, all replicates of the group are refitted. A red verdict at a `supported` row stops the merge. A study that moves gets its row in `recorded-before.md`. A verdict that turns red goes to section 2a.4.

## 6. Plots and assessment

No estimator, engine, target family, estimand, support-key value or result class is added, so `KINDS` and the plot result matrix gain no entry.

| operation | answer |
| --- | --- |
| forest and contrast plots | unchanged: they draw `ci`. No plot compares with `"log"` or `"skew_t"` (`plotting/_diagnostics.py:1394` reads `"range_logit"` alone) |
| E-value and its plot | supported, T6: it reads the limit nearest 1, which moves toward 1 |
| omitted-variable, tilt and marginal bounds | the tilt bounds of static arms do not change. Those of `par` and `paf` (`_tilt_targeting.py:867`) take the flag and the part, T3. The others read `interval_reference`, T6 |
| refuters | supported, T6. `_z_clause` (`validation/refute.py:5790`) reads `_skew_reference` |
| influence and support plots | unchanged: the curve does not change |
| simultaneous bands | a derived ratio joins no band. `par` and `paf` are members of the default band and follow X334's rule: the half-width reads the sum, and the critical value the curves alone, T13 |
| `covariance()` | supported: the part of `par`, `paf` and the mediation differences is added to the diagonal, as X334 does, T13 |
| bootstrap | the note of section 2a.2 |
| `CoverageStudy` | unchanged: it reads `ci` |

## 7. Docs

- `docs/technical-reference/validation-methods.md` and `docs/api/sensitivity-validation.md`, which describe `missingness_tilt`: the interval of a tilted `par` and `paf`, and when it is withheld.
- `docs/technical-reference/inference.md`: "Small-sample scale" (the rule for ratios, contrasts of derived estimates, the shared rows, static arms, the limit of section 2a.3) and the table row "a ratio: it keeps its log scale" (2754).
- `docs/user-guide/inference.md`: the table of `ratio()` and `contrast()`, and why a ratio of two similar policies can have a wide interval.
- `docs/user-guide/reading-output.md`: the new `interval_scale` words.
- Where X334's docs state the limits of the added variance and of the flag, a sentence that they hold for ratios, and that a level which both policies share and nobody took at an earlier node stays unseen.
- The docs of `ratio()` name the weakness of a risk ratio of two static arms with a risk near 1, until its own row repairs it.
- `docs/technical-reference/longitudinal-tmle.md:2391` and the mediation page: the interval of `ratio()`, and on the mediation page also the indirect effect as a difference and the incremental effects.
- The `paf` row of the table at `docs/technical-reference/inference.md:2755` and the transform row of the same table; `docs/user-guide/survival.md` and `docs/user-guide/assessment.md`, which describe log-scale intervals.
- `docs/technical-reference/validation-methods.md`: the E-value's limit.
- A method-evidence page for the study, a **Recorded before** note per moved study, and a changelog entry.
- `python -m tests.docs_impact` settles what is left.

## 8. Order of work

1. Plan review and the independent challenge are done, with [the check](independent-plan-review-check.md). So is the second and last round, on rev 9 ([check](independent-plan-review-repeat-check.md)). It left two blockers. Rev 10 answers its six findings and nothing else. The [closing read](independent-plan-read-rev10.md) closed both and found a new one in the tilted bounds ([check](independent-plan-read-rev10-check.md)). Rev 11 withholds those bounds and corrects one control and the labels of `paf_missing`. A session that did not write it [compared the text with the check](independent-plan-compare-rev11.md), and rev 12 takes its corrections. The two were then compared line by line and agree, so the plan is final. The code waits for X334 on main.
2. X334 on main.
3. The list of registered cells of section 5.
4. Code and tests of sections 3 and 4, then the refits of that list.
5. Implementation review, then the independent review of the finished change.
6. The study, its design review first; registration, docs, PR.

## 9. Open questions

1. **Ship before X334?** Recommended: no. The supported fault is S1, but the repair needs X334's record and its added variance, and X334 is itself S1 and ahead.
2. **Should static arms take the rule too?** Recommended: not in this row. Where the arms are not sparse it costs length and power for nothing. Two faults go to new rows. Where a few rows of one stratum decide the contrast, ratios and differences fail alike under an `experimental` label. And a risk ratio of two arms with a risk of .9 or more and few rows without the outcome covers down to .889 (section 2). In package fits with cross-fitting it reads `supported` and covers down to .915. That is [X395](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X395/scope.md).
3. **Should a ratio of two policies become `supported` after the study?** Recommended: not in this row, apart from `paf`, `par` and the mediation effects, which have supported routes now. Individual fits retain their existing support classification, subject to the withholding rule for tilted bounds. It needs declared targets per row, which is a feature.
