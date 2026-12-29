# X347 plan: report a regimen whose followers have no event at its limit, and withhold its interval

Rev 6, 2026-12-28. Reviews: [1](plan-review.md), [2](plan-review-2.md), [3](plan-review-3.md). The [independent challenge](independent-plan-review.md) and its [check](independent-plan-review-check.md) asked for the amendments B2, B3 and B4. Their [repeat](independent-plan-review-repeat.md) and its [check](independent-plan-review-repeat-check.md) found no blocker, and this revision takes over the check's eight changes

Code is cited at cleverly-tmle `e59fdeb8` (the X337 branch), because this row is built on X337. `hazard`, `sequential` and `estimator` are the modules of `src/cleverly/longitudinal/`. Numbers are in [probes/results.md](probes/results.md).

**In short.** When none of a regimen's followers has the event, the targeting step of a hazard-survival fit has nothing to stop it. It pushes the followers' hazards down until a numerical floor stops it, and the result shows a tight interval around that floor. In 408 simulated targets of that kind, on two of the three laws tried, the interval covered the truth 8 times. On the third a shipped rule already catches half (probes). The iterated-mean fit of the same data gives exactly 0 and withholds the interval. This row makes the hazard fit do the same: the estimate is 0, no interval is shown, and the target leaves the targeting step, so it no longer disturbs the regimens beside it.

## 0. Sources read

| source | what it gives |
| --- | --- |
| [finding 3 of the X337 review](../../archive/closed/2026-12-29-X337.md) | the defect, on one node and one cause |
| `docs/technical-reference/longitudinal-tmle.md:1332`, "A node with no event", and `:1634`, "A hazard cell with no event" | the shipped rules: a node regression without events is held at a constant, and an estimate at its bound is withheld |
| `docs/roadmap.md`, F31 and F41 | the limits those rules record |
| [X345](../X345/plan.md), sections 1, 2.2 and 2.2a | the neighbour row. It leaves the hazard walks alone |
| [X337](../../archive/closed/2026-12-29-X337.md) | the outcome floor and the separation status that this row reads |

No paper was read. Section 2 is arithmetic on the score and on the plug-in variance.

## 1. Scope

**Ships**, for `LTMLE(survival_model="hazard")` without a working model, for every regimen kind the fit accepts (static, dynamic, stochastic, and a modified policy):

1. **Limit 0.** No follower of the regimen has the cause at any node through the horizon. The estimate is 0.
2. **Limit 1.** At some node through the horizon every follower at risk has an event, and no follower has an event of another cause through the horizon. The estimate is 1.
3. Both are withheld by statuses that ship already, with every contrast, ratio, restricted mean or lost time that reads them. A restricted mean loses its interval when any horizon it sums is at a limit, as it does today for a static arm and for the iterated mean, even when its later horizons are ordinary. A ratio with a limit of 0 is refused, as today: `ratio()` needs both inputs above 0. A ratio with a limit of 1 is withheld.
4. The target leaves the targeting step. The other targets are solved as if it had not been asked for.
5. Where the user's `node_bounds` exclude the limit, the estimate is the value at the bound, its interval is withheld with `separated_score_plugin`, and the target leaves the targeting step too.
6. All of this holds with covariates after baseline too. That route withholds most limits today, but not always at 0 or 1 (it gave .0066 and .867 where the limits are 0 and 1), and with a lower bound of .002 it showed .0020 (.0019 to .0021) for a true risk of 0. Its status there is `constant_node_plugin`, because the supplement does not reach it.
7. **Support is counted in rows of positive weight** (B4), for every regimen kind and in every longitudinal fit that uses the shared support checks: both survival models, and the mean of an outcome that is not survival. A stochastic policy is also refused when it gives positive probability, on a row at risk of positive weight, to a treatment level that no follower of positive weight received at that node. This holds in each training complement as well. A regimen with no follower of positive weight at a node through its last horizon is refused, with the refusal that a sample without such rows gets today. Today rows of weight 0 pass the check. A static arm then showed .145 (.103 to .201), and the iterated mean .572 (.548 to .596), from rows of weight 0 alone. The refusal also holds after a node at which every weighted follower failed, as it does today for a static arm when no row is left. Rows of weight 0 carry no information, so the fit with them and the fit without them must give the same answer. The message says that the risk set is empty because every follower of positive weight had the event, and that the curve is estimable up to an earlier horizon. The user can ask for that horizon, or fit the other regimens alone. Carrying the limit forward for both kinds of sample would be sound, but it replaces a deliberate refusal and is not part of this row. A rule now gets this refusal too: today it raises an `IndexError` on both models.
8. **The bootstrap band** (B3). A draw in which a banded estimate has a standard error of 0 counts as an infinite deviation. When the critical value falls on such a draw, no band is shown, with the reason. Today those draws are left out.

A follower is a unit at risk at a node, with a positive observation weight, to whose observed treatment history the regimen gives positive probability. Item 5 also covers a static arm: a lower bound above 0 hides the empty cell from the shipped rule today. So does item 2: with observation weights the shipped level of a full cell can round to just below 1, and 24 of 60 such static fits showed an interval, one of them 0 to 1.

**This is wider than the row's title.** The title says "withhold". Withholding alone would leave the estimate at an arbitrary floor, the neighbour's equation unsolved, and the walk running for 20,000 useless steps (section 2.3).

**A rule can assign a treatment that nobody took.** If the rule asks some units for treatment 1 and none of them takes it, all followers sit at treatment 0. Followers can then have no event although the plug-in also reads treatment 1, where others had events. On 800 such rows the shipped fit gives .0059 (.0024 to .0144) for a true risk of about .1, and the iterated mean gives 0, withheld. The rule reads followers only, so it covers this case.

**Unchanged.** Working models (`msm=`): they have their own rule, and no false interval was found (section 2a, question 2). `SurvivalCTMLE`, separable effects and `drift` take static arms only. Hazard fits of learned rules are refused already (`learned.py:386`, `:420`).

**Recorded, not repaired.** A *combination* of targets can have no joint solution although each target has events: two horizons with no follower event between them, or two regimens that share the only events. Such a fit still reports that it did not converge and reads `experimental`. Its intervals covered .98 in 162 cases, and it differs from the iterated-mean estimate by .089 standard errors on average, against .093 for converged fits. The same holds for the other coefficients of a working model whose design isolates an empty regimen: the empty one is withheld, and the others come from a step that did not converge.

A declared bound that the data contradict although there are events still shows a tight interval: a control with an observed risk near .025 and a lower bound of .05 showed .0501 (.0412 to .0609). The bound is false there. The docs say so.

**A row of its own.** When every follower fails but from different causes, no cause is at a limit and their sum is. `incidence_total()` then prints a standard error near 0 on both survival models. [X350](../X350/scope.md) owns it.

## 2. Theory

The estimand, its identification, its influence curve and its remainder do not change. The linear-remainder question does not arise: the row adds no reduced regression and no interval.

### 2.1 The defect

For one cause, the score of regimen $r$ at horizon $t$ is

$$\sum_i \omega_i \sum_{k \le t} H_{ik}\,\frac{S_i(t)}{S_i(k)}\,\{dN_i(k) - \lambda_i(k)\},$$

where $H_{ik}$ is positive on followers and 0 elsewhere. If $dN = 0$ on every follower, each term is negative at every hazard above 0. No finite solution exists, and the sum reaches 0 only as the followers' hazards do. The floor stops the walk first. The curve of the estimate is then of the size of the floor, and so is its standard error. Nothing in it reflects the binomial uncertainty of having seen no event.

The shipped rule holds a cell of (node, treatment level, cause) at 0 when no row of that level has the event. It does not see this case. Under the rule "treat if $W = 1$", followers and non-followers share both levels, and the non-followers have events.

With several causes, the terms of the other causes can have either sign, so a finite solution can exist beside the limit. The same holds for limit 1, where nodes before the full one add terms of either sign. The estimate at such a solution comes from the learner, not from the followers' data, and its standard error still leaves out the node that never varied. This is why the rule reads the sample and not the solver.

### 2.2 The rule

The rule returns what the iterated-mean estimator returns on the same rows. (A modified policy is the exception in form: its iterated-mean fit keeps followers of ratio 0 in the regression and returns 4e-13 with `separated_score_plugin`, also withheld. The comparison there is the identical dynamic rule.) With no follower event, every pseudo-outcome is 0, so the estimate is 0. With a full node and no other cause, the prediction there is 1, and every earlier pseudo-outcome is 1, whether the unit had its event or lived on to the full node.

| case | estimate | curve | status |
| --- | --- | --- | --- |
| limit allowed, inside the reach of the boundary-node supplement | 0 or 1 | 0 | `out_of_range_plugin` |
| limit allowed, outside that reach (repeats, isotonic, and the other cases of `estimator:11958`) | 0 or 1 | 0 | `constant_node_plugin` |
| limit excluded by `node_bounds` | the plug-in at the bound (below) | the plug-in curve there | `separated_score_plugin` |

**When a bound excludes the limit.**

- Limit 0 is excluded when the *target's own cause* has a lower bound above 0 at a node through the horizon that has followers.
- Limit 1 is excluded when every full node through the horizon is bounded, or when *another* cause has a lower bound above 0 at a node with followers up to the first unbounded full node. A bound on an earlier, partial node excludes nothing when a later full node is free. An upper bound of 1 excludes nothing: read "bounded" here as "with an upper bound below 1".

The estimate is then the plug-in with the cause at its bound. It starts from the hazards the other targets reach. For limit 0 it puts the cause's hazard at its lower bound (0 at a free node) at every node with followers. For limit 1 it puts the full node at the bound: the cause at its upper bound and the other causes at their lower bounds. With lower bounds of .002 at two nodes this is .003996, where today's walk stops at .004493, one floor above. For limit 1 after a free partial node it is a definition, not the end of the walk: the unsolvable score would push the partial node to 1 as well. For the partial nodes it takes the hazards of the last horizon at which the same regimen and cause was an ordinary target, and those of the walk when there is no such horizon (B2). Both algorithms then agree in the example of the challenge (.82; without this the iterative one gave .55). The interval is withheld in every case.

**A withheld value moves no other estimate** (B2). With `isotonic=True` the horizons of a curve are projected together. A value at an excluded limit leaves that projection. It is afterwards raised to the largest level before it, so that the curve does not fall. In 14 samples where visit 2 was full and bounded, the plan's earlier version moved the ordinary horizon 1 by 5 to 16 standard errors, and its interval covered in 0 of them. With the two changes it moves by at most .01, and covers in 14, as on the shipped code. A limit of 0 or 1 stays in the projection: it is the largest or smallest value possible, and moves nothing.

**The reason text.** `separated_score_plugin` says that the score has no finite solution. For limit 1 with a bound, one can exist (section 2.1). Its reason gains: "or the outcomes of the followers lie at a limit that a declared bound excludes".

With covariates after baseline a hazard at the bound does not give the level directly, because later nodes are regressions. There the excluded target keeps today's estimate, from a pass of its own (code item 6). When a free node after the bounded one also has no event, that route reports `constant_node_plugin`, which comes first in the table of statuses. Both withhold.

**The cells.** A limit target carries boundary cells, so its plug-in standard error includes the binomial supplement. It is printed as a diagnostic and gives no interval. The cells sit at the nodes the limit rests on: every node with followers for limit 0, the full nodes for limit 1. Every cell the shipped rule files through the horizon stays. At a node the limit rests on that the shipped rule does not hold for all followers, one cell with all followers replaces them. When no cell is shipped, the standard error for limit 0 equals the iterated mean's. For limit 1 after a partial node it is smaller (.00490 against .00695), because the iterated mean also counts the partial node, where the hazard did vary.

**A target is defined per regimen, cause and horizon.** One follower event at node 3 leaves horizons 1 and 2 at their limit and horizon 3 an ordinary estimate.

**The rule reads outcomes, and that is safe.** It is a fixed function of the sample, it only withholds, and at a law with a positive event probability among followers its chance goes to 0.

### 2.3 Alternatives rejected

| alternative | why not |
| --- | --- |
| withhold only, and keep the walk | the estimate stays at the floor (.0005 or 1e-12, depending on the regimens beside it). The neighbour's equation stays unsolved: beside an empty rule the control converged in 27% of 506 fits, against 100%, and moved by up to .89 of its standard error. The same happened beside a target whose limit a bound excludes: 0 of 30 converged, with a mean shift of .21 standard errors. With item 5 all 30 converge and the shift is 0. One-step fits took 24 s, against .1 s |
| add the binomial supplement around the floor estimate and show an interval | the interval has no derivation at a bound (F41), and at large samples the floor lies outside the supplement's own bound |
| hold every (node, level) cell in which the *followers* have no event, as the static-arm rule does | it repairs a case that is not broken. When only a level or some nodes are empty, today's intervals cover .92 to 1.0, and this made them 1.2 to 13 times wider |
| hold the followers' cells at 0 for the empty horizons and keep them at 0 for the later ones | the later horizons then widen (.080 to .280), and regimens that share those rows change |
| a new status | the two shipped statuses say what happened |

### 2.4 Ties with existing rules

- **No target is skipped because cells are held already.** Every exception tried left a false interval. For limit 0 the held cells of the followers say nothing about a level that the rule assigns and nobody took. For limit 1 a held hazard of 1 can round below 1.
- **Static arms do not change** where the shipped rule is right. A held cell has score 0, level 0 and its own cells already, and the rule sets the same values. A probe gave the same estimates, standard errors and neighbours to the last digit.
- `constant_node_plugin` comes before `separated_score_plugin`, as in `_parameter_status` today.
- A regimen with no follower at a node of the horizon is refused before the walk, as today. Item 7 makes that check read weights.

## 2a. Four questions

1. **Can it work at all?** Yes. A prototype ([prototype.patch](probes/prototype.patch)) gives the iterated-mean answer on the row's own example for both algorithms: 0, withheld, plug-in standard error .0009614 in both. A repair that knew the truth would gain nothing more, because no interval is shown. In 7,122 other estimates of the same simulations it changed no estimate, and no standard error by more than 2e-16. The 506 controls beside an empty rule do move, because their equation is now solved.
2. **Which routes reach the code?**

   | route | today | with the rule |
   | --- | --- | --- |
   | both algorithms, one or more nodes, treatment at several nodes | false interval | covered: T1, T4 |
   | modified policy | false interval | covered: T5 |
   | a cause absent among followers | .00044 (.00042 to .00047) | covered: T3 |
   | every follower has the event | .9997 (.99969 to .99972) | covered: T2 |
   | clusters, observation weights, rows of weight 0 | false interval | covered: T6 |
   | `repeats=`, isotonic calibration | false interval | `constant_node_plugin`: T7 |
   | `node_bounds`, lower bound 0 | false interval | covered: T8 |
   | `node_bounds`, lower bound above 0, static arms too | false interval at the bound | `separated_score_plugin`: T8 |
   | static arm, full node, observation weights | 24 of 60 show an interval, because 1 rounds below 1 | covered: T2 |
   | `rmst`, `rmtl`, differences, ratios | false interval | withheld: T9 |
   | percentile bootstrap | the draw enters | the draw enters at its limit: T10 |
   | studentized bootstrap band | the draw enters with the floor's tiny standard error, and the band is far too wide | infinite deviation, or no band: T10 |
   | `isotonic=True` beside an excluded limit | horizons are projected together | the value leaves the projection: T7 |
   | nodes with followers of weight 0 only | an interval from rows of weight 0 | refused, both survival models: T15 |
   | a policy level that only rows of weight 0 received | a tight interval from no data, on every model | refused: T15 |
   | three arms, clusters with weights, two causes with one at a bound | false interval | run in the check, equal to the iterated mean where it applies: T6, T8 |
   | delayed entry; `RieszLTMLE` | no such argument on this route; survival is refused | untouched: T11 pins the refusal |
   | `stopping=`, `iterate="best"`, `step_bound=` | false interval | covered: T1 |
   | saved results, replayed bounds, jackknife and replicate refits | not probed | T10 |
   | `msm=` | a coefficient that only the empty regimen determines is withheld already (`few_deciding_units_plugin`). A trend across regimens converges, with ordinary widths | untouched: T11 |
   | covariates after baseline | withheld, but at .0066 or .867 instead of 0 or 1 when a rule assigns a treatment nobody took | covered: T16 |
   | covariates after baseline with a lower bound above 0 | false interval at the bound | `separated_score_plugin`: T16 |
   | a rule that assigns a treatment nobody took | false interval | covered: T1 |
   | stochastic regimen | false interval | covered: T5 |
3. **Which input would break the rule?** The hardest tried: a law whose first two visits have almost no events (278 empty targets), a rule whose followers have no event at one level only, a node with none between two that have some, all followers with an event but split between two causes, and a contrast whose discordant followers have no event. In the last, both arms have events and the interval of the difference covered in 86 of 86. In the split-cause case the interval has an ordinary width (standard error .020). Neither needs the rule.
4. **What ends the row?** A registered study that would lose more fits than its rules allow (section 5), if no narrower rule keeps them. None is expected.

## 3. Code

1. **The limits.** One function takes the followers by node, the event indicators and the bounds, and returns a frozen record `limits` of three boolean arrays by regimen, cause and time: `zero`, `one` and `excluded` (section 2.2), or `None` when all are empty. It lives in `hazard` and serves all routes. `HazardInputs` (`hazard:580`) carries the record. A method `follows(regimen)` returns the followers from `path_weight()` on several treatment nodes, `loss_weight` on a policy, and the regimen's probability of the observed level times the inverse weight otherwise, each with a positive observation weight. The record is computed where the inputs are built for `target_regimens` (`:4835`) and `target_mtp` (`:5040`), and never for `target_hazard_msm` (`:5302`). Every new branch is skipped when it is `None`.
2. **The walk.** `scores` (`:3286`) returns 0 for every target in `limits`, the excluded ones too, so it leaves the direction, the norm and the convergence test. `solve_per_horizon` (`:3800`) also zeroes its direction and its clever column, for the Newton step (`:4021`) and the bounded step (`:4147`). The one-step walk (`:4953`) needs only the score. If every target of a walk is in `limits`, the walk stops at once as converged.
3. **The estimate.** `influence` (`:3310`) returns level 0 or 1 and a zero curve. For an excluded target, `_target` (`:4953`) builds the state at the bound from the state the walk returns, and reads the level and the curve of that one target there. It moves every slot that the plug-in reads and the slot that the residual reads. For a policy at a continuous node these differ, since the observed slot has plug-in probability 0 (`mtp_inputs`, `:2455`). A free full node whose limit another cause's bound excludes needs the state's `full` flag, because no finite logit gives a hazard of 1. Both algorithms report `initial_levels` of a limit target as the untargeted plug-in: today the one-step record would take it from `influence` and the other from the state, and the two would differ.
4. **The record.** `HazardFit` (`:1422`) keeps the target in `targets` with score 0 and gains `limit_targets`, a tuple of (label, cause, horizon, value). It must stay in `targets`: `_hazard_score_row` (`validation/longitudinal.py:1299`) looks a missing target up under another regimen's name and would report that one's score. The row says that the target is at its limit and was not solved.
5. **The cells.** `_cell_fits` (`:5152`) files the cells of section 2.2 in `hazard_boundary` and `hazard_constant_nodes` (`sequential:1289`), so `constant_nodes`, `boundary_loadings` (`sequential:5244`) and `_parameter_status` (`estimator:6664`) need no change. An excluded target files none.
6. **The excluded limit.** `RegimenFit` gains `hazard_limit_excluded: bool`, and `_separated` (`estimator:6687`) returns true for it. 

   **Covariates after baseline** (`hazard_backward.py:1008`). One pass serves all causes and horizons of a regimen, with one walk per node. `backward_pass` computes `limits` from `weight` and the observation weights before its loop, and gives each node panel the part from that node on, so `scores` drops the targets. `_assemble` (`:1122`) sets the level and the curve of a limit target, and `_regimen_fits` (`:1673`) sets the flag and, for a limit target, at least its follower nodes as constant nodes. When a target is excluded, a second pass without the mask gives that target's estimate and curve, as today. The masked pass alone would give the untargeted fit: .081 in a sample without events. The second pass runs only then, and only for the targeted pass, not for the untargeted passes that make stitched folds. It fits its continuations inside `not_kept(...)`: with `keep_learners=True` a second fit under the same key raises a `KeepingError`. It records no width and warns about no convergence. `limit_targets` marks the target as "at a bound, from a separate pass", with that pass's convergence and step count, so `validate()` and a saved result show that it did not converge. The fit count of `plan_time_varying` (`:1554`) includes it as an upper bound.
7. **Messages.** `HazardFit.bound_excludes_data` lists a node and cause for item 6 as it does for a cell. The warning of `_warn_parameter_statuses` (`estimator:6819`) names the regimen and says that none of its followers had the event through the horizon, or all did, and that a later horizon may give an interval.

8. **The refusal.** `_require_regimen_followers` (`sequential:3783`) and `_check_policy_arm_support` (`sequential:3744`) are the shared checks of every sequential fit and of every training complement. Both read only rows of positive observation weight. In the second this applies to the rows at risk, whose policy probability it reads, and to the fitted rows. Masking the fitted rows alone would refuse a valid fit in which only rows of weight 0 are given the level. The mask is applied inside the two functions, so that the preflight, the recursion and the replicate refits (`frequency.py:536`) cannot differ. `_risk_set_hint` (`sequential:6842`) counts the same rows. With observation weights the messages say 'of positive weight'. The covariates-after-baseline route and the hazard route reach it through the same preflight; where one does not, it calls it before its first walk. `_rule_hint` (`sequential:6866`) returns an empty hint for a node beyond the plan's last treatment, so the refusal is raised. A bootstrap draw or a replicate refit that loses its weighted followers raises, and counts as a failed draw or replicate, as it does when the rows are absent. The bootstrap that reweights instead of resampling follows the same rule.
9. **The projection.** `_project_fits` (`estimator:4979`) leaves out levels with `hazard_limit_excluded`, projects the rest, and raises the left-out ones to the largest level before them. `_target` keeps, per regimen and cause, the state of the last horizon that was an ordinary target, for the value of an excluded limit 1.
10. **The band.** `studentized_critical_value` (`inference/bootstrap.py`) reads a draw whose standard errors are finite and not negative, and sets its maximum to infinity when one is 0. When the order statistic is infinite, `bootstrap_band` returns no band and a reason: "too many draws have a standard error of 0 for an estimate". Draws with a missing estimate stay out. The function is shared, so bands of the iterated mean with such draws change as well, and no others.

The newest prototype is [fix.patch](evidence-review/fix.patch). It lacks the second pass, the refusal on covariates after baseline and the reason of a missing band, and it does not refuse weight-0 survivors of a full node. It is a sketch of the arithmetic. Do not copy its environment switch or its cell code.

## 4. Tests

One module, `tests/unit/test_hazard_limit_targets.py`, library tier. A test that compares the two survival models at a limit must hold no follower of weight 0 with the other outcome: the iterated mean reads such rows when it decides that a node is constant, and gives 4e-13 with another withheld status. Each test names the mutation that must fail it.

| test | asserts | mutation |
| --- | --- | --- |
| T1 | on the review's example, and on a law where the rule assigns a treatment nobody took, both algorithms: estimate 0, status, and contrasts equal the iterated-mean fit's, and on the first law the plug-in standard error too; the walk converges; also with `stopping="scaled_var"`, `iterate="best"` and `step_bound=` | drop the rule; skip a target whose followers' cells are held |
| T2 | the mirror: estimate exactly 1, withheld, as the iterated mean. A second law with an earlier partial node. A static arm with a full node and observation weights, on a sample where the shipped level rounds below 1. An unweighted static arm keeps its cells and plug-in standard error, with two causes too. The censored sample of the challenge (B1), where the score has a finite solution at .75: the estimate is 1, withheld, as the iterated mean | skip limit 1 when the cells are held; keep a target whose initial score is 0 |
| T3 | two causes, one absent among followers: only that cause is at its limit. All followers have an event but of two causes: neither is at limit 1 | read any event instead of the cause's; drop the "no other cause" clause |
| T4 | first follower event at node 3: horizons 1 and 2 at the limit, horizon 3 an ordinary estimate, equal to the fit that asks only for horizon 3. Treatment at two nodes, where only the joint history separates followers | make the rule per regimen instead of per horizon; read the first node's follower mask |
| T5 | a policy that equals the rule gives the estimate and status of that dynamic rule under the hazard fit. A stochastic regimen with mass on the followers' levels only gives the iterated mean's | use the numerator without its positivity |
| T6 | a follower with an event but weight 0 does not lift the limit; with a small positive weight it does. Clustered supplement counts clusters, and equals the iterated mean's | drop the weight clause |
| T7 | `repeats=2` and isotonic give `constant_node_plugin`. Both algorithms, with and without `isotonic=True`, a full visit 2 with an upper bound: horizon 1 has the estimate and interval of the fit that asks for horizon 1 alone, and the curve does not fall. `_project_fits` on two given levels, an ordinary .80 and an excluded .55, returns .80 and .80 and leaves the ordinary curve unchanged. With the excluded level in the projection both are .675. The learner is wrong at visit 1, as in the check's case 2 | skip the boundary cells; leave the excluded level in the projection (caught by the two given levels); start from the untargeted state |
| T8 | lower bound 0: as T1. Lower bound .002 at two nodes: the rule and a static arm read .003996 by hand, with `separated_score_plugin`, and the control equals the fit without the target. Two causes: a lower bound on the other cause does not exclude limit 0. Limit 1: a bound on the partial node only gives exactly 1 and `out_of_range_plugin`; a bound on the only full node excludes it; so does a lower bound on another cause before the full node. A bounded node after the horizon changes nothing. One bounded policy at a continuous node, with the plug-in and its standard error by hand. For limit 1 the expected value is written by hand and is the same for both algorithms when an earlier horizon is ordinary. The censored sample of B1 with visit 2 bounded: withheld. The two causes sum to at most 1 | drop `excluded`; keep the excluded target in the step; read bounds over all nodes; read the other cause's bound; count any bounded node for limit 1 |
| T9 | one restricted mean with an excluded first horizon by hand. A ratio with a limit of 0 is refused, and one with a limit of 1 withheld. `rmst`, `rmtl`, differences (0 minus 0 too) and ratios that read the target are withheld, and those that do not are not. A restricted mean with only its first horizon at a limit is withheld | return an unflagged fit |
| T10 | save and load, replayed `g_bounds`, a percentile draw at the limit is kept, and a jackknife refit at the limit counts as other withheld refits do. A hand example has 40 draws with deviations 1 to 40 and standard errors of 1, the first of them then set to 0. At 90% the rank is 37: with 2 zeros the critical value is 39, with 20 there is no band. At 95% the rank is 39: with 1 zero the critical value is 40, with 2 there is no band. Each case reads 40 draws, and a missing band states its reason. A fit whose draws have no standard error of 0 keeps its band bit for bit. A replicate that loses its weighted followers counts as failed | drop the field from the copy; leave out draws at the limit; print a band with infinite or missing limits |
| T11 | bit-identity with the code before the change: static, dynamic, stochastic and policy fits without a limit target; a static arm with an empty cell; `msm=`; covariates after baseline without a limit target | file one follower cell in place of the shipped cells of a static arm (two causes); apply the rule to the working model |
| T12 | the neighbour: control estimates and standard errors beside an empty rule equal the fit without the rule, to solver tolerance, and so does the whole influence curve | keep the target's direction in the step |
| T13 | near miss: one follower event keeps an ordinary interval | test `<= 1` |
| T14 | `validate()` finds the score row of a limit target and says that it was not solved. `converged`, `n_iter` and `initial_levels` agree between the algorithms' definitions, and a fit with only limit targets reports 0 steps | drop the target from `HazardFit.targets`; read `initial_levels` after the limit is set |
| T16 | covariates after baseline: limits 0 and 1 are exact and withheld, on the law of T1's second case too; a lower bound on every node gives `separated_score_plugin` with today's estimate, also with `keep_learners=True`, and with a later free empty node `constant_node_plugin`; horizon 2 beside an excluded horizon 1 converges and equals the fit that asks for horizon 2 alone, in sample and cross-fitted | drop the mask; drop the second pass; read all rows instead of followers |
| T15 | a rule whose followers all fail at node 1, asked for horizon 2, raises the refusal of a static arm, on both survival models. The rows of the check's B4 table are refused, on both models: a later node with followers of weight 0 only, for a rule and a static arm, bounded and not; all followers of weight 0; weight-0 survivors of a full node; a training complement without a weighted follower; a covariate after baseline. The sample with weight-0 survivors of a full node and the sample without them raise the same refusal, and both give 1, withheld, at horizon 1 alone. A policy with probability .9 on a level that only rows of weight 0 received is refused on both survival models and for a mean outcome, in sample and with five folds. With one weighted row at that level the in-sample fit is unchanged and the five-fold fit is refused. When only rows of weight 0 are given the level by the policy, the fit is unchanged. A weighted sample with 30% zeros and support in every arm is bit-identical to the code before the change. The same samples with a small positive weight fit | drop the guard; count rows instead of weights; mask the followers only; mask the fitted rows of the arm check only |

`test_hazard_mtp.py::test_a_held_dose_cell_holds_every_slot` changes. Its mutation removes a hold, and the new rule now catches that law too, so the test needs a law with one follower event. With the prototype the other failures in 388 tests of 11 modules were two of `test_the_loss_is_weighted_by_omega`, which fail on `e59fdeb8` without it too. The two modules on covariates after baseline pass with it.

## 5. Studies

**No new study.** The row shows no interval that is hidden today and derives none. It removes intervals and returns the estimate of a method whose rule ships. The critical value of the bootstrap band only rises, or the band is withheld. In 200-draw bands on 400 rows with rule risk .02, joint coverage was .864 with these draws left out, and .990 with them counted.

**First step: count the existing draws.** A registered study could lose fits. From the laws and seeds alone, without fitting, count, for each registered hazard study, the draws with a limit target. Leave out limit 0 only when the shipped rule holds the cause in every cell the regimen *reads*, taken or not, since nothing changes there. Count also the draws with a zero standard error in the studies of the bootstrap band, on both survival models, and draws with a follower of weight 0 (none is expected without observation weights). A draw counts whole, because the other estimates beside such a target move. A draw with followers of weight 0 counts only when the new check could decide differently: a fit, refit or training complement in which a regimen has no follower of positive weight at a node it reads, or a policy asks, on a row of positive weight, for a level that no such follower received (ruling of 2026-12-29, after the first count). Include static arms with a full node, stochastic regimens, bounded fits with covariates after baseline, and restricted means, which read every horizon. The likely ones have a rule, a policy or `node_bounds`: `point_survival_curve_properties`, `hazard_multinode_properties`, `hazard_mtp_properties`, `survival_node_bounds_properties`, `option_ratio_trim_hazard`, and their `canonical_*` partners. List any other from `git grep` over `tests/studies` for hazard fits. The table goes in `studies.md`.

| count in a study | reading |
| --- | --- |
| 0, expected: these laws have 1,000 rows or more and moderate hazards | nothing changes, by T11 |
| above 0 | first ask whether any registered margin (coverage, joint coverage, standard-error ratio, bias, failures) could turn if every affected draw counted against it. If one could, stop and tell the coordinator: the study reruns under the usual rule, or the row ends (2a, question 4) |
| above 0, and no margin can turn | the numbers can only move. A row in `tests/canonical/recorded-before.md` |

The count costs minutes on one machine. No runner is needed.

## 6. Plots and assessment

No new estimator, engine, target, option, status or support key, so `KINDS` and the plot result matrix gain nothing. Which results reach the shipped statuses changes:

| operation | answer | shown by |
| --- | --- | --- |
| survival, incidence, forest and effect plots; `summary()`; `to_frame()` | the point at 0 or 1 without an interval, as for the iterated-mean fit | T9, one curve drawn |
| targeting curve | unchanged: it ranks rows by a score and never reads the hazard walk | unchanged |
| truncation curve with several bounds | each bound is a fit of its own and takes the rule | T10 |
| `contrast()`, `simultaneous_bands()`, sensitivity bounds, E-value | refused or withheld with the status's reason | T9 |
| `validate()`, `assess()` | run, and show the status | T14 |
| `refute()` | runs; a test that needs an interval reads `descriptive`, as for other withheld estimates | unchanged |
| balance, overlap, learner assessments | unchanged: they read no interval | unchanged |

## 7. Docs

- `technical-reference/longitudinal-tmle.md:1634`, "A hazard cell with no event": the rule, its two limits and the bounded case. Line 1642 says that a zero within a stratum is not a held cell. That stays true, and gains the case where all followers share the zero. Also the rows on held cells at `:1700` and `:1845`, and the recorded combination case.
- `technical-reference/inference.md`: the rows of `out_of_range_plugin`, `constant_node_plugin` and `separated_score_plugin`.
- `technical-reference/scope-and-refusals.md:153`, `architecture-invariants.md:330` (`_parameter_status`, which gains the excluded limit) and `:1015` (held cells, described by level only), `hard-stop-review.md:129`, and `user-guide/survival.md:83`, which speaks only of an arm.
- `roadmap.md`: F31 and F41 gain hazard fits, and the combination case. The X347 row leaves the backlog.
- `technical-reference/inference.md` on the bootstrap band, and the docs on observation weights: support is counted in rows of positive weight. With covariates after baseline a value at a bound lies one floor above it (.0119 for .01).
- The release note: these estimates change from a tiny number to 0 or 1, and lose their interval, and so does a restricted mean that sums one of them. Some weighted samples are now refused in every longitudinal fit with these checks, and some bootstrap bands are wider or absent.

## 8. Order of work and dependencies

1. **Needs X337 on main**, for the outcome floor and `_separated`. Start in a fresh thread from main after it lands.
2. **Independent of X345 and X336.** X345 states that it leaves `LTMLE(survival_model="hazard")` alone, and X336 changes replicate refits. The overlap is text: `_parameter_status`, the reasons in `_inference_status.py`, the longitudinal page, F31 and F41. The first that is ready lands first, and the later one takes main. If X345 lands first, its `constant_node_plugin` text already speaks of any constant, and this row adds only the hazard sentence.
3. Steps: the count of section 5; code items 1 to 6 for baseline covariates with T1 to T9, T12 and T13; then covariates after baseline with T16; then the rest with T10, T11, T14 and T15; docs; implementation review; one independent review of the finished change; merge. The band count of section 5 is part of the first step.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Should the fit give an upper limit such as 3 divided by the number of followers? | Not in this row. F41 owns an interval at a bound, for all estimators at once |
| 2. Should the plug-in diagnostic of a limit target count followers per node or per treatment level? | Per node, at the nodes the limit rests on. No interval reads it |
| 3. Should the combination case be repaired by dropping one of the targets? | No. No target is at a limit there, and its intervals behaved. The record in the docs is enough |
