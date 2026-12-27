# X347 plan: report a regimen whose followers have no event at its limit, and withhold its interval

Rev 1, 2026-12-27

Code is cited at cleverly-tmle `e59fdeb8` (the X337 branch), because this row is built on X337. `hazard`, `sequential` and `estimator` are the modules of `src/cleverly/longitudinal/`. Numbers are in [probes/results.md](probes/results.md).

**In short.** When none of a regimen's followers has the event, the targeting step of a hazard-survival fit has nothing to stop it. It pushes the followers' hazards down until a numerical floor stops it, and the result shows a tight interval around that floor. In 408 simulated targets of that kind, on two of the three laws tried, the interval covered the truth 8 times. On the third a shipped rule already catches half (probes). The iterated-mean fit of the same data gives exactly 0 and withholds the interval. This row makes the hazard fit do the same: the estimate is 0, no interval is shown, and the target leaves the targeting step, so it no longer disturbs the regimens beside it.

## 0. Sources read

| source | what it gives |
| --- | --- |
| [finding 3 of the X337 review](../X337/independent-review-check.md) | the defect, on one node and one cause |
| `docs/technical-reference/longitudinal-tmle.md:1332`, "A node with no event", and `:1634`, "A hazard cell with no event" | the shipped rules: a node regression without events is held at a constant, and an estimate at its bound is withheld |
| `docs/roadmap.md`, F31 and F41 | the limits those rules record |
| [X345](../X345/plan.md), sections 1, 2.2 and 2.2a | the neighbour row. It leaves the hazard walks alone |
| [X337](../X337/plan.md) | the outcome floor and the separation status that this row reads |

No paper was read. Section 2 is arithmetic on the score and on the plug-in variance.

## 1. Scope

**Ships**, for `LTMLE(survival_model="hazard")` without a working model and with baseline covariates only, for every regimen kind the fit accepts (static, dynamic, stochastic, and a modified policy):

1. **Limit 0.** No follower of the regimen has the cause at any node through the horizon. The estimate is 0.
2. **Limit 1.** At some node through the horizon every follower at risk has an event, and no follower has an event of another cause through the horizon. The estimate is 1.
3. Both are withheld by statuses that ship already, with every contrast, ratio, restricted mean or lost time that reads them.
4. The target leaves the targeting step. The other targets are solved as if it had not been asked for.
5. Where the user's `node_bounds` exclude the limit, the estimate stays as today and its interval is withheld with `separated_score_plugin`.

A follower is a unit at risk at a node, with a positive observation weight, to whose observed treatment history the regimen gives positive probability. With `node_bounds`, item 5 also covers a static arm: a lower bound above 0 hides the empty cell from the shipped rule today.

**This is wider than the row's title.** The title says "withhold". Withholding alone would leave the estimate at an arbitrary floor, the neighbour's equation unsolved, and the walk running for 20,000 useless steps (section 2.3).

**Unchanged.** Working models (`msm=`) and covariates after baseline: both have their own rules, and no false interval was found (section 2a, question 2). `SurvivalCTMLE`, separable effects and `drift` take static arms only. Hazard fits of learned rules are refused already (`learned.py:386`, `:420`).

**Recorded, not repaired.** A *combination* of targets can have no joint solution although each target has events: two horizons with no follower event between them, or two regimens that share the only events. Such a fit still reports that it did not converge and reads `experimental`. Its intervals covered .98 in 162 cases, and it differs from the iterated-mean estimate by .089 standard errors on average, against .093 for converged fits.

## 2. Theory

The estimand, its identification, its influence curve and its remainder do not change. The linear-remainder question does not arise: the row adds no reduced regression and no interval.

### 2.1 The defect

For one cause, the score of regimen $r$ at horizon $t$ is

$$\sum_i \omega_i \sum_{k \le t} H_{ik}\,\frac{S_i(t)}{S_i(k)}\,\{dN_i(k) - \lambda_i(k)\},$$

where $H_{ik}$ is positive on followers and 0 elsewhere. If $dN = 0$ on every follower, each term is negative at every hazard above 0. No finite solution exists, and the sum reaches 0 only as the followers' hazards do. The floor stops the walk first. The curve of the estimate is then of the size of the floor, and so is its standard error. Nothing in it reflects the binomial uncertainty of having seen no event.

The shipped rule holds a cell of (node, treatment level, cause) at 0 when no row of that level has the event. It does not see this case. Under the rule "treat if $W = 1$", followers and non-followers share both levels, and the non-followers have events.

With several causes, the terms of the other causes can have either sign, so a finite solution can exist beside the limit. The same holds for limit 1, where nodes before the full one add terms of either sign. The estimate at such a solution comes from the learner, not from the followers' data, and its standard error still leaves out the node that never varied. This is why the rule reads the sample and not the solver.

### 2.2 The rule

The rule returns what the iterated-mean estimator returns on the same rows. With no follower event, every pseudo-outcome is 0, so the estimate is 0. With a full node and no other cause, the prediction there is 1, and every earlier pseudo-outcome is 1, whether the unit had its event or lived on to the full node.

| case | estimate | curve | status |
| --- | --- | --- | --- |
| limit allowed, inside the reach of the boundary-node supplement | 0 or 1 | 0 | `out_of_range_plugin` |
| limit allowed, outside that reach (repeats, isotonic, and the other cases of `estimator:11958`) | 0 or 1 | 0 | `constant_node_plugin` |
| limit excluded by `node_bounds`: a lower bound above 0 at a node of the horizon with followers (limit 0), or any bounded such node (limit 1) | as today | as today | `separated_score_plugin` |

The estimate carries the followers of each node as boundary cells, so its plug-in standard error is the binomial supplement of that node. It is printed as a diagnostic and gives no interval.

**A target is defined per regimen, cause and horizon.** One follower event at node 3 leaves horizons 1 and 2 at their limit and horizon 3 an ordinary estimate.

**The rule reads outcomes, and that is safe.** It is a fixed function of the sample, it only withholds, and at a law with a positive event probability among followers its chance goes to 0.

### 2.3 Alternatives rejected

| alternative | why not |
| --- | --- |
| withhold only, and keep the walk | the estimate stays at the floor (.0005 or 1e-12, depending on the regimens beside it). The neighbour's equation stays unsolved: beside an empty rule the control converged in 27% of 506 fits, against 100%, and moved by up to .89 of its standard error. One-step fits took 24 s, against .1 s |
| add the binomial supplement around the floor estimate and show an interval | the interval has no derivation at a bound (F41), and at large samples the floor lies outside the supplement's own bound |
| hold every (node, level) cell in which the *followers* have no event, as the static-arm rule does | it repairs a case that is not broken. When only a level or some nodes are empty, today's intervals cover .92 to 1.0, and this made them 1.2 to 13 times wider |
| hold the followers' cells at 0 for the empty horizons and keep them at 0 for the later ones | the later horizons then widen (.080 to .280), and regimens that share those rows change |
| a new status | the two shipped statuses say what happened |

### 2.4 Ties with existing rules

- When every cell a regimen reads is held already, as for a static arm, the shipped path gives the same answer and stays in charge. The new rule skips such targets, so those fits stay bit-identical.
- `constant_node_plugin` comes before `separated_score_plugin`, as in `_parameter_status` today.
- A regimen with no follower at all at a node is refused before the walk, as today. The rule requires at least one follower.

## 2a. Four questions

1. **Can it work at all?** Yes. A prototype ([prototype.patch](probes/prototype.patch)) gives the iterated-mean answer on the row's own example for both algorithms: 0, withheld, plug-in standard error .0009614 in both. A repair that knew the truth would gain nothing more, because no interval is shown. In 7,122 other estimates of the same simulations it changed no estimate, and no standard error by more than 2e-16.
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
   | `rmst`, `rmtl`, differences, ratios | false interval | withheld: T9 |
   | bootstrap refits | the draw enters | the draw enters at its limit: T10 |
   | `stopping=`, `iterate="best"`, `step_bound=` | false interval | covered: T1 |
   | saved results, replayed bounds, jackknife and replicate refits | not probed | T10 |
   | `msm=` | a coefficient that only the empty regimen determines is withheld already (`few_deciding_units_plugin`). A trend across regimens converges, with ordinary widths | untouched: T11 |
   | covariates after baseline | holds cells over followers already, and withholds | untouched: T11 |
3. **Which input would break the rule?** The hardest tried: a law whose first two visits have almost no events (278 empty targets), a rule whose followers have no event at one level only, a node with none between two that have some, all followers with an event but split between two causes, and a contrast whose discordant followers have no event. In the last, both arms have events and the interval of the difference covered in 86 of 86. In the split-cause case the interval has an ordinary width (standard error .020). Neither needs the rule.
4. **What ends the row?** A registered study that would lose more fits than its rules allow (section 5), if no narrower rule keeps them. None is expected.

## 3. Code

1. **`HazardInputs`** (`hazard:580`): a frozen record `limits` of three boolean arrays by regimen, cause and time: `zero`, `one` and `excluded`. A method `follows(regimen)` returns followers by node from `path_weight()` on several treatment nodes, `loss_weight` on a policy, and the regimen's probability of the observed level times the inverse weight otherwise, each with a positive observation weight. The record is computed once, where the inputs are built for `target_regimens` (`:4835`) and `target_mtp` (`:5040`), and never for `target_hazard_msm` (`:5302`). `limits` is `None` when no target is at a limit, and every new branch is skipped then.
2. **The walk.** `scores` (`:3286`) returns 0 for a target at its limit, so it leaves the direction, the norm and the convergence test. `solve_per_horizon` (`:3800`) also zeroes its direction and its clever column, for the Newton step (`:4021`) and the bounded step (`:4147`). The one-step walk (`:4953`) needs only the score. If every target of a walk is at its limit, the walk stops at once as converged.
3. **The estimate.** `influence` (`:3310`) returns level 0 or 1 and a zero curve. `walk_curve` (`:4523`), which the targeting curve reads, does the same.
4. **The record.** `HazardFit` (`:1422`) keeps the target in `targets` with score 0 and gains `limit_targets`, a tuple of (label, cause, horizon, value). It must stay in `targets`: `_hazard_score_row` (`validation/longitudinal.py:1299`) looks a missing target up under another regimen's name and would report that one's score. The row says that the target is at its limit and was not solved.
5. **The cells.** `_cell_fits` (`:5152`) gives a limit target its boundary cells: one per node of the horizon with followers for limit 0, and the full nodes for limit 1, each holding the followers as rows. They fill `hazard_boundary` and `hazard_constant_nodes` (`sequential:1289`), so `constant_nodes`, `boundary_loadings` (`sequential:5244`) and `_parameter_status` (`estimator:6664`) need no change.
6. **The excluded limit.** `RegimenFit` gains `hazard_limit_excluded: bool`, and `_separated` (`estimator:6687`) returns true for it.
7. **Messages.** `HazardFit.bound_excludes_data` lists a node and cause for item 6 as it does for a cell. The warning of `_warn_parameter_statuses` (`estimator:6819`) names the regimen and says that none of its followers had the event through the horizon, or all did, and that a later horizon may give an interval.

The prototype is a sketch of the arithmetic. Do not copy its environment switch or its cell code.

## 4. Tests

One module, `tests/unit/test_hazard_limit_targets.py`, library tier. Each test names the mutation that must fail it.

| test | asserts | mutation |
| --- | --- | --- |
| T1 | on the review's example, both algorithms: estimate 0, status, plug-in standard error and contrasts equal the iterated-mean fit's; the walk converges; also with `stopping="scaled_var"`, `iterate="best"` and `step_bound=` | drop the rule |
| T2 | the mirror: estimate 1, withheld, equal to the iterated mean. A second law with an earlier partial node | compute limit 1 at the last node only |
| T3 | two causes, one absent among followers: only that cause is at its limit. All followers have an event but of two causes: neither is at limit 1 | read any event instead of the cause's; drop the "no other cause" clause |
| T4 | first follower event at node 3: horizons 1 and 2 at the limit, horizon 3 an ordinary estimate, equal to the fit that asks only for horizon 3. Treatment at two nodes, where only the joint history separates followers | make the rule per regimen instead of per horizon; read the first node's follower mask |
| T5 | a policy that equals the rule gives the rule's estimate and status | use the numerator without its positivity |
| T6 | a follower with an event but weight 0 does not lift the limit; with a small positive weight it does. Clustered supplement counts clusters, and equals the iterated mean's | drop the weight clause |
| T7 | `repeats=2` and isotonic give `constant_node_plugin` | skip the boundary cells |
| T8 | lower bound 0: as T1. Lower bound .001: estimate unchanged, `separated_score_plugin`, for a rule and for a static arm. An upper bound below 1 with limit 1: the same. A bounded node after the horizon or without followers changes nothing | drop `excluded`; read bounds over all nodes |
| T9 | `rmst`, `rmtl`, differences and ratios that read the target are withheld, and those that do not are not | return an unflagged fit |
| T10 | save and load, replayed `g_bounds`, a bootstrap draw at the limit is kept, and a jackknife refit at the limit counts as other withheld refits do | drop the field from the copy |
| T11 | bit-identity with the code before the change: static, dynamic, stochastic and policy fits without a limit target; a static arm with an empty cell; `msm=`; covariates after baseline | apply the rule to held static cells or to the working model |
| T12 | the neighbour: control estimates and standard errors beside an empty rule equal the fit without the rule, to solver tolerance | keep the target's direction in the step |
| T13 | near miss: one follower event keeps an ordinary interval | test `<= 1` |
| T14 | `validate()` finds the score row of a limit target and says that it was not solved. The targeting curve draws the limit | drop the target from `HazardFit.targets` |

`test_hazard_mtp.py::test_a_held_dose_cell_holds_every_slot` changes. Its mutation removes a hold, and the new rule now catches that law too, so the test needs a law with one follower event. With the prototype the other failures in 388 tests of 11 modules were two of `test_the_loss_is_weighted_by_omega`, which fail on `e59fdeb8` without it too.

## 5. Studies

**No new study.** The row shows no interval that is hidden today and derives none. It removes intervals and returns the estimate of a method whose rule ships.

**First step: count the existing draws.** A registered study could lose fits. From the laws and seeds alone, without fitting, count the limit targets of each registered hazard study that has a dynamic rule, a policy or `node_bounds`: `point_survival_curve_properties`, `hazard_multinode_properties`, `hazard_mtp_properties`, `survival_node_bounds_properties`, `option_ratio_trim_hazard`, and their `canonical_*` partners. List any other from `git grep` over `tests/studies` for hazard fits. The table goes in `studies.md`.

| count in a study | reading |
| --- | --- |
| 0, expected: these laws have 1,000 rows or more and moderate hazards | nothing changes, by T11 |
| above 0, and the lost fits stay within the study's failure rule | the numbers can only move. A row in `tests/canonical/recorded-before.md` |
| above 0, and a verdict could turn | stop and tell the coordinator. The study reruns under the usual rule, or the row ends (2a, question 4) |

The count costs minutes on one machine. No runner is needed.

## 6. Plots and assessment

No new estimator, engine, target, option, status or support key, so `KINDS` and the plot result matrix gain nothing. Which results reach the shipped statuses changes:

| operation | answer | shown by |
| --- | --- | --- |
| survival, incidence, forest and effect plots; `summary()`; `to_frame()` | the point at 0 or 1 without an interval, as for the iterated-mean fit | T9, one curve drawn |
| targeting curve | drawn at the limit, at every step | T14 |
| `contrast()`, `simultaneous_bands()`, sensitivity bounds, E-value | refused or withheld with the status's reason | T9 |
| `validate()`, `assess()` | run, and show the status | T14 |
| `refute()` | runs; a test that needs an interval reads `descriptive`, as for other withheld estimates | unchanged |
| balance, overlap, learner assessments | unchanged: they read no interval | unchanged |

## 7. Docs

- `technical-reference/longitudinal-tmle.md:1634`, "A hazard cell with no event": the rule, its two limits and the bounded case. Line 1642 says that a zero within a stratum is not a held cell. That stays true, and gains the case where all followers share the zero. Also the rows on held cells at `:1700` and `:1845`, and the recorded combination case.
- `technical-reference/inference.md`: the rows of `out_of_range_plugin`, `constant_node_plugin` and `separated_score_plugin`.
- `technical-reference/scope-and-refusals.md:153`, `architecture-invariants.md` (who sets each status), `hard-stop-review.md:129`.
- `roadmap.md`: F31 and F41 gain hazard fits, and the combination case. The X347 row leaves the backlog.
- The release note: these estimates change from a tiny number to 0 or 1, and lose their interval.

## 8. Order of work and dependencies

1. **Needs X337 on main**, for the outcome floor and `_separated`. Start in a fresh thread from main after it lands.
2. **Independent of X345 and X336.** X345 states that it leaves `LTMLE(survival_model="hazard")` alone, and X336 changes replicate refits. The overlap is text: `_parameter_status`, the reasons in `_inference_status.py`, the longitudinal page, F31 and F41. The first that is ready lands first, and the later one takes main. If X345 lands first, its `constant_node_plugin` text already speaks of any constant, and this row adds only the hazard sentence.
3. Steps: the count of section 5; code items 1 to 6 with T1 to T9, T12 and T13; then the rest with T10, T11 and T14; docs; implementation review; one independent review of the finished change; merge.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Should the fit give an upper limit such as 3 divided by the number of followers? | Not in this row. F41 owns an interval at a bound, for all estimators at once |
| 2. Should the plug-in diagnostic of a limit target count followers per node or per treatment level? | Per node. The iterated-mean fit does that, so the two agree. No interval reads it |
| 3. Should the combination case be repaired by dropping one of the targets? | No. No target is at a limit there, and its intervals behaved. The record in the docs is enough |
