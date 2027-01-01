---
priority: S2
title: [Allow for hidden outcomes in ratios of two means with missing outcomes](scope.md)
status: plan rev 2 waiting for independent reading; statistical
owner: local builds (plan)
next: independent reading of [rev 2](plan.md), and the choice of the gate again
---

## Log

- 2027-01-01: X426 opened by the independent plan review of X424.
- 2027-01-01: [Plan rev 1](plan.md) ([report](plan-report-2.md)): with the targeted prediction of X424 rev 3 the screen passes, and means and differences are taken in. Priority stays S2, because the poor-overlap caution fires on all supported fits that miss.
- 2027-01-01: [independent plan review](independent-plan-review.md): 0 blockers, 3 majors, 4 minors. The slope floor makes ratios far too wide, ordinary fits with continuous covariates are widened, and the study needs cross-fitting and a line at .92. Priority stays S2.
- 2027-01-01: [Plan rev 2](plan.md) ([report](amendment-report.md)) has every finding in, and asks to decide the gate again. When the model for missing outcomes leaves out its interaction, the poor-overlap count fires in 0 of 100 thin fits: ate covers 10 with the gate and 85 without it. Widening everywhere costs ordinary fits about 8% at the median.
