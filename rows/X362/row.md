---
priority: S2
title: [A fitted policy at a categorical visit, or a randomized one at a dose visit, gives every unit the policy of fold 1](scope.md)
status: independent review and its repeat are clean at `55282317`; cleverly-tmle PR 1354 is open
owner: local builds
next: merge PR 1354 once CI is green on its head, then close the row
---

## Log

- 2026-12-28: X362 opened from X355's tests and ranked S2. `LTMLE` with a `FittedPolicy` at a categorical visit returns the mean under fold 1's policy (1.0122) in place of the fold average (about .5), with an interval and no warning. `SDR` gives .51. The fix is to stitch the policy and its level maps by fold.
- 2026-12-28: built on `codex/x362`. The build found the same bug at dose visits, when a randomized fitted policy has other probabilities or branches in other folds (.90 or .10 for a right answer of .50), and repaired it too. No registered study fit changes.
- 2026-12-28: built. The same bug was found and repaired at dose visits with a randomized fitted policy: .90 or .10 where .50 is right. The balance table is its own row, [X367](../X367/scope.md).
- 2026-12-28: [independent review](independent-review.md) of `ab5b4c29`: the numbers are right on every route. One major: the check for unseen levels reads every fold's policy, with a tested patch. The hold stays until the finding is checked and the fix is reviewed.
- 2026-12-28: [check of the review](independent-review-check.md): 0 blockers, 1 major, 1 minor, both confirmed. The patch is taken unchanged. A short repeat reads the fix, because it changes a refusal.
- 2026-12-28: [repeat of the review](independent-review-repeat.md), on the fix `55282317` only: clean. Every refusal matches a rule written separately, on 350 random laws for each estimator. The hold is lifted.
