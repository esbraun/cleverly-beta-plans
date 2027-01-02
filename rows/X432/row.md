---
priority: S3
title: [Ignore rows of weight 0 in the classifier route's dose range](scope.md)
status: reviewed, one repair by the reviewer waits for its reading; statistical
owner: cloud thread "Review shared invariance tests plan [X415]"
next: read the repair `1d0e721d`, then open the pull request with X429
---

## Log

- 2027-01-01: X432 opened from the review of X421's build. Same on main `99dbbbdf`.
- 2027-01-02: [Built](build-report.md) from the scope, branch codex/x432 at 54e84aa8. Open: the quantile of the optional `ratio_trim` still counts rows of weight 0.
- 2027-01-02: [build review](independent-review.md) of `54e84aa8`, design included: 0 blockers, 1 major, 1 minor. The `ratio_trim` quantile and shares belong to this row and now leave out rows of weight 0 too (`1d0e721d`).
