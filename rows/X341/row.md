---
priority: S2
title: [Measure the plain omitted-variable limits with tree and boosting learners](scope.md)
status: waiting for independent review (cleverly-tmle 3669e165e6eb, merge base 45645f68)
hold: no launch and no merge until the independent review is checked, see [early challenge](../../guide/early-challenge.md)
owner: thread "Build omitted-variable label fix [X341]"
next: close the independent review, then merge the PR; hand-over in [progress.md](progress.md)
---

## Log

- 2026-12-25: X341 opened.
- 2026-12-25: claimed; plan phase started.
- 2026-12-25: plan rev 1. The report is confirmed (4,000 fits). A learner with no column count loses the license on every row that caps columns, X328's learned-rule and tilt rows included.
- 2026-12-25: plan rev 2 after the first plan review. The rule names the model that needs a count: the treatment model for a bound, the outcome model for a tilted interval.
- 2026-12-25: plan rev 3; the [last review](plan-review-rev3.md) found no blocker or major. Plan phase done.
- 2026-12-25: implemented on `claude/project-thread-97kvnt`; implementation review started.
- 2026-12-27: implementation review closed, findings fixed.
- 2026-12-27: hold set while the finished change waits for its independent review ([rule](../../guide/process.md#holds)). It names no defect. The session that checks the findings clears it.
