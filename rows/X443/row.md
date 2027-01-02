---
priority: S3
title: [Keep a withheld mean difference withheld through derived estimates](scope.md)
status: built, waiting for independent review; statistical
owner: local builds (build)
next: independent review of f96c9af7, then the pull request after X413
---

## Log

- 2027-01-02: X443 opened.
- 2027-01-02: [Plan rev 1](plan.md): the stored conflict at extreme spacing is a rounding failure in the skew correction, repaired by computing in units of the risk. The other cases get a paragraph in the docs. No study.
- 2027-01-02: Independent review of plan rev 1: clear to build, three minors. The repair divides by a power of two, one guard is enough, and one docs sentence goes.
- 2027-01-02: Build started, with the three minors of the review.
- 2027-01-02: [Built](build-report.md) on main 2552e5e6: nine lines of code. 906 records equal main byte for byte, and 2,196 near tests pass.
