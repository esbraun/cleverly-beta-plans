---
priority: S2
title: [Withhold working-model and blip coefficients whose cumulative bound clips](scope.md)
status: plan rev 3 in review, no library code
owner: thread "Fix unreliable working-model intervals [X338]"
next: the repeat review of [plan.md](plan.md) rev 3
---

## Log

- 2026-12-25: X338 opened, found by the review of X54's S-l3 record.
- 2026-12-25: triage: real, S2 ([scope](scope.md)). Not in the early challenge trial, whose fifth row is X337.
- 2026-12-25: [plan](plan.md) rev 1: each coefficient reads the plan means' truncation rule over the plans that it uses. Weighing plans by use was tried and rejected, because it kept intervals that cover .88.
- 2026-12-25: [plan review](plan-review.md): amend, 2 blockers. Rev 2 counts only the rows that a coefficient reads, reads the retention before a blip's visit, and gates on a law with correct nuisances. X340 opened for plan means that miss under the 5% line.
- 2026-12-25: [repeat review](plan-review-2.md): the rule and the code path hold, the study does not. Rev 3 gives every control an unclipped reference on the same draws, adds a discrete law for the blip, and no longer gates on the 5% line.
