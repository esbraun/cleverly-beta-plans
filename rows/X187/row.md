---
order: 170
priority: S1
title: [Make clustered point inference invariant to arm labels](scope.md)
status: confirmed at `bd9cb302`, with a second defect that uses the wrong reference arm; part A ([plan](plan.md) rev 3, reviews clean) implemented on cleverly-tmle `claude/project-thread-pl36p1` @ b16cd53e0, in implementation review
owner: Claude thread "Fix label-dependent clustered inference [X187]"
next: Implementation review, then the part A pull request. Part B (stratum and three-arm ATT/ATC masses) then needs its plan.
fix: S1 | X187 | EFA-003 · Make clustered point inference invariant to arm labels | [acceptance checks](scope.md#acceptance-criteria) and merge | none
---

## Log
- 2026-12-22: claimed; plan phase started.
- 2026-12-22: replay confirmed EFA-003. It also found that `reference=0` on labels -1/0 (or 1 on 0/.5/1) picks the wrong arm on every point fit, so the row moves from S2 to S1. No longitudinal and no registered number moves.
- 2026-12-22: [plan review 1](plan-review.md): 2 blockers, 4 majors, 4 minors, all adopted in rev 2. Part B opened for the stratum and three-arm masses.
- 2026-12-22: [plan review 2](plan-review-2.md): 5 minors, folded into rev 3. Part A code and tests pushed.
