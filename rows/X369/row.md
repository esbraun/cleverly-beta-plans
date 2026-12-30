---
priority: S2
title: [The cluster jackknife refits a fitted policy, so its standard error can be many times too large](scope.md)
status: plan rev 6, waiting for a short independent read of its amendment; statistical
owner: none
next: the independent read of what rev 6 changes in [plan](plan.md) (item 3.5 and T7 out, X393's rule for node bounds in their place), then the build
hold: no build until that read is checked
---

## Log

- 2026-12-28: X369 opened from X362's independent review and ranked S2. `LTMLE(cluster_variance="jackknife")` runs a `FittedPolicy` step again for each left-out cluster. With X362's fix, one example gives a standard error of .518 against .056 from the influence curve, with an interval and no warning. The bootstrap refuses the same fit.
- 2026-12-30: claimed for the plan.
- 2026-12-30: [plan](plan.md) rev 1. The refits keep the policy that each fold of the full fit got, so the target stays the same and the interval stays. Nothing is refused, and no study reruns.
- 2026-12-30: the independent [challenge of the plan](independent-plan-review.md) found 5 majors and 1 minor in rev 1, no blocker. All are [confirmed](independent-plan-review-check.md) by running its scripts: the finite-sample factor held only for balanced folds of equal clusters; test T1 compared the held code with itself; near a tie of two policies the held jackknife covers less than today's; refits that did not converge count without a warning; the theory left out products between training and held-out rows.
- 2026-12-30: [plan](plan.md) rev 2 amends all of them and keeps the rule. The silent refits are on main for other fits too, so they are [X393](../X393/scope.md).
- 2026-12-30: the [second round](independent-plan-review-repeat.md) says stop: 2 blockers, 2 majors, 2 minors, all [confirmed](independent-plan-review-repeat-check.md). The challenge of the plan found the majors: the mass condition does not give a consistent variance, the default can cover better than the held jackknife at a tie, population and deletion scores are mixed, and refits that did not converge still count. All are repairs of the plan's claims. The rule stands. New: when the choice does not read the outcome, the held jackknife is right at its cut and today's standard error grows to 5 times the spread at 300 clusters.
- 2026-12-30: [plan](plan.md) rev 3. The rule stands. Changed: the conditions and expansions of 2.3, no claim that the held jackknife beats the default at a tie, the label `experimental` with the limit in its support reason, and a refit that did not converge now withholds the interval. `LTMLE` fits with limits declared first confirm the held jackknife at a cut that does not read the outcome (.959 and .958), and the loss when the choice reads it (.924 and .893).
- 2026-12-30: the [closing read](independent-plan-read-rev3.md) of rev 3: 1 blocker, 1 major, 3 minors, all [confirmed](independent-plan-read-rev3-check.md). The blocker is one condition on the split. The major, found by the challenge of the plan: a switch on an effect modifier loses coverage without reading the outcome. The row is parked for a choice, with rev 4 ready for the recommended option, hold and warn.
- 2026-12-30: [X393's plan](../X393/plan.md) rev 1 covers refits that did not converge on every route. If its review clears it, item 3.5 and T7 of this plan fall away: the refits are solved in full, and a fixed plan beside a separated refit keeps its interval.
- 2026-12-30: Eric chose to hold the policies and warn about ties, knowing that near a tie coverage falls to 87% to 95% from today's 91% to 98%. The label stays `experimental`.
- 2026-12-30: the [read of rev 4](independent-plan-read-rev4.md) closes the blocker of rev 3 and finds 2 blockers, 4 majors and 2 minors, all [confirmed](independent-plan-read-rev4-check.md) and repaired in [plan](plan.md) rev 5. The majors, found by the challenge of the plan: the weight shortcut, a row-wise cut on tied values, the reach of the sentence on ties, and several splits given to `refit`. The rule that Eric chose is unchanged. No blocker is left: hold lifted, ready to build.
- 2026-12-30: [X393](../X393/independent-plan-review-check.md) dropped its plan, so its line above is void. Its draws speak against item 3.5 and T7 of this plan: a refit that did not converge does not by itself make the jackknife standard error wrong (742 such intervals, coverage .954 to 1), and 3.5 withholds them. Advice to the build: leave 3.5 and T7 out. The coordinator decides.
- 2026-12-30: [X393](../X393/independent-plan-review-check.md) finds that withholding an interval for a refit that did not converge mostly takes sound intervals of fixed plans. That speaks against item 3.5 and T7. Hold set. The check for fitted policies is [declared](probes/open-refits-declared.md) and not run.
<<<<<<< HEAD
- 2026-12-30: correction to the X393 line above: one silent case does harm, a declared node bound that excludes the data of some refits. [X393's plan](../X393/plan.md) rev 2 withholds those intervals, on this route too. The advice stands: leave 3.5 and T7 out.
=======
- 2026-12-30: the [declared check](probes/open-refits-declared.md) ran. For fitted policies the intervals that item 3.5 would hide are sound: .965, .955 and .990 in 753 cases. [Plan](plan.md) rev 6 takes 3.5 and T7 out and leaves refits that did not converge to [X393](../X393/scope.md). X393's rule for node bounds also takes 168 sound intervals of fitted policies here, a stated cost.
>>>>>>> origin/main
