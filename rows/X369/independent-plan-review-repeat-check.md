# X369 check of the second round, on plan rev 2

Review: [independent-plan-review-repeat.md](independent-plan-review-repeat.md): 2 blockers, 2 majors, 2 minors. This was the last round. All its Python scripts were run again on cleverly-tmle `3e2fe8ff` and on a copy with [held.patch](probes/held.patch), and gave the reported numbers. Two exceptions: `price.py` was not run, because `cv3.py` is the same draw with the default's cluster multiplier added, and `mass.ps1` was not run, because `mass.py` does it exactly.

**All six findings stand.** Both blockers are errors in what the plan claims. Neither is an error of the rule or of its code, and neither speaks for today's behaviour. Plan rev 2 must not be built as it is: it needs a rev 3 with the changes below, and a fresh read of them.

| finding | verdict | what was seen | change for rev 3 |
| --- | --- | --- | --- |
| Blocker 1: condition (a) of 2.3 is too weak | confirmed | one cluster of weight √J: variance ratios .675 and 2.379 at J=101, .625 and 2.499 at 1,000,001. With weight 2 both go to 1 | (a) asks for representative independent clusters, folds with a positive limiting share, and a law of large numbers for the squared cluster contributions, training scores included. For bounded cluster means: Σw² = O(J) and max w²/Σw² → 0. The example uses a step that always returns one policy, so the shipped jackknife of a static regimen needs the same condition. The docs state it for both |
| Blocker 2: the default can cover better at a tie | confirmed | normal design, tie, 100 clusters: default .886, main .942, held .903. Second design (`projection.py`): default .951, main .957, held .926 | "At least as well as the default" is limited to the normal design. The second design goes in the table. `ties.py` gets the multiplier √(J/(J−1)). The "three standard errors" rule goes. The user guide gives the price |
| Major 1: population and deletion scores are mixed | confirmed by algebra | a curve centred in its fold sums to 0 there, so rev 2's $L_i$ would give an error of 0 | the review's two expressions: population centring and deterministic limits for the error, empirical centring for the deletions. A separate linearization of the full fit. Folds with a positive limiting share |
| Major 2: refits that did not converge | confirmed | 0 of 1,200 with default targeting on both. With `step_bound=.1, max_iter=5`: 129 of 720 on main, 105 of 720 held, none of them recorded | settle the order with [X393](../X393/scope.md). Proposal: X369 records such a refit as failed in `_jackknife`, which withholds the interval with the shipped warning. X393 keeps the other routes |
| Minor 1: T1 shares `refit_folds` | confirmed | the same error put in both callers passes T1 | T1 also asserts that the hand split equals `folds.assignment[keep]` |
| Minor 2: routes and wording | confirmed | repeated outcomes work, with 4 calls. The refusal beside replicates comes before the fold check (`estimator.py:8015`). A summary shows both standard errors (`influence.py:3902`) | the route is added and the wording corrected as the review says |

The [first check](independent-plan-review-check.md) said that the held jackknife covers at least as well as the default in every row of its table but for noise. That is true of that table only.

## Is the change still worth making for a user at a tie?

Yes, but not for each such user. There are two kinds of tie.

**The step chooses on the outcome, and the policies are about equally good.** The user loses coverage: .942 to .903 at 100 clusters in the normal design, .957 to .926 in the second, and the default is better than the held one in the second. Main's extra width does buy coverage here. It is not a method: its average standard error is 1.6 to 2.3 times the spread, and its coverage is .931 at 300 clusters ([ties.py](probes/ties.py)). Both the default and the held one leave out the error that the unsettled choice adds.

**The step sits at its cut for another reason**, such as a cost, a covariate or a capacity. This was not measured before. [own_choice.py](probes/own_choice.py): the choice reads a cluster covariate, and the arms differ in value by the gap. 4,000 samples a row.

| clusters | gap | SE over spread, main (coverage) | held | main's largest SE over spread |
| ---: | ---: | --- | --- | ---: |
| 30 | 0 | 1.68 (.986) | 1.08 (.964) | 6.5 |
| 30 | .5 | 2.10 (.987) | 1.07 (.966) | 11.4 |
| 100 | 0 | 1.88 (.976) | 1.03 (.954) | 13.7 |
| 100 | .5 | 3.29 (.980) | 1.03 (.955) | 22.5 |
| 300 | 0 | 2.05 (.971) | 1.02 (.954) | 16.4 |
| 300 | .5 | 5.42 (.974) | 1.01 (.953) | 42.1 |

Here the held jackknife is right and today's gets worse with more data. That is the defect of the scope.

**Recommendation:** keep the rule, write rev 3 with the changes above, and tell the user of the first kind the price. A refusal would take a right interval from the second kind, and from everyone away from a tie.

Limits: these coverages come from formulas for fold means, not from library fits. The second design and the normal one are two examples, not a bound on the loss.

**Later the same day:** `LTMLE` fits confirm both kinds of tie, with limits declared before the draws. The table is in 2a.3 of [plan](plan.md) rev 3.
