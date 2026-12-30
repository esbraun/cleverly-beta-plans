---
priority: S2
title: [Refuse a regimen name that a stored restricted difference would take](scope.md)
status: finished change reviewed, merge on green CI (PR 1374)
owner: review thread (claude/project-thread-j7dgrt)
next: merge PR 1374, then close the row; the rest is [X400](../X400/scope.md)
---

## Log

- 2026-12-30: X394 opened.
- 2026-12-30: opened from the independent review of X389 and X390, blocker 2. S2: the stored number is wrong, but only for a regimen whose name holds ` vs ` and two other labels.
- 2026-12-30: claimed for the plan.
- 2026-12-30: reproduced the X389/X390 review finding at fcae02df. Rev 1 covers stored name collisions found during planning. S2 retained.
- 2026-12-30: independent plan review of rev 1: amend then implement, 0 blockers, 3 majors, 2 minors. The challenge found: refutation reads a level's name as a contrast (truth 2.0 for 1.0), one right report is refused against the stop rule, and one PR is too wide. X400 split off. The rule is unchanged, so there is no second round.
- 2026-12-30: [built](build-report.md) by plan rev 2: 100 paired reports with 1,956 estimates equal to main bit for bit, 7 mutations caught. T2's sevenfold scaling is checked with clusters only: without them a unit spacing gets another interval method (correlated MOVER) than a spacing of 7 (Wald), on main as well. X334 replaces that method.
- 2026-12-30: [independent review](independent-review.md) of the finished change: 0 blockers, 0 majors, 1 minor, no repair run. Hold cleared. The interval that changes with the time unit is X404.
