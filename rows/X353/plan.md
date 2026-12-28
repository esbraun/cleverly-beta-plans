# X353 plan: bound the hidden error of a node with few followers and no event

Rev 1, 2026-12-28

Code is cited at cleverly-tmle `e5b8b2c1` (main). `hazard`, `sequential` and `estimator` are the modules of `src/cleverly/longitudinal/`, and `node_variance` is `src/cleverly/inference/node_variance.py`. Numbers are in [probes/results.md](probes/results.md).

**In short.** When no follower at a node has the event, `LTMLE` adds a variance to the interval for what the data cannot show. For five followers or fewer the formula is wrong: with one follower it adds almost nothing. A policy that gives weight to a rarely taken treatment reaches this under the label `supported`. There the 95% interval covered .56 with one such follower, .82 with two and .87 with three. This row makes the added variance large enough that the interval reaches the largest error the node can hide. The label, the estimate and every fit without such a node stay the same.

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
3. The hidden error reads the share of the plug-in that rests on the cell, not the clever weights alone.
4. The mirror case, a cell in which everyone has the event, takes the same rule.

**Changes for a user.** Intervals with an event-free cell of fewer than 50 units get wider. For equal weights the added standard error grows by a factor of 3.2 with one unit, 1.7 with two, 1.4 with three, 1.2 with five, 1.08 with ten and 1.03 with 20. It grows more where the clever weights understate the cell's share. No interval gets narrower. No estimate, label, status or refusal changes.

**Out of scope**

- Fits outside the reach of the supplement. They withhold the interval already.
- A cell with one or two events, and a stratum of a rule whose few followers have no event while others with the same treatment do. No cell is event-free there. Such fits read `supported` with coverage of .62 to .91 in the probes, because the count behind the sparse label is taken over all followers of a policy. That is a defect of the label and not of this variance: [X357](../X357/scope.md).
- Regimens whose followers have no event at all: X347.
- The labels. The `G62` rows measured no draw with an event-free cell (`refuse_held_cells`, `tests/studies/canonical_hazard_multinode.py:474`). The study of section 5 is the first evidence for such draws under a policy.

**Refused.** Nothing new.

## 2. Theory

The estimand, identification, estimate and influence curve do not change. **Linear-remainder verdict: not affected.** No reduced regression is fitted.

### 2.1 The defect

A cell is a node, a treatment level (or treatment path) and the units at risk there. Suppose none of its m units has the event. Its residuals are 0, so the curve holds nothing for it. The supplement adds, for row i of the cell, the coefficient squared times

$$s^2 = \hat h(1-\hat h), \qquad \hat h = 1-(\alpha/2)^{1/m}.$$

The largest variance of a yes/no outcome whose risk is at most $\hat h$ is $\hat h(1-\hat h)$ only for $\hat h \le 1/2$. For m of 5 or less it is 1/4, and the shipped term is too small: .024 with one unit.

There is a second gap, and it does not end at five units. The fit holds the hazard of the cell at 0. If the true hazard is d, the estimate is off by d times the share of the plug-in that rests on the cell. This is an error in one direction, not a spread around the truth. With m units of equal weight and total share M, the interval of the cell alone reaches $z M \sqrt{p(1-p)/m}$ and the error at the limit is $\hat h M$. The first is shorter for every m under 50, even with the right variance: by 18% for two units and 7% for ten.

### 2.2 The rule

For level fit r and a flagged cell c at node t let

- $C_i$ be the weighted clever covariate of row i, $C_u$ its sum over the rows of unit u in the cell, and $a = n^{-1}\sum_u |C_u|$;
- m be the number of units with $C_u \ne 0$, $\hat h$ the limit above, and $p = \min(\hat h, 1/2)$. When m is 0, $\hat h = 1$;
- $M_c$ be the **plug-in mass**: the average, over all rows with their observation weights, of the regimen's probability of the cell's level or path times the fitted probability of being event-free before node t under it.

The unit loadings of the cell are $\ell_u = \kappa\, k \sqrt{p(1-p)}\,|C_u|$, with k the number of dropped residuals as today, and $\kappa \ge 1$ the smallest number for which

$$z\, n^{-1}\Big(\sum_u \ell_u^2\Big)^{1/2} \;\ge\; \hat h\, \max(a, M_c) .$$

z is the normal quantile of the fit's alpha. When every $C_u$ is 0 and $M_c > 0$, the loading is spread evenly over the units of the cell. Everything after the loadings stays: they add over the cells of a node, over levels with the absolute gradient, over nodes inside a cluster, and in squares over nodes for independent rows (`NodeLoadings.bound`).

**Why it bounds the error.** Let the hazards of the causes held at 0 in the cell be $d_1, d_2, \dots$ The chance that none of the m units shows any of these events is at most $(1-\sum d)^m$, so $\sum d \le \hat h$ at level $\alpha/2$. The risk of one cause by horizon t changes with its own hazard at node k by the survival before k times a factor in [0, 1], and with a competing hazard by minus such a term. So the hidden error is at most $\hat h M_c$, whatever the number of causes. That is why k is not in the bound on the error. A cell held at 1 is the mirror image: the sum of the hazards is at least $1-\hat h$. For units whose hazards differ, the chance of no event is at most $(1-\bar d)^m$ with $\bar d$ their mean, because $\log(1-d)$ is concave. With clusters, the chance that a cluster shows no event is at most 1 minus the hazard of any one of its rows, as shipped.

**What it claims.** For one hidden cell beside a known rest, the interval misses because of the cell with probability at most $\alpha/2$ on that side, at any m and any hazard. With several cells the squares are added, and the hidden errors could add in full. A bound for the joint error was tried and changed nothing (section 2.3).

**Large samples.** At a law with hazards inside (0, 1) and cells that grow with n, a flagged cell has a probability that falls exponentially, as for the shipped rule. For equal weights and m over 50 the rule is the shipped one unless $M_c$ exceeds a.

**Limits, stated in the docs.** The mean hazard $\bar d$ is unweighted, and the error weights rows by $C$. A cell whose units have very unequal weights and hazards can hide more. The mass $M_c$ reads the fitted hazards of earlier nodes. The bound is built at the fit's alpha and stays when the interval is read at another level, as today.

**The mass for the iterated mean.** The iterated mean has no hazard for the earlier nodes. Its mass is the larger of a and $n^{-1}\sum_i w_i C_{t-1,i} 1\{i \text{ at risk at } t\}$, with $C_0 = 1$: the weights before the last treatment factor. A static or dynamic plan at a node with few followers reads `experimental` there in any case (section 2a.2).

### 2.3 Alternatives rejected

Coverage of one, two and three units, and of all estimates, on the law of the first table of the results (250 fits): today .60, .83, .86 and .836.

| rule | result | why not |
| --- | --- | --- |
| cap p at 1/2, the scope's proposal | .85, .90, .90; .895 | the hidden error is an error in one direction, and the clever weights understate the share |
| the reach with a in place of $M_c$ | .85, .93, .94; .902 | with one unit the clever weight is capped by `g_bounds` or set by a mechanism fitted to that unit |
| **the reach with the plug-in mass (chosen)** | **.91, .98, 1.00; .925** | without a flagged cell the same law covers .906, so the rest is not this defect |
| the true mass, which no fit knows | 1.00, 1.00, 1.00; .945 | the ceiling |
| the joint reach of all cells of an estimate | over 2,206 laws, 38 under .93 against 39 | 3% wider, no gain |
| multiply the mass by the survival after the cell | 55 laws under .93 against 39 | narrower by 8%, but it leans on hazards fitted to even fewer units |
| withhold below six units, as X345 does for mixed regimens on the iterated path | not run as a rule | it takes away intervals that cover: 1,557 of 1,570 in `boundary-node-ltmle` (X345, 2.2a), and it removes the estimate's interval although the cell may hold 1% of it |
| lower the label only | the interval still covers .56 | the interval can be repaired |

## 2a. Four questions

1. **Can it work at all?** Yes. A version that knows the true mass covers .945 over all estimates of the first law. The chosen rule reaches .925, and today's .836. On known weights ([emul.py](probes/emul.py)) the lowest coverage over 2,206 laws goes from .000 to .886, and laws under .90 from 322 to 4. On the logit scale of the shipped interval it goes from .000 to .891.

2. **Which routes reach the code?**

   | route | state |
   | --- | --- |
   | hazard walk, several treatment nodes, policy (`G62`, `supported`) | covered: the defect was measured here. T1, study |
   | hazard walk, held treatment with three levels, rule or policy (`G31.three_arm`, `supported`) | covered: T2 |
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
   - Very small cells in which the units left at a late node depend on earlier events. With one unit coverage stays at .80 on the law with a policy share of .05, where the error of the earlier nodes dominates.
   - Three rows and hazards of .5 and .3: .891 in the emulator, from few events.
   - A mean above 1/2 on the logit scale, where the upper side is shorter: at a rest of .8 the lowest coverage is .894, the same as on the plain scale.
4. **What ends the row?** The study's gate on flagged draws fails on a law of section 5 although the implementation is right. Then the intervals of cells under six units are withheld by a new plan. The row also stops if a registered study's gated verdict would turn (section 5).

## 3. Code

| # | file | change |
| --- | --- | --- |
| 1 | `sequential:825` `BoundaryCell` | a new field `mass: float`, $M_c$, with no default |
| 2 | `hazard:951`, `:982` `boundary_cells`, `_multinode_boundary_cells` | take the survival before each node from the reported state and compute $M_c$ over the slots that carry the cell's key, with `q[regimen]` and the observation weights. One pass per cell over the rows |
| 3 | `hazard:4851` `_Report`; built at `:4824`, `:4845`, `:5230` | carries the mass of each held cell by regimen and node, computed where the state is at hand, so that the state itself is not kept. Computed only when a cell is held. `_cell_fits` (`:5039`) passes it on |
| 4 | `sequential:5128` `boundary_cells` | the mass of section 2.2 for an iterated-mean cell, from the step before |
| 5 | `node_variance` | a function `cell_scale(units, loading, share, alpha)` that returns $\hat h$ and the factor of 2.2. `hazard_bound` stays, and accepts no m of 0; the caller handles it. The module text gets the new derivation and drops "at most $\hat h(1-\hat h)$" |
| 6 | `sequential:5178` `boundary_loadings` | count the units with a nonzero coefficient, apply the factor cell by cell, spread evenly when all coefficients are 0. `BoundaryNode` gains `share`, the mass over the estimate's scale |
| 7 | `estimator:6828` `_warn_boundary_nodes`, `_inference_status.py:1931` | "bounds the error that the node can hide" in place of "adds the node's variance". The warning lists the share beside the units |
| 8 | the docstrings of `boundary_coefficient`, `boundary_loadings`, `NodeLoadings` | the new rule |

The prototype [proto.py](probes/proto.py) patches lines 2 to 6 at run time. It is for probes only.

## 4. Tests

In `tests/unit/test_boundary_node_variance.py` unless named.

| test | witness | fails when |
| --- | --- | --- |
| T1 the bound | units 1 to 6, 20, 50 and 200 with equal and unequal loadings: z times the added SE is at least the hidden error, equal to it when $\kappa > 1$, and equal to the shipped form at 200 | $\hat h(1-\hat h)$ in place of the capped form; $\kappa$ fixed at 1; the variance without the reach |
| T2 the mass | a three-node policy fit and a held three-level fit with saturated learners: set the held hazard of one cell to d in the reported state, recompute the plug-in, and compare the change with $d M_c$. At the last node they agree to 1e-10. At an earlier node the change is no larger. Both algorithms, a cell held at 1, and two causes held at 0 together | the mass of the wrong level; survival through the node in place of before it; q left out; k in the bound |
| T3 iterated mean | static, dynamic and cross-fitted fits with a thin event-free node: the mass and m against a hand count | the last weights in place of those before; count rows that do not follow |
| T4 readers | difference, ratio, restricted mean: the added variance equals the closed form from the cells | the factor applied after the sum over levels |
| T5 units | clusters with two thin cells, observation weights, rows of weight 0, a rule with 3 followers among 40 rows of the level, and a level with weight but no follower | count rows for clusters; count all rows of the level; skip a cell with no follower |
| T6 variance routes | replicate weights, jackknife, a replay at other bounds: each adds the new part | any of them keeps the old one |
| T7 no change | a fit without an event-free cell, and one whose bound excludes the limit: bit-identical numbers | the rule reads a cell that is not held |
| T8 never narrower | 200 random fits: the added variance is at least the shipped one | the count of followers without the maximum over the shipped term |

T8 holds because fewer units give a larger $\hat h$, and $p(1-p)$ grows with $\hat h$ up to 1/2.

The existing tests that rebuild the shipped formula (`_loading` and its callers) take the new formula from an independent helper in the test file.

## 5. Studies

**New: `thin-node-supplement`.** The law of [sup.py](probes/sup.py): three treatment nodes, 2,000 rows, a policy that draws at node 1 and then keeps the arm, 3% dropout a visit, correct logistic learners, `g_bounds=1e-3` as in `hazard-multinode`. The target is the risk at horizon 3 under the policy. Each cell has its own seed stream and reads today's form and the new one off the same fit.

| cell | share treated, policy share, hazard | role | pilot: flagged draws, coverage there today and new |
| --- | --- | --- | --- |
| `primary` | .004, .05, .3 | primary, 1,000 fits | .62; all fits .910 and .940; SE over SD 1.12 |
| `rare` | .002, .15, .25 | gated | .87; .774 and .944 |
| `rare_high` | .002, .15, .5 | gated | .89; .870 and .996 |
| `rare_low` | .003, .2, .05 | gated | 1.00; .968 and .988 |
| `rare_zero` | .003, .2, 0 | gated | every draw: the true hazard is 0 |

- **Gates.** On the flagged draws, the exact 99% lower end of coverage is at least .90. The bias interval lies inside a quarter of the SD. For `rare` and `rare_high`, the paired gain over today's form has an exact 99% McNemar lower end above 0. Today's form is the negative control: on `rare` and `rare_high` its upper end must be under .90.
- **Size.** 2,400 fits a cell. With the pilot's coverage each gated cell passes its coverage gate with probability over .99, and the control its gate with probability over .99 on `rare`. `rare_high` has a control coverage of .870 on 261 pilot draws, so its probability is lower. The design test computes it from a pilot of 1,000 fits, and the control is dropped there if it is under .98. The whole study must reach .90.
- **Published, not gated.** Coverage over all draws, by units in the smallest cell, and the width over the interval with the true hazards. Draws with no flagged cell cover .87 to .91 in the pilot. X357 owns them.
- **Red reading.** A failed coverage gate stops the row (2a.4). A width reading cannot fail.
- **Comparator.** None: no package has such a supplement.
- **Cost.** About .4 CPU-seconds a fit: 10,600 fits, under 2 CPU-hours. It runs in the cloud.

**Registered studies on the changed path**

| study | class | reason |
| --- | --- | --- |
| `boundary-node-ltmle` | stands | every coverage gate and the paired gain can only rise, because no interval narrows. The two standard-error legs that are red by declaration stay red, a little further out. The primary row `never` passes with an SE ratio of .951, and the change moves it up by under 1%, because its node 4 is flagged on 11% of draws with about 20 units or more. The implementation checks this on 300 paired fits of `interior_n200` |
| `hazard-multinode`, `survival-node-bounds`, `hazard-time-varying`, `option-ratio-trim-hazard` | unaffected | a draw with an event-free cell is a lost replicate or reads a point estimate only |
| other survival studies of `LTMLE` | stands or unaffected | the implementation counts the committed draws with a supplemented estimate from the laws. A study with none is unaffected |

`boundary-node-ltmle` gets a **Recorded before** note.

## 6. Plots and assessment

No new estimator, engine, target, option, status or support key. `KINDS` and the plot result matrix gain nothing. Forest plots, curves, `summary()`, `to_frame()`, `contrast()`, `refute()` and the sensitivity bounds read `std_error` or the loadings and need no change; T4 covers the frame. The boundary-node diagnostics plot (`plotting/_diagnostics.py`) shows units and bound: unchanged.

## 7. Docs

- `longitudinal-tmle.md:1327-1381`: the bound, what it claims, its limits, the new study beside the old one.
- `inference.md:3104` and `:1590`; `architecture-invariants.md:402`; `hard-stop-review.md:129`; `scope-and-refusals.md:153`: the words "node variance" where they state the formula.
- `boundary-node-ltmle.md`: the note. A new evidence page, its row in the validation grid and in `index.md`, and an entry in `_exempt.py`: the study licenses no row.
- `hazard-multinode.md:435`: the sentence on held cells links to the new study.
- `roadmap.md` F31: the reach of the claim.
- `user-guide/inference.md`: one sentence on why such an interval is wide.
- The release note.

## 8. Order of work and neighbours

| row | where it meets X353 | order |
| --- | --- | --- |
| X337 | edits the hazard walks; merges soon | X337 first |
| [X347](../X347/plan.md) | replaces the cells of a regimen at its limit (its code items 3 and 5) and withholds the interval there. It needs the new field `mass` on its cells. Its standard error at a limit is a printed diagnostic | X353 first. X347 then sets the mass of its cells: every follower of the regimen, so the mass of section 2.2 for the whole node |
| [X345](../X345/plan.md) | splits the last node of a mixed regimen on the iterated path into a cell per level, and withholds a level with five units or fewer because the shipped term fails there (29 of 114) | X353 first. X345's reason for the floor is then open: its row should run its own probe again with the new bound before it builds the floor. Its plan stays valid either way |
| [X334](../X334/plan.md) | reuses `hazard_bound` and the record `NodeVariance`, and takes the larger of its part and this one. It bounds the hidden error in the same way | either order. `hazard_bound` keeps its meaning |
| [X343](../X343/plan.md) | working models, which this supplement does not reach | none, apart from nearby lines in the docs |

Steps: tests T1 and T2 with the code, then T3 to T8; the paired check of `boundary-node-ltmle`; the implementation review and the independent review; the study; the docs review; the merge. X353 is the smallest of the four and is S1, so it should not wait for X343 or X334.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Should an estimate with a cell of five units or fewer read `experimental`? | Not in this row. The study measures these draws, and a cell can hold 1% of an estimate. X357 decides the label for a policy that rests on few followers |
| 2. Should the bound use the t quantile of a clustered fit? | No. The interval multiplies by the t quantile, which is larger, so it reaches further than needed |
