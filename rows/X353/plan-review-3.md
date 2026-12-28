# X353 plan review 3

A repeat review of the change from rev 2 (`4bb15dd1`) to rev 3, on cleverly-tmle `e5b8b2c1`.

**Verdict: amend then implement.** The order by weight closes the blocker of review 2. One detail is wrong: the weight must use the treatment chance before `g_bounds`. The rest can be fixed in the text.

**Counts:** 0 blockers, 1 major, 7 minors, 1 nit.

## Verified

| claim | result |
| --- | --- |
| pilots, flagged samples | recomputed from the stored fits: `swapped` .005 today and 1.000 new, `rare` .735 and .957, `rare_mid` .845 and .943 |
| [order.py](probes/order.py), 1,500 seeds of each kind | laws over .03. Policy: 82 with one limit, 7 by share, 1 by weight. Static: 77 and 0 |
| iterated mean, the weight | in the flagged cells inspected it equals the clever weight on followers and is finite for rows at risk that do not follow |
| iterated mean, coverage | few flagged samples. Static, horizon 3: .64 to .82 (11). Two policies: .81 to .90 (57) and .46 to 1.00 (13) |
| the study sees a missing empty-path cell | yes: `rare` would cover .866 on flagged samples, under its floor |
| `few-cluster-longitudinal-designs` | "stands" is right. Its control reads the variance of the curve alone (`few_cluster_floor.py:288`) |

## Findings

**1. Major: the order uses the bounded treatment chance, so `g_bounds` ties groups that must be kept apart.** Two groups below the bound get one weight and one cut, however different their chances are. The argument in 2.2 also fails there: a group has $n\mu_j/\omega_j$ rows at risk only when $\omega_j$ is not truncated. Law: 2,000 rows, policy share .2, treated .04 / .004, hazard 0 / .5, `g_bounds=.05`, outcome model with the interaction, 300 fits:

| flagged samples | today | rev 3 | order by the chance before the bound |
| --- | ---: | ---: | ---: |
| horizon 1 (45) | .000 | .044 | 1.000 |
| horizon 2 (172) | .395 | .488 | .640 |

The last column used the true chance at node 1. It is not a blocker: these fits read `experimental`, and unflagged samples cover only .31 and .41 because of the truncation itself. With .0095 / .0015 and the default bound of .01 at 3,500 rows the rule worked (39 of 39).

*Remediation:* define $\omega_i$ with the cumulative chance before `g_bounds` and `ratio_trim=`. `cumulative_with_unbounded` returns it (`estimator.py:4785`), and `RegimenFit.cumulative_unbounded` holds it. Pass it to `HazardInputs`, treat a chance of 0 as the largest weight, keep the bounded weight in $C_i$, and correct "for a follower it is $|C_i|$". Add a test with two groups under the bound and the bounded order as the mutation.

**2. Minor: the effect of a wrong treatment model is not stated.** Limit (a) names it without its size, and "In short" says the interval "reaches the largest error the node can hide". On the law of `swapped` with a constant treatment model and a correct outcome model, 62 of 300 samples are flagged at horizon 1. All read `supported`, coverage is .000 today and with rev 3, and the interval does not grow. A strongly penalized logistic model (C = .01) covered 0 of 22, and C = 1 covered 22 of 22. *Remediation:* put the number in limit (a) and the docs, qualify "In short", and publish this case in the study, ungated.

**3. Minor: "for a cell of many units ... every pattern of hazards" is false as written.** The heaviest group that holds risk must be large, not the cell. Example with true chances: the heavy group expects .2 treated rows at hazard .95, the light one 100 at .005 with .04 of the weight. The miss rate is .495, though the shortfall is at most 5%. In a grid of 3,619 such laws 175 miss more than .03 of the time, 14 of them by over a quarter of the reach. *Remediation:* restate the condition, and report the shortfall beside the miss rate.

**4. Minor: the code table can count one path twice.** `_multinode_boundary_cells` already returns a cell for a key held only by rows of weight 0 when none has an event. Item 2 of section 3 then appends another for the same key, as the prototype does. Law: share .2 / 0, treated .005 / .002, hazard .4 / .05, 150 fits. The SE ratio of empty-path samples at horizon 2 is 1.51 with the prototype and 1.22 when the path counts once (13 samples). The study's cells are not affected. *Remediation:* drop every shipped cell without a follower, at each node, before appending the joint one. Name this mutation in T9.

**5. Minor: a stochastic plan on the iterated mean gets a wrong weight for rows that left it.** The formula takes the numerator at the observed arm, so a row that left at node t gets 0 although the plan would weigh it heavily. In one fit such rows held .079 of a mass of .752, and the prototype drops them. No loss of coverage showed. The table in 2a still argues from m under 20, but the few heavy followers matter now. *Remediation:* sum over the arms at node t. If the arm chances are not at hand, use one cut for a stochastic plan and add it to limit (d). Correct the 2a row, and add a stochastic plan to T3.

**6. Minor: the price is hidden in an average.** "1.1 to 1.7 times as long" covers all samples. Where a sample is flagged, the median SE ratio is 4.0 in `swapped` (interval width .028 to .145, for a risk near .06), 2.5 in `unequal`, 1.1 to 1.5 in the other cells, and 1.33 for the always-treated risk of `boundary-node-ltmle` (2.32 at the 95% point, 150 fits). I found no clearly better form, and the static laws above justify it. *Remediation:* give the flagged ratios in "Changes for a user".

**7. Minor: the study has no static cell.** The evidence for static plans is the emulator with known chances. In `boundary-node-ltmle` the rule only costs: flagged always-treated samples cover 1.00 today and with it. In a static law of mine (treated .3 / .004, hazard 0 / .4) flagged samples at horizon 2 went from .756 to .821 (78 samples, a third `supported`). *Remediation:* pilot one static cell with unlike chances. Gate it if its unflagged samples cover well, otherwise publish it.

**8. Minor: some studies are classified by a promise.** Five groups are left to the implementation, and the other few-cluster studies with an `LTMLE` (cross-fitted, arm means, floors) are not named, although small clusters are where cells occur. *Remediation:* name them, and count flagged fits before the change merges.

**9. Nit: a path without mass is not a cell.** The prototype tests `q > 0`. After a node held at 1 the survival is 0, and the warning would list a cell with a reach of 0. Require a positive mass.

## The 13 findings of review 2

| # | state |
| --- | --- |
| 1 blocker, order of the cuts | closed, except for chances under the bound (finding 1) |
| 2 major, static plans | closed; evidence and price in findings 6 and 7 |
| 3 major, key set by followers | closed in the rule and T9; finding 4 for the code table |
| 4 major, few-cluster studies | closed for the study named; finding 8 for the rest |
| 5 major, swapped shares | closed: the control of today's form fails as it should |
| 6 to 8 | closed |
| 9 held designs | closed ([held.py](probes/held.py), read and not rerun) |
| 10 to 13 | closed |

**Not checked:** a continuous dose, cross-fitted fits with an empty path, replicate weights, unequal observation weights, clusters on the hazard walk, and a static plan without a follower left. The controls "one cut" and "cuts by share" and the replay counts were read, not rerun.

## What rev 4 of the plan does with each finding

| finding | rev 4 |
| --- | --- |
| 1 major | fixed: the order uses the chance before `g_bounds` and `ratio_trim=` (2.2, code line 2, T1). On such a law all samples go from .29, .38, .66 to .41, .60, .89. No pilot of the study changes |
| 2 minor | the size is in limit (a), "In short" is qualified, and the case is a published cell |
| 3 minor | the condition is restated, with the shortfall |
| 4 minor | the code table drops shipped cells without a follower, and T9 names the mutation |
| 5 minor | a drawing node of the iterated mean has one cut until X345; limit (d), the route table and T3 say so |
| 6 minor | flagged ratios are in "Changes for a user" |
| 7 minor | a static cell was piloted. Its samples without a flagged cell cover too little for a gate, so it is published |
| 8 minor | the few-cluster studies are named and classified; the rest are counted first in the implementation |
| 9 nit | positive mass required |
