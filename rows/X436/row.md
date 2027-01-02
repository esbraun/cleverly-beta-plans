---
priority: S3
title: [Keep rows of weight 0 out of the last longitudinal counts and ratios](scope.md)
status: plan rev 1 reviewed, 2 majors; waits for its amendment; statistical
owner: local builds (plan)
next: amend [the plan](plan.md) by its [review](independent-plan-review.md); builds after cleverly-tmle PR 1413
---

## Log

- 2027-01-02: X436 opened from a reading of X432's repair.
- 2027-01-02: [Plan rev 1](plan.md) ([report](plan-report.md)): a row of weight 0 takes part in no decision of a fit. A sampled refutation that lost a treatment combination which a policy needs is refused.
- 2027-01-02: [independent review](independent-plan-review.md): 0 blockers, 2 majors, 2 minors. Both decisions stand. The build should be much smaller: the count of rows with weight is enough for the SE, and splits, families and level names stay as they are. A treatment arm held only by rows of weight 0 gets an estimate with a supported interval today; that is [X437](../X437/scope.md).
