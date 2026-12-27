# X347 plan review, rev 2

**Verdict: amend then implement.**

Plan read at plans `4cd995ace`. Code read at cleverly-tmle `e59fdeb8`. Counts: 1 blocker, 2 majors, 3 minors, 0 nits. This review reads only the fixes for [review 1](plan-review.md).

In the output below, `off` is the shipped code, `drop` the prototype and `iter` the iterated mean. The laws are given so that each case can be rebuilt.

## Prior findings

| finding | state |
| --- | --- |
| 1. false interval with covariates after baseline and a bound | closed for the status. The flag reaches every level and contrast |
| 2. excluded target stays in the walk | closed for baseline covariates. **Not closed** for covariates after baseline (new finding 2) |
| 3. skip rule | closed for limit 1. **Not closed** for limit 0: the condition is wrong (new finding 1) |
| 4. exclusion of limit 1 too wide | closed. The two conditions are correct |
| 5. limit 1 supplement | closed by the stated difference: no interval reads it. The text needs one repair (new finding 5) |
| 6. targeting curve | closed |
| 7. `IndexError` for a rule | closed. With the guard, both survival models raise the refusal |
| 8. restricted-mean cost | closed |
| 9. missing evidence | closed |
| 10. count and pages | closed |

## New findings

### 1. Blocker: limit 0 is skipped where the shipped level is not 0, and a false interval stays

Section 2.4 skips the target when the shipped rule holds the cause "for all followers at every node", and says that the level is then exactly 0. It is not. The plug-in averages over every unit at the level the regimen assigns, not over followers only. If a rule assigns level 1 to some units and none of them follows it, all followers can sit in the held level 0. The level 1 cell has events among non-followers, so it is not held, and the plug-in reads it.

| law | rule estimate, `off` and `drop` | `iter` |
| --- | --- | --- |
| 800 units, `A = 0` whenever `W = 1`, rule "treat if `W = 1`", risk .2 at level 1 and 0 at level 0. True risk of the rule about .1 | .00593, interval .0024 to .0144, `influence_curve`, both algorithms | 0, `out_of_range_plugin` |
| 60 data sets of 400 rows, `P(W = 1) = .03`, treated with probability .15 there, risk .1 at level 1 | 46 have no follower event. 13 of them have no follower at level 1, and all 13 show an interval (0 to 1 in the three printed) | withheld in all 46 |
| two causes, two nodes, all followers at level 1 leave through cause 2 at node 1 | .0000106, interval 0 to 1, `influence_curve` | 0, `out_of_range_plugin` |

The prototype has the same condition, so its results did not show this.

**Fix.** Skip only when the target's own cause is held in every cell that the regimen *reads* (positive probability for a unit of positive weight) at every node through the horizon. That is the condition under which the plug-in is exactly 0. A static arm still meets it. Otherwise take the target through the rule. Use the same condition in the count of section 5. Add the first law to T2 or T1, with "test the followers' cells only" as its mutation.

### 2. Major: with covariates after baseline, the excluded target still drives the walk of its siblings

Code item 6 says "Each target has its own backward pass there, so nothing else changes". That is false. A pass belongs to a regimen, and each node has one walk for all causes and horizons (`hazard_backward.py:1101`, `backward_pass`: `targets = tuple((plan.label, cause, t) for cause in causes for t in panel.reported)`, then one `_walked`). So section 1, items 4 to 6, is not met on this route: the target does not leave the step, and its estimate is not the value at the bound.

Case: 1,000 rows, followers without an event at node 1 and with risk .15 at node 2, bounds (.002, .5) at node 1, seeds 0 and 1. With horizons 1 and 2, the rule's horizon 2 does not converge and still shows its interval. With horizon 2 alone it converges. The estimate moves by -.004 and .042 standard errors. The control is a pass of its own and converges. The shift is small, but the sibling's equation is unsolved, which section 2.3 gives as the reason to reject "withhold only".

**Fix.** Either compute the limits before the pass and zero the excluded targets' scores in each node panel (`scores` is shared, so a mask on the panel's inputs is enough), and report the value at the bound. Or state that on this route only the status is set, that sibling horizons and causes of the same regimen keep an interval from an unconverged step, and record it beside the working-model case. Correct item 6 of the code section in both cases. T8 needs the matching assertion on the sibling horizon.

### 3. Major: the value at the bound is not where the bounded walk runs for limit 1

Section 2.2 says that the direct value is "the one the bounded walk runs to". This holds for limit 0 with one cause. It fails for limit 1 when a partial node comes before the bounded full one. Take $n$ followers, event share $p$ at a free node 1, hazard $\lambda$ there, and upper bound $u$ at the full node 2. The score at horizon 2 is $(1-u)\,n\,\{(p-\lambda)+(1-p)\} = (1-u)\,n\,(1-\lambda)$. It is positive for every $\lambda < 1$, so the walk pushes node 1 to 1 and the level to 1, not to the plug-in at the bound.

On 800 rows with `p` about .3 and $u = .6$, the rule alone gives:

| algorithm | `off` | `drop` |
| --- | --- | --- |
| iterative | .973, not converged | .698 (plug-in standard error .011) |
| one step | .782, not converged | .720 |

The two algorithms now differ by two standard errors, because the iterative walk for horizon 2 never targets node 1 once its only target is dropped. One step gets node 1 from horizon 1: $.2995 + .7005 \times .6 = .7198$. The interval is withheld, so no inference is wrong. The justification is wrong, and the estimate depends on which other horizons and regimens are requested.

**Fix.** Drop the claim for limit 1, and for several causes, where the other causes' terms can have either sign. Call the value "the plug-in with the full node at its bound", and say that earlier nodes keep the hazards of the other targets, which can be the untargeted ones. If one value for both algorithms is wanted, take a partial node from the fit of the horizon before the full node. T8 then states the expected value of the limit 1 case, which it does not do now.

### 4. Minor: one mutation of T2 cannot fail

"Compute limit 1 at the last node only" is the correct rule on the laws T2 names. After a full node no weighted follower is left. A later horizon is then refused, so the full node is always the horizon. "Every full node" and "the first unbounded full node" in section 2.2 describe at most one node for the same reason.

There is one exception, which makes a good test: followers of weight 0 that survive the full node. They pass the refusal, and horizon 2 is then at limit 1 through node 1. With 20 such rows of 800, `off` gives .99999975 at horizon 2, with an interval that rounds to 1 to 1, and `drop` gives exactly 1, withheld. The iterated mean raises a `ValueError` there, so T2 cannot compare with it.

**Fix.** Add that law to T2 as the target of this mutation, with the value 1 and the status by hand. Or remove the mutation and use "read only node 1".

### 5. Minor: the text on cells contradicts T2 for two causes

Section 2.2 puts the cells of limit 1 at "the full nodes" only. Section 2.4 and T2 say that an unweighted static arm keeps its cells and its diagnostic. With two causes these conflict: a static arm whose second cause never occurs has a shipped cell at the partial node 1 as well. The prototype keeps it, and the plug-in standard error stays .00874 (`probes/e3.py`, case `crs`). Built from the text it would drop. Also, "for limit 0 the standard error equals the iterated mean's" is false for the skipped static target of that fit: .00874 against .00553.

**Fix.** Say that shipped cells stay at every node through the horizon, and that a follower cell is added only at the nodes the limit rests on. Limit the equality to targets that the rule takes over.

### 6. Minor: code item 3 does not say which slots move

The state at the bound must move the slots the plug-in reads and the slot the residual reads. For a policy at a continuous node these differ: slot 0 is the observed one and has plug-in probability 0 (`mtp_inputs`, `hazard:2455`). The prototype moves only slots with positive probability, so the curve there would mix two states. Also, a free full node whose limit 1 is excluded by another cause's bound needs a hazard of 1, which the logits cannot hold. It needs the state's `full` flag. For several treatment nodes, moving every slot of positive probability is right.

**Fix.** Name both sets of slots, and the `full` flag. Give T8 one bounded policy case that checks the curve's mean or the plug-in standard error by hand.

## Questions asked

| question | answer |
| --- | --- |
| a. exclusion conditions | no finding. They are correct with several causes and with bounds on some nodes. A node without followers is refused, except in the weight 0 case above, where the rule still gives 1 |
| a. coherence of the value | no finding on range or sum. Upper bounds sum to at most 1 at a bounded node (`check_hazard_node_bounds`), so one cause at its upper bound and the others at their lower ones stay below 1. Limit 0 and excluded siblings also sum to at most 1. For limit 1, monotone horizons are not guaranteed under the iterative algorithm, because each horizon has its own state, as today |
| a. value equals the walk's limit | not for limit 1 after a partial node (finding 3) |
| a. item 3 implementable | yes, with finding 6 |
| b. limit 0 held | no (finding 1) |
| b. limit 1 and T11 | consistent. T11 lists only fits without a limit target and a static arm with an empty cell. 60 unweighted static arms with a full last node gave 1 both ways |
| c. flag in `_regimen_fits` | it reaches the status of levels and contrasts, since both call `_parameter_status`, and of restricted means, which read the levels' statuses. Followers are computable there: `at_risk` and `weight` are in hand. The function must be given `node_bounds`, which it does not receive today |
| d. mutations | T5, T9, T14 and T15 each fail under theirs, by reading. For T15 I ran the guard: with it both models raise the refusal, without it an `IndexError`. T8 fails under each one named, but tests no sibling horizon after baseline (finding 2). T2: one cannot fail (finding 4) |
| e. new numbers | reproduced: `f1.py zero` (.004493 to .003996, control .07396 to .07136) and `f1.py full` (1, and .955 to .719). `e16.py` on the first 8 of its 30 data sets: all converged, shift 0 |
