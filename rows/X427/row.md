---
priority: S2
title: [A direct retarget drops the sparse-arm correction and label](scope.md)
status: plan rev 1 reviewed, waits for its amendment; statistical
owner: none
next: amend the plan for the [independent review](independent-plan-review.md), then a reading of the amendment; builds on main, before X413
---

## Log

- 2027-01-01: X427 opened from the review of X374's build. Same on main `f53face3` and on X385's head `91b14ccb`.
- 2027-01-01: [independent review](independent-plan-review.md) of rev 1: amend, then implement; 0 blockers, 1 major, 4 minors. The rule stands and can ship before X413. Major: a derivative C-TMLE retargeted without its partner would read `supported`.
