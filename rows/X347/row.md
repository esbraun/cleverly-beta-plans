---
priority: S2
title: [Withhold the hazard-survival interval of a regimen whose followers have no event](scope.md)
status: reviewed, no blocker or major ([review](independent-review.md)); cleverly-tmle PR 1365 waits for PR 1363 (X343) and its CI
owner: the review session
next: merge main with X343, push, merge on green CI, then `close-row`
---

## Log

- 2026-12-25: X347 opened.
- 2026-12-27: Claimed for the plan phase.
- 2026-12-27: Plan rev 1 written. It also moves the estimate to its limit, not only the interval.
- 2026-12-27: First plan review: 1 blocker (a bounded fit with covariates after baseline still showed a false interval), 3 majors. Plan rev 2 answers them.
- 2026-12-27: Second plan review: 1 blocker (a rule that assigns a treatment nobody took kept a false interval), 2 majors. Plan rev 3 answers them.
- 2026-12-27: Third plan review: no blocker, 2 majors. Plan rev 4 answers them.
- 2026-12-27: [independent challenge](independent-plan-review.md) of rev 4 and its [check](independent-plan-review-check.md): 1 blocker, 2 majors, 6 minors. The challenge of the plan found them: a withheld horizon can move an ordinary one under the isotonic projection (B2), the bootstrap band drops draws at the limit (B3), and followers with weight 0 count as support (B4). Go on with amendments; no new study.
- 2026-12-27: Plan rev 5 answers the challenge. X350 opened for the total of causes at its limit.
- 2026-12-28: [repeat](independent-plan-review-repeat.md) of B2, B3 and B4 on rev 5 and its [check](independent-plan-review-repeat-check.md): 0 blockers, 1 major, 3 minors, all found by the repeat. The major: a policy can give most of its mass to a level that only rows of weight 0 received. The hold rested on B2, whose repair is sound, so it is lifted. The refusal that the fix adds gets its own short repeat on rev 6. Code need not wait for it, the merge does.
- 2026-12-28: Plan rev 6, final. No study run needed. Owner released for the implementation.
- 2026-12-28: [second repeat](independent-plan-review-repeat-2.md), on the refusal that rev 6 adds, and its [check](independent-plan-review-repeat-2-check.md): 0 blockers, 0 majors for this row, 2 minors. T15 gains two cases. The gap it found on unseen treatment histories exists without weights too and is the new row X355. The merge waits for no further plan review.
- 2026-12-29: claimed for the build. X337 is on cleverly-tmle main (`15be3f69`).
- 2026-12-29: the [count of studies](studies.md) is done. No registered hazard or band draw is affected. Taken literally, the screen for followers of weight 0 flags all 5,600 draws of `replicate_weight_ltmle`, whose survey refits set some weights to 0. Each refit keeps 125 or more weighted followers in both regimens, so the new check cannot refuse one. The plan's section 5 now says that such a draw counts only when the check could decide differently. The build must show on the first five draws that nothing moves, and the review of the finished change reads this ruling.
- 2026-12-29: built ([report](build-report.md)), cleverly-tmle PR 1365. 40 planted faults each made a test fail, fits outside the change are bit-identical, and [no registered draw](studies.md) could change. One question on test T15 goes to the review. Hold set until that review.
- 2026-12-29: [independent review](independent-review.md) of the finished change: 0 blockers, 0 majors, 4 minors, fixed in `3bea0ad7`, which changes no number, label or refusal. The hold is lifted. The open question on T15 is an older defect of `constant_target` and is now X382.
