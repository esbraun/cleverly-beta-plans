---
priority: S2
title: [Reserve sampling noise for groups without responders in the PAR and PAF of independent rows](scope.md)
status: join read and clear, results pages in correction; statistical
owner: local builds (build)
next: correct the [results pages](results-pages-reading.md), then the pull request after X428
---

## Log

- 2027-01-02: X433 opened from the review of X424's study.
- 2027-01-02: [Plan rev 1](plan.md) ([report](plan-report.md)): the rule that X426 uses for an empty group, carried to the unclustered PAF. Open: whether X424's study must run again, where the plan predicts that one control fails.
- 2027-01-02: [Independent review of plan rev 1](independent-plan-review.md): 2 majors, 2 minors. The PAR has the same gap (262 of 300 on one law, still called supported), so it comes in and the row goes to S2. X424's study does not rerun.
- 2027-01-02: [Plan rev 2](plan.md) ([report](plan-report.md)) takes all four findings: the PAR is in, and X424's study does not run again. One new study of 33,600 fits, 1.7 CPU-hours.
- 2027-01-02: [Reading of plan rev 2](independent-plan-review-rev2.md): clear. The build can start.
- 2027-01-02: [Built](build-report.md) on 5e7669c0. Open: the empty PAF gate of cell 2 fails by chance 17.8% of the time at the smoke rate (302 of 323), and the driver stops on a fit without an interval.
- 2027-01-02: [Build reviewed](independent-build-review.md): clear, no change to the library. Cell 2 keeps 4,800 fits, because 2,948 more smoke fits cover .959 on the empty ones. The driver now keeps a draw without an interval and counts it against its gate (a0147fe7).
- 2027-01-02: [Study read](study-reading.md): all 18 gates clear, no interval missing.
- 2027-01-02: [Joined](join-main-report.md) with X428 and main: 19,200 smoke limits equal before and after, 18 gates come out again, 63 mutations caught. The evidence files of the join were lost, so the reviewer checks the order of the rules with fits of their own.
- 2027-01-02: The join at 28ede929 is read and clear: in 21 own fits every interval carries exactly one allowance. The [reading of the pages](results-pages-reading.md) confirms every number and asks for one sentence and a stricter scoring test.
