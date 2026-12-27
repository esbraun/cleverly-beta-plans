# X347 plan review, rev 1

**Verdict: amend then implement.**

Plan read at plans `422af6854`. Code read at cleverly-tmle `e59fdeb8`. Counts: 1 blocker, 3 majors, 6 minors, 0 nits.

The central rule is sound. In every ordinary case tried, the prototype gave the iterated-mean estimate and status, and left the neighbours at the values of a fit without the empty regimen. The findings are at the edges: `node_bounds`, covariates after baseline, and limit 1.

Scripts are in [probes](probes). Each runs as `. /tmp/p/env.sh; $PY <script>`. In their output, `off` is the shipped code, `drop` the prototype and `iter` the iterated mean.

## Plan claims checked

| claim | verdict |
| --- | --- |
| cited lines in `hazard`, `sequential`, `estimator`, `learned` and `validation/longitudinal` | the named object is at each line |
| the defect, on dynamic, stochastic, competing-cause and clustered fits | true (`e1`, `e3`, `e5`, `e9`) |
| 408 empty targets, 8 covered; 278 in `early`, 133 covered, 136 withheld | reproduced by rerunning `off0.py` on the stored output |
| 7,122 other estimates unchanged; 506 controls, convergence .27 to 1.00, shift up to .89 SE | reproduced the same way |
| estimate and status equal the iterated mean's | true for limits 0 and 1, two causes, a stochastic regimen, clusters, and 1 minus 0 |
| plug-in standard error equals the iterated mean's | true for limit 0. False for limit 1 after a partial node (finding 5) |
| neighbours are solved as if the target had not been asked for | true for dropped targets: the control is .7449175932382864 both ways (`e5`). False for excluded targets (finding 2) |
| static fits stay bit-identical | not for limit 1 (finding 3) |
| no false interval with covariates after baseline | false with `node_bounds` (finding 1) |
| `msm=` withholds a coefficient that only the empty regimen determines | true: `few_deciding_units_plugin` for a saturated and a reference-coded model (`e10`, `e13`) |
| `walk_curve` is read by the targeting curve | false (finding 6) |
| a regimen with no follower at a node is refused before the walk | true for a static arm. A rule crashes (finding 7) |
| linear remainder does not arise | agreed. No regression on an estimated index is added, and no interval |
| the section 2.3 rejections | supported. The `prefix` rejection rests on one data set |

## Findings

### 1. Blocker: the excluded case still prints a false interval with covariates after baseline

Section 1 leaves this route unchanged because "no false interval was found". The recorded probe (`routes2.py tv`) used no `node_bounds`. With a lower bound of .002, no event among the rule's followers and a true risk of 0, the shipped code gives (`e7.py`):

| target | estimate | interval | status |
| --- | --- | --- | --- |
| rule, t = 1 | .002003 | .001897 to .002116 | `influence_curve` |
| rule, t = 2 | .002250 | .002131 to .002376 | `influence_curve` |
| rule minus control, t = 2 | -.1761 | -.2088 to -.1476 | `influence_curve` |

This is the defect of item 5, on a route that the plan declares free of it. Without a bound the route does withhold (`constant_node_plugin`), and so does a full node with weights.

**Fix.** Apply `excluded` to this route as well: compute the limits per regimen in `hazard_backward._regimen_fits`, and set `hazard_limit_excluded`. Add the case to T8. Correct section 1 and the 2a table. T11 then covers this route only without bounds.

### 2. Major: an excluded target stays in the walk, so its neighbour keeps an interval from an unsolved equation

Item 5 keeps the estimate "as today", so the target still has no solution and still drives the shared walk. The plan rejects "withhold only" in section 2.3 for exactly this reason. In 30 data sets of 600 rows with a bound of .002 (`e16.py`), the control beside an excluded rule never converged, always showed its interval, and moved by .21 standard errors on average and .48 at most from the fit without the rule.

**Fix.** Take excluded targets out of the direction, the norm and the convergence test too. Their estimate is withheld, so report the plug-in at the state the other targets reach, or from a walk of their own. State which, and say that the estimate is not "as today". T8 then asserts the status and that the control equals the fit without the rule. T12 gets a bounded case.

### 3. Major: the skip rule is not defined for limit 1, and one reading leaves a false interval

Section 2.4 skips a target when "every cell a regimen reads is held already". A static arm with a partial node 1 and a full node 2 does not meet that, because the cell at node 1 is not held. The new rule therefore takes it over, against the bit-identity claim. In `e3.py` the plug-in standard error of a static arm with two causes goes from .00874 to .00391.

Leaving such arms to the shipped path is not safe either. With observation weights the shipped level can round to just below 1, and `bounded_status` then shows an interval. In `e8.py`, 24 of 60 weighted static fits with a full last node printed one: risk .9999999999999999 with interval 0 to 1, and a difference of .7187 with interval -.284 to .784. The prototype withheld all 60.

For limit 0 the skip is safe, because held hazards of exactly 0 give a level of exactly 0. It must read the cells of the target's own cause, at nodes through its horizon.

**Fix.** Skip only limit 0, under that per-cause condition. Always take limit 1 through the new rule, so that the level is exactly 1. Say that static arms with a full node change their plug-in diagnostic, and that some weighted ones lose an interval. Add the weighted static arm to T2, with the shipped path as its mutation.

### 4. Major: the exclusion for limit 1 is too wide

Section 2.2 excludes limit 1 at "any bounded such node". A bound at an earlier, partial node does not stop the estimate from being 1 when the full node is unbounded. With node 1 bounded to (0, .6) and node 2 full and unbounded (`e1.py`):

- the static arm is exactly 1 and `out_of_range_plugin` today, and becomes `separated_score_plugin`, whose reason is untrue there;
- the rule stays at .999698 and unconverged, although its limit is allowed.

**Fix.** Exclude limit 1 only when no full node of the horizon is unbounded, or when another cause has a lower bound above 0 at a node with followers up to the first unbounded full node. State that the limit 0 test reads the lower bound of the target's own cause. Give T8 one case on each side.

### 5. Minor: the limit 1 supplement does not match the iterated mean

Code item 5 gives limit 1 "the full nodes" as cells. The iterated mean reads a constant 1 at every node up to the full one. With a partial node first, the plug-in standard errors are .00490 against .00695 (`e1.py`) and .00193 against .00272 (`e9.py`). T2 would fail on its second law, and the answer to open question 2 is wrong for limit 1. No interval reads the number.

**Fix.** For limit 1, file one cell of followers at every node through the first full node. Compare the plug-in standard error in T2.

### 6. Minor: the targeting curve is not the hazard walk

Code item 3, the section 6 row and T14 say that the targeting curve reads `walk_curve` and is drawn "at every step". `walk_curve` (`hazard:4523`) is the one-step solver and returns a state and a record, not levels. The targeting curve (`targeting_curves.py`) ranks rows by a score and never names the hazard walk (`grep -n "hazard\|walk"` finds nothing).

**Fix.** Drop the sentence, the row and that half of T14. `walk_curve` needs only the zeroed score. Test `n_iter`, `converged` and `initial_levels` instead: the one-step record takes `initial_levels` from `influence`, and the per-horizon record from `state.levels`, so a limit target would show two different values.

### 7. Minor: a rule whose followers all fail early crashes when a later horizon is requested

Section 2.4 says that such a regimen is refused. A static arm gets a `LongitudinalError`. A rule gets `IndexError: tuple index out of range` on both survival models (`e16.py`), because `_rule_hint` (`sequential:6866`) calls `is_rule(time)` past a one-node plan. Limit 1 leads users there.

**Fix.** Guard `_rule_hint` for a node beyond the plan in this row, with a test that expects the refusal text.

### 8. Minor: the restricted-mean cost is not stated

A rule with no event at visit 1 and ordinary visits 2 and 3 has an ordinary restricted mean today: 2.8707, interval 2.8416 to 2.8998. With the rule it is withheld (`e12.py`). Static arms and the iterated mean already do this, so the choice is consistent. The plan lists the route only as a "false interval".

**Fix.** Say in sections 1 and 7 that a restricted mean loses its interval when any of its horizons is at a limit. Give T9 this case.

### 9. Minor: evidence that the plan cites is missing from the record

`results.md` has no line on `msm=` or on covariates after baseline, and the stored `q_msm.txt` is a traceback. My smaller fits support the `msm=` claim. They also show that the other coefficients keep intervals from a walk that did not converge (`e10.py`, saturated model).

**Fix.** Record both probes, and add the unsolved neighbours under `msm=` to "Recorded, not repaired".

### 10. Minor: the counting step and the page list have gaps

- **Count.** The filter names dynamic rules, policies and `node_bounds`. After finding 3, a static arm with a full node also changes, and after finding 1 so do bounded fits with covariates after baseline. Count these, stochastic regimens and restricted means. Report draws, not only targets, because the control beside a limit target moves too.
- **Pages.** Add `user-guide/survival.md:83`, which speaks only of an arm, and `architecture-invariants.md:1015`, which describes held cells only by level. Row 330 of that page gives the rule of `_parameter_status`, which gains the excluded limit.

## Row checks

| check | answer |
| --- | --- |
| a. same as the iterated mean | yes for estimate and status, no for the limit 1 supplement (finding 5). A node with no follower left is refused, or crashes for a rule (finding 7) |
| b. the skip condition | well defined for limit 0 once it is per cause and horizon. Not for limit 1 (finding 3) |
| c. other readers of a dropped target | sibling causes agree with the iterated mean, since each cause solves its own score. Causes still sum to at most 1, and the curve stays monotone, because limit 0 holds from the first horizon and limit 1 to the last. `summary()`, `validate()`, bootstrap and jackknife fits run. Bands are refused with a reason. A truncation curve with a bounds grid was not run |
| d. `out_of_range_plugin` in reach | yes for levels, 1 minus 0, clusters, stochastic regimens and `rmst`, with no crash. 0 minus 0 was not run. It reads two flagged levels, so it takes the same status |
| e. section 2.3 | supported |

**Studies.** No new study is right: the row derives no interval. Counting first can detect a study that would change, once finding 10 widens it. I did not run the count.

**Early challenge.** All four questions are answered. The feasibility result reproduces. The routes left out are findings 1 and 3.

## Open questions

1. Agree. An upper limit at a bound belongs to F41.
2. Agree with per node. For limit 1, use every node through the first full one (finding 5).
3. Agree. No target is at its limit there, and the 162 recorded intervals covered .98.
