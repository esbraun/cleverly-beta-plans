---
priority: S3
title: [Do not let the rounding of the node cuts narrow an interval](scope.md)
status: being planned; statistical
owner: local builds (plan)
next: plan with cuts defined by cell membership; the variance floor stays
---

## Log

- 2026-12-31: X410 opened from the second reading of X382's merge.
- 2026-12-31: claimed for the plan.
- 2027-01-01: the [first attempt](plan-report.md) stopped: both rules that work on the computed orders fail, and rounding can also depend on the scale of the weights. Direction for the next one: cuts defined by cell membership before the weights are added up. The floor is not relaxed, because the scope asks for a rule that never lowers the variance. First measure how often this widens ordinary data with genuine ties; if that is common, apply it only where orders lie within the rounding step of each other.
