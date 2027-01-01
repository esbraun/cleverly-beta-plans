---
priority: S2
title: [Check every estimator against one battery of invariances](scope.md)
status: reviewed, cleverly-tmle PR 1405 open, waits for CI
owner: cloud thread "Review shared invariance tests plan"
next: merge PR 1405 when every job is green, then close
---

## Log

- 2026-12-31: X415 opened from an assessment of the workflow, which Eric adopted. Ranked S2 because it prevents wrong results in many rows, though none is wrong today. S1 and S2 repairs go first until the date in next.
- 2027-01-01: claimed for the plan.
- 2027-01-01: [plan rev 1](plan.md) written ([report](plan-report.md)): 17 of 140 estimator-by-change cells are partly covered today; the three undone repairs are caught by name.
- 2027-01-01: [independent review](independent-plan-review.md) of rev 1: amend, then implement; 0 blockers, 2 majors, 5 minors. The common change cannot fail because of an estimator, and the missing weight-0 cell finds a defect, now [X421](../X421/scope.md).
- 2027-01-01: [plan rev 2](plan.md) answers all seven findings of the review and waits for its second reading.
- 2027-01-01: second reading of rev 2: clear, 0 blockers, 0 majors, 3 minors for the builder. Opened [X422](../X422/scope.md) and [X423](../X423/scope.md), both S3.
- 2027-01-01: [Built](build-report.md) on main f53face3, branch codex/x415 at 448c5bcc, one new test file. 139 checks in 90 s, with five strict expected failures: X421, X422, X423 twice, and the documented limit of X410. Whichever of those rows lands later removes its own mark.
- 2027-01-01: [independent review of the build](independent-review.md): clear, 0 blockers, 0 majors, 1 minor (fixed). PR 1405 opened with `full-ci`.
