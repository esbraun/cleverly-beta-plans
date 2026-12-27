---
priority: S1
title: [Make a result own its data and its learners](scope.md)
status: waiting for independent review
owner: thread "Stop results reading changed learners [X346]"
next: the independent challenge of plan rev 3; [plan.md](plan.md)
---

## Log

- 2026-12-25: X346 opened.
- 2026-12-25: claimed for triage, the plan and the plan review.
- 2026-12-25: triage: real, and wider than reported. 233 of 253 kinds of fit keep the caller's own learners.
- 2026-12-25: raised to S1: the data is shared too. After `df.loc[mask, "Y"] = 0` the next estimate from the same study goes from 1.48 to -1.94 with no warning.
- 2026-12-25: [plan](plan.md) rev 1: copy the data when a container is built (part A), and the settings when a fit starts (part B). Tried on a scratch copy: no number moves in 253 fits.
- 2026-12-27: plan review: amend. Confirmed by a run each: the copy broke `simulated_confounding` for questions that hold a learner (blocker), and four majors. Rev 2 closes them; no number moves in 253 fits.
- 2026-12-27: repeat review of rev 2: the blocker is closed; two majors in routes it had not reached (a user's own method class, a pandas Series regimen). Rev 3 closes them.
- 2026-12-27: takes the statistical path: the fix leaves every rule as it is, but the label and the refits that a kept result reports after an edit change.
