---
priority: S2
title: [Reserve sampling noise for groups without responders in the PAR and PAF of independent rows](scope.md)
status: built and reviewed, clear; statistical
owner: local builds (build)
next: the study driver keeps draws without an interval, then the [study](runner-brief-x433.md) on Google
---

## Log

- 2027-01-02: X433 opened from the review of X424's study.
- 2027-01-02: [Plan rev 1](plan.md) ([report](plan-report.md)): the rule that X426 uses for an empty group, carried to the unclustered PAF. Open: whether X424's study must run again, where the plan predicts that one control fails.
- 2027-01-02: [Independent review of plan rev 1](independent-plan-review.md): 2 majors, 2 minors. The PAR has the same gap (262 of 300 on one law, still called supported), so it comes in and the row goes to S2. X424's study does not rerun.
- 2027-01-02: [Plan rev 2](plan.md) ([report](plan-report.md)) takes all four findings: the PAR is in, and X424's study does not run again. One new study of 33,600 fits, 1.7 CPU-hours.
- 2027-01-02: [Reading of plan rev 2](independent-plan-review-rev2.md): clear. The build can start.
- 2027-01-02: [Built](build-report.md) on 5e7669c0. Open: the empty PAF gate of cell 2 fails by chance 17.8% of the time at the smoke rate (302 of 323), and the driver stops on a fit without an interval.
- 2027-01-02: [Independent build review](independent-build-review.md): clear. All limits equal an independent calculation, 4,800 fits per cell are enough, and the study driver gets one change.
