---
priority: S3
title: [Apply `threads_per_fit` to native libraries that load after the thread controller](scope.md)
status: claimed in [batch N](../../handoffs/batches/N.md)
owner: local builds
next: confirm the finding on main, then the batch's short plan
---

## Log

- 2026-12-28: X373 opened.
- 2026-12-28: Ranked S3, from S4, and taken out of batch M. The plan of that batch confirmed the gap for a user's own learner ([plan](https://github.com/esbraun/cleverly-beta-plans/blob/d7fd4a33/rows/X358/batch-m-plan.md), [review](https://github.com/esbraun/cleverly-beta-plans/blob/018efe16/rows/X358/batch-m-plan-review.md)). The fix changes the thread count such a learner sees, so its results can move, and the other rows of the batch change no result.
- 2026-12-29: claimed in batch N.
