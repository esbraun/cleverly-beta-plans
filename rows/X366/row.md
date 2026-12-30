---
priority: S2
title: [A validation fold of weight 0 breaks the fold report of an ordinary fit](scope.md)
status: plan in progress; statistical
owner: X366 plan thread
next: write the plan that settles which folds the average covers when one has no weight
---

## Log

- 2026-12-28: X366 opened, found by X333's implementation review.
- 2026-12-29: claimed in batch N.
- 2026-12-29: ranked S2 and taken out of batch N. With `cv_evaluation=True` the reported ATE, its standard error and its interval are NaN under the status `influence_curve`, and ATT and ATC stop with `ZeroDivisionError` in both modes ([the plan of batch N](https://github.com/esbraun/cleverly-beta-plans/blob/63bd14e092a4d46af44beb8e0366fd2ab3738ef6/rows/X363/batch-n-plan.md), [probe](probes/n366.py)).
- 2026-12-30: claimed for the plan phase.
