# X369 check of the challenge of plan rev 1

Review: [independent-plan-review.md](independent-plan-review.md), 0 blockers, 5 majors, 1 minor. Every script in [evidence-review](evidence-review) was run again on cleverly-tmle `3e2fe8ff` and on a copy with [held.patch](probes/held.patch). All ran and all gave the reported numbers. All six findings are confirmed, and the challenge of the plan found them. Section numbers are those of [plan](plan.md) rev 2.

| finding | verdict | what was seen | change in rev 2 |
| --- | --- | --- | --- |
| 1 major: the factor (J−1)/(J−V) | confirmed | with one cluster of 90 rows and one of 10 per fold, J=20, V=10, the variance ratio is 8.318 and its root 2.884 | 2.3 keeps the factor as an example for equal folds and equal clusters. The bound of 1.42 and "on the safe side" are gone, and the docs give no factor |
| 2 major: T1 shares the held code | confirmed | both sides of rev 1's T1 read the same attribute | T1 compares with refits by hand that hold nothing. [oracle.py](probes/oracle.py): equal in every bit, and all four mutations fail (first fold everywhere, folds reversed, visits swapped, the other regimen's policies) |
| 3 major: coverage near a tie | confirmed | at 100 clusters and a tie, .903 held against .941 on main. [ties.py](probes/ties.py) adds other gaps and 20 and 300 clusters | the rule stays, for the reason below. Section 1 states the price, 2a.3 has the table, and the user guide gets a warning. "Always too wide" is gone |
| 4 major: refits that did not converge count | confirmed | `bound.py`, seed 370: 2 unconverged refits, no failure recorded, no warning, standard error .07509 against .07355 with more iterations. None in the tried fits with default steps | on main and not special to a fitted policy, so a row of its own, [X393](../X393/scope.md) |
| 5 major: the theory conditions on training rows | confirmed | the products between a cluster's held-out part and its training part, and between two training parts, were missing. `q.py`: true spread .01399, held .01392 | 2.3 is rewritten with one term per cluster, all products and the conditions, among them correct treatment and censoring models |
| 6 minor: routes and one caller | confirmed | the call at `:8863` serves the band-rank placebo. Vector visits, held baseline decisions and saved results behave as the review says | routes in 2a.2, section 3.4, T2, T3, T5 and T6 |

**Why finding 3 does not change the rule.** Near a tie the folds' choices do not settle, and no variance here estimates the error that this adds. Today's jackknife covers more only because its standard error is up to 1.9 times the true spread. That excess measures the gap between targets, grows against the spread as clusters are added, and still leaves .931 at 300 clusters and a tie. From an effect of about three to four standard errors the held jackknife is right. It covers at least as well as the default interval in every row of the table but for noise.

**Corrected by the [second round](independent-plan-review-repeat-check.md):** in another design the default covers better than the held jackknife at a tie, so the last sentence holds for this table only.
