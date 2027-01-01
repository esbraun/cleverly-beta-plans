---
priority: S2
title: [Give sharded studies one tested runner](scope.md)
status: plan rev 1 reviewed (amend, then implement); waiting for the amendment
owner: local builds (plan)
next: amend [plan rev 1](plan.md) by its [review](independent-plan-review.md) (1 blocker, 5 majors), then one reading of the amendment
---

## Log

- 2026-12-31: X416 opened from an assessment of the workflow, which Eric adopted. Ranked S2 because it prevents wrong results in many rows, though none is wrong today. S1 and S2 repairs go first until the date in next.
- 2027-01-01: claimed for the plan.
- 2027-01-01: plan rev 1 and probes ready against tmle 30b94302. No plan commit requested. Waiting for independent challenge.
- 2027-01-01: [independent review](independent-plan-review.md) of plan rev 1: amend, then implement. 1 blocker (a lost fit can make an availability gate pass), 5 majors, 5 minors. No registered result on main found affected by the reader that counts a gap as a hit.
