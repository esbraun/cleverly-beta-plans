---
priority: S3
title: [A jackknife or replicate refit whose targeting did not converge counts without a warning](scope.md)
status: docs, closes with a documented limit; waiting for PR #1375
owner: plan thread (claude/project-thread-pwast5)
next: merge cleverly-tmle PR #1375, then close the row
---

## Log

- 2026-12-30: X393 opened from the challenge of X369's plan and ranked S3: a silent wrong share of a standard error, so far seen only with a small step bound and few iterations.
- 2026-12-30: claimed for the plan.
- 2026-12-30: stopped before plan. A whole-refit failure removes five other-arm intervals in 30 default rare-event fits. See [evidence](evidence.md).
- 2026-12-30: the rule "a refit whose score is within its own tolerance counts" failed: with `sample_size` and one short step all 16 refits pass and the standard error is 4.34% too small. A third rule is written down and not tested.
- 2026-12-30: claimed again for the plan, by a fresh planner.
- 2026-12-30: [plan](plan.md) rev 1, on a fourth rule: every refit solves its targeting with the default controls, and a replicate design centres at one more such refit. Limits declared first and all met: 648 default fits equal in every bit, limited fits get the standard error of the default fit (main −25% to +130%). A refit that stays open fails. It replaces item 3.5 of X369, whose 61 fixed-arm intervals all stay.
- 2026-12-30: the independent review of rev 1 says stop, 2 blockers, both [confirmed](independent-plan-review-check.md). The rule is dropped: the standard error must describe the reported estimate. A smaller rule, withhold on an open refit, takes mostly sound intervals (2,802 of 3,334), and the unsound ones all come from full fits that already warn. The row closes with a documented limit, cleverly-tmle PR #1375.
