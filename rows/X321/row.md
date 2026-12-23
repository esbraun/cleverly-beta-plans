---
order: 269.5
priority: S1
title: [Bind the sensitivity limits of the bounds and the E-value to the measured confidence level and model width](scope.md)
status: S1 fix, in implementation (step 1 of plan rev 3 section 8)
owner: Claude thread "Implement sensitivity limit levels [X321]"
next: Implement step 1 of [plan.md](plan.md) section 8. The handoff is [progress.md](progress.md). Study D (about 40 CPU-hours, cloud) decides the default level.
---

## Log

- 2026-12-23: X321 opened, found by the X286 plan.
- 2026-12-23: Width of an in-sample outcome model added to the scope, from the review of cleverly-tmle PR 1285. That PR must merge first.
- 2026-12-23: Claimed for the plan phase by Claude thread "Plan fix for audit follow-up [X321]", which starts when a cloud session frees up.
- 2026-12-23: Plan review 1 ([plan-review.md](plan-review.md)): 1 blocker and 5 majors, all fixed in plan rev 2. X326 opened for the level of the plain bound.
- 2026-12-23: Plan review 2 ([plan-review-2.md](plan-review-2.md)): no blocker or major, 8 minors fixed in plan rev 3. The plan phase is done.
- 2026-12-23: Claimed for the implementation phase by Claude thread "Implement sensitivity limit levels [X321]", on cleverly-tmle branch `claude/project-thread-h6frex`.
