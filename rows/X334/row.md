---
priority: S1
title: [Repair the interval of a contrast between two strongly correlated means](scope.md)
status: plan rev 4 answers the third pass of its plan review; waits for a repeat on that fix
owner: thread "Fix intervals of near-equal contrasts [X334]"
next: repeat of the plan review, then the independent challenge
---

## Log

- 2026-12-25: X334 opened, found by the check of the X331 challenge.
- 2026-12-27: triage at cleverly-tmle `0c2e4d0b`: real, and worse than filed. S1: the interval can also be far too short on one side, and a `supported` 95% interval covers .86 ([scope.md](scope.md), Triage).
- 2026-12-27: claimed for the plan and the plan review.
- 2026-12-28: [plan](plan.md) rev 1: keep MOVER while the two means' correlation is at most .3, and above it read the skew-widened t of the contrast's own curve, a rule the library already has. Over 1,184 laws the lowest coverage goes from .823 to .945. The triage grid was corrected.
- 2026-12-28: plan review: 0 blockers, 4 majors, 6 minors ([review](plan-review.md)). It found that two policies that differ on few rows can leave the new interval far too short. Plan rev 2 marks those contrasts `experimental`, computes the choice live, and adds three study cells.
- 2026-12-28: second pass: 1 blocker, 3 minors ([review](plan-review-2.md)). The label of rev 2 missed the samples where one side of the deciding rows has no event. Plan rev 3 withholds the interval there, as the library does for a whole arm. The shown intervals then cover .937 or more at all 4,074 laws searched.
- 2026-12-28: third pass: 2 blockers, 1 major, 3 minors ([review](plan-review-3.md)). Withholding missed an empty side and took away sound intervals. Plan rev 4 adds the hidden variance instead, with the bound of the library's boundary-node supplement. Over 4,019 laws the lowest coverage is .929, from .216 without it.
