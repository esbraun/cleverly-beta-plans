# X353 plan: bound the hidden error of a node with few followers and no event

Rev 6, 2026-12-28. Four plan reviews ([first](plan-review.md), [second](plan-review-2.md), [third](plan-review-3.md), [fourth](plan-review-4.md)) and the [independent challenge](independent-plan-review.md) with its [check](independent-plan-review-check.md) are answered. The last section of each review, and of the check, says how.

Code is cited at cleverly-tmle `e5b8b2c1` (main). `hazard`, `sequential` and `estimator` are the modules of `src/cleverly/longitudinal/`, and `node_variance` is `src/cleverly/inference/node_variance.py`. Numbers are in [probes/results.md](probes/results.md).

**In short.** When no follower at a node has the event, `LTMLE` adds a variance to the interval for what the data cannot show. For five followers or fewer the formula is wrong: with one follower it adds almost nothing. A policy that gives weight to a rarely taken treatment reaches this under the label `supported`. There the 95% interval covered .56 with one such follower, .82 with two and .87 with three. It also fails with 50 followers when a few of them carry most of the policy's weight: .28 in the case the plan review found. This row makes the added variance large enough that the interval reaches the largest error the node can hide, as far as the fitted treatment chances are right. The label and the estimate stay the same. One thing is lost: an estimate that newly gets such a variance, because a path has nobody left, leaves the simultaneous band and the covariance matrix.

## 0. Sources read

| source | what it gives |
| --- | --- |
| `node_variance`, module text; `longitudinal-tmle.md:1306-1381`, "A node with no event" | the shipped bound, its derivation and what it claims |
| `docs/technical-reference/method-evidence/boundary-node-ltmle.md` | the registered study of the bound: hazards near .08, static plans |
| [X334's plan](../X334/plan.md) rev 5, section 2, "the reach" | the same idea for a contrast of two policies: bound the hidden error, not the hidden variance |
| [X345's plan](../X345/plan.md) section 2.2a; [X347's plan](../../archive/closed/2026-12-29-X347.md) sections 2.2 and 3; [X343's plan](../../archive/closed/2026-12-29-X343.md) section 1 | the neighbours (section 8) |

No paper was read. The bound is the exact binomial limit for zero events, and the rest is arithmetic on it. The plan claims no limit theorem beyond the shipped one.

## 1. Scope

**Ships**, for every fit inside the reach of the supplement (`estimator:11957`, `_boundary_reach` returns `None`): the iterated mean and the hazard walk of `LTMLE`, and `SurvivalDRTMLE(guard=())`, which runs the second.

1. The added variance of an event-free cell is at least the square of its hidden error over z (section 2.2).
2. The count m is the number of units that carry the regimen's weight in the cell. Today it is every unit at risk with that treatment, also those who do not follow the regimen.
3. The count and the hidden error are read again above each size of the weight, so that many followers of little weight cannot stand in for a few of large weight. This holds for policies, rules and static plans.
4. The hidden error reads the share of the plug-in that rests on the cell, not the clever weights alone.
5. On the hazard walk, a treatment path or level that the policy uses and on which no follower is left at risk becomes a cell without followers. Its hidden error is its whole share. Today it adds nothing and is not named.
6. The mirror case, a cell in which everyone has the event, takes the same rule.
7. With `id=`, the hidden error is also read by cluster, above each size of a cluster's total weight, because patients of one site can share one fate.

**Changes for a user.** Intervals with an event-free cell get wider. For equal weights the added standard error grows by a factor of 3.2 with one unit, 1.7 with two, 1.4 with three, 1.2 with five, 1.08 with ten, 1.03 with 20 and 1 from 50 on. Where the weights differ it grows at any number of followers, because the heaviest few are read on their own: with equal hazards and smoothly varying weights by 1.07 to 1.18 in the median, and by 1.3 to 1.7 at the 95% point, for 5 to 200 units. It also grows where the clever weights understate the cell's share and where a path has no follower left. No interval gets narrower. In the pilots of section 5 the intervals of all samples are on average 1.1 to 1.7 times as long as today. Where a sample is flagged, the standard error grows in the median by 1.1 to 1.5 times in the six cells with equal weights (up to 3.8 at the 95% point), 2.5 in `unequal` and 4.0 in `swapped`, where today's interval covers .66 and .005. In `boundary-node-ltmle`, static plans of 200 rows with 11% to 49% of samples flagged, the mean standard error grows by 2% (never treated) and 29% (always treated), although today's intervals already cover there. That is the price of a bound that does not know whether the heaviest rows are at risk. With clusters of unequal size it also grows where outcomes inside a cluster are independent. No estimate, label or status changes.

**What stops working for a sample with an empty path (item 5).** Its estimates at and after that node, and their contrasts, get an added variance where they had none. The package treats them as it treats every estimate beside an event-free cell today:

- `result.covariance()` raises when its selection, by default the whole result, holds such an estimate. The message names it. `contrast()` works;
- the simultaneous band leaves the estimate out;
- the bootstrap interval of the estimate reads as a diagnostic.

The refusal is right. The added part bounds an error and is no quadratic form, so no matrix can hold it, and today's matrix and band leave out the whole hidden share without a word. In the pilots 0% to 6% of samples are newly affected at horizon 3. In 65% to 100% of the samples of six cells it is so today already, because of an event-free cell.

**Out of scope**

- Fits outside the reach of the supplement. They withhold the interval already.
- A cell with one or two events, and a stratum of a rule whose few followers have no event while others with the same treatment do. No cell is event-free there. Such fits read `supported` with coverage of .62 to .91 in the probes, because the count behind the sparse label is taken over all followers of a policy. That is a defect of the label and not of this variance: [X357](../X357/scope.md).
- Regimens whose followers have no event at all: X347.
- A policy that asks for a level that no unit at risk received after a history: [X355](https://github.com/esbraun/cleverly-beta-plans/blob/a5053a9bb8f22cd39f1a378d07d744b75e363d2b/rows/X355/plan.md) refuses that fit when at least 10 units would get it. Under 10 the fit stands, and item 5 gives its interval the hidden share.
- The labels. The `G62` rows measured no draw with an event-free cell (`refuse_held_cells`, `tests/studies/canonical_hazard_multinode.py:474`). The study of section 5 is the first evidence for such draws under a policy.

**Refused.** No new refusal is written. The covariance matrix refuses in more samples: see above.

## 2. Theory

The estimand, identification, estimate and influence curve do not change. **Linear-remainder verdict: not affected.** No reduced regression is fitted.

### 2.1 The defect

A cell is a node, a treatment level (or treatment path) and the units at risk there. Suppose none of its m units has the event. Its residuals are 0, so the curve holds nothing for it. The supplement adds, for row i of the cell, the coefficient squared times

$$s^2 = \hat h(1-\hat h), \qquad \hat h = 1-(\alpha/2)^{1/m}.$$

The largest variance of a yes/no outcome whose risk is at most $\hat h$ is $\hat h(1-\hat h)$ only for $\hat h \le 1/2$. For m of 5 or less it is 1/4, and the shipped term is too small: .024 with one unit.

There is a second gap, and it does not end at five units. The fit holds the hazard of the cell at 0. If the true hazard is d, the estimate is off by d times the share of the plug-in that rests on the cell. This is an error in one direction, not a spread around the truth. With m units of equal weight and total share M, the interval of the cell alone reaches $z M \sqrt{p(1-p)/m}$ and the error at the limit is $\hat h M$. The first is shorter for 2 to 45 units, even with the right variance: by 18% for two and 7% for ten.

### 2.2 The rule

For level fit r and a flagged cell at node t let

- $C_i$ be the weighted clever covariate of row i, and $C_u$ its sum over the rows of unit u in the cell;
- $\omega_i$ be the **weight at the plan**: the clever weight that the regimen would give row i if the row were in the cell, with the observation weight, and with the treatment chance **before `g_bounds` and `ratio_trim=`**. On the hazard walk it is $w_i\sum_s q_{is}/g_{is}$ over the slots s with the cell's key, where $g$ is the fitted chance of the treatments and of staying observed through t. On the iterated mean it is $w_i$ times the cumulative numerator over `cumulative_unbounded` at t. Rows with a chance of 0 and a positive policy probability form the first group, above every finite weight. A slot with policy probability 0 adds 0. Every row at risk has $\omega_i$, also one that does not follow. It sets the order of the cuts and nothing else: $C_i$ keeps the bounded chance. Three places take 1 for every row, so they have one cut. The first is a modified treatment policy, also with a categorical dose: its walk holds the ratio at the observed dose and not at the policy's dose. The second is a plan with `ratio_trim=` on the iterated mean: its chance before the bound is already trimmed, for followers only. The third is a node of the iterated mean at which the plan draws its treatment: its cell mixes the levels, until X345 gives it a cell per level;
- $M_i$ be the **plug-in mass** of row i, over all rows of the sample: $w_i$ times the regimen's probability of the cell's level or path for the row, times the fitted probability of being event-free before node t under the regimen, with the weights scaled to mean 1.

For a cut c, let $m(c)$ be the number of units with a row in the cell that has $C_i \ne 0$ and $\omega_i \ge c$, let $\hat h(m) = 1-(\alpha/2)^{1/m}$ with $\hat h(0) = 1$, and

$$R = \max_c\; \hat h(m(c))\, \max\Big( n^{-1}\!\!\sum_{\omega_i \ge c} M_i,\;\; n^{-1}\!\!\sum_{\text{cell},\, \omega_i \ge c} |C_i| \Big).$$

The cuts are the distinct values of $\omega_i$ over all rows with mass or a follower, rounded to nine significant digits, each on its own and never against the largest one, so the last cut is the whole cell. With equal weights there is one cut.

**With clusters** a second set of cuts is added when some unit has more than one row with $C_i \ne 0$ in the cell. It orders the units by their total $|C_u|$, with the units that carry a nonzero total as rows and $|C_u|$ as mass:

$$R_{\text{cl}} = \max_c\; \hat h\big(\#\{u : |C_u| \ge c\}\big)\; n^{-1}\!\!\sum_{|C_u| \ge c} |C_u| .$$

R is then the larger of the two. The cluster cuts are rounded in the same way. When each cluster has one row in the cell they are not used, so `id=` with one row for each value gives the numbers of a fit without it.

The unit loadings of the cell are $\ell_u = \kappa\, k \sqrt{p(1-p)}\,|C_u|$. Here $p = \min(\hat h(m),1/2)$ at the full count m, k is the number of dropped residuals as today, and $\kappa \ge 1$ is the smallest number with

$$z\, n^{-1}\Big(\sum_u \ell_u^2\Big)^{1/2} \;\ge\; R .$$

z is the normal quantile of the fit's alpha. A cell without a follower has $\ell_u$ equal over all units of positive weight, scaled to reach R. The even loading reaches R alone. In a sum over cells it never subtracts, because the inner product of two nonnegative loadings is not negative. Everything after the loadings stays: they add over the cells of a node, over levels with the absolute gradient, over nodes inside a cluster, and in squares over nodes for independent rows (`NodeLoadings.bound`).

**Cells without a follower.** On the hazard walk, take the keys (level or path) that the regimen gives mass at node t and for which no row at risk has $C_i \ne 0$. The mass must be positive: after a node held at 1 it is 0. A row of the same path that the policy gives weight 0 is not a follower, so an event of such a row does not remove the cell. If such rows show no event, the shipped code already makes a cell of the key. That cell is dropped, so that the path counts once. All such keys of a node that were not already without a follower at an earlier node form one cell with m = 0 and one cut. A key whose path was empty before is not counted again: the first cell already holds the largest error of the whole later path, because the risk after node t lies in [0, 1].

**A flagged node whose cells are all without mass.** This happens when only rows of observation weight 0 are sent to a level, as in a subset analysis through `weights=`. The shipped cells have no follower and no mass, so the rule above would drop them and add none, and a fit that works today would fail an internal assertion (`sequential:5145`). When a regimen would be left without a cell at the horizon, its shipped cells therefore stay, with reach 0 and loading 0. The numbers are today's.

**Why the order by weight.** Write the hidden error as a sum over groups of rows, $\sum_j \mu_j d_j$, with $d_j$ the hidden hazard of group j and $\mu_j$ its mass. The number of its rows that are at risk in the cell is about $n\mu_j/\omega_j$. "No event" therefore limits $\sum_j n\mu_j d_j/\omega_j$, to $\log(2/\alpha)$ at level $\alpha/2$ when the cell is large. The error is at most the weight of the heaviest group that holds risk times that sum. A cut that ends at that group has mass at least its weight times $m(c)/n$, so its reach is at least $\omega\, m(c)\hat h(m(c))/n$, and $m\hat h(m)$ tends to $\log(2/\alpha)$. So the largest cut bounds the error for every pattern of hazards, when the heaviest group that holds risk has many units in the cell. A group under `g_bounds` has fewer rows than $n\mu_j$ over its bounded weight. That is why the order needs the chance before the bound: two groups under the bound would otherwise share one cut. An order by the policy's share, rev 2 of this plan, does not have this property: many followers of large share and no risk hid a few of small share and all the risk, and flagged intervals covered 0 of 64.

For few units, take one cut whose rows share one hidden hazard $d = \sum_j d_j$ over the causes. The chance that none of the m units shows any event is $(1-d)^m$, so $d \le \hat h(m)$ except with probability $\alpha/2$. The risk of one cause by horizon t changes with its own hazard at node k by the survival before k times a factor in [0, 1], and with a competing hazard by minus such a term. So the error is at most $\hat h(m)$ times the mass, whatever the number of causes. That is why k is not in the bound on the error. A cell held at 1 is the mirror image: the sum of the hazards is at least $1-\hat h$. With clusters, the chance that a cluster shows no event is at most 1 minus the largest hazard $d_u$ among its rows, as shipped, whatever the dependence inside it.

**Why cuts by cluster total.** The argument of the order by weight counts rows, and that is false when rows of one cluster share a fate: 25 sites of 20 patients that fail together with hazard .10, beside 475 single patients without risk, show no event with probability .072. The error is then .051 and the cuts by row reach .018. Read the argument with the cluster as the unit. Its share of the error is at most $|C_u|d_u/n$, and "no event" limits $\sum_u d_u$ to $\log(2/\alpha)$ when there are many clusters. A cut at the heaviest cluster that holds risk has mass at least its total times the number of clusters above it. So the largest cut bounds the error for every pattern of hazards and any dependence inside clusters. On 12,075 random laws whose clusters fail together ([cluster_laws.py](probes/cluster_laws.py): two to four groups, 3 to 500 clusters each, 1 to 60 rows a cluster, equal or unequal weights) the cuts by row alone miss more than .03 of the time in 502 and at worst .77. With the cluster cuts no law misses more than .025. The reach grows by a factor of 1.15 in the median and 4.5 at the 95% point. The cluster cuts read the clever weights and not the plug-in mass, so where these differ (`g_bounds`, an empty path) the row cuts carry the difference and count rows there.

**What it claims.** On the scale of the risk, for one hidden cell beside a known rest, with a known mass and with true treatment chances, the error exceeds R with probability at most $\alpha/2$ when the rows of the cell share one hidden hazard, at any m, and approximately for any hazards, when the heaviest group that holds risk has many units. With clusters the same holds with the cluster as the unit. Otherwise (a heavy group of few units beside many light ones, with unlike hazards) the claim rests on the simulations below. There the error can exceed R often but by little: with .2 treated rows expected at a hazard of .95 beside 100 light ones, R falls short in half of the samples, by at most 5%. In a grid of 3,619 such laws 175 miss more than 3% of the time, and 14 of these by more than a quarter of R (review 3). With several cells the squares are added, and the hidden errors could add in full; a bound for the joint error was tried and changed nothing (section 2.3).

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

**Limits, stated in the docs.** (a) The weights are fitted. Where the treatment model gives a thin stratum too large a chance of treatment, the order is wrong and the rule adds nothing. On the law of `swapped` with a treatment model that ignores the covariate, flagged intervals at horizon 1 cover .00 today and with the rule (38 of 200 samples, right outcome model). Samples without a flagged cell cover .49 there. (b) The mass is estimated, on both algorithms, from the followers of earlier nodes, and the reach can fall short when they had more events than expected. Example on the iterated mean: 1,000 rows, a chance of treatment of .02, survival of .5 to visit 2 and a hazard of .30 there. No event comes with an error above R in 3.6% of samples, against an allowance of 2.5%. The interval also holds the variance of visit 1, so all samples cover .943 today, .944 with the rule and .945 with the true mass, and the 4.9% flagged ones .910, .927 and .952 ([iterated.py](evidence-review/iterated.py)). (c) The bound is built at the fit's alpha and stays when the interval is read at another level, as today. (d) A modified treatment policy has one cut, and so have a trimmed plan on the iterated mean and a node of the iterated mean at which the plan draws. (e) The rule does not repair truncation. With treated chances of .04 and .004 under `g_bounds=.05` samples without a flagged cell cover .33, .40 and .74, and all samples .41, .60 and .89 at the three horizons (today .29, .38, .66). (f) Outside the reach of the supplement a cell without a follower is not named. (g) The claim is on the scale of the risk. The shipped interval of a risk is on the logit scale, where the side toward 1/2 is longer and the other shorter. A cell held at 1 needs the shorter side: in `rare_high` at horizon 1, 12 flagged intervals of 1,000 samples missed there and 7 would on the plain scale. Both are inside the allowance.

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
| a path or level with mass and no follower left at risk | covered on the hazard walk, held and several nodes: T9 and results, section 5. On the iterated mean the cell is the whole node, and an empty node is refused |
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
   | bootstrap, simultaneous band, `result.covariance()` | their code does not change. They read whether an estimate has an added variance, so an estimate with an empty path now reads as a diagnostic, leaves the band and makes the matrix refuse (section 1). T9 |
   | rows of weight 0 as the only rows of a level | covered: the shipped cells stay with reach 0. T5 |
   | `node_bounds` | a node whose bound excludes the limit is not held, so it has no cell. Unchanged. T7 pins it |
   | saved results | the record holds the loadings. No compatibility is kept |
   | replays at other bounds | go through `boundary_loadings` again. T6 |
   | `msm=`, repeats, isotonic, `SDR`, `IPSI`, learned rules, later covariates | untouched: outside the reach |
   | unconverged fits | the same rule on the same state |

3. **Which input would break the rule?**
   - A rule whose followers in a cell are few while others with the same treatment are many. Today m counts all of them. The rule counts the followers.
   - A regimen that gives weight to a level at a node where only rows with weight 0 for it are at risk: m is 0 and the bound is the whole mass.
   - **A policy whose share depends on a covariate, and the few followers that carry the estimate are hidden among many.** Flagged estimates at horizon 1, 1,000 samples each: with the large weight on the large share (cell `unequal`) today covers .66 and the rule 1.00. With the large weight on the small share (cell `swapped`; a treatment given often where it works and rarely elsewhere) today covers .005 and the rule 1.00. Cells there have about 60 and 300 followers. At horizons 2 and 3 the flagged estimates of `swapped` cover 1.00 and .94 (today .79 and .83), and those of `unequal` .95 and .88 (today .79 and .74). Estimates without a flagged cell cover .67 to .89 on these laws, because one or two events carry them. That is X357's subject.
   - **A path held only by units that the policy gives weight 0.** Policy share .2 when W is 1 and 0 when W is 0, 200 samples of 2,000 rows: when no follower is left, today covers .22 and .52 at horizons 2 and 3 (18 and 60 samples), and the rule .94 and .78. The rest cover .80 to .82.
   - **Paths without a follower left**, a treatment held over three visits with a level that .6% took, 150 samples of 1,000 rows: 1.00 today and with the rule in the 8 samples with an empty path at horizon 3, and .74 and .94 in the 119 with an event-free cell. With several treatment nodes, samples with an empty path at horizon 3 cover .63 to 1.00 today and .86 to 1.00 with the rule (13 to 81 of 1,000 samples a cell; results, section 5).
   - Very small cells in which the units left at a late node depend on earlier events. With one unit coverage stays at .80 on the law with a policy share of .05, where the error of the earlier nodes dominates.
   - Three rows and hazards of .5 and .3: .891 in the emulator, from few events.
   - A mean above 1/2 on the logit scale, where the upper side is shorter: at a rest of .8 the lowest coverage is .894, the same as on the plain scale.
4. **What ends the row?** The study's gate on flagged draws fails on a law of section 5 although the implementation is right. Then a new plan decides whether to withhold the intervals of such cells. The row also stops if a registered study's gated verdict would turn (section 5).

## 3. Code

| # | file | change |
| --- | --- | --- |
| 1 | `sequential:825` `BoundaryCell` | two new fields without defaults: `order` and `mass`, the vectors $\omega_i$ and $M_i$ over all rows. They are stored with the cell, as `rows` is today, because `boundary_loadings` needs them with the clusters and the alpha, also in a replay. A constant is stored as a scalar. Horizons that read one state share `order`, and `mass`, which do not depend on the horizon there |
| 2 | `hazard:951`, `:982` `boundary_cells`, `_multinode_boundary_cells` | take the survival before each node from the reported state and compute $\omega_i$ and $M_i$ over the slots that carry the cell's key, with `q[regimen]`, the reciprocal of the chance before the bound, in the layout of `inverse` (`(n, T, U)`, so every row has it), and the observation weights. `cumulative_with_unbounded` returns that chance beside the bounded one (`estimator:4785`); `HazardInputs` gets it as a new field, built only when a cell exists. `target_regimens` empties its chance columns before the walk, so the raw ones must be kept for it. A weighted walk (every modified treatment policy) takes 1 for $\omega_i$. One pass per cell over the rows. Drop every shipped cell that has no follower, then append the joint cell without a follower, for the held keys, the paths, and the slot keys of a held mixed dose (`(n, T, U)` keys; the prototype has no branch for these when the dose is held). If no cell is left at a horizon with a flagged node, keep the shipped cells with mass 0. `constant_nodes` does not change: outside the reach it decides which intervals are withheld |
| 3 | `hazard:4851` `_Report`; built at `:4824`, `:4845`, `:5230` | carries the boundary cells of each regimen, built where the state is at hand, so that the state itself is not kept. `_cell_fits` (`:5039`) passes them on. |
| 4 | `sequential:5128` `boundary_cells` | the mass of section 2.2 for an iterated-mean cell, from the step before, and $\omega_i$ from `cumulative_numerator` and `cumulative_unbounded` of the fit at the cell's node, or 1 at a node that draws |
| 5 | `node_variance` | a function `cell_reach(units, order, mass, coefficient, alpha)` that returns R, in one sort by the rounded weight. The order is an argument. `hazard_bound` stays, and accepts no m of 0; the function handles it. [X334](../X334/plan.md)'s `hidden_variance` has cuts by a weight too, with the bounded chance (its section 2), plus parts for groups that show some events. Whichever row lands second reuses the first one's cuts. The module text gets the new derivation and drops "at most $\hat h(1-\hat h)$" |
| 6 | `sequential:5178` `boundary_loadings` | count the units with a nonzero coefficient, call `cell_reach` a second time on the cluster totals when a cluster has more than one such row, take the larger R, apply $\kappa$ cell by cell, spread evenly over the units when a cell has no follower. `BoundaryNode` gains `reach`, R on the estimate's scale |
| 7 | `estimator:6824` `_warn_boundary_nodes`, `_inference_status.py:1931` | "bounds the error that the node can hide" in place of "adds the node's variance". The warning lists the reach beside the units, and says "nobody left" for a cell without a follower |
| 8 | the docstrings of `boundary_coefficient`, `boundary_loadings`, `NodeLoadings`, `boundary_node_parameters` (`estimator:6856`) | the new rule. The last one and the warning say "read as a constant 0 or 1", which is not true of a cell without a follower |

The prototype of this revision is [proto6.py](probes/proto6.py). It is [proto5.py](evidence-review/proto5.py) of the check, which holds the cluster cuts and the kept cell, with one condition added: the cluster cuts need a cluster with two rows in the cell. It patches lines 2 to 6 at run time. The files `proto.py` to `proto4.py` in `probes/` are those of the earlier revisions. On 540 estimates of three pilot laws `proto4.py` and `proto5.py` agree to the last bit. The prototype is for probes only.

## 4. Tests

In `tests/unit/test_boundary_node_variance.py` unless named.

| test | witness | fails when |
| --- | --- | --- |
| T1 the bound | units 1 to 6, 20, 50 and 200 with one weight: z times the added SE is at least the hidden error, equal to it when $\kappa > 1$, and equal to the shipped form at 200. Then, by hand, two groups: 3 units of large weight beside 100 of small, once with the large weight on the large share and once on the small share; and a group with mass but no follower. Two groups whose treatment chances both lie under `g_bounds`, with all risk in the rarer one. Then a third group with a fitted chance of 0 beside two groups of unlike weight. Last, two groups that the policy share orders against the chance: 9,800 rows with g .01 and q .001, 98 of them following, and 200 with g .02 and q .2, 4 following, hazard .4 in the second: R is .0024 and the error .0016. In every case with two groups the reach is also **equal** to a hand-computed R where $\kappa > 1$, so an inflated reach fails | the bounded chance in the order; rounding against the largest weight, which merges all finite ones; $\hat h(1-\hat h)$ in place of the capped form; $\kappa$ fixed at 1; one cut (rev 1); cuts by share (rev 2); cuts over the followers only, which skip the empty group; **the order $1/g$, without the policy's share, which reaches .0007 in the last case** |
| T2 the mass | a three-node policy fit and a held three-level fit with saturated learners: set the held hazard of one cell to d in the reported state, recompute the plug-in, and compare the change with $d M_c$. At the last node they agree to 1e-10. At an earlier node the change is no larger. Both algorithms, a cell held at 1, two causes held at 0 together, a continuous dose, and `ratio_trim=` | the mass of the wrong level; the observed slot in place of the policy slots; survival through the node in place of before it; q left out; k in the bound |
| T3 iterated mean | static, dynamic, stochastic and cross-fitted fits with a thin event-free node: the mass and m against a hand count, and one cut under `ratio_trim=`. The law of limit (b) by hand: with 8 survivors and a treated chance of .02 in 1,000 rows, the mass is .4 and R is .1478 | the last weights in place of those before; count rows that do not follow |
| T4 readers | difference, ratio, restricted mean: the added variance equals the closed form from the cells | the factor applied after the sum over levels |
| T5 units | clusters with two thin cells, observation weights, rows of weight 0, a rule with 3 followers among 40 rows of the level, and a level with rows but no follower, beside rows of weight 0. 25 clusters of 20 beside 475 single rows: R is $\hat h(25)\cdot 500/975 = .0704$ against an error of .0513. The same data with one row for each cluster: the numbers of a fit without `id=`. A policy that treats only when W is 1, with weight 0 for all those rows: the fit works and returns today's numbers | count rows for clusters; count all rows of the level; skip a cell with no follower; load rows of weight 0; **cuts by rows only**, which reach .0176; cluster cuts used when every cluster has one row; the shipped cells dropped with nothing in their place |
| T6 variance routes | replicate weights, jackknife, a replay at other bounds: each adds the new part | any of them keeps the old one |
| T7 no change | a fit without an event-free cell, and one whose bound excludes the limit: bit-identical numbers | the rule reads a cell that is not held |
| T8 never narrower | 200 random fits: the added variance is at least the shipped one, with cells of 1 to 5 units and unequal weights among them | a $\kappa$ allowed under 1; $\hat h(1-\hat h)$ past 1/2 without $\kappa$ |
| T9 no follower left | a three-node policy, a held three-level policy and a held mixed dose in which the last follower of a path is censored after node 1: the added SE times z is the path's mass, the warning names the node, the next node adds nothing, and a contrast with another level carries it. Then the same with one row on the path to which the policy gives weight 0, with and without an event: the same reach both times. With all followers of node 1 having the event (held at 1): no second cell, because the mass is 0. For the affected estimate `result.covariance()` raises and names it, the band leaves it out and keeps the others, the bootstrap interval reads as a diagnostic, and `contrast()` returns the wider interval | no cell for the empty path; a key set by rows in place of followers; the shipped cell of rows without weight kept beside the joint one; a second cell at the next node; a cell for a path without mass; the loading on no unit; an added variance that does not mark the estimate |

T8 holds because fewer units give a larger $\hat h$, and $p(1-p)$ grows with $\hat h$ up to 1/2.

The existing tests that rebuild the shipped formula (`_loading` and its callers, and `test_a_continuous_dose_policy_reads_the_shared_cell_of_its_slots`) take the new formula from an independent helper in the test file.

## 5. Studies

**New: `thin-node-supplement`.** The law of [laws3.py](probes/laws3.py): three treatment nodes, 2,000 rows, a policy that draws at node 1 and then keeps the arm, 3% dropout a visit, correct logistic learners, `g_bounds=1e-3` as in `hazard-multinode`. The target is the risk under the policy. Each cell has its own seed stream, and today's form and the new one are read off the same fit. "Flagged" is a sample with an event-free cell or an empty path. Pilot: 1,000 fits a cell ([results](probes/results.md), section 7).

| cell | share treated, policy share, hazard among the treated | horizon | role | flagged | covers there today | new | all samples, new |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| `primary` | .004, .05, .3 | 3 | primary | .68 | .930 | .972 | .972 |
| `rare` | .003, .2, .4 | 3 | gated | .82 | .735 | .957 | .960 |
| `rare_mid` | .003, .15, .25 | 3 | gated | .82 | .845 | .943 | .929 |
| `rare_high` | .003, .15, .5 | 3 | gated | .87 | .852 | .979 | .980 |
| `rare_low` | .003, .2, .05 | 3 | gated | .99 | .973 | .991 | .989 |
| `rare_zero` | .003, .2, 0 | 3 | gated | 1.00 | 1.000 | 1.000 | 1.000 |
| `unequal` | W = 1: .004, .3, .3. W = 0: .06, .003, .002 | 1 | gated | .29 | .663 | 1.000 | .910 |
| `swapped` | W = 1: .3, .6, 0. W = 0: .004, .15, .4 | 1 | gated | .20 | .005 | 1.000 | .909 |
| `static_late` | always treated. W = 1: .3 treated, hazard .15, 0, 0 by visit. W = 0: .004, hazard .02, .4, .4 | 2 | gated | .29 | .255 | 1.000 | .899 |

- **`static_late` shows what a static plan gains.** Static plans are the most common use, and they pay for the rule in `boundary-node-ltmle`. Its thin stratum has little risk at visit 1 and much at visit 2. A flagged cell there holds about 220 followers, a few of them from the thin stratum. Most flagged estimates read `experimental`: 314 of 368 in the pilot and the check's 300 fits together. The page says so. The 54 `supported` ones cover .06 today and .96 with the rule. Horizon 2 is gated. At horizon 3 the flagged samples cover .67 today and .88 with the rule, and the others .75, which is X357's subject.
- **Which horizon is gated.** Horizon 3 in the cells with equal weights, because it is the target of the fit and has the most flagged samples, among them the empty paths. Horizon 1 in `unequal` and `swapped`: their other horizons rest on about one event among the few followers that matter, and samples without a flagged cell cover .67 to .84 there. That would test X357 and not this rule. All three horizons are published for every cell. At horizon 1 flagged samples cover less in `rare_high` (.88) and `rare` (.91), because a sample that shows no event at a hazard of .4 or .5 is itself an unlucky one; over all samples these misses are 1% (results, section 7).
- **The primary's legs**, on all samples: the harness's three. Bias within a quarter of the SD, the exact 99% lower end of coverage at least .90, and the SE ratio within .80 to 1.20. The pilot reads -.02, .972 and 1.11.
- **The gated cells' leg**, on flagged samples: the same floor of .90 for coverage. The bias over all samples is published and not gated, because the row does not change an estimate: it is at most .05 SD in every cell but `unequal` (-.18), `swapped` (-.09) and `static_late` (-.24). The SE ratio is published and not gated, because the added part bounds an error and is wide by design (1.0 to 2.6 over all samples, and more when the true hazard is 0).
- **The gain.** For `rare`, `rare_mid`, `rare_high`, `unequal`, `swapped` and `static_late` the exact 99% McNemar lower end of the paired gain over today's form is above 0. In the pilot every discordant sample is covered by the new form alone (80 to 219 of 1,000 samples).
- **Negative controls**, each with its coverage's exact 99% upper end under .90 on flagged samples: today's form in `rare`, `rare_mid`, `unequal`, `swapped` and `static_late`; one cut (rev 1) in `unequal`, where it covers .667 (147 flagged samples); and cuts by share (rev 2) in `swapped`, where it covers .000 (56 flagged samples). `rare_high` has no control.
- **Lost fits.** At a treated share of .003 nobody is treated in about .25% of samples, and the fit is refused. The pilot lost 0 to 6 of 1,000. The harness's bound of .01 stands.
- **Size.** 2,400 fits a cell. [joint6.py](probes/joint6.py) resamples the pilots of all nine gated cells with every leg, and carries the pilot's own error: the whole study passes with probability .94. The weakest legs are the primary's SE ratio (.946), and in `rare_mid` the floor (.994) and the control (.996). The others pass in every resample. Those chances are for the gates under a right implementation; a primary that misses its SE ratio by Monte Carlo error is read as the harness reads any such miss.
- **Two cells are published and not gated**, 1,000 fits each. `static`: always treated, 30% and .4% treated by W, hazards 0 and .4, horizons 2 and 3. In a pilot of 500 fits (seed 83), over all reported estimates, flagged samples cover .72 and .58 today and .81 and .71 with the rule, and samples without a flagged cell .66 and .44. (For `supported` estimates only: .46 and .39, .47 and .49, .81 and .49.) An estimate that the package withholds counts as neither, and its share is published. The samples without a flagged cell cover too little, so a gate would read X357's subject. For static plans the evidence is `static_late` and the table of 2.2 with known chances. The SE ratios of static plans are published and have no gate, because the bound is wide by design. `wrong_treatment_model`: the law of `swapped` with a treatment model without W, to show limit (a).
- **Published, not gated.** Coverage over all samples of the gated cells, by units in the smallest cell and by empty path, and the length over the interval with the true hazards. X357 owns samples without a flagged cell.
- **Red reading.** A failed coverage gate stops the row (2a.4). A failed control or gain means the law no longer shows the defect, and the row stops for a new design.
- **Comparator.** None: no package has such a supplement.
- **Cost.** 23,600 fits at about .6 CPU-seconds: about 4 CPU-hours. It runs in the cloud.

**Registered studies on the changed path.** Replaying the committed seeds (results, section 8) found flagged cells in `boundary-node-ltmle` and `few-cluster-longitudinal-designs` only.

| study | class | reason |
| --- | --- | --- |
| `boundary-node-ltmle` | stands | every coverage gate and the paired gain can only rise, because no interval narrows. In 300 paired fits of `interior_n200` the primary row `never` covers .923 today and .927 with the rule, and its SE ratio moves from .956 to .980, inside the band. The two SE-ratio legs that are red by declaration stay red and move further out: the always risk from 1.36 to 1.75 and the contrast from 1.22 to 1.51. Its oracle arm reads an empty cell as 0; an iterated mean has none |
| `hazard-multinode` | stands | a sample with a flagged cell is a lost replicate: 4 of 8,000 in its pilot, against an allowance of 80. Empty paths now count too. None was seen in 119 replayed samples. Its design test is run with the change |
| `hazard-mtp`, `point-survival-hazard`, `point-survival-curve` and its cross-fitted form, `survival-dr-tmle` (its hazard LTMLE arm), `survival-ctmle` (the same arm), `eliminated-competing-events`, `ltmle-survival`, `ltmle-competing` | unaffected | 5 to 12 samples of each replayed scenario: no flagged cell. Their arms hold hundreds of units |
| `hazard-msm`, `separable-effects`, the subject arm of `survival-dr-tmle` | unaffected | they never ask for a supplement |
| `hazard-time-varying` and its multinode form | unaffected | later covariates are outside the reach |
| `survival-node-bounds`, `option-ratio-trim-hazard` | unaffected | a constant node is a lost replicate, or only the point estimate is read |
| `few-cluster-longitudinal-designs` | stands | 16 of its 30 designs are survival or competing-risk curves on the iterated path, and cells with one to six clusters occur. In 40 replayed samples of each of six designs with 7 to 40 clusters, 2% to 14% of the estimates are flagged. With the cluster cuts their standard error grows by 1.1 to 1.4 times in the median and up to 3.8. The positive cells gate a lower end of coverage and bias. Coverage can only rise. The control reads the row-wise standard error over the clustered one of the same fit, which can only fall. So no passing cell turns, and no shipped floor rises. A floor could be lower with the new rule; that is not claimed without a new run. A row in `recorded-before.md` says so |
| `point-survival`, its policies and cross-fitted forms, `ltmle-survival` and `ltmle-competing` cross-fitted | unaffected | 6 to 8 replayed samples of each scenario: no flagged cell |
| `few-cluster-floor-cross-fitted-ltmle`, `few-cluster-arm-means-cross-fitted-ltmle`, `few-cluster-cross-fitted-longitudinal-tmle`, `clustered-crossfit-ltmle`, `cluster-mass-concentration` | stands | they read a yes/no outcome at the end of two nodes with 40 rows a cluster. A cell exists only when all followers have one value. Their positive cells gate the lower end of coverage and bias, as in the study above |
| working models (`few-cluster-longitudinal-msm`, `ltmle-msm` and others) | unaffected | outside the reach of the supplement |
| `option-stopping-ltmle`, the long-horizon studies, `replicate-weight-ltmle`, the thin-projection studies, `longitudinal-calibration` | not replayed | step 1 of the implementation counts their flagged fits, before any other code. A lower leg can only rise. A flagged row with an upper leg, or a flagged sample that the study counts as lost, comes back to this plan |

`boundary-node-ltmle` gets a **Recorded before** note with the numbers above.

## 6. Plots and assessment

No new estimator, engine, target, option, status or support key. `KINDS` and the plot result matrix gain nothing. Forest plots, curves, `summary()`, `to_frame()`, `contrast()`, `refute()` and the sensitivity bounds read `std_error` or the loadings and need no change; T4 covers the frame. The boundary-node diagnostics plot (`plotting/_diagnostics.py`) shows units and bound: unchanged.

## 7. Docs

- `longitudinal-tmle.md:1327-1381`: the bound, what it claims, its limits, the new study beside the old one.
- `inference.md:3104` and `:1590`; `architecture-invariants.md:402`; `hard-stop-review.md:129`; `scope-and-refusals.md:153`: the words "node variance" where they state the formula.
- `boundary-node-ltmle.md`: the note. A new evidence page, its row in the validation grid and in `index.md`, and an entry in `_exempt.py`: the study licenses no row.
- `hazard-multinode.md:435`: the sentence on held cells links to the new study.
- `roadmap.md` F31: the reach of the claim. `roadmap.md:489` and `:643`, the owner `X54-supplement-width`: the bound is now on the error, and a new version of the study would read a wider SE ratio.
- `user-guide/inference.md`: one sentence on why such an interval is wide, and one that such an estimate leaves the simultaneous band and the covariance matrix.
- `inference.md`, the sections on simultaneous bands, the covariance matrix and the bootstrap: an estimate with an empty path counts among those with an added variance.
- The release note: the wider intervals, and that `result.covariance()` can now refuse where a path has nobody left, with `contrast()` as the way out.

## 8. Order of work and neighbours

| row | where it meets X353 | order |
| --- | --- | --- |
| X337 | edits the hazard walks; merges soon | X337 first |
| [X347](../../archive/closed/2026-12-29-X347.md) | replaces the cells of a regimen at its limit (its code items 3 and 5) and withholds the interval there. It needs the new field `mass` on its cells. Its standard error at a limit is a printed diagnostic | X353 first. X347 then sets the share and mass of its cells: every follower of the regimen, so the mass and the weight of section 2.2 for the whole node |
| [X345](../X345/plan.md) | splits the last node of a mixed regimen on the iterated path into a cell per level, and withholds a level with five units or fewer because the shipped term fails there (29 of 114) | X353 first. X345's reason for the floor is then open: its row should run its own probe again with the new bound before it builds the floor. Its plan stays valid either way. Its cells per level then take the weight and the mass at the level |
| [X334](../X334/plan.md) | reuses `hazard_bound` and the record `NodeVariance`, and takes the larger of its part and this one. Since its rev 6 it bounds the hidden error with cuts by the weight, taken with the bounded chance where X353 takes the chance before the bound. It subtracts the variance that the curve already shows and adds two more orders. Both concern groups that show some events, and an event-free cell shows none, so neither changes anything here | either order. The second to land reuses the first one's cuts and passes its own order. `hazard_bound` keeps its meaning |
| [X355](https://github.com/esbraun/cleverly-beta-plans/blob/a5053a9bb8f22cd39f1a378d07d744b75e363d2b/rows/X355/plan.md) | refuses a policy that would give at least 10 units at risk a level that none of them received. It counts units at risk, so it passes a path on which nobody is left. Item 5 of section 1 covers that case, and a demand under 10 | either order. No sample is refused by one row and widened by the other: a refused fit has no interval |
| [X343](../../archive/closed/2026-12-29-X343.md) | working models, which this supplement does not reach | none, apart from nearby lines in the docs |

Steps: first the count of flagged fits in the studies not yet replayed (section 5), with the prototype; then tests T1 and T2 with the code, then T3 to T9; the paired check of `boundary-node-ltmle`; the implementation review and the independent review; the study; the docs review; the merge. X353 is the smallest of the four and is S1, so it should not wait for X343 or X334.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Should an estimate with a cell of five units or fewer, or with an empty path, read `experimental`? | Not in this row. The study measures these samples, and a cell can hold 1% of an estimate. X357 decides the label for a policy that rests on few followers |
| 2. Should the bound use the t quantile of a clustered fit? | No. The interval multiplies by the t quantile, which is larger, so it reaches further than needed |
