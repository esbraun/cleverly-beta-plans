---
priority: S2
title: [Read a node as constant from its rows of positive weight only](scope.md)
status: change reviewed and approved (cleverly-tmle `ef26b490`, branch `claude/project-thread-rqstxs`); waits for X353 to merge
owner: review thread (claude/project-thread-rqstxs)
next: a read of `ef26b490` (tests and one study module), then after X353 merges take main in as the [review](independent-review.md) says, open the pull request and merge
hold: no merge until X353 is merged in and `ef26b490` is read by somebody other than its author
---

## Log

- 2026-12-29: X382 opened from the review of X347. S2: an `SDR` interval is shown where the rule withholds it, on weighted samples with rows of weight 0.
- 2026-12-30: claimed for the plan.
- 2026-12-30: decision applied in [Rev 1](plan.md) against fcae02df. Waiting for independent review.
- 2026-12-30: [independent review](independent-plan-review.md) of Rev 1: 0 blockers, 2 majors, 4 minors, all found by the challenge. A1: `SequentialIPW`, `SequentialGComputation` and `IPSI` show the same silent interval. A2: the scope flag and the stored field are not needed, only `msm.py:718` keeps today's rows. Amend, then implement, no second round. Working models stay as they are; [X401](../X401/scope.md) opened, S3. No study reruns. Order: X353, X382, X385.
- 2026-12-30: built ([report](build-report.md)). All 112 fits with rows of weight 0 agree with deletion on status, interval and label. 153 fits with positive weights and 9 without weights equal main bit for bit. 14 of 200 ordinary draws get their risk and difference intervals back.
- 2026-12-30: [independent review](independent-review.md) of the change: 0 blockers, 0 majors, 4 minors. Two fixed in `ef26b490`: a study module that patches the node solve crashed on the new argument, and the fold-average solve had no test. The merge with X353 was rehearsed and agrees with deletion.
