---
priority: S2
title: [The cluster jackknife refits a fitted policy, so its standard error can be many times too large](scope.md)
status: plan rev 2 stopped by its review, needs rev 3
owner: plan thread (claude/project-thread-4iv2ae)
next: plan rev 3 with the changes listed in [the check](independent-plan-review-repeat-check.md), then a fresh read of them
hold: no code until the two blockers of [the second round](independent-plan-review-repeat.md) are closed in plan rev 3 and a fresh independent read confirms it
---

## Log

- 2026-12-28: X369 opened from X362's independent review and ranked S2. `LTMLE(cluster_variance="jackknife")` runs a `FittedPolicy` step again for each left-out cluster. With X362's fix, one example gives a standard error of .518 against .056 from the influence curve, with an interval and no warning. The bootstrap refuses the same fit.
- 2026-12-30: claimed for the plan.
- 2026-12-30: [plan](plan.md) rev 1. The refits keep the policy that each fold of the full fit got, so the target stays the same and the interval stays. Nothing is refused, and no study reruns.
- 2026-12-30: the independent [challenge of the plan](independent-plan-review.md) found 5 majors and 1 minor in rev 1, no blocker. All are [confirmed](independent-plan-review-check.md) by running its scripts: the finite-sample factor held only for balanced folds of equal clusters; test T1 compared the held code with itself; near a tie of two policies the held jackknife covers less than today's; refits that did not converge count without a warning; the theory left out products between training and held-out rows.
- 2026-12-30: [plan](plan.md) rev 2 amends all of them and keeps the rule. The silent refits are on main for other fits too, so they are [X393](../X393/scope.md).
- 2026-12-30: the [second round](independent-plan-review-repeat.md) says stop: 2 blockers, 2 majors, 2 minors, all [confirmed](independent-plan-review-repeat-check.md). The challenge of the plan found the majors: the mass condition does not give a consistent variance, the default can cover better than the held jackknife at a tie, population and deletion scores are mixed, and refits that did not converge still count. All are repairs of the plan's claims. The rule stands. New: when the choice does not read the outcome, the held jackknife is right at its cut and today's standard error grows to 5 times the spread at 300 clusters.
