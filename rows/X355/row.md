---
priority: S1
title: [Hazard survival fits accept a policy level that nobody received after an unseen history](scope.md)
status: waiting for independent review of plan rev 4, commit `bfa2ff4dc408`
owner: thread "Plan refusal of unseen policy levels [X355]"
next: independent challenge of [plan.md](plan.md) rev 4
---

## Log

- 2026-12-28: X355 opened from the second repeat of X347's plan challenge.
- 2026-12-28: ranked S1 and claimed for the plan. The fault reaches a fit that reads `supported`: three visits, 2,000 rows, a policy that starts treatment late and data in which nobody did. The hazard fit averages .221 for a true risk of .274 with a mean standard error of .008, so its interval covers in 0 of 100 samples, and it matches support row G62.three_node. The iterated mean accepts the case too, with .220 and 0 of 100 (`experimental`).
- 2026-12-28: Plan rev 1 written. It refuses a policy that would send 10 or more units to a history that none of them has, on every sequential route, and extends the shipped positivity warning to policy nodes. No new study is expected.
- 2026-12-28: The [first plan review](plan-review.md) found 1 blocker, 6 majors, 5 minors and 1 nit: the count of rev 1 started again at each history, so it passed a policy that sends 45% of its population to an empty history (coverage .08 to .20 at n = 2,000).
- 2026-12-28: Plan rev 2. It carries the policy's share forward through every visit, compares the error it could cause with the fit's own standard error, and withholds the interval instead of refusing the fit. A cutoff by sample size alone was tried and dropped, because it hides sound intervals in registered long-horizon cells.
- 2026-12-28: The [second plan review](plan-review-2.md) confirmed the rule for means and reported contrasts and found 1 blocker and 3 majors: ratios, user contrasts and working-model coefficients only inherited the status (a ratio of two similar policies covers 0 of 30), a tilt followed by a fixed level was left out, few-cluster labels show their interval, and refits with the status would have counted as failed.
- 2026-12-28: Plan rev 3. Every derived quantity carries its own possible shift through its gradient, tilts count as draws, and refits with the status do not fail.
- 2026-12-28: The [third plan review](plan-review-3.md) read only the changes: no blocker, 1 major, 3 minors, all adopted in rev 4. The major is a working-model coefficient that compares baseline groups, whose shift cancelled.
