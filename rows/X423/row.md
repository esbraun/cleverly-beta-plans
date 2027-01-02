---
priority: S3
title: [Ignore rows of weight 0 in DR-TMLE's stop and the Riesz dictionary](scope.md)
status: reviewed, clear; waits for its pull request; statistical
owner: cloud thread "Review shared invariance tests plan [X415]"
next: open the pull request with X429 and X432 once cleverly-tmle PR 1413 has merged
---

## Log

- 2027-01-01: X423 opened from the amendment of X415's plan.
- 2027-01-01: [Plan rev 1](plan.md): one mask for the stop of DR-TMLE, the ranks of DirectRiesz and the penalty. 60 added rows of weight 0 then move nothing.
- 2027-01-01: [independent review](independent-plan-review.md): 0 blockers, 1 major, 2 minors. The rule stands. Ordinary TMLE under a declared stopping rule has the same fault, up to .017 SE, so the mask goes into the shared stopping context.
- 2027-01-02: [Built](build-report.md), branch codex/x423 at 4776791c on X421. Fits with positive weights only are equal in 37 digests.
- 2027-01-02: [build review](independent-review.md) at `8df65f38`: 0 blockers, 1 major, 0 minors. Inside folds with unequal shares of rows of weight 0, a declared stopping rule still moved estimates by up to .10 SE. The reviewer repaired it.
- 2027-01-02: [review of the second repair](independent-review.md) at `ef9b5955`: clear, 0 blockers, 0 majors, 0 minors.
