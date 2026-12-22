---
order: 222
priority: S1
title: [Limit composite TMLE support to measured targets](scope.md)
status: S1 EFA-056 confirmed on main 4940e26b; [plan](plan.md) rev 4 reviewed, implementation in progress
owner: thread "Implement measured-target limits for composite TMLE [X239]"
next: Implementation phase, from [progress](progress.md).
---

## Log
- 2026-12-22: claimed for the plan phase.
- 2026-12-22: confirmed on cleverly-tmle 4940e26b. At n = 2,000 the sparse-arm rule now hides it; from n = 3,000 all 14 outputs read supported and 2 were scored. Plan rev 1 written after a [pilot](pilot/results.txt).
- 2026-12-22: [plan review 1](plan-review.md): 1 blocker, 3 majors, 7 minors, 1 nit. All adopted in rev 2, with new pilots.
- 2026-12-22: [plan review 2](plan-review-2.md): no blocker, 2 majors, 3 minors, 1 nit. All adopted in rev 3.
- 2026-12-22: [plan review 3](plan-review-3.md): no blocker or major, 3 minors and a nit, fixed in rev 4. The plan phase is done.
- 2026-12-22: claimed for implementation, on cleverly-tmle `claude/project-thread-mj4wt2` (main + X221 + X217).
