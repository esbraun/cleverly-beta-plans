---
priority: S2
title: [Let the overlap report read a g-formula plan that tilts and has no policy](scope.md)
status: repaired and reviewed, clear; its pull request is open; statistical
owner: local builds (build)
next: merge cleverly-tmle PR 1426 when its checks are green, then close. X444's pull request carries the release paragraph
---

## Log

- 2027-01-02: X440 opened.
- 2027-01-02: [Built](build-report.md): the overlap report reads plans that only tilt the odds. Intervals, labels and warnings stay as they were, guarded by a mutation.
- 2027-01-02: [independent review](independent-review.md) of 06d13280: the report is right, 1 major. The build kept an older wrong interval: a contrast with a tilted plan has a standard error up to 27 times too large, because the tilt is read as everyone's own treatment. Ranked S2, from S3.
- 2027-01-02: [Repaired](build-report.md#after-the-review): the tilted densities enter the variance record, the cluster counts stay as on main. In 3,000 samples at 720 and at 2,880 rows the tilt contrasts cover 94.6 to 95.2%, like the untilted ones of the same samples.
- 2027-01-02: reading of the repair (f488cb54): clear. The standard errors are right, cluster counts stay, and a test fails when either half is removed. cleverly-tmle PR 1426 opened.
- 2027-01-02: CI found a test that expected the faulty interval of an odds-tilt contrast on the G29 study law (standard error 0.926, now 0.063). Corrected at 96e473c8, with main joined.
