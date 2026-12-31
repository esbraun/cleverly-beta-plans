---
priority: S3
title: [Apply `threads_per_fit` to native libraries that load after the thread controller](scope.md)
status: waiting for independent review
owner: local builds (plan)
next: independent challenge of [Rev 1](plan.md) against 810f4aebbc2b856677c9b838e4770b27380f66d1
---

## Log

- 2026-12-28: X373 opened.
- 2026-12-28: Ranked S3, from S4, and taken out of batch M. The plan of that batch confirmed the gap for a user's own learner ([plan](https://github.com/esbraun/cleverly-beta-plans/blob/d7fd4a33/rows/X358/batch-m-plan.md), [review](https://github.com/esbraun/cleverly-beta-plans/blob/018efe16/rows/X358/batch-m-plan-review.md)). The fix changes the thread count such a learner sees, so its results can move, and the other rows of the batch change no result.
- 2026-12-29: claimed in batch N.
- 2026-12-29: taken out of batch N, because the repair moves the estimate of a learner that depends on the thread count, .3897 to .4369 in the [probe](probes/n373b.py). The plan of the batch names two further faults ([section X373](https://github.com/esbraun/cleverly-beta-plans/blob/63bd14e092a4d46af44beb8e0366fd2ab3738ef6/rows/X363/batch-n-plan.md)).
- 2026-12-31: claimed for the plan.
- 2026-12-30: Rev 1 ready for independent challenge. Real torch check pending.
