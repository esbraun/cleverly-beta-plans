---
priority: S3
title: [Fit ParametricMechanism where its Newton steps stall at rounding size](scope.md)
status: plan queued
owner: local builds (plan)
next: a numerical review of a retry that centers the polynomial, and a decision on fits that it changes
---

## Log

- 2026-12-29: X379 opened, found by a test of X337 that failed on an older processor.
- 2026-12-29: claimed in batch N.
- 2026-12-29: taken out of batch N. A retry can change a fit that succeeds today: a Super Learner keeps a candidate that it dropped, and a bootstrap keeps a draw ([probe](probes/parents.py), [the plan of batch N](https://github.com/esbraun/cleverly-beta-plans/blob/63bd14e092a4d46af44beb8e0366fd2ab3738ef6/rows/X363/batch-n-plan.md)).
- 2026-12-31: claimed for the plan.
