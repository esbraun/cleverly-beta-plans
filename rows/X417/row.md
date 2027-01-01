---
priority: S2
title: [Read the rows of a working-model coefficient the same way when a link is near rounding](scope.md)
status: closing refuted by the independent review, repair named; statistical
owner: local builds (plan)
next: after X385 merges, raise the cutoff from 1e-9 to 1e-6 with its tests and the docs sentence, as [the review](review.md) lists
---

## Log

- 2026-12-31: X417 opened, split from X385 after two readings of its basis rows. The fault is rare and was seen only in constructed designs.
- 2027-01-01: claimed for the plan.
- 2027-01-01: [The plan](plan-report.md) stopped and recommends closing ([decision](decision.md)): the fault is real in one constructed design, 200 ordinary fits had none, and no simple rule meets the five conditions of the scope.
- 2027-01-01: the [independent review](review.md) refutes the closing (1 major). Interaction columns stored in single precision switch the check off in an ordinary design. In 87 samples with a constant group 62 showed an interval and 31 of those covered. A cutoff of 1e-6 repairs it. Raised to S2.
