---
priority: S1
title: [Make a result own its data and its learners](scope.md)
status: plan rev 4 final, independent challenge closed; part A free to build, part B waits for X341 and the owner's decision on its time limit
owner: thread "Stop results reading changed learners [X346]"
next: implement part A ([plan.md](plan.md), section 3, steps 1 to 6)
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
- 2026-12-27: [independent challenge](independent-plan-review.md) of rev 3 and its [check](independent-plan-review-check.md): 0 blockers, 3 majors, 8 minors. The challenge of the plan found the majors: the 1% stop rule was met by the prototype and names no benchmark, `refit` keeps the caller's fold labels, and a frozen learner stays shared. No hold, no repeat.
- 2026-12-28: rev 4 closes the challenge. The first prototype broke rev 3's 1% time limit (2.0% to 2.8%). The cheaper copy costs 0.3% to 0.4% at n = 600. The limit is reworded with a named benchmark after that result, so the owner decides whether part B goes on under it.
