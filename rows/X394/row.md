---
priority: S2
title: [Refuse a regimen name that a stored restricted difference would take](scope.md)
status: plan reviewed, amend then implement; no hold
owner: local builds (build)
next: amend [the plan](plan.md) with the three majors of its [review](independent-plan-review.md), then build the longitudinal part; the rest is [X400](../X400/scope.md)
---

## Log

- 2026-12-30: X394 opened.
- 2026-12-30: opened from the independent review of X389 and X390, blocker 2. S2: the stored number is wrong, but only for a regimen whose name holds ` vs ` and two other labels.
- 2026-12-30: claimed for the plan.
- 2026-12-30: reproduced the X389/X390 review finding at fcae02df. Rev 1 covers stored name collisions found during planning. S2 retained.
- 2026-12-30: independent plan review of rev 1: amend then implement, 0 blockers, 3 majors, 2 minors. The challenge found: refutation reads a level's name as a contrast (truth 2.0 for 1.0), one right report is refused against the stop rule, and one PR is too wide. X400 split off. The rule is unchanged, so there is no second round.
