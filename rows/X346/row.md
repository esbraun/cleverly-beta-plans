---
priority: S1
title: [Make a result own its data and its learners](scope.md)
status: plan rev 1, in its first review
owner: thread "Stop results reading changed learners [X346]"
next: close the plan review, then the independent challenge; [plan.md](plan.md)
---

## Log

- 2026-12-25: X346 opened.
- 2026-12-25: claimed for triage, the plan and the plan review.
- 2026-12-25: triage: real, and wider than reported. 233 of 253 kinds of fit keep the caller's own learners.
- 2026-12-25: raised to S1: the data is shared too. After `df.loc[mask, "Y"] = 0` the next estimate from the same study goes from 1.48 to -1.94 with no warning.
- 2026-12-25: [plan](plan.md) rev 1: copy the data when a container is built (part A), and the settings when a fit starts (part B). Tried on a scratch copy: no number moves in 253 fits.
