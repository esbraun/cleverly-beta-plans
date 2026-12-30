---
priority: S2
title: [A doubly robust projection depends on the coding of its basis](scope.md)
status: plan rev 4, waiting for independent review (second round); the build waits for the merge of X359
owner: thread "Plan coding-invariant DR-TMLE targeting"
next: the second round of the independent review of [plan](plan.md) rev 4, then the build once X359 has merged
---

## Log

- 2026-12-28: X356 opened.
- 2026-12-28: claimed. Triage at cleverly-tmle `581e1a3a`: real, S2, statistical. Recoding the basis alone moves the slope by a median of up to 2 standard errors and at most 5, also with a declared mechanism, where the interval is shown.
- 2026-12-28: plan rev 1. X359 opened for the unstable alternation, which the trial runs found.
- 2026-12-28: plan review of rev 1: 2 blockers, 4 majors. All fixed in rev 2. X359 gained a coverage finding on a shown interval.
- 2026-12-28: repeat review: no blocker, 2 majors, 5 minors. All taken as written in rev 3.
- 2026-12-28: on hold. X359 plan rev 1 takes projections out of the alternation, which removes cause D2 and most of the record mapping of section 3.4. Cause D1 (the basis given to the reduced regressions) stays here. A challenge report on rev 3, if one arrives, is kept for the shorter plan.
- 2026-12-29: from X313: `few_cluster_point_estimands` leaves `reruns-pending.md` with cleverly-tmle PR 1366 and gets a row in `recorded-before.md`. A change here that moves its `DRTMLE` projections adds its own change to that row, with a paired probe.
- 2026-12-30: [independent review](independent-plan-review.md) of plan rev 3 landed with its [check](independent-plan-review-check.md): 5 blockers, 5 majors, 1 minor, all confirmed, all found by the review.
- 2026-12-30: still needed after X359: with declared probabilities the slope spreads up to 2.5 times as much under trees, and 3.5 times under boosting, when the modifier has the mean and SD of body temperature in °F. Plan rev 4 drops the canonical axes and the record mapping: only the targets of the reduced regressions change. Lands after X359.
