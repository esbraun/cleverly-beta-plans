# X353 plan: bound the hidden error of a node with few followers and no event

Rev 12, 2026-12-30. Rev 12 answers the [independent review](independent-review.md) of the finished change ([check](independent-review-check.md)): the order of three kinds of cells in 2.2, the labels in section 1, the study in section 5 and the tool in 5a. Rev 7 with section 5a added during the build: the few-cluster floors. Rev 9 answered the [independent review](independent-review-5a.md) of that section ([check](independent-review-5a-check.md)); rev 11 replaces it by a simpler rule after a [second review](independent-review-5a-2.md) ([check](independent-review-5a-2-check.md)). Four plan reviews ([first](plan-review.md), [second](plan-review-2.md), [third](plan-review-3.md), [fourth](plan-review-4.md)) and the [independent challenge](independent-plan-review.md) with its [second round](independent-plan-review-repeat.md) are answered. The last section of each review, and of the checks ([first](independent-plan-review-check.md), [second](independent-plan-review-repeat-check.md)), says how.

Code is cited at cleverly-tmle `3447345d` (main). `hazard`, `sequential` and `estimator` are the modules of `src/cleverly/longitudinal/`, and `node_variance` is `src/cleverly/inference/node_variance.py`. Numbers are in [probes/results.md](probes/results.md).

**In short.** When no follower at a node has the event, `LTMLE` adds a variance to the interval for what the data cannot show. For five followers or fewer the formula is wrong: with one follower it adds almost nothing. A policy that gives weight to a rarely taken treatment reaches this under the label `supported`. There the 95% interval covered .56 with one such follower, .82 with two and .87 with three. It also fails with 50 followers when a few of them carry most of the policy's weight: .28 in the case the plan review found. This row makes the added variance large enough that the interval reaches the largest error the node can hide, as far as the fitted treatment chances are right. The estimate stays the same. So does every rule that withholds an interval. Under four support rows whose study left such estimates out, the label goes from `supported` to `experimental`.

## 0. Sources read

| source | what it gives |
| --- | --- |
| `node_variance`, module text; `longitudinal-tmle.md:1306-1381`, "A node with no event" | the shipped bound, its derivation and what it claims |
| `docs/technical-reference/method-evidence/boundary-node-ltmle.md` | the registered study of the bound: hazards near .08, static plans |
| [X334's plan](../X334/plan.md) rev 5, section 2, "the reach" | the same idea for a contrast of two policies: bound the hidden error, not the hidden variance |
| [X345's plan](https://github.com/esbraun/cleverly-beta-plans/blob/8fef39ef9ea0cf538f874fcb1f5d1d7edc37ac8a/rows/X345/plan.md) section 2.2a; [X347's plan](../../archive/closed/2026-12-29-X347.md) sections 2.2 and 3; [X343's plan](../../archive/closed/2026-12-29-X343.md) section 1 | the neighbours (section 8) |

No paper was read. The bound is the exact binomial limit for zero events, and the rest is arithmetic on it. The plan claims no limit theorem beyond the shipped one.

## 1. Scope

**Ships**, for every fit inside the reach of the supplement (`estimator:11957`, `_boundary_reach` returns `None`): the iterated mean and the hazard walk of `LTMLE`, and `SurvivalDRTMLE(guard=())`, which runs the second.

1. The added variance of an event-free cell is at least the square of its hidden error over z (section 2.2).
2. The count m is the number of units that carry the regimen's weight in the cell. Today it is every unit at risk with that treatment, also those who do not follow the regimen.
3. The count and the hidden error are read again above each size of the weight, so that many followers of little weight cannot stand in for a few of large weight. This holds for policies, rules and static plans.
4. The hidden error reads the share of the plug-in that rests on the cell, not the clever weights alone.
5. The mirror case, a cell in which everyone has the event, takes the same rule.
6. With `id=`, the hidden error is also read by cluster, above each size of a cluster's total weight, because patients of one site can share one fate.

**Changes for a user.** Intervals with an event-free cell get wider. For equal weights the added standard error grows by a factor of 3.2 with one unit, 1.7 with two, 1.4 with three, 1.2 with five, 1.08 with ten, 1.03 with 20 and 1 from 50 on. Where the weights differ it grows at any number of followers, because the heaviest few are read on their own: with equal hazards and smoothly varying weights by 1.07 to 1.18 in the median, and by 1.3 to 1.7 at the 95% point, for 5 to 200 units. It also grows where the clever weights understate the cell's share. No standard error gets smaller. A difference of two risks is built from its two arms, so one end can move inward by a trace: by less than .1% of the length in .3% of 20,000 random cases, and the length never shrank. In the pilots of section 5 the intervals of all samples are on average 1.0 to 1.7 times as long as today, and 2.7 times in `static_late`. Where a sample is flagged, the standard error grows in the median by 1.1 to 1.5 times in the six gated cells with equal weights (up to 3.8 at the 95% point) and by 1.03 in `primary`. It grows by 2.5 times in `unequal`, 4.0 in `swapped` and 4.7 in `static_late` (22 at the 95% point there), where today's interval covers .66, .005 and .26. In `boundary-node-ltmle`, static plans of 200 rows with 11% to 49% of samples flagged, the mean standard error grows by 2% (never treated) and 29% (always treated), although today's intervals already cover there. That is the price of a bound that does not know whether the heaviest rows are at risk. With clusters of unequal size it also grows where outcomes inside a cluster are independent. No estimate and no refusal changes. The label changes for the rows named under "Labels" below and where one of the six floors of section 5a is not cleared, and the status of an estimate below 40 clusters can change by section 5a. And the same estimates stand in the band and in the covariance matrix as today. One rule reads the standard error to withhold an interval, the rule for unseen treatment histories (X355). It keeps reading today's standard error (section 2.2).

**Out of scope**

- Fits outside the reach of the supplement. They withhold the interval already.
- A cell with one or two events, and a stratum of a rule whose few followers have no event while others with the same treatment do. No cell is event-free there. Such fits read `supported` with coverage of .62 to .91 in the probes, because the count behind the sparse label is taken over all followers of a policy. That is a defect of the label and not of this variance: [X357](../X357/scope.md).
- Regimens whose followers have no event at all: X347.
- A treatment path or level that the policy uses and on which no follower is left. For a policy that draws, [X355](../../archive/closed/2026-12-28-X355.md) has settled this on main: it withholds the interval when the hidden share could move the estimate by half a standard error or more, and shows it otherwise. Rev 2 to 6 of this plan added a variance for the same share. That is gone: it repaired nothing that X355 leaves open, and it cost the covariance matrix and the band. A rule that does not draw is outside X355. Such fits read `experimental` in the probe ([rulegap.py](probes/rulegap.py)), and they fail with one or two followers left as much as with none. That belongs to X357.
- Whether the study of section 5 can give these estimates their label back. It licenses no row.

**Labels (rev 12).** A study that rejects every draw with an event-free cell says nothing about the interval of such a draw. This holds for `hazard-multinode` (row `G62`), `hazard-time-varying` and its multinode form (`G63`) and `survival-node-bounds` (`G45`). So an estimate that reads an event-free cell, and whose row rests on these studies alone, is `experimental` from this row on, with the reason in its text. The other estimates of the same fit keep their label. The label is the same on the report, in the stored splits and after saving. In the pilot of `swapped` it concerns a fifth of the samples.

**Refused.** Nothing new.

## 2. Theory

The estimand, identification, estimate and influence curve do not change. **Linear-remainder verdict: not affected.** No reduced regression is fitted.

### 2.1 The defect

A cell is a node, a treatment level (or treatment path) and the units at risk there. Suppose none of its m units has the event. Its residuals are 0, so the curve holds nothing for it. The supplement adds, for row i of the cell, the coefficient squared times

$$s^2 = \hat h(1-\hat h), \qquad \hat h = 1-(\alpha/2)^{1/m}.$$

The largest variance of a yes/no outcome whose risk is at most $\hat h$ is $\hat h(1-\hat h)$ only for $\hat h \le 1/2$. For m of 5 or less it is 1/4, and the shipped term is too small: .024 with one unit.

There is a second gap, and it does not end at five units. The fit holds the hazard of the cell at 0. If the true hazard is d, the estimate is off by d times the share of the plug-in that rests on the cell. This is an error in one direction, not a spread around the truth. With m units of equal weight and total share M, the interval of the cell alone reaches $z M \sqrt{p(1-p)/m}$ and the error at the limit is $\hat h M$. The first is shorter for 2 to 45 units, even with the right variance: by 18% for two and 7% for ten.

### 2.2 The rule

For level fit r and a flagged cell at node t let

- $C_i$ be the weighted clever covariate of row i, and $|C_u|$ the sum of $|C_i|$ over the rows of unit u in the cell, so that opposite signs do not cancel;
- $\omega_i$ be the **weight at the plan**: the clever weight that the regimen would give row i if the row were in the cell, with the observation weight, and with the treatment chance **before `g_bounds` and `ratio_trim=`**. On the hazard walk it is $w_i\sum_s q_{is}/g_{is}$ over the slots s with the cell's key, where $g$ is the fitted chance of the treatments and of staying observed through t. On the iterated mean it is $w_i$ times the cumulative numerator over `cumulative_unbounded` at t. Rows with a chance of 0 and a positive policy probability form the first group, above every finite weight. A slot with policy probability 0 adds 0. Every row at risk has $\omega_i$, also one that does not follow. It sets the order of the cuts and nothing else: $C_i$ keeps the bounded chance. Three places know no weight at the plan, and there $\omega_i = |C_i|$, the clever weight of the row itself (rev 12; rev 11 took 1 for every row, so one cut). The first is a modified treatment policy, also with a categorical dose: its walk holds the ratio at the observed dose and not at the policy's dose. The second is a plan with `ratio_trim=` on the iterated mean: its chance before the bound is already trimmed, for followers only. The third is a node of the iterated mean at which the plan draws its treatment: its cell mixes the levels, until X345 gives it a cell per level;
- $M_i$ be the **plug-in mass** of row i, over all rows of the sample: $w_i$ times the regimen's probability of the cell's level or path for the row, times the fitted probability of being event-free before node t under the regimen, with the weights scaled to mean 1.

For a cut c, let $m(c)$ be the number of units with a row in the cell that has $C_i \ne 0$ and $\omega_i \ge c$, let $\hat h(m) = 1-(\alpha/2)^{1/m}$ with $\hat h(0) = 1$, and

$$R = \max_c\; \hat h(m(c))\, \max\Big( n^{-1}\!\!\sum_{\omega_i \ge c} M_i,\;\; n^{-1}\!\!\sum_{\text{cell},\, \omega_i \ge c} |C_i| \Big).$$

The cuts are the distinct values of $\omega_i$ over all rows with mass or a follower, rounded to nine significant digits, each on its own and never against the largest one, so the last cut is the whole cell. With equal weights there is one cut.

**With clusters** a second set of cuts is added when some unit has more than one row with $C_i \ne 0$ in the cell. It orders the units by their total $|C_u|$, with the units that carry a nonzero total as rows and $|C_u|$ as mass:

$$R_{\text{cl}} = \max_c\; \hat h\big(\#\{u : |C_u| \ge c\}\big)\; n^{-1}\!\!\sum_{|C_u| \ge c} |C_u| .$$

R is then the larger of the two. The cluster cuts are rounded in the same way. When each cluster has one row in the cell they are not used, so `id=` with one row for each value gives the numbers of a fit without it.

The unit loadings of the cell are $\ell_u = \kappa\, k \sqrt{p(1-p)}\,|C_u|$. Here $p = \min(\hat h(m),1/2)$ at the full count m, k is the number of dropped residuals as today, and $\kappa \ge 1$ is the smallest number with

$$z\, n^{-1}\Big(\sum_u \ell_u^2\Big)^{1/2} \;\ge\; R .$$

z is the normal quantile of the fit's alpha. Everything after the loadings stays: they add over the cells of a node, over levels with the absolute gradient, over nodes inside a cluster, and in squares over nodes for independent rows (`NodeLoadings.bound`).

**Cells that keep today's loading.** A cell in which no row has $C_i \ne 0$ (only rows that the policy gives weight 0, or rows of observation weight 0) has loading 0, today and here. It stays a cell, so the same estimates are marked as today. A cell that [X347](../../archive/closed/2026-12-29-X347.md) builds for a regimen at its follower limit (`_limit_cells`, `hazard:5871`) also keeps the shipped loading. The interval is withheld there, and the standard error is a printed diagnostic. An iterated-mean fit whose estimate is 0 or 1 does the same, so that both algorithms print one number.

**The rule for unseen histories keeps today's variance.** X355 withholds an interval when the possible shift is not below half of the finished standard error (`UnseenShift.withholds`, `inference/unseen_history.py:190`). A wider standard error would let an estimate pass that today is withheld: one estimate of 1,800 in the pilots ([cmp.py](probes/cmp.py)), and the example of the second round, which went from `unseen_history_plugin` to `supported`. The added variance pays for the error that a cell can hide. It must not pay for a second error. So `NodeLoadings` holds a second array, the shipped loadings with $s^2 = \hat h(1-\hat h)$ over all units of the cell, and `NodeVariance.decision_variance` is its bound at the estimate's gradient. The two places that call the rule read `decision_variance` in place of `node_variance`: `_judge_unseen` (`estimator:6562`) for a fit, and `_analytic_variance` (`inference/results.py:754`) for a contrast built later. No other rule that sets a status reads a standard error with the added part: the omission rule of X340 reads the influence curve alone. With this the prototype changes no status, label or estimate in 1,800 estimates of five laws, and no standard error is smaller.

**Why the order by weight.** Write the hidden error as a sum over groups of rows, $\sum_j \mu_j d_j$, with $d_j$ the hidden hazard of group j and $\mu_j$ its mass. The number of its rows that are at risk in the cell is about $n\mu_j/\omega_j$. "No event" therefore limits $\sum_j n\mu_j d_j/\omega_j$, to $\log(2/\alpha)$ at level $\alpha/2$ when the cell is large. The error is at most the weight of the heaviest group that holds risk times that sum. A cut that ends at that group has mass at least its weight times $m(c)/n$, so its reach is at least $\omega\, m(c)\hat h(m(c))/n$, and $m\hat h(m)$ tends to $\log(2/\alpha)$. So the largest cut bounds the error for every pattern of hazards, when the heaviest group that holds risk has many units in the cell. A group under `g_bounds` has fewer rows than $n\mu_j$ over its bounded weight. That is why the order needs the chance before the bound: two groups under the bound would otherwise share one cut. An order by the policy's share, rev 2 of this plan, does not have this property: many followers of large share and no risk hid a few of small share and all the risk, and flagged intervals covered 0 of 64.

For few units, take one cut whose rows share one hidden hazard $d = \sum_j d_j$ over the causes. The chance that none of the m units shows any event is $(1-d)^m$, so $d \le \hat h(m)$ except with probability $\alpha/2$. The risk of one cause by horizon t changes with its own hazard at node k by the survival before k times a factor in [0, 1], and with a competing hazard by minus such a term. So the error is at most $\hat h(m)$ times the mass, whatever the number of causes. That is why k is not in the bound on the error. A cell held at 1 is the mirror image: the sum of the hazards is at least $1-\hat h$. With clusters, the chance that a cluster shows no event is at most 1 minus the largest hazard $d_u$ among its rows, as shipped, whatever the dependence inside it.

**Why the row's own weight where the plan gives none (rev 12).** One cut leaves the claim for unlike hazards false there. Take a drawn node of the iterated mean at which the policy equals the treatment law. Let 100 rows hold half of the mass at a hazard of .02, and 9,900 rows the other half at 0. No event comes with probability .133, and the error .01 is far above the reach of one cut, .0004. Cut by $|C_i|$, the reach is .018. The argument above needs only that rows of one group share a weight and that no row outside the cell has one that is larger, so it carries over to $|C_i|$ as long as the ratio is not lowered. A trimmed or clipped ratio is lower than the weight at the plan, and there the claim has a gap, which the docs state. Rows without a coefficient come last, so their mass is counted in the last cut. The price on ordinary fits ([order_cost.py](probes/order_cost.py), 40 seeds a case): at a drawn node the standard error grows by a factor of 1 in the median, 1.33 at the 95% point and 2.31 at most with 200 rows. For a modified policy and a trimmed plan it does not move.

**Why cuts by cluster total.** The argument of the order by weight counts rows, and that is false when rows of one cluster share a fate: 25 sites of 20 patients that fail together with hazard .10, beside 475 single patients without risk, show no event with probability .072. The error is then .051. The cuts by row give R = .0074, and the interval reaches .018 through the shipped variance. Read the argument with the cluster as the unit. Its share of the error is at most $|C_u|d_u/n$, and "no event" limits $\sum_u d_u$ to $\log(2/\alpha)$. A cut at the heaviest cluster that holds risk has mass at least its total times m, the number of clusters at or above it. Its reach is at least the total times $m\hat h(m)/n$. That product is below $\log(2/\alpha) = 3.69$ at every m and near it only when m is large: .97 at one, 2.61 at five, 3.08 at ten, 3.37 at 20. So the argument holds, for any hazards and any dependence inside clusters, **when many clusters are at least as heavy as the heaviest one that holds risk**. Many clusters in all are not enough. With one site of 100 patients at hazard .90 and 100 sites of 26 at .012, no event comes with probability .030, and the error .0449 is above R = .0361. Replacing $m\hat h(m)$ by its limit would close this, and reach .137 there. It is not taken, because it is that wide in every such cell. On 28,792 random laws whose clusters fail together ([cluster_laws.py](probes/cluster_laws.py): two to four groups, 1 to 500 clusters each, 1 to 60 rows a cluster, equal or unequal weights) the cuts by row alone miss more than .03 of the time in 1,023 and at worst .86. With the cluster cuts no law misses more than .027. The reach grows by a factor of 1.08 in the median and 4.1 at the 95% point. **Clipping is outside the claim.** The cluster totals are sums of $|C_i|$ with the bounded chance. When `g_bounds` clips, they are smaller than the hidden mass, and neither set of cuts makes that up: in the example with a chance of .01 bounded at .05, R is .0141 against an error of .0513.

**What it claims.** On the scale of the risk, for one hidden cell beside a known rest, with a known mass and with true treatment chances, the error exceeds R with probability at most $\alpha/2$ when the rows of the cell share one hidden hazard, at any m, and approximately for any hazards, when the heaviest group that holds risk has many units. With clusters the same holds with the cluster as the unit, when no chance is clipped. Otherwise (a heavy group of few units beside many light ones, with unlike hazards) the claim rests on the simulations below. There the error can exceed R often but by little: with .2 treated rows expected at a hazard of .95 beside 100 light ones, R falls short in half of the samples, by at most 5%. In a grid of 3,619 such laws 175 miss more than 3% of the time, and 14 of these by more than a quarter of R (review 3). With several cells the squares are added, and the hidden errors could add in full; a bound for the joint error was tried and changed nothing (section 2.3).

[order.py](probes/order.py): random laws of one visit with two to four groups, each with its own size, policy share (.003 to 1), chance of treatment (.003 to .5) and hazard (.003 to .9), true treatment chances, 500 to 8,000 rows. A miss is a sample without an event whose hidden error exceeds R. The allowance is .025.

| laws | rule | worst miss rate | laws over .03 | over .05 | over .03 when only samples with a Kish count of 20 or more count | length over one limit: median |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| policy (1,205) | one limit for the cell (rev 1) | .775 | 160 | 119 | 78 | 1.00 |
| | cuts by share (rev 2) | .415 | 21 | 14 | 17 | 1.67 |
| | **cuts by weight (chosen)** | .227 | **3** | **3** | **2** | 2.14 |
| static plan (1,256) | one limit for the cell | .486 | 150 | 104 | 97 | 1.00 |
| | **cuts by weight (chosen)** | .018 | **0** | **0** | **0** | 1.89 |

In the three laws left, a group that expects .1 to .4 treated rows holds nearly all of the error, its hazard is above .8, and a second group adds a few percent. The error is then just above the first group's whole mass.

"0 of 1,256" does not say that a static plan has no such case. The challenge gave one: 80 patients with a chance of treatment of .003 and a hazard of .80, beside 7,920 with .05 and .006, all to be treated. The rule misses .074 of the time and today's form .078. About .24 treated patients are expected in the risky group, so no rule that reads the sample can see it. In the median miss the error is 1.4 times the reach.

**Limits, stated in the docs.** (a) The weights are fitted. Where the treatment model gives a thin stratum too large a chance of treatment, the order is wrong and the rule adds nothing. On the law of `swapped` with a treatment model that ignores the covariate, flagged intervals at horizon 1 cover .00 today and with the rule (38 of 200 samples, right outcome model). Samples without a flagged cell cover .49 there. (b) The mass is estimated, on both algorithms, from the followers of earlier nodes, and the reach can fall short when they had more events than expected. Example on the iterated mean: 1,000 rows, a chance of treatment of .02, survival of .5 to visit 2 and a hazard of .30 there. No event comes with an error above R in 3.6% of samples, against an allowance of 2.5%. The interval also holds the variance of visit 1, so all samples cover .943 today, .944 with the rule and .945 with the true mass, and the 4.9% flagged ones .910, .927 and .952 ([iterated.py](evidence-review/iterated.py)). (c) The bound is built at the fit's alpha and stays when the interval is read at another level, as today. (d) A modified treatment policy, a trimmed plan on the iterated mean and a node of the iterated mean at which the plan draws order the rows by the clever weight itself. Where trimming or `g_bounds` lowers that weight, a heavy group can stand behind a lighter one. (e) The rule does not repair truncation. With treated chances of .04 and .004 under `g_bounds=.05` samples without a flagged cell cover .33, .40 and .74, and all samples .41, .60 and .89 at the three horizons (today .29, .38, .66). (f) A path on which no follower is left is X355's subject for policies that draw, and is not named for a rule that does not draw. (g) The claim is on the scale of the risk. The shipped interval of a risk is on the logit scale, where the side toward 1/2 is longer and the other shorter. A cell held at 1 needs the shorter side: in `rare_high` at horizon 1, 12 flagged intervals of 1,000 samples missed there and 7 would on the plain scale. Both are inside the allowance.

**Large samples.** At a law with hazards inside (0, 1) and cells that grow with n, a flagged cell has a probability that falls exponentially, as for the shipped rule.

**The mass for the iterated mean.** The iterated mean has no hazard for the earlier nodes. Its mass is the larger of the clever weights of the cell and $n^{-1}\sum_i w_i C_{t-1,i} 1\{i \text{ at risk at } t\}$, with $C_0 = 1$. When the treatment is chosen once, $C_{t-1}$ already holds the one treatment factor, so from node 2 on this mass has the truncation of the clever weights and gains little: with one or two units coverage was .565 and .75 before and after (results, section 4). These fits read `experimental`.

### 2.3 Alternatives rejected

Coverage of one, two and three units, and of all estimates, on the law of the first table of the results (250 fits): today .60, .83, .86 and .836.

| rule | result | why not |
| --- | --- | --- |
| cap p at 1/2, the scope's proposal | .85, .90, .90; .895 | the hidden error is an error in one direction, and the clever weights understate the share |
| the reach with a in place of $M_c$ | .85, .93, .94; .902 | with one unit the clever weight is capped by `g_bounds` or set by a mechanism fitted to that unit |
| **the reach with the plug-in mass (chosen)** | **.91, .98, 1.00; .925** | without a flagged cell the same law covers .906, so the rest is not this defect |
| the true mass, which no fit knows | 1.00, 1.00, 1.00; .945 | the ceiling |
| order the cuts by the policy's share (rev 2) | 21 of 1,205 policy laws over .03, and nothing for static plans; 0 of 64 flagged intervals cover on the law with the shares swapped | "no event" limits the rows treated and not the policy's share. [X334](../X334/plan.md) met the same fault and orders by weight since its rev 6 |
| cut only where the weight falls by a factor of 1.5 or 2 | the same laws over .03. `boundary-node-ltmle`, always treated: SE ratio 1.67 and 1.63 against 1.75 | it saves 5 to 7% of length there, and its bound can fall short by the factor when the weights vary smoothly |
| the largest weighted error the data allow (the first review's proposal) | 52 policy laws over .03 against 3, and 27 of the static laws that read `supported` against 0 ([unequal.py](probes/unequal.py)) | weaker, because it does not see groups with mass and no follower, and longer for many units |
| one limit for static plans | 150 of 1,256 laws over .03, 97 of them `supported` | the fitted chance of treatment orders the rows of a static plan as well, and it is known for every row |
| the joint reach of all cells of an estimate | over 2,206 laws, 38 under .93 against 39 | 3% wider, no gain |
| multiply the mass by the survival after the cell | 55 laws under .93 against 39 | narrower by 8%, but it leans on hazards fitted to even fewer units |
| withhold below six units, as X345 does for mixed regimens on the iterated path | not run as a rule | it takes away intervals that cover: 1,557 of 1,570 in `boundary-node-ltmle` (X345, 2.2a), and it removes the estimate's interval although the cell may hold 1% of it |
| lower the label only | the interval still covers .56 | the interval can be repaired |

## 2a. Four questions

1. **Can it work at all?** Yes. A version that knows the true mass covers .945 over all estimates of the first law. The chosen rule reaches .925, and today's .836. (These numbers are of rev 1. On this law the policy's share is constant, so rev 3 changes them little: section 5, cell `rare`.) On known weights ([emul.py](probes/emul.py)) the lowest coverage over 2,206 laws goes from .000 to .886, and laws under .90 from 322 to 4. On the logit scale of the shipped interval it goes from .000 to .891.

2. **Which routes reach the code?**

   | route | state |
   | --- | --- |
   | hazard walk, several treatment nodes, policy (`G62`, `supported`) | covered: the defect was measured here. T1, study |
   | hazard walk, held treatment with three levels, rule or policy (`G31.three_arm`, `supported`) | covered: T2 |
   | a path or level with mass and no follower left at risk | untouched: X355 withholds or shows the interval, by today's standard error. T9 |
   | modified policies: a categorical dose | covered, with the mass of its policy slots and one cut: limit (d), T2 |
   | modified policies: a continuous or mixed dose (`mtp_inputs`, `hazard:2258`) | covered. All policy slots of a unit read the shared cell, and the observed slot has probability 0, so the mass sums the policy slots. One cut, because the ratio is known at the observed dose only: T2 |
   | `ratio_trim=` | covered. It trims the clever weights and leaves the plug-in, so the mass keeps the full share: T2 |
   | two-phase designs, missing baseline data | no such option in `LTMLE`. A missing outcome is censoring |
   | both algorithms, one-step and iterative | covered: T2 |
   | static or dynamic plan on the iterated mean | covered. Under 20 followers at the last node it reads `experimental` (`estimator:5418`), and followers at an earlier node are at least as many. T3 |
   | stochastic plan on the iterated mean | covered with one cut at a node that draws, because its cell is the whole node. Few heavy followers can hide there among many: limit (d). After X345 its last node has a cell per level, and takes the cuts: section 8. T3 |
   | contrasts, ratios, restricted means | covered: they read the loadings through the gradient. T4 |
   | clusters | covered: m and the sums go by cluster, and a second set of cuts reads the cluster totals. T5. A cell can hold one cluster and many rows: `few-cluster-longitudinal-designs` has such cells (section 5) |
   | observation weights, rows of weight 0 | covered: $C$ and $M_c$ hold the weights. T5 |
   | cross-fitted fits | covered: the cell is read on all rows, as today. T3 |
   | replicate weights, cluster jackknife | covered: each adds `node_variance` to its own part (`replicate.py:862`, `:1116`, `cluster_jackknife.py:828`). T6 |
   | bootstrap, simultaneous band, `result.covariance()` | unchanged. The same estimates have a node record as today, so the same ones leave the band and refuse the matrix. T9 |
   | the rule for unseen histories (X355), in a fit, a contrast and a replay | reads `decision_variance`, so no status moves. T9 |
   | the cells of a regimen at its follower limit (X347) | keep the shipped loading. T7 |
   | rows of weight 0 as the only rows of a level | unchanged: the shipped cell with loading 0. T5 |
   | `node_bounds` | a node whose bound excludes the limit is not held, so it has no cell. Unchanged. T7 pins it |
   | saved results | the record holds the loadings. No compatibility is kept |
   | replays at other bounds | go through `boundary_loadings` again. T6 |
   | `msm=`, repeats, isotonic, `SDR`, `IPSI`, learned rules, later covariates | untouched: outside the reach |
   | unconverged fits | the same rule on the same state |

3. **Which input would break the rule?**
   - A rule whose followers in a cell are few while others with the same treatment are many. Today m counts all of them. The rule counts the followers.
   - **A policy whose share depends on a covariate, and the few followers that carry the estimate are hidden among many.** Flagged estimates at horizon 1, 1,000 samples each: with the large weight on the large share (cell `unequal`) today covers .66 and the rule 1.00. With the large weight on the small share (cell `swapped`; a treatment given often where it works and rarely elsewhere) today covers .005 and the rule 1.00. Cells there have about 60 and 300 followers. At horizons 2 and 3 the flagged estimates of `swapped` cover 1.00 and .94 (today .79 and .83), and those of `unequal` .95 and .88 (today .79 and .74). Estimates without a flagged cell cover .67 to .89 on these laws, because one or two events carry them. That is X357's subject.
   - **A path held only by units that the policy gives weight 0**, or on which nobody is left: not this rule's subject since X355 (section 1).
   - Very small cells in which the units left at a late node depend on earlier events. With one unit coverage stays at .80 on the law with a policy share of .05, where the error of the earlier nodes dominates.
   - Three rows and hazards of .5 and .3: .891 in the emulator, from few events.
   - A mean above 1/2 on the logit scale, where the upper side is shorter: at a rest of .8 the lowest coverage is .894, the same as on the plain scale.
4. **What ends the row?** The study's gate on flagged draws fails on a law of section 5 although the implementation is right. Then a new plan decides whether to withhold the intervals of such cells. The row also stops if a registered study's gated verdict would turn (section 5). This rule was met during the build: section 5a.

## 3. Code

| # | file | change |
| --- | --- | --- |
| 1 | `sequential:841` `BoundaryCell` | two new fields, `order` and `mass`, the vectors $\omega_i$ and $M_i$ over all rows, `None` by default. `None` means today's loading: `_limit_cells` (`hazard:5871`) builds its cells without them and does not change. They are stored with the cell, as `rows` is today, because `boundary_loadings` needs them with the clusters and the alpha, also in a replay. Horizons that read one state share them |
| 2 | `hazard:1063`, `:1094` `boundary_cells`, `_multinode_boundary_cells` | take the survival before each node from the reported state and compute $\omega_i$ and $M_i$ over the slots that carry the cell's key, with `q[regimen]`, the reciprocal of the chance before the bound, in the layout of `inverse` (`(n, T, U)`, so every row has it), and the observation weights. `cumulative_with_unbounded` returns that chance beside the bounded one (`estimator:4851`, `:4885`); `HazardInputs` gets it as a new field, built only when a cell exists. `target_regimens` empties its chance columns before the walk, so the raw ones must be kept for it. A weighted walk (every modified treatment policy) takes 1 for $\omega_i$. One pass per cell over the rows. The list of cells does not change, and a cell with $C_i = 0$ on all its rows gets no `order` and no `mass` |
| 3 | `hazard:5723` `_Report` | carries the boundary cells of each regimen, built where the state is at hand, so that the state itself is not kept. `_cell_fits` (`:5910`) passes them through `_limit_cells`, which keeps its order: an excluded limit first, then held cells, then its own |
| 4 | `sequential:5292` `boundary_cells` | the mass of section 2.2 for an iterated-mean cell, from the step before, and $\omega_i$ from `cumulative_numerator` and `cumulative_unbounded` of the fit at the cell's node, or 1 at a node that draws. An iterated-mean fit whose estimate is 0 or 1 gets no `order` and no `mass`: its interval is withheld as well, and `test_t1_review` in `test_hazard_limit_targets.py` requires the two algorithms to print the same diagnostic standard error at a limit |
| 5 | `node_variance` | a function `cell_reach(units, order, mass, coefficient, alpha)` that returns R, in one sort by the rounded weight. The order is an argument. `hazard_bound` stays, and accepts no m of 0; a cut without a follower takes 1. `NodeLoadings` gains the array `decision`, `bound` takes which array it reads, `same_as` compares both, and `NodeVariance` gains `decision_variance`. [X334](../X334/plan.md)'s `hidden_variance` has cuts by a weight too, with the bounded chance (its section 2), plus parts for groups that show some events. Whichever row lands second reuses the first one's cuts. The module text gets the new derivation and drops "at most $\hat h(1-\hat h)$" |
| 6 | `sequential:5342` `boundary_loadings` | the shipped loadings as they are, into `decision`. Then, for a cell with `mass`: count the units with a nonzero coefficient, call `cell_reach` a second time on the cluster totals when a cluster has more than one such row, take the larger R, and apply $\kappa$ cell by cell. `BoundaryNode` gains `reach`, R on the estimate's scale |
| 7 | `estimator:7395` `_warn_boundary_nodes`, `_inference_status.py:1992` | "bounds the error that the node can hide" in place of "adds the node's variance". The warning lists the reach beside the units |
| 7a | `estimator:6562` `_judge_unseen`, `inference/results.py:754` `_analytic_variance` | read `decision_variance` (section 2.2). Every branch of both functions replaces the node part, also the last return of `_analytic_variance`, which serves plain fits and linearized replicate weights: the full variance less `node_variance` plus `decision_variance` |
| 8 | the docstrings of `boundary_coefficient`, `boundary_loadings`, `NodeLoadings`, `NodeVariance`, `boundary_node_parameters` (`estimator:7427`) and `covariance` | the new rule. The last one says that a selection with a node record refuses, as it does today |

The prototype of this revision is [proto7.py](probes/proto7.py), for cleverly-tmle `3447345d`. It patches lines 2 to 7a at run time. The files `proto.py` to `proto6.py` and [proto5.py](evidence-review/proto5.py) are those of the earlier revisions. The prototype is for probes only.

## 4. Tests

In `tests/unit/test_boundary_node_variance.py` unless named.

| test | witness | fails when |
| --- | --- | --- |
| T1 the bound | units 1 to 6, 20, 50 and 200 with one weight: z times the added SE is at least the hidden error, equal to it when $\kappa > 1$, and equal to the shipped form at 200. Then, by hand, two groups: 3 units of large weight beside 100 of small, once with the large weight on the large share and once on the small share; and a group with mass but no follower. Two groups whose treatment chances both lie under `g_bounds`, with all risk in the rarer one. Then a third group with a fitted chance of 0 beside two groups of unlike weight. Last, two groups that the policy share orders against the chance: 9,800 rows with g .01 and q .001, 98 of them following, and 200 with g .02 and q .2, 4 following, hazard .4 in the second: R is .0024 and the error .0016. In every case with two groups the reach is also **equal** to a hand-computed R where $\kappa > 1$, so an inflated reach fails | the bounded chance in the order; rounding against the largest weight, which merges all finite ones; $\hat h(1-\hat h)$ in place of the capped form; $\kappa$ fixed at 1; one cut (rev 1); cuts by share (rev 2); cuts over the followers only, which skip the empty group; **the order $1/g$, without the policy's share, which reaches .0007 in the last case** |
| T2 the mass | a three-node policy fit and a held three-level fit with saturated learners: set the held hazard of one cell to d in the reported state, recompute the plug-in, and compare the change with $d M_c$. At the last node they agree to 1e-10. At an earlier node the change is no larger. Both algorithms, a cell held at 1, two causes held at 0 together, a continuous dose, and `ratio_trim=` | the mass of the wrong level; the observed slot in place of the policy slots; survival through the node in place of before it; q left out; k in the bound |
| T3 iterated mean | static, dynamic, stochastic and cross-fitted fits with a thin event-free node: the mass and m against a hand count, and one cut under `ratio_trim=`. The law of limit (b) by hand: with 8 survivors and a treated chance of .02 in 1,000 rows, the mass is .4 and R is .1478 | the last weights in place of those before; count rows that do not follow |
| T4 readers | difference, ratio, restricted mean: the added variance equals the closed form from the cells | the factor applied after the sum over levels |
| T5 units | clusters with two thin cells, observation weights, rows of weight 0, and a rule with 3 followers among 40 rows of the level. 25 clusters of 20 beside 475 single rows: R is $\hat h(25)\cdot 500/975 = .0704$ against an error of .0513. One cluster of 100 and 100 of 26: R = .0361, the stated limit. Coefficients of +1 and -1 in one cluster: a total of 2. The same data with one row for each cluster: the reach and the loadings of each cell equal those of a fit without `id=` (not the variance over several nodes, which adds inside a cluster by design). A policy that treats only when W is 1, with weight 0 for all those rows: today's numbers | count rows for clusters; count all rows of the level; load rows of weight 0; **cuts by rows only**, which give R = .0074; cluster cuts used when every cluster has one row; signed totals |
| T6 variance routes | replicate weights, jackknife, a replay at other bounds: each adds the new part | any of them keeps the old one |
| T7 no change | bit-identical numbers for a fit without an event-free cell, one whose bound excludes the limit, and the regimen at its limit in `test_hazard_limit_targets.py`, rows shuffled: risk 0, `out_of_range_plugin`, diagnostic standard error .0094714 | the rule reads a cell that is not held; `_limit_cells` without a default for the new fields; the new loading in an iterated-mean fit at its limit |
| T8 never narrower | 200 random fits: the added variance is at least the shipped one, with cells of 1 to 5 units and unequal weights among them | a $\kappa$ allowed under 1; $\hat h(1-\hat h)$ past 1/2 without $\kappa$ |
| T9 no status moves | the law of `rare_high`, seed 330017 at 2,000 rows (the difference at horizon 3 has a standard error of .0331 and a shift of .0139, [flip.py](probes/flip.py)), and one built by hand with a flagged cell and a possible shift between half of today's standard error and half of the new one. The estimate stays `unseen_history_plugin` and `experimental` in the fit, for its difference with another regimen, in `result.contrast()` (difference, ratio and the change from visit 2 to 3), in a replay at other bounds, and after saving and loading. Each is run plain, with `id=`, with the cluster jackknife, and with linearized and refitted replicate weights. Next to it a shift under half of today's: the interval is shown and is wider. A path whose last follower is censored: today's numbers, the same members of the band, the same answer of `result.covariance()` | `node_variance` in either of the two places, or in one branch only; no added variance taken out at all, which would withhold more than today; a cell for the empty path |

T8 holds because fewer units give a larger $\hat h$, and $p(1-p)$ grows with $\hat h$ up to 1/2.

The existing tests that rebuild the shipped formula (`_loading` and its callers, and `test_a_continuous_dose_policy_reads_the_shared_cell_of_its_slots`) take the new formula from an independent helper in the test file.

## 5. Studies

**New: `thin-node-supplement`.** The law of [laws3.py](probes/laws3.py): three treatment nodes, 2,000 rows, a policy that draws at node 1 and then keeps the arm, 3% dropout a visit, main-terms logistic learners, `g_bounds=1e-3` as in `hazard-multinode`. The target is the risk under the policy. The learners are right for the treatment and the retention in every cell but `wrong_treatment_model`. For the hazards they are right in `primary`, `light` and the `rare` cells. In `unequal`, `swapped`, `static_late`, `static` and `wrong_treatment_model` the treated hazard depends on W and the untreated one does not, and a main-terms model cannot hold that. These cells are stress tests with a wrong outcome model: the estimate rests on the treatment model there. The true risks do not depend on this. Each cell has its own seed stream, and today's form and the new one are read off the same fit. "Flagged" is a sample with an event-free cell whose estimate has an interval. Pilot: 1,000 fits a cell on cleverly-tmle `3447345d`, with the statuses of that version ([results](probes/results.md), section 11).

| cell | share treated, policy share, hazard among the treated | horizon | role | flagged | covers there today | new | all samples, new |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| `primary` | .01, .05, .3 | 3 | primary | .16 | .950 | .950 | .946 |
| `light` | .004, .05, .3 | 3 | gated | .63 | .926 | .972 | .972 |
| `rare` | .003, .2, .4 | 3 | gated | .73 | .734 | .963 | .965 |
| `rare_mid` | .003, .15, .25 | 3 | gated | .76 | .848 | .943 | .928 |
| `rare_high` | .003, .15, .5 | 3 | gated | .78 | .851 | .982 | .983 |
| `rare_low` | .003, .2, .05 | 3 | gated | .95 | .974 | .991 | .989 |
| `rare_zero` | .003, .2, 0 | 3 | gated | .99 | 1.000 | 1.000 | 1.000 |
| `unequal` | W = 1: .004, .3, .3. W = 0: .06, .003, .002 | 1 | gated | .29 | .663 | 1.000 | .910 |
| `swapped` | W = 1: .3, .6, 0. W = 0: .004, .15, .4 | 1 | gated | .20 | .005 | 1.000 | .885 |
| `static_late` | always treated. W = 1: .3 treated, hazard .15, 0, 0 by visit. W = 0: .004, hazard .02, .4, .4 | 2 | gated | .29 | .255 | 1.000 | .918 |

- **`static_late` shows what a static plan gains.** Static plans are the most common use, and they pay for the rule in `boundary-node-ltmle`. Its thin stratum has little risk at visit 1 and much at visit 2. A flagged cell there holds about 220 followers, a few of them from the thin stratum. Most flagged estimates read `experimental`: 314 of 368 in the pilot and the check's 300 fits together. The page says so. The 54 `supported` ones cover .06 today and .96 with the rule. In 2.1% of samples the package withholds the estimate for truncated weights. Those estimates are .56 to .61 where the truth is .28. Horizon 2 is gated. At horizon 3 the flagged samples cover .71 today and .90 with the rule, and the others .74, which is X357's subject.
- **Which horizon is gated.** Horizon 3 in the cells with equal weights, because it is the target of the fit and has the most flagged samples. Horizon 1 in `unequal` and `swapped`: their other horizons rest on about one event among the few followers that matter, and samples without a flagged cell cover .67 to .91 there. That would test X357 and not this rule. All three horizons are published for every cell. At horizon 1 flagged samples cover less in `rare_high` (.88) and `rare` (.91), because a sample that shows no event at a hazard of .4 or .5 is itself an unlucky one; over all samples these misses are 1% (results, section 11).
- **The primary's legs**, on all samples: the harness's three. Bias within a quarter of the SD, the exact 99% lower end of coverage at least .90, and the SE ratio within .80 to 1.20. The pilot reads -.04, .946 and 1.00. This law has more treated rows than the primary of rev 6, now `light`: the package withholds 3.8% of the estimates of that one (2.5% for unseen histories, 1.3% for truncation), and a primary may lose 1%. Of the new one it withheld none in 1,000.
- **The gated cells' leg**, on flagged samples: the same floor of .90 for coverage. The bias over all samples is published and not gated, because the row does not change an estimate: it is at most .05 SD in every cell but `unequal` (-.18), `swapped` (-.09) and `static_late` (-.29). 
- **The ceiling.** Coverage alone cannot see an interval that is far too wide. In the six cells with a gain leg the mean standard error over the standard deviation of the estimates must be under 2 at the 99% upper end. Both are on the logit scale, over all shown estimates of the cell, with the delta-method interval of `few_cluster_moments.se_ratio`. The pilots read .96 to 1.38 (today .64 to .91). The largest multiple of the added standard error that still passes is 1.5 to 2 in five of the cells and 3.25 in `swapped`. The ratio is published and not gated in `light` (1.09), `rare_low` (2.6) and `rare_zero` (11.8), where the true hazard is small or 0 and the bound is wide by design.
- **The gain.** For `rare`, `rare_mid`, `rare_high`, `unequal`, `swapped` and `static_late` the exact one-sided McNemar test of the paired gain over today's form, conditional on the discordant samples, has p < .005. The page gives the observed gain and this p-value. Rev 11 gave a lower end of the gain that took the share of discordant samples as known, and it is gone. The decision is the same test as before.
- **Negative controls**, each with its coverage's exact 99% upper end under .90 on flagged samples: today's form in `rare`, `rare_mid`, `unequal`, `swapped` and `static_late`; one cut (rev 1) in `unequal`, where it covers .667 (147 flagged samples); and cuts by share (rev 2) in `swapped`, where it covers .000 (56 flagged samples). `rare_high` has no control.
- **Lost and withheld.** At a treated share of .003 nobody is treated in about .25% of samples, and the fit is refused. The pilot lost 0 to 6 of 1,000. The harness's bound of .01 stands. A withheld estimate is an outcome and no lost fit in the nine gated cells: it is in no leg, and its share is published. In the pilots it is 1.3% to 8.4% at horizon 3 in the cells with a rare level, for unseen histories (X355) or truncated weights, 0 in `unequal` and `swapped` and 2.1% in `static_late`. The page gives the share of every status (`statuses.csv`). The **status gate**: on every draw and horizon the driver judges the unseen-history rule again. It reads the shift from the level's fit, today's variance from the cells and not from the estimate, and the order of precedence of the statuses. One status that differs is red. A test takes the package's check out and the gate turns red. In the primary a withheld estimate counts as lost.
- **Size.** 2,400 fits a cell, 4,000 in `rare` and 6,000 in `rare_mid`. The pilot has 2,000 fits a cell on the repaired code (`thin_node_supplement_pilot.csv`). The design test draws studies from it with the pilot's own error: first the lost fits, then the flagged samples, the rule's hits, and each other arm's hits among the rule's. A lost fit counts against every gate and against the allowance of 1%, and the primary is read on the scale of its row. The whole study passes with probability .96. `rare_zero` carries the risk (.96, the allowance alone): a sample without a treated and observed person at visit 1 has a chance of .0029, so 5.9 losses were to be expected in 2,000, and the pilot lost 11: eight without a treated person and three whose only treated person dropped out. With the known chance the allowance is kept with probability above .999999, so .96 is what the pilot alone supports. The status gate has no chance of its own. The pilot moved no status in 71,913 readings. The table above is from the earlier pilot. The new one gives, for flagged samples with today's form and with the rule: `rare` .723 and .955, `rare_mid` .849 and .948, `rare_high` .862 and .988, `unequal` .696 and 1.000, `swapped` .013 and .998, `static_late` .252 and .994.
- **Two cells are published and not gated**, 1,000 fits each. `static`: always treated, 30% and .4% treated by W, hazards 0 and .4, horizons 2 and 3. In a pilot of 500 fits (seed 83), over all reported estimates, flagged samples cover .72 and .58 today and .81 and .71 with the rule, and samples without a flagged cell .66 and .44. (For `supported` estimates only: .46 and .39, .47 and .49, .81 and .49.) An estimate that the package withholds counts as neither, and its share is published. The samples without a flagged cell cover too little, so a gate would read X357's subject. For static plans the evidence is `static_late` and the table of 2.2 with known chances. `wrong_treatment_model`: the law of `swapped` with a treatment model without W, to show limit (a).
- **Published, not gated.** Coverage over all samples of the gated cells, by units in the smallest cell, and the length over the oracle: the interval whose event-free cells carry the variance at the true hazards. Every cell has an arm for it at its gated horizon. X357 owns samples without a flagged cell.
- **Red reading.** A failed coverage gate stops the row (2a.4). A failed control or gain means the law no longer shows the defect, and the row stops for a new design.
- **Comparator.** None: no package has such a supplement.
- **Cost.** 32,200 fits at .39 CPU-seconds: about 3.5 CPU-hours. It runs in the cloud.

**Registered studies on the changed path.** Replaying the committed seeds (results, section 8) found flagged cells in `boundary-node-ltmle` and `few-cluster-longitudinal-designs` only.

| study | class | reason |
| --- | --- | --- |
| `boundary-node-ltmle` | stands | every coverage gate and the paired gain can only rise, because no interval narrows. In 300 paired fits of `interior_n200` the primary row `never` covers .923 today and .927 with the rule, and its SE ratio moves from .956 to .980, inside the band. The two SE-ratio legs that are red by declaration stay red and move further out: the always risk from 1.36 to 1.75 and the contrast from 1.22 to 1.51. Its oracle arm reads an empty cell as 0; an iterated mean has none |
| `hazard-multinode` | stands | a sample with a flagged cell is a lost replicate: 4 of 8,000 in its pilot, against an allowance of 80. Its design test is run with the change |
| `hazard-mtp`, `point-survival-hazard`, `point-survival-curve` and its cross-fitted form, `survival-dr-tmle` (its hazard LTMLE arm), `survival-ctmle` (the same arm), `eliminated-competing-events`, `ltmle-survival`, `ltmle-competing` | unaffected | 5 to 12 samples of each replayed scenario: no flagged cell. Their arms hold hundreds of units |
| `hazard-msm`, `separable-effects`, the subject arm of `survival-dr-tmle` | unaffected | they never ask for a supplement |
| `hazard-time-varying` and its multinode form | unaffected | later covariates are outside the reach |
| `survival-node-bounds`, `option-ratio-trim-hazard` | unaffected | a constant node is a lost replicate, or only the point estimate is read |
| `few-cluster-longitudinal-designs` | 358 entries below 40 read 40, not verified for this version. The six with a supported label are measured on the shipped library | rev 7 said that it stands because its gates read lower ends only. That was wrong: section 5a |
| `point-survival`, its policies and cross-fitted forms, `ltmle-survival` and `ltmle-competing` cross-fitted | unaffected | 6 to 8 replayed samples of each scenario: no flagged cell |
| `few-cluster-floor-cross-fitted-ltmle`, `few-cluster-arm-means-cross-fitted-ltmle`, `few-cluster-cross-fitted-longitudinal-tmle`, `clustered-crossfit-ltmle`, `cluster-mass-concentration` | unaffected | they read a yes/no outcome at the end. A cell exists only when all followers have one value. With the learners of these studies the estimate is then 0 or 1, and the interval is withheld before and after |
| working models (`few-cluster-longitudinal-msm`, `ltmle-msm` and others) | unaffected | outside the reach of the supplement |
| `option-stopping-ltmle`, the long-horizon studies, `replicate-weight-ltmle`, the thin-projection studies, `longitudinal-calibration` | unaffected | no flagged fit in their first draws ([counts](independent-review-5a-check.md)) |

`boundary-node-ltmle` gets a **Recorded before** note with the numbers above.

## 5a. The few-cluster floors (rev 11)

**The question.** `few-cluster-longitudinal-designs` measured from how many clusters a mean or a contrast of `LTMLE` earns its label. Its second control clause reads the upper bound of the shipped interval's SE ratio against 1.20, and this row makes some of those intervals wider. [Finding 1](implementation-review.md) of the implementation review shows that a floor can rise. The gate of 1.20 stays as registered, and no threshold, seed, look or law of the study changes.

**The rule.** 364 entries for a mean or a contrast lie below 40.

1. **358 of them read 40 from this row on, marked as not verified for this version.** They are on end-of-study outcomes and on curves. Below 40 clusters their estimates take the status that the package has for an estimate without a floor study, `unmeasured_estimand_plugin`, with a reason of its own. The estimate and its interval do not depend on the entry.
2. **The six entries with a supported label are measured in full on the library that ships**, with X337, X345 and X353 in it, before the merge.

| fit | design | kinds and entries | row |
| --- | --- | --- | --- |
| in-sample | `k1_l2_none_end` | `contrast_always_never` 6, `arm_mean_always_never` 12 | `G06` |
| cross-fitted | `k2_l2_censored_end` | `contrast_always_never`, `arm_mean_always_never`, `rule_contrast`, `rule_mean`, all 5 | `G07` |

3. **If the run does not clear one of the six under the registered rule, that entry reads 40 as well.** This is fixed before any draw and leaves no choice after the numbers are in. An entry is cleared when every one of its cells, at every count of the ladder from the entry up to 39, both cluster-size laws and every mechanism that the study gates, ends in `pass`. A failed, open or missing cell does not clear it. An entry that clears keeps today's number, also where a lower one would pass.

This rule needs no argument about which cells the change can reach. Rev 10 had one, that no end-of-study interval can move. It is false: with a learner that predicts a constant, a flagged node leaves the estimate inside (0, 1), and a supported `G07` interval moved from [.398, .842] to [.389, .851] ([second review](independent-review-5a-2.md), [check](independent-review-5a-2-check.md)).

**Why these six.** [`supported.py`](probes/floors/supported.py) fits the study's designs at 20 and 39 clusters. Below 40 clusters an estimate with a shown interval reads `supported` under six of the 364 entries, and under no working-model coefficient (4,224 read). Estimates whose interval is withheld can read `supported` too, as a curve of `G16` at 25 clusters does when the risk is 0. No interval stands behind that label, and no floor decides it.

**What inherits.** An unmeasured 40 counts in a maximum like any other value. So the identity coefficients of a design with such an entry read 40 with the same status. On one binary node without censoring every link takes the entry of the plan means. In sample that entry is one of the six, so the log and logit coefficients keep 12. Cross-fitted it is not, so all three links read 40 there.

**For [X385](../X385/plan.md).** Its rules and plans that draw share 187 of the 364 entries, 185 of them among the 358. An unmeasured 40 stays until a complete run on the shipped code replaces it, and may then be replaced by a lower number. Among the static entries, those of X385's 14 frozen combinations come first, because its coefficients take their maximum over them. The floors are rebuilt once, after the runs of both rows. Where X385 changes the two rule entries of `G07`, its own run replaces the result of this one.

**The run.** [`measure_six.py`](probes/floors/measure_six.py) runs the study's own pilot (400 draws, scaled and step laws), its gate rule, its driver with the five looks, and its `decide`, on the run's streams from draw 0. No old sum enters a verdict.

- A clause gates an estimate where the committed pilot or the fresh one says so, and both decisions run through the study's own lock.
- 88 of the 95 keys gate a cell of the six. The other seven are not run. The pilot has no fit at four and five clusters in sample, because that ladder starts at six, so these keys are left out.
- `run` refuses a folder of another commit or version. A key without a seal is dropped and drawn again, because nothing says which stream wrote it. The committed gates are read by their digest. Each finished pilot and key has a seal with its stamp and the digests of its files. `read` builds the gates again from both pilots and must get the table of the run. For each key it checks the seal, the study's own stamp and that the cells belong to the key, and replays the decisions from the moments. Every look must hold the draws from 0 up to its count, kept or lost, so blocks in a wrong order cannot decide an earlier look. A key that fails a check stops the reading. A key that is missing leaves its cells missing, and the entry reads 40.
- It costs about 30 CPU-hours: one machine with 4 cores, about 8 hours ([brief](floor-measure-brief.md)).

**Check of the tool.** Run on the library of the committed run (`3d1c9e1f`), it must give the committed pilot's flags and the committed decisions, looks and bounds. The check runs now: all pilots, every key of `k1_l2_none_end`, and five keys of `k2_l2_censored_end` with both size laws and two step keys. Its result is entered here before the run on the shipped library starts. [`check_measure.py`](probes/floors/check_measure.py) damages copies of its record: each fault must be refused.

**`outcome-floor-targeting`.** This is a third registered study with a shown interval that moves. Its cell `hazard_fitted` gates the SE ratio in [.93, 1.07] and the coverage in [.92, .98] for six risks and differences, over 6,400 draws. [`outcome_floor.py`](probes/floors/outcome_floor.py) finds every draw with an arm and visit without an event, fits it with the shipped bound and with the new one, puts the new intervals into the committed rows and runs the study's own reader. Of the 6,400 draws 604 have such a visit. The shipped bound gives the committed rows exactly. **No gate turns:** the ratio goes from .973 to 1.023 (upper limit .997 to 1.049) for the untreated risk at the last visit and from .991 to 1.029 (1.015 to 1.054) for the difference, and the coverage from .938 to .946 and from .946 to .953. The two gates of the untreated risk at the first visit were red before and do not move. The study stands, with a row in `recorded-before.md`.

**Other registered studies.** All 162 were run on their own first draws ([table](independent-review-5a-check.md)). Flagged fits with a shown interval occurred in `boundary-node-ltmle` and in this study. That count read ten studies only in part, and it missed `outcome-floor-targeting` for that reason. The ten are read again for 400 seconds a loop, eight times as long. All ten are read in every cell. The first nine are `outcome-floor-targeting`, `hazard-mtp`, `cumulative-bound-rate`, `vector-mtp`, `mtp-policy-variance`, `hazard-time-varying`, `longitudinal-calibration`, `inverse-weight-calibration-longitudinal` and `few-cluster-floor-tmle`. One flagged fit came up, in the last. All its draws were then searched ([floor_tmle.py](probes/floors/floor_tmle.py)): 474 of 152,000 have an arm where nobody or everybody has the event, at 4 to 11 clusters. Every one of the 335 fitted shows no interval, before and after, because the estimate is 0 or 1. It stands. The tenth, `long-horizon-categorical-ltmle`, needed more time: all 27 cells are read with 306 fits, and none is flagged. No further study needs a refit.

**The committed study.** Its artifacts stay. `recorded-before.md` names X337 beside X340, X355 and this row. The tables of the study's page, the lookup in the reference and the guide say that most entries read 40 until a study verifies a lower one for this version. The sentence that no passing cell can fail is gone.

**The rest of the static entries** are not needed for this row. Measuring them costs about 900 CPU-hours and gives no estimate a supported label. It is a row of its own if someone wants the numbers.

## 6. Plots and assessment

No new estimator, engine, target, option, status or support key. `KINDS` and the plot result matrix gain nothing. Forest plots, curves, `summary()`, `to_frame()`, `contrast()`, `refute()` and the sensitivity bounds read `std_error` or the loadings and need no change; T4 covers the frame. `refute()`, the sensitivity readings and the remainder of the stopping rule (`residual_se`, `fluctuation/_score.py:928`) read the wider standard error, so their printed numbers move. None of them sets a status, and an existing test requires `refute()` to read it. The boundary-node diagnostics plot (`plotting/_diagnostics.py`) shows units and bound: unchanged.

## 7. Docs

- `longitudinal-tmle.md:1327-1381`: the bound, what it claims, its limits, the new study beside the old one.
- `inference.md:3104` and `:1590`; `architecture-invariants.md:402`; `hard-stop-review.md:129`; `scope-and-refusals.md:153`: the words "node variance" where they state the formula.
- `boundary-node-ltmle.md`: the note. A new evidence page, its row in the validation grid and in `index.md`, and an entry in `_exempt.py`: the study licenses no row.
- `hazard-multinode.md:435`: the sentence on held cells links to the new study.
- `roadmap.md` F31: the reach of the claim. `roadmap.md:489` and `:643`, the owner `X54-supplement-width`: the bound is now on the error, and a new version of the study would read a wider SE ratio.
- `user-guide/inference.md`: one sentence on why such an interval is wide.
- `inference.md` and `longitudinal-tmle.md`, the rule for unseen histories: it reads the standard error with the shipped node variance, and why.
- The release note: the wider intervals, and that no label or status changes.

## 8. Order of work and neighbours

| row | where it meets X353 | order |
| --- | --- | --- |
| X337, X343, X347, X355 | merged. X347 builds its own cells at a follower limit and X355 withholds intervals for unseen histories: sections 1 and 2.2 | none |
| [X345](https://github.com/esbraun/cleverly-beta-plans/blob/8fef39ef9ea0cf538f874fcb1f5d1d7edc37ac8a/rows/X345/plan.md) | is being built. It splits the last node of a mixed regimen on the iterated path into a cell per level, and withholds a level with five units or fewer because the shipped term fails there (29 of 114) | either order. The second to land gives the cells per level the weight and the mass at the level. X345's reason for the floor is then open and can be probed again; nothing in this row lifts it |
| [X334](../X334/plan.md) | reuses `hazard_bound` and the record `NodeVariance`, and takes the larger of its part and this one. It bounds the hidden error with cuts by the weight, formed with the bounded chance and with the chance before the bound, because one event among a few rows in front can hide a part. An event-free cell shows no event, so that cannot happen here. X334 is on hold | either order. The second to land reuses the first one's cuts and passes its own order. `hazard_bound` keeps its meaning. If X334 adds a variance of its own, `decision_variance` leaves it out as well |

Steps: first the count of flagged fits in the studies not yet replayed (section 5), with the prototype; then tests T1 and T2 with the code, then T3 to T9; the paired check of `boundary-node-ltmle`; the implementation review and the independent review; the study; the docs review; the merge. X353 waits for no other row.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Should an estimate with a cell of five units or fewer, read `experimental`? | Not in this row. The study measures these samples, and a cell can hold 1% of an estimate. X357 decides the label for a policy that rests on few followers |
| 2. Should the bound use the t quantile of a clustered fit? | No. The interval multiplies by the t quantile, which is larger, so it reaches further than needed |
