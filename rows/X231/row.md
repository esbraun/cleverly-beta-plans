---
order: 214
priority: S1
title: [Qualify SNMM intervals near the information floor](scope.md)
status: S1 EFA-048 fix, plan rev 1 in review
owner: thread "Fix serious audit finding X231"
next: Remediate plan-review-1.md, then implement plan.md section 8.
---

## Log

- 2026-12-19: Added independently verified sparse SNMM evidence with correctly specified nuisance means to X231. No change in priority or row count.
- 2026-12-22: Claimed; planning at cleverly-tmle main 4940e26b.
- 2026-12-22: Finding reproduced on main. Cause: the variance ignores leverage, so it is low by about (K-1)/K with K rare rows. Plan rev 1 corrects the influence curve and names the thin cell.
