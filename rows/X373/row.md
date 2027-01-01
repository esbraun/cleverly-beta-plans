---
priority: S3
title: [Apply `threads_per_fit` to native libraries that load after the thread controller](scope.md)
status: reviewed and repaired (9d28c4b1), pull request open, waiting for CI and the reading of that commit; statistical
owner: local builds (build)
next: merge the pull request of branch claude/project-thread-4wigqw, then close the row
---

## Log

- 2026-12-28: X373 opened.
- 2026-12-28: Ranked S3, from S4, and taken out of batch M. The plan of that batch confirmed the gap for a user's own learner ([plan](https://github.com/esbraun/cleverly-beta-plans/blob/d7fd4a33/rows/X358/batch-m-plan.md), [review](https://github.com/esbraun/cleverly-beta-plans/blob/018efe16/rows/X358/batch-m-plan-review.md)). The fix changes the thread count such a learner sees, so its results can move, and the other rows of the batch change no result.
- 2026-12-29: claimed in batch N.
- 2026-12-29: taken out of batch N, because the repair moves the estimate of a learner that depends on the thread count, .3897 to .4369 in the [probe](probes/n373b.py). The plan of the batch names two further faults ([section X373](https://github.com/esbraun/cleverly-beta-plans/blob/63bd14e092a4d46af44beb8e0366fd2ab3738ef6/rows/X363/batch-n-plan.md)).
- 2026-12-31: claimed for the plan.
- 2026-12-30: Rev 1 ready for independent challenge. Real torch check pending.
- 2026-12-31: [plan](plan.md) ready. Reproduced: with a learner sensitive to threads the estimate moves from .4083 to .4226 after a late import of torch. The controller is rebuilt when torch appears and no limited block is active. Not tried with the real torch.
- 2026-12-31: [independent review](independent-plan-review.md) of rev 1, with the real torch: amend. The challenge found that the built-in torch learner loses its limit, that a new thread's first torch call removes the limit, and that overlapping fits leave torch's default wrong. A tried rule closes all three.
- 2027-01-01: [plan rev 2](plan.md) answers the review ([report](amendment-report.md)).
- 2027-01-01: [second reading](independent-plan-review-2.md): rev 2 closes every finding on the real torch and MKL. One new major, a limit lost after a learner sets its own count, is repaired in rule 6. Cleared for the build.
- 2027-01-01: [Built](build-report.md), branch codex/x373 at 18d0c8cb. One gate is open: the slowdown without torch must stay within 2%, and two runs on a shared machine gave lower ends of -11.8% and +39.3%. Three later runs on another machine gave -3.0% to -3.6%. A quiet machine decides, also with torch, which nobody has timed.
- 2027-01-01: [independent review](independent-review.md) of the build: 0 blockers, 1 major, 2 minors. The review of the finished change found that a fit on a thread that outlives the main thread failed with torch loaded. Repaired in 300ffd98.
- 2027-01-01: the [Google checks](evidence/google-checks.md) pass: timing under the 2% gate in every run, 41 memory tests. The cost with torch loaded is accepted ([review](independent-review.md)).
- 2027-01-01: the reading of 300ffd98 found 1 major, in a guard test, and 1 minor. Both repaired in 9d28c4b1. The review's statement on the cost with torch loaded is [corrected](independent-review.md#timing).
