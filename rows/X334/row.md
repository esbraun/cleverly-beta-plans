---
priority: S1
title: [Repair the interval of a contrast between two strongly correlated means](scope.md)
status: plan rev 1 written; waits for its plan review
owner: thread "Fix intervals of near-equal contrasts [X334]"
next: plan review of plan.md, then the independent challenge
---

## Log

- 2026-12-25: X334 opened, found by the check of the X331 challenge.
- 2026-12-27: triage at cleverly-tmle `0c2e4d0b`: real, and worse than filed. S1: the interval can also be far too short on one side, and a `supported` 95% interval covers .86 ([scope.md](scope.md), Triage).
- 2026-12-27: claimed for the plan and the plan review.
- 2026-12-28: [plan](plan.md) rev 1: keep MOVER while the two means' correlation is at most .3, and above it read the skew-widened t of the contrast's own curve, a rule the library already has. Over 1,184 laws the lowest coverage goes from .823 to .945. The triage grid was corrected.
