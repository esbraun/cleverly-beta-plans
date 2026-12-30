---
priority: S2
title: [Read a node as constant from its rows of positive weight only](scope.md)
status: plan reviewed, amend then implement; waits for X353 to merge before its pull request
owner: local builds (plan)
next: amend [Rev 1](plan.md) by its [independent review](independent-plan-review.md) (majors A1, A2), then build; the review of the finished change reads the amendments
---

## Log

- 2026-12-29: X382 opened from the review of X347. S2: an `SDR` interval is shown where the rule withholds it, on weighted samples with rows of weight 0.
- 2026-12-30: claimed for the plan.
- 2026-12-30: decision applied in [Rev 1](plan.md) against fcae02df. Waiting for independent review.
- 2026-12-30: [independent review](independent-plan-review.md) of Rev 1: 0 blockers, 2 majors, 4 minors, all found by the challenge. A1: `SequentialIPW`, `SequentialGComputation` and `IPSI` show the same silent interval. A2: the scope flag and the stored field are not needed, only `msm.py:718` keeps today's rows. Amend, then implement, no second round. Working models stay as they are; [X401](../X401/scope.md) opened, S3. No study reruns. Order: X353, X382, X385.
