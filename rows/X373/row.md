---
priority: S3
title: [Apply `threads_per_fit` to native libraries that load after the thread controller](scope.md)
status: plan rev 1 waits for its independent review; statistical
owner: local builds (plan)
next: independent review of [the plan](plan.md), with a run of its section 4 on the real torch
---

## Log

- 2026-12-28: X373 opened.
- 2026-12-28: Ranked S3, from S4, and taken out of batch M. The plan of that batch confirmed the gap for a user's own learner ([plan](https://github.com/esbraun/cleverly-beta-plans/blob/d7fd4a33/rows/X358/batch-m-plan.md), [review](https://github.com/esbraun/cleverly-beta-plans/blob/018efe16/rows/X358/batch-m-plan-review.md)). The fix changes the thread count such a learner sees, so its results can move, and the other rows of the batch change no result.
- 2026-12-29: claimed in batch N.
- 2026-12-29: taken out of batch N, because the repair moves the estimate of a learner that depends on the thread count, .3897 to .4369 in the [probe](probes/n373b.py). The plan of the batch names two further faults ([section X373](https://github.com/esbraun/cleverly-beta-plans/blob/63bd14e092a4d46af44beb8e0366fd2ab3738ef6/rows/X363/batch-n-plan.md)).
- 2026-12-31: claimed for the plan.
- 2026-12-30: Rev 1 ready for independent challenge. Real torch check pending.
- 2026-12-31: [plan](plan.md) ready. Reproduced: with a learner sensitive to threads the estimate moves from .4083 to .4226 after a late import of torch. The controller is rebuilt when torch appears and no limited block is active. Not tried with the real torch.
