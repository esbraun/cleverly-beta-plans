---
priority: S2
title: [The cluster jackknife refits a fitted policy, so its standard error can be many times too large](scope.md)
status: plan rev 2 waiting for independent review
owner: plan thread (claude/project-thread-4iv2ae)
next: the second and last round of the challenge, on the amendments of [plan](plan.md) rev 2, then its check
---

## Log

- 2026-12-28: X369 opened from X362's independent review and ranked S2. `LTMLE(cluster_variance="jackknife")` runs a `FittedPolicy` step again for each left-out cluster. With X362's fix, one example gives a standard error of .518 against .056 from the influence curve, with an interval and no warning. The bootstrap refuses the same fit.
- 2026-12-30: claimed for the plan.
- 2026-12-30: [plan](plan.md) rev 1. The refits keep the policy that each fold of the full fit got, so the target stays the same and the interval stays. Nothing is refused, and no study reruns.
- 2026-12-30: the independent [challenge of the plan](independent-plan-review.md) found 5 majors and 1 minor in rev 1, no blocker. All are [confirmed](independent-plan-review-check.md) by running its scripts: the finite-sample factor held only for balanced folds of equal clusters; test T1 compared the held code with itself; near a tie of two policies the held jackknife covers less than today's; refits that did not converge count without a warning; the theory left out products between training and held-out rows.
- 2026-12-30: [plan](plan.md) rev 2 amends all of them and keeps the rule. The silent refits are on main for other fits too, so they are [X393](../X393/scope.md).
