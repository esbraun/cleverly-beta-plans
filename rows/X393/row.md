---
priority: S3
title: [A jackknife or replicate refit whose targeting did not converge counts without a warning](scope.md)
status: plan rev 2 ready, waiting for independent review; statistical
owner: plan thread (claude/project-thread-pwast5)
next: the independent challenge of [plan](plan.md) rev 2, then the build on cleverly-tmle PR 1375 (draft)
---

## Log

- 2026-12-30: X393 opened from the challenge of X369's plan and ranked S3: a silent wrong share of a standard error, so far seen only with a small step bound and few iterations.
- 2026-12-30: claimed for the plan.
- 2026-12-30: stopped before plan. A whole-refit failure removes five other-arm intervals in 30 default rare-event fits. See [evidence](evidence.md).
- 2026-12-30: the rule "a refit whose score is within its own tolerance counts" failed: with `sample_size` and one short step all 16 refits pass and the standard error is 4.34% too small. A third rule is written down and not tested.
- 2026-12-30: claimed again for the plan, by a fresh planner.
- 2026-12-30: [plan](plan-rev1.md) rev 1, on a fourth rule: every refit solves its targeting with the default controls, and a replicate design centres at one more such refit. Limits declared first and all met: 648 default fits equal in every bit, limited fits get the standard error of the default fit (main −25% to +130%). A refit that stays open fails. It replaces item 3.5 of X369, whose 61 fixed-arm intervals all stay.
- 2026-12-30: the independent review of rev 1 says stop, 2 blockers, both [confirmed](independent-plan-review-check.md). The rule is dropped: the standard error must describe the reported estimate. A smaller rule, withhold on an open refit, takes mostly sound intervals (2,802 of 3,334), and the unsound ones all come from full fits that already warn. The row closes with a documented limit, cleverly-tmle PR #1375.
- 2026-12-30: the line above is wrong. The review of PR 1375 found a silent case that fails: a declared node bound that excludes the data of some refits. The standard error is a third too short, and coverage falls to .733, .613 and .424 in three cells with a converged full fit. The refits cause it, as the same bound does no harm where all refits converge. [Plan](plan.md) rev 2 counts such a refit as failed. It changes only fits with `node_bounds=` and a refit variance.
- 2026-12-30: X369's check adds two facts to rev 2, before its challenge: the joined fold solve hides an exclusion in a later fold (now item 0 of the build), and with fitted policies the rule takes 437 intervals that were sound as groups (stated in section 2).
