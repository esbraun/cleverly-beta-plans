---
priority: S2
title: [Read a node as constant from its rows of positive weight only](scope.md)
status: read twice after the merge with X353, pull request 1386 at `c09fec43` waits for full CI
owner: review thread (claude/project-thread-rqstxs)
next: merge on green CI, close the row
---

## Log

- 2026-12-29: X382 opened from the review of X347. S2: an `SDR` interval is shown where the rule withholds it, on weighted samples with rows of weight 0.
- 2026-12-30: claimed for the plan.
- 2026-12-30: decision applied in [Rev 1](plan.md) against fcae02df. Waiting for independent review.
- 2026-12-30: [independent review](independent-plan-review.md) of Rev 1: 0 blockers, 2 majors, 4 minors, all found by the challenge. A1: `SequentialIPW`, `SequentialGComputation` and `IPSI` show the same silent interval. A2: the scope flag and the stored field are not needed, only `msm.py:718` keeps today's rows. Amend, then implement, no second round. Working models stay as they are; [X401](../X401/scope.md) opened, S3. No study reruns. Order: X353, X382, X385.
- 2026-12-30: built ([report](build-report.md)). All 112 fits with rows of weight 0 agree with deletion on status, interval and label. 153 fits with positive weights and 9 without weights equal main bit for bit. 14 of 200 ordinary draws get their risk and difference intervals back.
- 2026-12-30: [independent review](independent-review.md) of the change: 0 blockers, 0 majors, 4 minors. Two fixed in `ef26b490`: a study module that patches the node solve crashed on the new argument, and the fold-average solve had no test. The merge with X353 was rehearsed and agrees with deletion.
- 2026-12-30: [`ef26b490` read](fix-reading.md) by somebody other than its author: 0 blockers, 0 majors, 1 minor. The one-bin control used unit weights, so it could not see wrong weight values. Fixed in `aa2594d4`: it now has a disagreeing row of weight 0 and fails when the weights are lost.
- 2026-12-31: X353 merged into the branch. The [comparison](evidence-review/build/compare.txt) was repeated on the merged tree against main `edd7cb45`: affected fits agree with deletion, all others equal main bit for bit, also at five folds (main now refuses one split of fewer). PR 1386 opened with `full-ci`.
- 2026-12-31: [reading of the merge](merge-reading.md): 0 blockers, 1 major, 3 minors. Major, reproduced: the weights sum to all rows, so rows of weight 0 rescale the orders before they are rounded to nine digits. A group with a third of the mass and no follower could be lost, and the interval came out as .119 to .228 instead of .017 to .693. Repaired in `ef7968fa` in `boundary_loadings`, so for the iterated mean, the hazard fit and the cuts by cluster: the order is multiplied by the share of rows with positive weight. The factor is exactly 1 without such rows. A test on both algorithms fails without it.
- 2026-12-31: minors. The scope page now separates a visit without events from a horizon without events. The one-bin control now expects zero iterations and unmoved predictions, and fails when the shared solve ignores the weights. The cluster cutoff at 39.5 is left as it is: both fits have the same count up to the last bit, main does the same, and it needs one exact weight. A tolerance would only move that point.
- 2026-12-31: [second reading](merge-reading-2.md), of `ef7968fa`: 0 blockers, 1 major, 2 minors. The repair is right. The major is not this change's: on main `810f4aeb`, without any row of weight 0, shuffling the rows alone moves the standard error from .172 to .031 ([script](../X410/evidence/row_order.py)). It is the rounding that came with X353, and [X410](../X410/scope.md) takes it.
- 2026-12-31: the scope page now asks for a fitted risk strictly between 0 and 1. The other minor, the count of all rows in the unclustered variance, is documented and stays. Main merged in again (`c09fec43`). Hold cleared.
