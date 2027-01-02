---
priority: S3
title: [Show a restricted mean difference where its mirror image is shown](scope.md)
status: in review, cleverly-tmle PR 1419; statistical
owner: local builds (build)
next: merge PR 1419 when its CI is green, then close
---

## Log

- 2027-01-02: X438 opened.
- 2027-01-02: four more points from the last reading of PR 1392 are in the [scope](scope.md).
- 2027-01-02: claimed for plan and build.
- 2027-01-02: [Planned](plan.md) and [built](build-report.md). A fixed scale cannot change the method, so both calls give the skewed interval.
- 2027-01-02: the independent [build review](build-review.md) is clear, 0/0/1. Both limits in the report are accepted. The branch is joined with main after PR 1392.
- 2027-01-02: two cases found after the merge of PR 1392 are repaired and read: a reversed contrast, and a contrast with its own transform. A third repair covers unused inputs, slopes opposite only by rounding, and declared slopes off by about 1e-9. Rarer cases are X443.
- 2027-01-02: merged as cleverly-tmle PR 1419 (b325bfca) with every CI job green. No study needed a rerun.
