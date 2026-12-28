---
priority: S1
title: [Hazard survival fits accept a policy level that nobody received after an unseen history](scope.md)
status: claimed for the plan and its review; branch `claude/project-thread-5p28g9`
owner: thread "Plan refusal of unseen policy levels [X355]"
next: repeat of the plan review on [plan.md](plan.md) rev 2 (findings of [plan-review.md](plan-review.md) answered in its section 10), then the independent challenge
---

## Log

- 2026-12-28: X355 opened from the second repeat of X347's plan challenge.
- 2026-12-28: ranked S1 and claimed for the plan. The fault reaches a fit that reads `supported`: three visits, 2,000 rows, a policy that starts treatment late and data in which nobody did. The hazard fit averages .221 for a true risk of .274 with a mean standard error of .008, so its interval covers in 0 of 100 samples, and it matches support row G62.three_node. The iterated mean accepts the case too, with .220 and 0 of 100 (`experimental`).
- 2026-12-28: Plan rev 1 written. It refuses a policy that would send 10 or more units to a history that none of them has, on every sequential route, and extends the shipped positivity warning to policy nodes. No new study is expected.
- 2026-12-28: The [first plan review](plan-review.md) found 1 blocker, 6 majors, 5 minors and 1 nit: the count of rev 1 started again at each history, so it passed a policy that sends 45% of its population to an empty history (coverage .08 to .20 at n = 2,000).
- 2026-12-28: Plan rev 2. It carries the policy's share forward through every visit, compares the error it could cause with the fit's own standard error, and withholds the interval instead of refusing the fit. A cutoff by sample size alone was tried and dropped, because it hides sound intervals in registered long-horizon cells.
