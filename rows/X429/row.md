---
priority: S3
title: [Solve adaptive IPTW for outcomes in small units](scope.md)
status: built, waiting for independent review; statistical
owner: local builds (build)
next: independent review of branch codex/x429 at 5015ee8d
---

## Log

- 2027-01-01: X429 opened from the review of X422's plan. Same on main `f53face3`.
- 2027-01-01: [Plan rev 1](plan.md) ([report](plan-report.md)): scale each tilt column before the bounded solve. With the outcome times .0001 the 20 false warnings of 20 samples go away, and at the ordinary scale nothing moves. X422 and part 3 of X413 edit the same loop in iptw.py.
- 2027-01-01: [independent review](independent-plan-review.md): clear, 0 blockers, 0 majors, 3 minors. In units near 1e-9 the shipped estimate is wrong as well, with a warning; the same repair covers it. Build before X422, and X413 part 3 after both.
- 2027-01-02: [Built](build-report.md), branch codex/x429 at 5015ee8d.
