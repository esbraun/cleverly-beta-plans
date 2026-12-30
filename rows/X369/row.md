---
priority: S2
title: [The cluster jackknife refits a fitted policy, so its standard error can be many times too large](scope.md)
status: plan rev 1 waiting for independent review
owner: plan thread (claude/project-thread-4iv2ae)
next: the independent challenge of [plan](plan.md) rev 1, then its check
---

## Log

- 2026-12-28: X369 opened from X362's independent review and ranked S2. `LTMLE(cluster_variance="jackknife")` runs a `FittedPolicy` step again for each left-out cluster. With X362's fix, one example gives a standard error of .518 against .056 from the influence curve, with an interval and no warning. The bootstrap refuses the same fit.
- 2026-12-30: claimed for the plan.
- 2026-12-30: [plan](plan.md) rev 1. The refits keep the policy that each fold of the full fit got, so the target stays the same and the interval stays. Nothing is refused, and no study reruns.
