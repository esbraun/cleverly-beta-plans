---
priority: S3
title: [Keep a withheld mean difference withheld through derived estimates](scope.md)
status: in review, cleverly-tmle PR 1428; statistical
owner: local builds (build)
next: merge PR 1428 when its CI is green, then close
---

## Log

- 2027-01-02: X443 opened.
- 2027-01-02: [Plan rev 1](plan.md): the stored conflict at extreme spacing is a rounding failure in the skew correction, repaired by computing in units of the risk. The other cases get a paragraph in the docs. No study.
- 2027-01-02: Independent review of plan rev 1: clear to build, three minors. The repair divides by a power of two, one guard is enough, and one docs sentence goes.
- 2027-01-02: Build started, with the three minors of the review.
- 2027-01-02: [Built](build-report.md) on main 2552e5e6: nine lines of code. 906 records equal main byte for byte, and 2,196 near tests pass.
- 2027-01-02: the independent [build review](build-review.md) is clear, 0/0/0. Joined with main and opened as cleverly-tmle PR 1428. X413 joins main after it or before it, whichever lands first.
- 2027-01-02: merged as cleverly-tmle PR 1428 (e3a1cd70) with every CI job green. X413 joins the two documentation paragraphs.
