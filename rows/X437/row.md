---
priority: S2
title: [Refuse a treatment arm that only rows of weight 0 hold](scope.md)
status: reviewed, clear; in cleverly-tmle PR 1413, waits for CI; statistical
owner: cloud thread "Review shared invariance tests plan [X415]"
next: merge PR 1413 when every job is green, then close
---

## Log

- 2027-01-02: X437 opened from the review of X436's plan.
- 2027-01-02: [Planned](plan.md) and [built](build-report.md) on PR 1413. To judge: a learned policy counts as needing every arm, and the subset refuter drops a failed draw.
- 2027-01-02: [independent review](independent-review.md) of both: clear, 0 blockers, 0 majors, 1 minor. Goes out in PR 1413.
