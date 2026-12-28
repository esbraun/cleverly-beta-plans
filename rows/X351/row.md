---
priority: S2
title: [One-step targeting of a projection depends on the units of its basis](scope.md)
status: claimed: triage and plan; branch `claude/project-thread-ajdwu6`
owner: thread "Plan fix for coding-dependent one-step estimates"
next: repeat review of rev 2, on the changes only
---

## Log

- 2026-12-28: X351 opened.
- 2026-12-28: claimed.
- 2026-12-28: triage at cleverly-tmle `581e1a3a`: real, S2 (a wrong number that reads `experimental`). An age-like modifier under the default scheme gives an interval that covers 0 of 160 times, with a convergence warning. Statistical. It also reaches `step_bound=`, the declared stopping rules and `LTMLE(msm=)` ([plan.md](plan.md)).
- 2026-12-28: plan rev 1. X356 opened for `DRTMLE`.
- 2026-12-28: plan review: 7 majors, no blocker ([plan-review.md](plan-review.md)). All adopted in rev 2. The fault also reaches `CTMLE` projections.
