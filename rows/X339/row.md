---
priority: S3
title: [Stop point working-model floors from covering unequal weights and site-level terms](scope.md)
status: plan rev 2, in its repeat review
owner: thread "Stop working-model intervals borrowing unmeasured floors [X339]"
next: close the [plan](plan.md) review, then ask for the independent challenge.
---

## Log

- 2026-12-25: X339 opened, found by the review of X54's S-l3 record. X319 closes most of it.
- 2026-12-27: claimed for the plan phase; X319 and X54's S-l3 PR are in cleverly-tmle main.
- 2026-12-27: [plan](plan.md) rev 1: the floor holds only for two arms, equal projection weights, terms that vary within clusters, and coefficients that enough clusters decide. Unequal weights cover .916 to .95 without a label; site terms cover about .95 since X319. Three arms and a dose also read the two-arm floor ([pilots](evidence/results.md)).
- 2026-12-27: [plan review](plan-review.md): 0 blockers, 5 majors, 9 smaller, all adopted in rev 2. A one-term model with three strata also read a four-term entry. Skewed covariates cover .81 to .92 without a label when few clusters decide them, so the share check takes `LTMLE`'s bound of .75.
