---
priority: S2
title: [A doubly robust projection depends on the coding of its basis](scope.md)
status: done, cleverly-tmle PR 1388 merged (82f88bd2)
owner: the review thread, cleverly-tmle branch claude/project-thread-2l6mc1
next: none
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
- 2026-12-30: second and last round of the [independent review](independent-plan-review-repeat.md): 1 blocker, 4 majors, 3 minors, [all confirmed](independent-plan-review-repeat-check.md), all found by the review. Plan rev 5 keeps the rule and narrows the promise.
- 2026-12-30: corrects the entry above on spreads: the runs of one law used a tenth of the stated SD. At °F trees spread 1.3 to 2.3 times as much, boosting about 1.1 times, and the default Super Learner hardly moves. The rank falls to S3 once X359 has merged.
- 2026-12-30: plan rev 5 compared line by line with the second review: every finding has its place. The plan is final.
- 2026-12-31: built at cleverly-tmle `c584185d` ([build report](build-report.md)). Shifting a modifier moved the slope by .98 (boosting) and 1.89 (tree) standard errors on main and by less than 1e-10 now. 62 of 62 other fits equal main byte for byte; no study reruns. Hold set for the independent review.
- 2026-12-31: [independent review](independent-review.md) of `c584185d`: 0 blockers, 0 majors, 2 minors. The rule agrees with a separate computation. It found that pooled reductions of a declared projection trained at moved probabilities, a defect of X359 on main, repaired in `c9936ea6`. 20 draws a cell are enough for the probe; no study reruns.
- 2026-12-31: [repair read](repair-reading.md): may merge, 2 minors, both fixed in `ec56c6b3`. No blocker or major is open, hold lifted.
- 2026-12-31: cleverly-tmle PR 1388 merged (82f88bd2). No study reran.
