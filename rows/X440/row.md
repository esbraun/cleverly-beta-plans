---
priority: S2
title: [Let the overlap report read a g-formula plan that tilts and has no policy](scope.md)
status: reviewed, 1 major, back for repair; statistical
owner: local builds (build)
next: drop the inference boundary as the review says, then a reading of the repair and the pull request
---

## Log

- 2027-01-02: X440 opened.
- 2027-01-02: [Built](build-report.md): the overlap report reads plans that only tilt the odds. Intervals, labels and warnings stay as they were, guarded by a mutation.
- 2027-01-02: [independent review](independent-review.md) of 06d13280: the report is right, 1 major. The build kept an older wrong interval: a contrast with a tilted plan has a standard error up to 27 times too large, because the tilt is read as everyone's own treatment. Ranked S2, from S3.
