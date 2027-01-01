---
priority: S3
title: [Solve adaptive IPTW for outcomes in small units](scope.md)
status: plan rev 1 waiting for independent review; statistical
owner: local builds (plan)
next: independent review of [the plan](plan.md)
---

## Log

- 2027-01-01: X429 opened from the review of X422's plan. Same on main `f53face3`.
- 2027-01-01: [Plan rev 1](plan.md) ([report](plan-report.md)): scale each tilt column before the bounded solve. With the outcome times .0001 the 20 false warnings of 20 samples go away, and at the ordinary scale nothing moves. X422 and part 3 of X413 edit the same loop in iptw.py.
