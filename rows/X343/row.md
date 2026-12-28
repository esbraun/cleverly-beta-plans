---
priority: S2
title: [Withhold working-model coefficients that a group of equal outcomes sets under a linear link](scope.md)
status: waiting for independent review (plan rev 5)
owner: thread "Plan working-model fix for all-zero rows [X343]"
next: the independent challenge of the plan, its check, then the code after PR 1333
---

## Log

- 2026-12-25: X343 opened, found by the thread of X327 and confirmed by X336. The [scope](scope.md) has the reproduction. Severity not set yet.
- 2026-12-27: Claimed for the plan phase. Severity S2: the interval misses by a wide margin (.57), and its label reads `experimental` (`sparse_arm_plugin`), not `supported`.
- 2026-12-27: [Plan](plan.md) rev 1: X327's two rules for every working-model and projection coefficient. The defect also reaches point, SDR, survival, hazard and blip fits, and yes/no outcomes. [X349](../X349/row.md) opened for averages that the older rule withholds although they cover.
- 2026-12-27: The [plan review](plan-review.md) found 2 blockers and 4 majors: the event count withheld good intervals on confounded data and missed larger dose groups. Plan rev 2 replaces it with a rule on the rows with the largest loadings.
- 2026-12-27: The [second plan review](plan-review-2.md) found 2 blockers and 3 majors: good intervals lost in models with many terms and in fits with many nodes. Plan rev 3 counts only the silent part of a loading and nets the nodes.
- 2026-12-28: The [third plan review](plan-review-3.md) found 1 blocker and 3 majors: a high early risk in the thin group hid a silent late node. Plan rev 4 caps what one node can offset, and takes near-equal loadings into the leading set.
- 2026-12-28: The [fourth plan review](plan-review-4.md) says implement: no blocker, no major, 5 minors. Plan rev 5 has the corrections. The hold is cleared.
