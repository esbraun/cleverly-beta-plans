---
title: [Withhold score calibration at a constant arm, and projections at an empty arm under replicate weights](scope.md)
status: implementation
owner: implementation thread, branch `claude/project-thread-i9wihp`
next: Merge cleverly-tmle PR 1333 on green CI, then close the row.
---

## Log

- 2026-12-25: X336 opened, found by the last check of X319. Both gaps are older than X319.
- 2026-12-25: Claimed for the plan phase.
- 2026-12-25: Plan phase finished after three reviews. Severity S2. Outside the early challenge trial, so the finished change gets the independent review. Released for the implementation phase.
- 2026-12-25: Claimed for the implementation phase.
- 2026-12-25: The last check of the plan's third remediation found 1 major and 4 minors. Rev 5 closes them.
- 2026-12-25: Code, tests and documentation pushed. The implementation review started.
- 2026-12-25: The [implementation review](implementation-review.md) found 1 blocker, 3 majors, 4 minors and 1 nit. All are closed. [X343](../X343/row.md) opened for a gap in the longitudinal working models that is older than this row.
- 2026-12-25: Independent review of the change (`36006ebb...afbc610f`) and its check landed ([check](independent-review-check.md)). One blocker to fix before the merge: a contrast of withheld coefficients under refits shows too small a standard error (2). Two majors: bands called directly read the design's degrees of freedom (3), and a dropped variance direction gets an ordinary interval (1). No repeat is needed.
- 2026-12-25: All findings of the independent review are fixed in `f31a0e55`. The study is written and its [design reviewed twice](design-review.md): no blocker. The sizing pilot is next.
- 2026-12-25: Sizing pilot done. The study is declared at `89fd4bbc`, with 240,000 fits for the score cell and 160,000 for the longitudinal one. The declared run is next.
- 2026-12-27: Declared run merged: all 54 gates pass. cleverly-tmle PR 1333 opened.
- 2026-12-27: Done. PR 1333 merged as `5156b22e`, every CI job green. All 54 gates of `replicate-thin-projections` pass.
