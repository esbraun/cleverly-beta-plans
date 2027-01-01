---
priority: S3
title: [Keep rows of weight 0 out of the density bin edges](scope.md)
status: being planned; statistical
owner: local builds (plan)
next: plan: density bins from rows with positive weight, and a refusal where the asked doses leave their range
---

## Log

- 2027-01-01: X421 opened from the review of X415's plan.
- 2027-01-01: the [first attempt](plan-report.md) confirms the fault (8 of 8 fits move) and stops at a choice. Direction: a row of weight 0 acts as if it were absent. The bins come from rows with positive weight, and doses outside their range are refused before the fit with that range in the message, as they are when those rows are deleted. The support count that still includes rows of weight 0 is repaired with it.
