---
order: 257
priority: S1
title: [Check arm evidence for fold-targeted CV-TMLE](scope.md)
status: S1 EFA-091 fixed in cleverly-tmle #1295, open and waiting for CI
owner: Claude thread claude/project-thread-qdpye1
next: Merge #1295 once CI is green, then close the row. Start from [progress](progress.md).
---

## Log

- 2026-12-23: Claimed on `claude/project-thread-eno1tc` for the plan phase.
- 2026-12-23: Confirmed on main ba22c730. Found a second false label on the same fits: `cv_targeting.pooled` borrows the row of the result. [Plan](plan.md) rev 1.
- 2026-12-23: [Plan review 1](plan-review.md): no blocker, 3 majors, 5 minors. All adopted in rev 2, which also covers per-draw copies that stay supported when the result is experimental.
- 2026-12-23: [Plan review 2](plan-review-2.md): no blocker, 1 major, 3 minors. All adopted in rev 3.
- 2026-12-23: [Plan review 3](plan-review-3.md): one major, the wording of one note. Adopted in rev 4.
- 2026-12-23: [Plan review 4](plan-review-4.md): no findings. The plan phase is done.
- 2026-12-23: X239 reached main in 6a08da3d. Implementation claimed on `claude/project-thread-qdpye1`.
- 2026-12-23: Implemented and reviewed. cleverly-tmle #1295 is open. It also fixes the same defect in longitudinal draws.
