---
priority: S2
title: [Measure the plain omitted-variable limits with tree and boosting learners](scope.md)
status: merged
owner: thread "Build omitted-variable label fix [X341]"
next: none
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
- 2026-12-27: [independent review](independent-review.md) and its [check](independent-review-check.md): 0 blockers, 2 majors, 5 minors, 1 not a defect. Both majors were found by the review of the finished change: an isotonic-calibrated treatment model passes the count rule (older than this row), and the published shifts of the learned-rule rows read the wrong scale. The withdrawal of the label stands. The hold stays for one narrow repeat.
- 2026-12-27: the independent review of the finished change found 2 majors that its check confirmed: isotonic calibration passed the column-count gate, and the published shifts of the learned-rule rows read the wrong norm. Both fixed.
- 2026-12-27: [repeat](independent-review-repeat.md) at c176e42c: no blocker or major, 2 minors on the wording of a cause. No isotonic fit keeps the label. Hold cleared.
- 2026-12-28: merged as cleverly-tmle PR 1332 (`d613cd90`). The two minors of the repeat are left: a search over isotonic calibration prints the general cause, and the note names isotonic calibration for every such model.
