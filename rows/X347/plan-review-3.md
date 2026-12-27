# X347 plan review, rev 3

**Verdict: amend then implement.**

Plan read at plans `1987f7085`. Code read at cleverly-tmle `e59fdeb8`. Counts: 0 blockers, 2 majors, 2 minors, 1 nit. This review reads only the fixes for [review 2](plan-review-2.md). The rule itself is right. The findings concern one missing piece of code and three statements in the tests.

In the output below, `off` is the shipped code, `drop` the prototype and `iter` the iterated mean. The scripts are scratch files in `/tmp/rev347c`. Each law is given so that it can be rebuilt.

## Prior findings

| finding of review 2 | state |
| --- | --- |
| 1. limit 0 skipped where the shipped level is not 0 | closed. No target is skipped, and T1 has the law with a treatment nobody took |
| 2. excluded target drives its siblings with covariates after baseline | closed. The masked pass solves the sibling, in sample and cross-fitted. The second pass that it needs has a new defect (finding 1) |
| 3. value at the bound for limit 1 | closed. The text calls it a definition, and T8 states the value per algorithm |
| 4. T2 mutation that cannot fail | closed. The followers of weight 0 make it fail |
| 5. cells with two causes | closed |
| 6. which slots move | closed |

## New findings

### 1. Major: the second pass raises an error under `keep_learners=True`

Code item 6 runs a second backward pass when a target is excluded. In sample, each pass fits the continuations again. Each fit is filed under (continuation, regimen, node, cause) (`hazard_backward.py:1492`), and a second fit under the same key raises (`learners/_keeping.py:755`).

`p2.py`: 1,000 rows, a covariate before visit 2, node 1 bounded by (.002, .5), and `backward_pass` called twice for each regimen. This is the shipped code with the second call added.

| fit | one pass | second pass |
| --- | --- | --- |
| `keep_learners=False`, in sample | runs | runs |
| `keep_learners=True`, in sample | runs | `KeepingError: two fits were filed under LearnerKey('continuation', node=1, regimen='rule') and fold 0` |
| `keep_learners=True`, two folds | runs | the same error, because the untargeted fold passes were doubled too |

The plan does not say where the second pass runs. Inside `backward_pass` it would also run in the fold passes, which need no estimate. In sample it would also report the continuation widths twice, and exceed the count that `plan_time_varying` calls "the most it can make". It would warn that its walk did not converge, for a target that the fit already withholds.

**Fix.** Say in code item 6 that the second pass runs only for the targeted pass (`walk=True`). It runs under `not_kept(...)`, without the width log and without a convergence warning. The record, the kept learners and the siblings come from the masked pass. Correct the text of `plan_time_varying`, or count the pass. T16 gains an excluded target with `keep_learners=True`, in sample and cross-fitted. Its mutation is "file the second pass".

### 2. Major: for a modified policy the iterated mean does not return 0, so T5 fails on correct code

Section 2.2 says that the rule returns what the iterated mean returns on the same rows. T5 asserts it for a policy that equals the rule. It is false there. For a modified policy the iterated mean keeps every row with a treatment, also rows whose ratio is 0 (`regimen.py:1004`, `support`). It then reads a constant only if all of those rows hold one value (`sequential.py`, `constant_target(fitted_target, fitted_on)`).

`p1.py`: 800 rows, one visit, policy "set the treatment to W", followers without an event or all with one, risk .2 elsewhere.

| law | `off` | `drop` | `iter`, policy | `iter`, the same rule |
| --- | --- | --- | --- | --- |
| limit 0 | .0005 (.00047 to .00054) | 0, `out_of_range_plugin`, plug-in SE .0048 | 4.3e-13, `separated_score_plugin`, plug-in SE 1.6e-14 | 0, `out_of_range_plugin`, .0048 |
| limit 1 | .9995 (.9995 to .9995) | 1, `out_of_range_plugin`, .0048 | .9999999999995, `separated_score_plugin`, 2.0e-14 | 1, `out_of_range_plugin`, .0048 |

The rule is still right for policies. The shipped interval is false, both methods withhold, and the prototype gives the answer of the identical rule.

**Fix.** In section 2.2, limit the equality to static, dynamic and stochastic regimens. For a modified policy say that the rule returns what the *rule with the same followers* returns, and that the iterated mean withholds with another status. In T5 compare the policy with the dynamic rule on the hazard fit, and require only that the iterated mean withholds and agrees to 1e-9. The stochastic half of T5 can stay as it is.

### 3. Minor: one mutation of T11 is now the plan's own behaviour

T11 names the mutation "apply the rule to held static cells". Since rev 3 the rule does apply there: section 2.4 says that no target is skipped because its cells are held, and that the values are the same to the last digit. So this mutation is the correct code, and T11 passes under it. "Apply the rule to the working model" still works.

**Fix.** Replace it with "file one cell of all followers in place of the shipped cells". That changes the plug-in standard error of a static arm with two causes, so T2's static case or T11's empty cell with two causes must fail under it.

### 4. Minor: with covariates after baseline an excluded target can read `constant_node_plugin`

The table of section 2.2, the route table of section 2a and T16 say `separated_score_plugin`. For baseline covariates that holds, because an excluded target files no cell. After baseline the panels still report constant nodes, and that status comes first.

`p3.py`: node 1 bounded by (.002, .5), no follower event at node 1 or 2, node 2 free. Horizon 1 reads `separated_score_plugin` and horizon 2 `constant_node_plugin`, in sample and with two folds. Both are withheld, so no inference is wrong.

**Fix.** Either drop the constant nodes of an excluded target in `_regimen_fits`, as code item 5 does, or name both statuses in the two tables. T16 should state the status of each horizon on a law with a free empty node 2.

### 5. Nit: an upper bound of 1 excludes nothing

`node_bounds` accepts an upper bound of 1. Section 2.2 calls limit 1 excluded whenever every full node is bounded. With node 2 bounded by (.05, 1), `drop` gives 1 with `separated_score_plugin` (`p5.py`), although the bound allows the limit. The interval is withheld either way. Code item 3 sets the `full` flag for a *free* full node only, and this node needs it too. Count a full node as bounded only if its upper bound is below 1.

## Questions asked

| question | answer |
| --- | --- |
| a. does the rule override a fit that is right today | no finding. A follower is a row with a positive loss weight. When none has the event, every score term is negative on every route, so no solution exists inside the bounds. For limit 1, and with several causes, a solution can exist, but the iterated mean withholds there too. I ran policies and covariates after baseline, and checked static and stochastic regimens, several nodes and several causes by reading the code. I found no counterexample |
| a. follower membership | no finding. Truncation bounds the denominator only, and trimming caps a positive ratio at a positive value, so neither changes which weights are positive. Folds change the size of a weight, not its sign |
| a. neighbours | no finding. `p4.py`: 8 data sets of 600 rows with a tree learner that predicts 0 in a stratum. The control beside an empty rule equals the fit without it to 1e-13 standard errors, with both algorithms |
| b. `limits` in `backward_pass` | no finding. `weight` is `clever_weights`, which is 0 off the followers for every plan kind and uses all rows, also when cross-fitted. In the untargeted fold passes the mask changes only a record that nobody reads |
| b. the slice from node k | no finding. The panel counts horizons as `t - k + 1`, so the part from index `k - 1` lines up, and the judgement on nodes 1 to t travels with it. `p3.py`: horizon 2 beside an excluded horizon 1 converges and equals the fit of horizon 2 alone in every digit, in sample (.1518067) and with two folds (.1505233) |
| b. the second pass | its value is well defined, since it is today's pass. Its side effects are not (finding 1) |
| c. every limit target is withheld | no finding on the status. Node 1 always has followers, or the fit is refused, so limit 0 files at least one cell and limit 1 one at its full node. In reach the estimate is exactly 0 or 1. Out of reach the constant nodes decide. After baseline, limits 0 and 1 read `constant_node_plugin` in sample and with two folds. The wording for excluded targets needs finding 4 |
| d. T1, T2, T8, T16 | no finding on their mutations, by reading: each one fails on a law that the test names |
| d. T11 | one mutation cannot fail (finding 3) |
| d. the count rule | no finding. A static arm whose cause is held in every cell it reads keeps every digit. A cell without a row, a bounded cell and every full node are not left out, so each of them counts. A search found no registered hazard study with resampled refits, so counting the original draws is enough |
