---
priority: S4
title: [Clear the higher cluster floors of longitudinal fits](scope.md)
status: study done and read, the line is 20 effective clusters; built in X414's last pull request; statistical
owner: local builds (plan)
next: X414's last pull request puts in the one line of 20 with the tests of plan section 4, after X413 merges ([result](result.md))
---

## Log

- 2026-12-31: X418 opened.
- 2027-01-01: [The plan](plan-report.md) recommends closing. With the 628 floors 49 misses carry no caution, with one line at 20 clusters 139, without any 190. The price: 1,727 fits that cover are marked only for their number of clusters.
- 2027-01-01: a plan that recommends closing was [reviewed](independent-plan-review.md): do not close. One line at 20 effective clusters does as well as the 628 floors, in 6,380 simulated fits. The plan is to be amended with one confirming study, and X414 deletes the table.
- 2027-01-02: [Plan rev 2](plan.md) withdraws the closing: one line on the raw effective clusters, proposed at 20; a study picks the smallest of 20, 30 and 40 that passes.
- 2027-01-02: [second reading](reading-rev2.md): cleared. The gate lost a step at 1,000 draws, a target without any interval is not judged, and competing risks cover 0.931 or more in 1,212 fresh samples.
- 2027-01-02: the changes of the second reading were read independently and repaired: the gate allows fewer misses for small counts, and targets not judged or sparse are counted and read.
- 2027-01-02: the study has its pins: cleverly-tmle c3d7e472 and plans b4db0c09.
- 2027-01-02: [Result](result.md): none of 804 targets failed at 20, 30 or 40, so the line is 20. 303 targets always carried another caution. 202 of them pass a second reading without `same_rows`, and 101 at three visits and three levels stay unstudied.
