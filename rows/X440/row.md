---
priority: S2
title: [Let the overlap report read a g-formula plan that tilts and has no policy](scope.md)
status: reviewed, one repair; statistical
owner: local builds (build)
next: repair: attach the tilted densities before inference, then read again
---

## Log

- 2027-01-02: X440 opened.
- 2027-01-02: [Built](build-report.md): the overlap report reads plans that only tilt the odds. Intervals, labels and warnings stay as they were, guarded by a mutation.
- 2027-01-02: Independent review of 06d13280: the report is right, the boundary for intervals is not. It keeps intervals for tilt contrasts 13 to 27 times too wide, because a tilt is read as a rule that assigns everyone their own treatment.
