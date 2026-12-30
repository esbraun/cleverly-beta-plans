---
priority: S2
title: [Read a node as constant from its rows of positive weight only](scope.md)
status: built from plan rev 2 (cleverly-tmle 78b12e52, branch codex/x382), waits for the review of the change
owner: local builds (build)
next: independent review of the change ([build report](build-report.md)) and of the two amendments in [plan rev 2](plan.md). After X353 merges, take main in, carry the rule into its new `boundary_cells` as the report says, then open the pull request
hold: no pull request or merge until the finished change is reviewed and X353 is merged in
---

## Log

- 2026-12-29: X382 opened from the review of X347. S2: an `SDR` interval is shown where the rule withholds it, on weighted samples with rows of weight 0.
- 2026-12-30: claimed for the plan.
- 2026-12-30: decision applied in [Rev 1](plan.md) against fcae02df. Waiting for independent review.
- 2026-12-30: [independent review](independent-plan-review.md) of Rev 1: 0 blockers, 2 majors, 4 minors, all found by the challenge. A1: `SequentialIPW`, `SequentialGComputation` and `IPSI` show the same silent interval. A2: the scope flag and the stored field are not needed, only `msm.py:718` keeps today's rows. Amend, then implement, no second round. Working models stay as they are; [X401](../X401/scope.md) opened, S3. No study reruns. Order: X353, X382, X385.
- 2026-12-30: built ([report](build-report.md)). All 112 fits with rows of weight 0 agree with deletion on status, interval and label. 153 fits with positive weights and 9 without weights equal main bit for bit. 14 of 200 ordinary draws get their risk and difference intervals back.
