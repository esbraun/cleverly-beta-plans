---
order: 222
priority: S1
title: [Limit composite TMLE support to measured targets](scope.md)
status: S1 EFA-056 confirmed on main 4940e26b; [plan](plan.md) rev 4 reviewed; code and study declared and reviewed, done: the study passed, and the code is in cleverly-tmle main 6a08da3d
owner: thread "Implement measured-target limits for composite TMLE [X239]"
next: Retire the row once the batch PR merges.
---

## Log
- 2026-12-22: claimed for the plan phase.
- 2026-12-22: confirmed on cleverly-tmle 4940e26b. At n = 2,000 the sparse-arm rule now hides it; from n = 3,000 all 14 outputs read supported and 2 were scored. Plan rev 1 written after a [pilot](pilot/results.txt).
- 2026-12-22: [plan review 1](plan-review.md): 1 blocker, 3 majors, 7 minors, 1 nit. All adopted in rev 2, with new pilots.
- 2026-12-22: [plan review 2](plan-review-2.md): no blocker, 2 majors, 3 minors, 1 nit. All adopted in rev 3.
- 2026-12-22: [plan review 3](plan-review-3.md): no blocker or major, 3 minors and a nit, fixed in rev 4. The plan phase is done.
- 2026-12-22: claimed for implementation, on cleverly-tmle `claude/project-thread-mj4wt2` (main + X221 + X217).
- 2026-12-22: labels limited, tested and documented on `claude/project-thread-mj4wt2`. [Implementation review 1](impl-review.md): 2 majors, 4 minors; [review 2](impl-review-2.md): 2 majors, 2 minors, 1 nit. All fixed.
- 2026-12-22: `composite-tmle-targets` declared. A new pilot raised its calibration size from 6,000 to 10,000 (pass probability 0.71 to 0.97).
- 2026-12-22: [implementation review 3](impl-review-3.md) and [design review 2](design-review-2.md): no blocker, major or should-fix. [Run brief](brief-run.md) written.
- 2026-12-23: the study ran: all 159 gated cells and 20 truth rows pass, and no fit failed. Every arm functional is declared on `D10.tmle_*` and `D10.three_arm`. [Registration review](registration-review.md): 1 major, 6 minors, 3 nits, all fixed; a second review found no blocker or major.
- 2026-12-23: PR 1273 goes into one batch PR with 1277, 1279, 1280, 1281 and 1282, built from `claude/x239-batch` (1618e0de).
- 2026-12-23: merged to cleverly-tmle main in batch PR 1285 (6a08da3d), which holds PR 1273.
