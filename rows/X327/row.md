---
title: [Size plain SNMM intervals and the SNMM model check by the rows that decide them](scope.md)
status: plan phase in progress
owner: Claude thread "Correct few-row nested mean intervals [X327]"
next: Review rows/X327/plan.md in a fresh context, then fix the findings.
---

## Log

- 2026-12-24: X327 opened, found by the X319 plan.
- 2026-12-25: X137's equivalence run found that rounding noise enters the count behind the Satterthwaite degrees of freedom. Added to the scope.
- 2026-12-25: Claimed for the plan phase.
- 2026-12-25: Plan rev 1 landed. The main defect is rare events: a cell with no event leaves its variance out, and those intervals covered 0. The model check holds its level and needs no change.
