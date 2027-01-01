---
priority: S3
title: [Warn when a fitted arm probability is zero throughout a cell](scope.md)
status: plan rev 2 waiting for independent review, statistical
owner: local builds (plan)
next: independent reading of the amendment before implementation
---

## Log

- 2026-12-31: X419 opened. Found by the second plan review of [X412](../../archive/closed/2027-01-01-X412.md), finding 2.
- 2027-01-01: [plan rev 1](plan.md) written ([report](plan-report.md)): a specific warning in place of withholding, because withholding would also remove sound intervals.
- 2027-01-01: independent review of rev 1: 0 blockers, 1 major, 4 minors. Major, found by the challenge: the rule warns for the group at 0 but not for its comparison arm or the ATE, which are as wrong. Warn by arm, once per fit.
- 2027-01-01: [Check](independent-plan-review-check.md) confirmed the major and four minors. Rev 2 warns by arm once per fit. Awaiting a second reading.
