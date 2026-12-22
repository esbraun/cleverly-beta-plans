---
order: 170
priority: S1
title: [Make clustered point inference invariant to arm labels](scope.md)
status: confirmed at `bd9cb302`, with a second defect that uses the wrong reference arm; [plan](plan.md) rev 1 in review
owner: Claude thread "Fix label-dependent clustered inference [X187]"
next: Plan review, then implementation in the same thread.
fix: S1 | X187 | EFA-003 · Make clustered point inference invariant to arm labels | [acceptance checks](scope.md#acceptance-criteria) and merge | none
---

## Log
- 2026-12-22: claimed; plan phase started.
- 2026-12-22: replay confirmed EFA-003. It also found that `reference=0` on labels -1/0 (or 1 on 0/.5/1) picks the wrong arm on every point fit, so the row moves from S2 to S1. No longitudinal and no registered number moves.
