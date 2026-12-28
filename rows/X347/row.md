---
priority: S2
title: [Withhold the hazard-survival interval of a regimen whose followers have no event](scope.md)
status: independent challenge and its repeat checked, no blocker left; put the eight sentences into the plan (rev 6), then code
owner: thread "Plan survival fix for event-free followers [X347]", branch `claude/project-thread-o1lq7o`
next: rev 6 by [the check of the repeat](independent-plan-review-repeat-check.md), then implement. The one refusal that rev 6 adds gets a short repeat beside the code, before the merge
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
