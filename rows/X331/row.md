---
priority: S2
title: [Say how far the optimal rule's value interval can be trusted as covariates grow](scope.md)
status: plan rev 3, in a last check of the changed text
owner: thread "Correct optimal-rule value support label [X331]"
next: check of plan rev 3's changes, then the independent challenge of the plan
---

## Log

- 2026-12-24: X331 opened.
- 2026-12-25: claimed for triage, the plan and the plan review. The change is statistical: early challenge trial, row 3 of 5.
- 2026-12-25: triage: real, S2. A `supported` 95% interval covers .85 at n = 2,000 with 20 covariates ([evidence](evidence/regret.csv)). The learned rules' own value covers .94.
- 2026-12-25: [plan](plan.md) rev 1: extend the interval by its estimated regret, and limit the label by that estimate. X328's cap is not reused.
- 2026-12-25: [plan review](plan-review.md): 1 blocker, 6 majors, 8 smaller, all adopted in plan rev 2. The label now also reads the share of rows on which the fold rules are unsettled, because the extension alone leaves small effects at .90 to .92.
- 2026-12-25: [repeat plan review](plan-review-rev2.md): 4 majors, 7 smaller, no blocker, all adopted in plan rev 3. New law found: with a very small effect a fit that keeps the label covers .86. The stop rule changed again after numbers were seen, and says so.
