---
priority: S2
title: [A fitted policy at a categorical visit, or a randomized one at a dose visit, gives every unit the policy of fold 1](scope.md)
status: built, branch `codex/x362`; the review's finding is confirmed, its patch is being applied
hold: no merge until the repeat review of the support-check fix is clean
owner: local builds
next: apply the [review's patch](evidence/independent-review/level-support.patch), repeat review of the fix only, then the pull request ([text](pr-body.md))
---

## Log

- 2026-12-28: X362 opened from X355's tests and ranked S2. `LTMLE` with a `FittedPolicy` at a categorical visit returns the mean under fold 1's policy (1.0122) in place of the fold average (about .5), with an interval and no warning. `SDR` gives .51. The fix is to stitch the policy and its level maps by fold.
- 2026-12-28: built on `codex/x362`. The build found the same bug at dose visits, when a randomized fitted policy has other probabilities or branches in other folds (.90 or .10 for a right answer of .50), and repaired it too. No registered study fit changes.
- 2026-12-28: built. The same bug was found and repaired at dose visits with a randomized fitted policy: .90 or .10 where .50 is right. The balance table is its own row, [X367](../X367/scope.md).
- 2026-12-28: [independent review](independent-review.md) of `ab5b4c29`: the numbers are right on every route. One major: the check for unseen levels reads every fold's policy, with a tested patch. The hold stays until the finding is checked and the fix is reviewed.
- 2026-12-28: [check of the review](independent-review-check.md): 0 blockers, 1 major, 1 minor, both confirmed. The patch is taken unchanged. A short repeat reads the fix, because it changes a refusal.
