---
priority: S3
title: [Keep rows of weight 0 out of the density bin edges](scope.md)
status: reviewed, clear; cleverly-tmle PR 1413 open, waits for CI; statistical
owner: cloud thread "Review shared invariance tests plan [X415]"
next: merge PR 1413 when every job is green, then close
---

## Log

- 2027-01-01: X421 opened from the review of X415's plan.
- 2027-01-01: the [first attempt](plan-report.md) confirms the fault (8 of 8 fits move) and stops at a choice. Direction: a row of weight 0 acts as if it were absent. The bins come from rows with positive weight, and doses outside their range are refused before the fit with that range in the message, as they are when those rows are deleted. The support count that still includes rows of weight 0 is repaired with it.
- 2027-01-01: [plan rev 1](plan.md) written: rows of weight 0 are dropped before the density is prepared, and doses outside the kept range are refused. Waiting for independent review.
- 2027-01-01: [independent review](independent-plan-review.md) of rev 1: amend, then implement; 0 blockers, 2 majors, 4 minors. The rule stands. Rows of weight 0 stay in the fit and are masked out of its decisions, instead of being deleted.
- 2027-01-01: [Plan rev 2](plan.md) uses a mask, so rows of weight 0 stay in the sample and in the influence curves ([report](amendment-report.md)). The tried patch alone breaks the integration over a working model; section 2a has the second change it needs.
- 2027-01-01: [second reading](independent-plan-review-rev2.md): clear, 0 blockers, 0 majors, 2 minors for the builder. Ready to build.
- 2027-01-01: [Built](build-report.md) on main 99dbbbdf, branch codex/x421 at 7d97554d. Its mark in the invariance file goes once PR 1405 is on main.
- 2027-01-01: [build review](independent-review.md) of `7d97554d`: 0 blockers, 1 major (only the dose-response curve had tests that fail without the repair; the reviewer added them), 3 minors. The classifier route has a fault of its own: X432.
- 2027-01-02: PR 1413 opened on main abd1610f, with X422. The mark in the invariance file is gone. The added tests were read: 2 minors, both fixed.
- 2027-01-02: one more repair in PR 1413, `f935e599`. A category held only by rows of weight 0 has no fitted column at a visit that combines a dose with categories, but the learner and weight checks still counted it and stopped with an error. The [build review](independent-review.md) missed it; the existing tests of those checks found it.
