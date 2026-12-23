---
order: 170
priority: S2
title: [Make clustered point inference invariant to arm labels](scope.md)
status: Part A merged in cleverly-tmle #1272 (`0ebd1067c`). Part B, the stratum and three-arm ATT/ATC masses, is free for its plan phase
owner: none
next: Plan part B from [progress](progress.md) "Current state".
fix: S2.1 | X187 | EFA-003 part B · Centre clustered stratum and three-arm ATT and ATC on their own arm | reviewed plan and merge | none
---

## Log
- 2026-12-22: claimed; plan phase started.
- 2026-12-22: replay confirmed EFA-003. It also found that `reference=0` on labels -1/0 (or 1 on 0/.5/1) picks the wrong arm on every point fit, so the row moves from S2 to S1. No longitudinal and no registered number moves.
- 2026-12-22: [plan review 1](plan-review.md): 2 blockers, 4 majors, 4 minors, all adopted in rev 2. Part B opened for the stratum and three-arm masses.
- 2026-12-22: [plan review 2](plan-review-2.md): 5 minors, folded into rev 3. Part A code and tests pushed.
- 2026-12-22: [implementation review](implementation-review.md): 1 major, 3 minors, 1 nit, fixed. PR 1272 opened.
- 2026-12-23: PR 1272 merged with every CI job green. Part A is done, and the row stays open for part B at S2.
