# X353 plan: bound the hidden error of a node with few followers and no event

Rev 2, 2026-12-28. The [plan review](plan-review.md) of rev 1 gave one blocker and four majors; its last section says what changed.

Code is cited at cleverly-tmle `e5b8b2c1` (main). `hazard`, `sequential` and `estimator` are the modules of `src/cleverly/longitudinal/`, and `node_variance` is `src/cleverly/inference/node_variance.py`. Numbers are in [probes/results.md](probes/results.md).

**In short.** When no follower at a node has the event, `LTMLE` adds a variance to the interval for what the data cannot show. For five followers or fewer the formula is wrong: with one follower it adds almost nothing. A policy that gives weight to a rarely taken treatment reaches this under the label `supported`. There the 95% interval covered .56 with one such follower, .82 with two and .87 with three. It also fails with 50 followers when a few of them carry most of the policy's weight: .28 in the case the plan review found. This row makes the added variance large enough that the interval reaches the largest error the node can hide. The label and the estimate stay the same.

## 0. Sources read

| source | what it gives |
| --- | --- |
| `node_variance`, module text; `longitudinal-tmle.md:1306-1381`, "A node with no event" | the shipped bound, its derivation and what it claims |
| `docs/technical-reference/method-evidence/boundary-node-ltmle.md` | the registered study of the bound: hazards near .08, static plans |
| [X334's plan](../X334/plan.md) rev 5, section 2, "the reach" | the same idea for a contrast of two policies: bound the hidden error, not the hidden variance |
| [X345's plan](../X345/plan.md) section 2.2a; [X347's plan](../X347/plan.md) sections 2.2 and 3; [X343's plan](../X343/plan.md) section 1 | the neighbours (section 8) |

No paper was read. The bound is the exact binomial limit for zero events, and the rest is arithmetic on it. The plan claims no limit theorem beyond the shipped one.

## 1. Scope

**Ships**, for every fit inside the reach of the supplement (`estimator:11957`, `_boundary_reach` returns `None`): the iterated mean and the hazard walk of `LTMLE`, and `SurvivalDRTMLE(guard=())`, which runs the second.

1. The added variance of an event-free cell is at least the square of its hidden error over z (section 2.2).
2. The count m is the number of units that carry the regimen's weight in the cell. Today it is every unit at risk with that treatment, also those who do not follow the regimen.
3. The count and the hidden error are read again above each size of the policy's share, so that many followers of little weight cannot stand in for a few of large weight.
4. The hidden error reads the share of the plug-in that rests on the cell, not the clever weights alone.
5. On the hazard walk, a treatment path or level that the policy uses and on which nobody is left at risk becomes a cell without followers. Its hidden error is its whole share. Today it adds nothing and is not named.
6. The mirror case, a cell in which everyone has the event, takes the same rule.

**Changes for a user.** Intervals with an event-free cell of fewer than 50 units get wider. For equal weights the added standard error grows by a factor of 3.2 with one unit, 1.7 with two, 1.4 with three, 1.2 with five, 1.08 with ten and 1.03 with 20. It grows more where the clever weights understate the cell's share, where a policy's share differs between units (at any number of followers), and where a path has nobody left. No interval gets narrower. In the pilots of section 5 the intervals of all samples are on average 1.1 to 1.7 times as long as today. No estimate, label, status or refusal changes.

**Out of scope**

- Fits outside the reach of the supplement. They withhold the interval already.
- A cell with one or two events, and a stratum of a rule whose few followers have no event while others with the same treatment do. No cell is event-free there. Such fits read `supported` with coverage of .62 to .91 in the probes, because the count behind the sparse label is taken over all followers of a policy. That is a defect of the label and not of this variance: [X357](../X357/scope.md).
- Regimens whose followers have no event at all: X347.
- A policy that asks for a level that no unit at risk received after a history: [X355](../X355/plan.md) refuses that fit when at least 10 units would get it. Under 10 the fit stands, and item 5 gives its interval the hidden share.
- A static plan or a rule whose followers have very unequal chances of treatment and unlike hazards. Each follower's share is 1, so there is nothing to order by. Section 2.2 gives the size of this limit.
- The labels. The `G62` rows measured no draw with an event-free cell (`refuse_held_cells`, `tests/studies/canonical_hazard_multinode.py:474`). The study of section 5 is the first evidence for such draws under a policy.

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

- $C_i$ be the weighted clever covariate of row i, and $C_u$ its sum over the rows of unit u in the cell;
- $\sigma_i$ be the **share**: the regimen's probability, for row i, of the cell's level or path. It is 1 for a static plan and a rule, 1 for a cell that all policy levels share (a continuous dose), and 1 on the iterated mean;
- $M_i$ be the **plug-in mass** of row i, over all rows of the sample: $w_i \sigma_i$ times the fitted probability of being event-free before node t under the regimen, with the weights scaled to mean 1.

For a cut $\sigma$, let $m(\sigma)$ be the number of units with a row in the cell that has $C_i \ne 0$ and $\sigma_i \ge \sigma$, let $\hat h(m) = 1-(\alpha/2)^{1/m}$ with $\hat h(0) = 1$, and

$$R = \max_\sigma\; \hat h(m(\sigma))\, \max\Big( n^{-1}\!\!\sum_{\sigma_i \ge \sigma} M_i,\;\; n^{-1}\!\!\sum_{\text{cell},\, \sigma_i \ge \sigma} |C_i| \Big).$$

The cuts are the distinct values of $\sigma_i$ over all rows, so the last cut is the whole cell. With equal shares there is one cut.

The unit loadings of the cell are $\ell_u = \kappa\, k \sqrt{p(1-p)}\,|C_u|$. Here $p = \min(\hat h(m),1/2)$ at the full count m, k is the number of dropped residuals as today, and $\kappa \ge 1$ is the smallest number with

$$z\, n^{-1}\Big(\sum_u \ell_u^2\Big)^{1/2} \;\ge\; R .$$

z is the normal quantile of the fit's alpha. A cell without a follower has $\ell_u$ equal over all units of positive weight, scaled to reach R. That adds no less than one unit's loading would to a contrast or a sum over cells, because the inner product of two nonnegative loadings is not negative. Everything after the loadings stays: they add over the cells of a node, over levels with the absolute gradient, over nodes inside a cluster, and in squares over nodes for independent rows (`NodeLoadings.bound`).

**Cells without a follower.** On the hazard walk, take the keys (level or path) that the regimen gives mass at node t and that no row at risk of positive weight holds. All such keys of a node that were not already empty at an earlier node form one cell with m = 0. A key whose path was empty before is not counted again: the first cell already holds the largest error of the whole later path, because the risk after node t lies in [0, 1].

**Why it bounds the error.** Take one cut. Let the hazards of the causes held at 0 be $d_1, d_2, \dots$ The chance that none of the m units above the cut shows any of these events is at most $(1-\bar d)^m$ with $\bar d$ the mean over these units of $\sum_j d_j$, because $\log(1-d)$ is concave. So $\bar d \le \hat h(m)$ except with probability $\alpha/2$. The risk of one cause by horizon t changes with its own hazard at node k by the survival before k times a factor in [0, 1], and with a competing hazard by minus such a term. So the error hidden above the cut is at most $\bar d$ times the mass above it, whatever the number of causes, when the hazard and the weights within the part above the cut are unrelated. That is why k is not in the bound on the error. A cell held at 1 is the mirror image: the sum of the hazards is at least $1-\hat h$. With clusters, the chance that a cluster shows no event is at most 1 minus the hazard of any one of its rows, as shipped.

**What it claims.** Consider one hidden cell beside a known rest, in which followers with the same share have hazards that do not vary with their weight. If one part of the shares holds the hidden risk, the interval misses because of the cell with probability at most $\alpha/2$ on that side, at any m and any hazard. With hidden risk in several parts, each cut bounds its own, and R is the largest and not their sum. With several cells the squares are added, and the hidden errors could add in full; a bound for the joint error was tried and changed nothing (section 2.3).

**Limits, stated in the docs.** (a) Within one share, the units' weights 1/g and hazards can go together. The mean $\bar d$ is unweighted, and a stratum with mass but few followers can hide more. This holds for static plans too. (b) The mass reads the fitted hazards of earlier nodes. (c) The bound is built at the fit's alpha and stays when the interval is read at another level, as today. (d) Outside the reach of the supplement a cell without a follower is not named.

How much (a) matters ([unequal.py](probes/unequal.py)): random laws of one visit with two to four strata, each with its own size, share, chance of treatment (.003 to .5) and hazard (.003 to .9), true treatment chances, 500 to 8,000 rows. A miss is a sample without an event whose hidden error exceeds R. The allowance is .025.

| laws | rule | worst miss rate | laws over .03 | over .05 | length over the unweighted limit: median |
| --- | --- | ---: | ---: | ---: | ---: |
| policy (1,205) | one limit for the cell (rev 1) | .773 | 160 | 118 | 1.00 |
| | **cuts by share (chosen)** | .419 | **21** | **14** | 1.68 |
| | largest weighted error, weights C | .746 | 52 | 38 | 1.77 |
| | largest weighted error, weights the share | .754 | 88 | 67 | 1.31 |
| static plan (1,256), only misses that read `supported` | one limit for the cell (chosen: no shares to cut) | .248 | 96 | 59 | 1.00 |
| | largest weighted error, weights C | .248 | 27 | 19 | 1.67 |

These laws are far harsher than those of a study. The static misses are strata in which almost nobody has the treatment, which is the subject of X357.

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
| the largest weighted error the data allow, in place of cuts (the review's proposal) | the unequal law of 2a.3: about the same at horizon 1, and .881, .838 at horizons 2 and 3 where cuts give .951, .884. Table of 2.2: 52 laws over .03 against 21 | weaker for policies, longer, and it would widen every static fit in which 1/g varies: by 1.2 to 2.4 times for 20 to 300 units with a log-normal weight of sd .6 |
| order the units by weight C and not by share | not run here | [X334](../X334/plan.md) tried it and its intervals became 1.46 times as long |
| the joint reach of all cells of an estimate | over 2,206 laws, 38 under .93 against 39 | 3% wider, no gain |
| multiply the mass by the survival after the cell | 55 laws under .93 against 39 | narrower by 8%, but it leans on hazards fitted to even fewer units |
| withhold below six units, as X345 does for mixed regimens on the iterated path | not run as a rule | it takes away intervals that cover: 1,557 of 1,570 in `boundary-node-ltmle` (X345, 2.2a), and it removes the estimate's interval although the cell may hold 1% of it |
| lower the label only | the interval still covers .56 | the interval can be repaired |

## 2a. Four questions

1. **Can it work at all?** Yes. A version that knows the true mass covers .945 over all estimates of the first law. The chosen rule reaches .925, and today's .836. (With one share the cuts do nothing, so these numbers of rev 1 stand. A path without anybody left widens a few more.) On known weights ([emul.py](probes/emul.py)) the lowest coverage over 2,206 laws goes from .000 to .886, and laws under .90 from 322 to 4. On the logit scale of the shipped interval it goes from .000 to .891.

2. **Which routes reach the code?**

   | route | state |
   | --- | --- |
   | hazard walk, several treatment nodes, policy (`G62`, `supported`) | covered: the defect was measured here. T1, study |
   | hazard walk, held treatment with three levels, rule or policy (`G31.three_arm`, `supported`) | covered: T2 |
| a path or level with mass and nobody left at risk | covered on the hazard walk, held and several nodes: T9. On the iterated mean the cell is the whole node, and an empty node is refused |
| modified policies: a categorical dose | covered like a policy: T2 |
| modified policies: a continuous or mixed dose (`mtp_inputs`, `hazard:2258`) | covered. All policy slots of a unit read the shared cell, and the observed slot has probability 0, so the mass sums the policy slots. No cuts: T2 |
| `ratio_trim=` | covered. It trims the clever weights and leaves the plug-in, so the mass keeps the full share: T2 |
| two-phase designs, missing baseline data | no such option in `LTMLE`. A missing outcome is censoring |
   | both algorithms, one-step and iterative | covered: T2 |
   | static or dynamic plan on the iterated mean | covered. Under 20 followers at the last node it reads `experimental` (`estimator:5418`), and followers at an earlier node are at least as many. T3 |
   | stochastic plan on the iterated mean | covered. Its cell is the whole node, so m is under 20 only when the label is `experimental`. After X345 its last node has a cell per level: section 8 |
   | contrasts, ratios, restricted means | covered: they read the loadings through the gradient. T4 |
   | clusters | covered: m and the sums go by cluster. T5. A cell with few clusters and 20 rows or more was not met in the probes, but nothing excludes it |
   | observation weights, rows of weight 0 | covered: $C$ and $M_c$ hold the weights. T5 |
   | cross-fitted fits | covered: the cell is read on all rows, as today. T3 |
   | replicate weights, cluster jackknife | covered: each adds `node_variance` to its own part (`replicate.py:862`, `:1116`, `cluster_jackknife.py:828`). T6 |
   | bootstrap, simultaneous band | unchanged: the first is a diagnostic there, and the second leaves such estimates out |
   | `node_bounds` | a node whose bound excludes the limit is not held, so it has no cell. Unchanged. T7 pins it |
   | saved results | the record holds the loadings. No compatibility is kept |
   | replays at other bounds | go through `boundary_loadings` again. T6 |
   | `msm=`, repeats, isotonic, `SDR`, `IPSI`, learned rules, later covariates | untouched: outside the reach |
   | unconverged fits | the same rule on the same state |

3. **Which input would break the rule?**
   - A rule whose followers in a cell are few while others with the same treatment are many. Today m counts all of them. The rule counts the followers.
   - A regimen that gives weight to a level at a node where only rows with weight 0 for it are at risk: m is 0 and the bound is the whole mass.
   - **A policy whose share depends on a covariate** (the review's law): the share is .3 when W is 1 and .003 when W is 0, .5% and 6% are treated there, and the treated hazards are .3 and .01. Cells have 37 to 76 followers, and about five carry the estimate. Flagged estimates that read `supported`, 300 samples: today .67, .75, .73 at the three horizons, now 1.00, .95, .88. Estimates without a flagged cell cover .83, .82 and .74 on the same law, because about 1.5 events carry them. That is what remains at horizons 2 and 3, and it is X357's subject.
   - **Paths without anybody left** (1% to 29% of samples on the laws of section 5 at horizon 3): .39 to .85 today, .75 to 1.00 now.
   - Very small cells in which the units left at a late node depend on earlier events. With one unit coverage stays at .80 on the law with a policy share of .05, where the error of the earlier nodes dominates.
   - Three rows and hazards of .5 and .3: .891 in the emulator, from few events.
   - A mean above 1/2 on the logit scale, where the upper side is shorter: at a rest of .8 the lowest coverage is .894, the same as on the plain scale.
4. **What ends the row?** The study's gate on flagged draws fails on a law of section 5 although the implementation is right. Then a new plan decides whether to withhold the intervals of such cells. The row also stops if a registered study's gated verdict would turn (section 5).

## 3. Code

| # | file | change |
| --- | --- | --- |
| 1 | `sequential:825` `BoundaryCell` | two new fields without defaults: `share` and `mass`, the vectors $\sigma_i$ and $M_i$ over all rows. They are stored with the cell, as `rows` is today, because `boundary_loadings` needs them with the clusters and the alpha, also in a replay |
| 2 | `hazard:951`, `:982` `boundary_cells`, `_multinode_boundary_cells` | take the survival before each node from the reported state and compute $\sigma_i$ and $M_i$ over the slots that carry the cell's key, with `q[regimen]` and the observation weights. One pass per cell over the rows. Append the cells without a follower. `constant_nodes` does not change: outside the reach it decides which intervals are withheld |
| 3 | `hazard:4851` `_Report`; built at `:4824`, `:4845`, `:5230` | carries the boundary cells of each regimen, built where the state is at hand, so that the state itself is not kept. `_cell_fits` (`:5039`) passes them on. |
| 4 | `sequential:5128` `boundary_cells` | the mass of section 2.2 for an iterated-mean cell, from the step before, with a share of 1 |
| 5 | `node_variance` | a function `cell_reach(units, share, mass, coefficient, alpha)` that returns R, in one sort by share. `hazard_bound` stays, and accepts no m of 0; the function handles it. X334 has the same cuts for outcomes of two policies; whichever row lands second calls the shared function. The module text gets the new derivation and drops "at most $\hat h(1-\hat h)$" |
| 6 | `sequential:5178` `boundary_loadings` | count the units with a nonzero coefficient, apply $\kappa$ cell by cell, spread evenly over the units when a cell has no follower. `BoundaryNode` gains `reach`, R on the estimate's scale |
| 7 | `estimator:6824` `_warn_boundary_nodes`, `_inference_status.py:1931` | "bounds the error that the node can hide" in place of "adds the node's variance". The warning lists the reach beside the units, and says "nobody left" for a cell without a follower |
| 8 | the docstrings of `boundary_coefficient`, `boundary_loadings`, `NodeLoadings` | the new rule |

The prototype [proto2.py](probes/proto2.py) patches lines 2 to 6 at run time ([proto.py](probes/proto.py) is rev 1's). It is for probes only.

## 4. Tests

In `tests/unit/test_boundary_node_variance.py` unless named.

| test | witness | fails when |
| --- | --- | --- |
| T1 the bound | units 1 to 6, 20, 50 and 200 with one share: z times the added SE is at least the hidden error, equal to it when $\kappa > 1$, and equal to the shipped form at 200. Then 3 units of share 1 beside 100 of share .01, where R is the limit for 3 units times their mass, and a stratum with share but no follower | $\hat h(1-\hat h)$ in place of the capped form; $\kappa$ fixed at 1; the last cut only (rev 1); cuts over the followers only, which skip the empty stratum |
| T2 the mass | a three-node policy fit and a held three-level fit with saturated learners: set the held hazard of one cell to d in the reported state, recompute the plug-in, and compare the change with $d M_c$. At the last node they agree to 1e-10. At an earlier node the change is no larger. Both algorithms, a cell held at 1, two causes held at 0 together, a continuous dose, and `ratio_trim=` | the mass of the wrong level; the observed slot in place of the policy slots; survival through the node in place of before it; q left out; k in the bound |
| T3 iterated mean | static, dynamic and cross-fitted fits with a thin event-free node: the mass and m against a hand count | the last weights in place of those before; count rows that do not follow |
| T4 readers | difference, ratio, restricted mean: the added variance equals the closed form from the cells | the factor applied after the sum over levels |
| T5 units | clusters with two thin cells, observation weights, rows of weight 0, a rule with 3 followers among 40 rows of the level, and a level with rows but no follower | count rows for clusters; count all rows of the level; skip a cell with no follower |
| T6 variance routes | replicate weights, jackknife, a replay at other bounds: each adds the new part | any of them keeps the old one |
| T7 no change | a fit without an event-free cell, and one whose bound excludes the limit: bit-identical numbers | the rule reads a cell that is not held |
| T8 never narrower | 200 random fits: the added variance is at least the shipped one, with cells of 1 to 5 units and policies of unequal share among them | a $\kappa$ allowed under 1; $\hat h(1-\hat h)$ past 1/2 without $\kappa$ |
| T9 nobody left | a two-node policy and a held three-level policy in which the last follower of a path is censored: the added SE times z is the path's mass, the warning names the node, the next node adds nothing, and a contrast with another level carries it | no cell for the empty path; a second cell at the next node; the loading on no unit |

T8 holds because fewer units give a larger $\hat h$, and $p(1-p)$ grows with $\hat h$ up to 1/2.

The existing tests that rebuild the shipped formula (`_loading` and its callers, and `test_a_continuous_dose_policy_reads_the_shared_cell_of_its_slots`) take the new formula from an independent helper in the test file.

## 5. Studies

**New: `thin-node-supplement`.** The law of [laws2.py](probes/laws2.py): three treatment nodes, 2,000 rows, a policy that draws at node 1 and then keeps the arm, 3% dropout a visit, correct logistic learners, `g_bounds=1e-3` as in `hazard-multinode`. The target is the risk under the policy. Each cell has its own seed stream, and today's form and the new one are read off the same fit. "Flagged" is a sample with an event-free cell or an empty path. Pilot: 1,000 fits a cell ([results](probes/results.md), section 7).

| cell | share treated, policy share, hazard among the treated | horizon | role | flagged | covers there today | new | all samples, new |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| `primary` | .004, .05, .3 | 3 | primary | .68 | .930 | .972 | .972 |
| `rare` | .003, .2, .4 | 3 | gated | .82 | .735 | .957 | .960 |
| `rare_mid` | .003, .15, .25 | 3 | gated | .82 | .845 | .943 | .929 |
| `rare_high` | .003, .15, .5 | 3 | gated | .87 | .852 | .979 | .980 |
| `rare_low` | .003, .2, .05 | 3 | gated | .99 | .973 | .991 | .989 |
| `rare_zero` | .003, .2, 0 | 3 | gated | 1.00 | 1.000 | 1.000 | 1.000 |
| `unequal` | W = 1: .004, .3, .3. W = 0: .06, .003, .002 | 1 | gated | .29 | .663 | 1.000 | .910 |

- **Why horizon 1 for `unequal`.** Its other horizons rest on about one event among the few followers that matter, and samples without a flagged cell cover about .70 there. That would test X357 and not this rule. Horizons 2 and 3 are published for every cell.
- **The primary's legs**, on all samples: the harness's three. Bias within a quarter of the SD, the exact 99% lower end of coverage at least .90, and the SE ratio within .80 to 1.20. The pilot reads -.02, .972 and 1.11.
- **The gated cells' leg**, on flagged samples: the same floor of .90 for coverage. The bias over all samples is published and not gated, because the row does not change an estimate: it is under .05 SD in every cell but `unequal`, where it is -.18. The SE ratio is published and not gated, because the added part bounds an error and is wide by design (1.2 to 2.6, and more when the true hazard is 0).
- **The gain.** For `rare`, `rare_mid`, `rare_high` and `unequal` the exact 99% McNemar lower end of the paired gain over today's form is above 0. In the pilot every discordant sample is covered by the new form alone (80 to 182 of 1,000 samples).
- **Negative controls.** Today's form has its coverage's 99% upper end under .90 in `rare`, `rare_mid` and `unequal`. In `unequal` the rule with one cut, rev 1 of this plan, is a second control: it covers .667 there (147 flagged samples), and its upper end must be under .90 too. `rare_high` has no control.
- **Lost fits.** At a treated share of .003 nobody is treated in about .25% of samples, and the fit is refused. The pilot lost 1 to 6 of 1,000. The harness's bound of .01 stands.
- **Size.** 2,400 fits a cell. By beta-binomial prediction from the pilot, which carries the pilot's own error, each coverage floor passes with probability above .98, the lowest being `rare_mid` at .987, and each control with .995 or more. The primary's bias and SE ratio and the gains pass in every resample. The whole study passes with probability about .97.
- **Published, not gated.** Coverage over all samples of the gated cells, by units in the smallest cell and by empty path, and the length over the interval with the true hazards. X357 owns samples without a flagged cell.
- **Red reading.** A failed coverage gate stops the row (2a.4). A failed control or gain means the law no longer shows the defect, and the row stops for a new design.
- **Comparator.** None: no package has such a supplement.
- **Cost.** 16,800 fits at about .6 CPU-seconds: under 3 CPU-hours. It runs in the cloud.

**Registered studies on the changed path.** Replaying the committed seeds (results, section 8) found no flagged cell and no empty path outside `boundary-node-ltmle`.

| study | class | reason |
| --- | --- | --- |
| `boundary-node-ltmle` | stands | every coverage gate and the paired gain can only rise, because no interval narrows. In 300 paired fits of `interior_n200` the primary row `never` keeps its coverage (.923) and its SE ratio moves from .956 to .958. The two SE-ratio legs that are red by declaration stay red: the always risk moves from 1.36 to 1.49 and the contrast from 1.22 to 1.32 |
| `hazard-multinode` | stands | a sample with a flagged cell is a lost replicate: 4 of 8,000 in its pilot, against an allowance of 80. Empty paths now count too. None was seen in 60 replayed samples. Its design test is run with the change |
| `hazard-mtp`, `point-survival-hazard`, `point-survival-curve` and its cross-fitted form, `survival-dr-tmle` (its hazard LTMLE arm), `survival-ctmle` (the same arm), `eliminated-competing-events`, `ltmle-survival`, `ltmle-competing` | unaffected | 5 to 12 samples of each replayed scenario: no flagged cell. Their arms hold hundreds of units |
| `hazard-msm`, `separable-effects`, the subject arm of `survival-dr-tmle` | unaffected | they never ask for a supplement |
| `hazard-time-varying` and its multinode form | unaffected | later covariates are outside the reach |
| `survival-node-bounds`, `option-ratio-trim-hazard` | unaffected | a constant node is a lost replicate, or only the point estimate is read |
| studies with few clusters | unaffected | none of them fits an `LTMLE` of an event over time: the implementation confirms this from their registry entries, with the option-stopping and long-horizon studies, which were not replayed |

`boundary-node-ltmle` gets a **Recorded before** note with the numbers above.

## 6. Plots and assessment

No new estimator, engine, target, option, status or support key. `KINDS` and the plot result matrix gain nothing. Forest plots, curves, `summary()`, `to_frame()`, `contrast()`, `refute()` and the sensitivity bounds read `std_error` or the loadings and need no change; T4 covers the frame. The boundary-node diagnostics plot (`plotting/_diagnostics.py`) shows units and bound: unchanged.

## 7. Docs

- `longitudinal-tmle.md:1327-1381`: the bound, what it claims, its limits, the new study beside the old one.
- `inference.md:3104` and `:1590`; `architecture-invariants.md:402`; `hard-stop-review.md:129`; `scope-and-refusals.md:153`: the words "node variance" where they state the formula.
- `boundary-node-ltmle.md`: the note. A new evidence page, its row in the validation grid and in `index.md`, and an entry in `_exempt.py`: the study licenses no row.
- `hazard-multinode.md:435`: the sentence on held cells links to the new study.
- `roadmap.md` F31: the reach of the claim. `roadmap.md:489` and `:643`, the owner `X54-supplement-width`: the bound is now on the error, and a new version of the study would read a wider SE ratio.
- `user-guide/inference.md`: one sentence on why such an interval is wide.
- The release note.

## 8. Order of work and neighbours

| row | where it meets X353 | order |
| --- | --- | --- |
| X337 | edits the hazard walks; merges soon | X337 first |
| [X347](../X347/plan.md) | replaces the cells of a regimen at its limit (its code items 3 and 5) and withholds the interval there. It needs the new field `mass` on its cells. Its standard error at a limit is a printed diagnostic | X353 first. X347 then sets the share and mass of its cells: every follower of the regimen, so the mass of section 2.2 for the whole node with a share of 1 |
| [X345](../X345/plan.md) | splits the last node of a mixed regimen on the iterated path into a cell per level, and withholds a level with five units or fewer because the shipped term fails there (29 of 114) | X353 first. X345's reason for the floor is then open: its row should run its own probe again with the new bound before it builds the floor. Its plan stays valid either way. Its cells per level then take the level's probability as the share, so that the cuts apply |
| [X334](../X334/plan.md) | reuses `hazard_bound` and the record `NodeVariance`, and takes the larger of its part and this one. It bounds the hidden error with the same cuts, by the policies' difference without the weights 1/g, so both rows use one device | either order. The second to land calls the first one's function for the cuts. `hazard_bound` keeps its meaning |
| [X355](../X355/plan.md) | refuses a policy that would give at least 10 units at risk a level that none of them received. It counts units at risk, so it passes a path on which nobody is left. Item 5 of section 1 covers that case, and a demand under 10 | either order. No sample is refused by one row and widened by the other: a refused fit has no interval |
| [X343](../X343/plan.md) | working models, which this supplement does not reach | none, apart from nearby lines in the docs |

Steps: tests T1 and T2 with the code, then T3 to T8; the paired check of `boundary-node-ltmle`; the implementation review and the independent review; the study; the docs review; the merge. X353 is the smallest of the four and is S1, so it should not wait for X343 or X334.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Should an estimate with a cell of five units or fewer, or with an empty path, read `experimental`? | Not in this row. The study measures these samples, and a cell can hold 1% of an estimate. X357 decides the label for a policy that rests on few followers |
| 2. Should the bound use the t quantile of a clustered fit? | No. The interval multiplies by the t quantile, which is larger, so it reaches further than needed |
