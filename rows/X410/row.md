---
priority: S3
title: [Do not let the rounding of the node cuts narrow an interval](scope.md)
status: documented, no code change
owner: none
next: nothing
---

## Log

- 2026-12-31: X410 opened from the second reading of X382's merge.
- 2026-12-31: claimed for the plan.
- 2027-01-01: the [first attempt](plan-report.md) stopped: both rules that work on the computed orders fail, and rounding can also depend on the scale of the weights. Direction for the next one: cuts defined by cell membership before the weights are added up. The floor is not relaxed, because the scope asks for a rule that never lowers the variance. First measure how often this widens ordinary data with genuine ties; if that is common, apply it only where orders lie within the rounding step of each other.
- 2027-01-01: the [second attempt](plan-report-2.md) shows that cell membership everywhere widens ordinary data with ties up to 20 times, and that main itself gives one exact tie two values at two weight scales. Direction: keep the floor, use cell membership only where rounding can change a cut, exact ties on an edge included. The plan states how often that happens and by how much it widens, and its review challenges whether main's split value at such a tie is worth keeping as the floor.
- 2027-01-01: the [third attempt](plan-report-3.md) stopped for good: rounding of rescaled weights makes different inputs equal, so no rule can be independent of the weight scale, never lower than today and leave genuine ties alone at once. The fault stays documented.
- 2027-01-01: the docs sentence is built on codex/small-1 (839a4c13).
- 2027-01-02: the docs sentence was rewritten in review: the cuts round the weight times the share of rows with positive weight, refits are compared with the same folds, and the wider interval is the cautious one. Merged in cleverly-tmle #1411 (ac34465b). `tests/unit/test_estimator_invariances.py` keeps the row-order case as an expected failure.
