---
priority: S2
title: [The cluster jackknife refits a fitted policy, so its standard error can be many times too large](scope.md)
status: plan rev 3 waiting for independent review
owner: plan thread (claude/project-thread-4iv2ae)
next: a fresh independent read of [plan](plan.md) rev 3, on the two blockers, the label near a tie, the library fits and the convergence step. If it finds a blocker, the row is parked and Eric decides
hold: no code until a fresh independent read confirms that [plan](plan.md) rev 3 closes the two blockers of [the second round](independent-plan-review-repeat.md)
---

## Log

- 2026-12-28: X369 opened from X362's independent review and ranked S2. `LTMLE(cluster_variance="jackknife")` runs a `FittedPolicy` step again for each left-out cluster. With X362's fix, one example gives a standard error of .518 against .056 from the influence curve, with an interval and no warning. The bootstrap refuses the same fit.
- 2026-12-30: claimed for the plan.
- 2026-12-30: [plan](plan.md) rev 1. The refits keep the policy that each fold of the full fit got, so the target stays the same and the interval stays. Nothing is refused, and no study reruns.
- 2026-12-30: the independent [challenge of the plan](independent-plan-review.md) found 5 majors and 1 minor in rev 1, no blocker. All are [confirmed](independent-plan-review-check.md) by running its scripts: the finite-sample factor held only for balanced folds of equal clusters; test T1 compared the held code with itself; near a tie of two policies the held jackknife covers less than today's; refits that did not converge count without a warning; the theory left out products between training and held-out rows.
- 2026-12-30: [plan](plan.md) rev 2 amends all of them and keeps the rule. The silent refits are on main for other fits too, so they are [X393](../X393/scope.md).
- 2026-12-30: the [second round](independent-plan-review-repeat.md) says stop: 2 blockers, 2 majors, 2 minors, all [confirmed](independent-plan-review-repeat-check.md). The challenge of the plan found the majors: the mass condition does not give a consistent variance, the default can cover better than the held jackknife at a tie, population and deletion scores are mixed, and refits that did not converge still count. All are repairs of the plan's claims. The rule stands. New: when the choice does not read the outcome, the held jackknife is right at its cut and today's standard error grows to 5 times the spread at 300 clusters.
- 2026-12-30: [plan](plan.md) rev 3. The rule stands. Changed: the conditions and expansions of 2.3, no claim that the held jackknife beats the default at a tie, the label `experimental` with the limit in its support reason, and a refit that did not converge now withholds the interval. `LTMLE` fits with limits declared first confirm the held jackknife at a cut that does not read the outcome (.959 and .958), and the loss when the choice reads it (.924 and .893).
