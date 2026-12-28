---
priority: S2
title: [A fitted policy at a categorical visit, or a randomized one at a dose visit, gives every unit the policy of fold 1](scope.md)
status: built, waits for its implementation review
owner: coordinator
next: review `codex/x362` with [the build notes](build-notes.md), then open its pull request with [this text](pr-body.md)
---

## Log

- 2026-12-28: X362 opened from X355's tests and ranked S2. `LTMLE` with a `FittedPolicy` at a categorical visit returns the mean under fold 1's policy (1.0122) in place of the fold average (about .5), with an interval and no warning. `SDR` gives .51. The fix is to stitch the policy and its level maps by fold.
- 2026-12-28: built on `codex/x362`. The build found the same bug at dose visits, when a randomized fitted policy has other probabilities or branches in other folds (.90 or .10 for a right answer of .50), and repaired it too. No registered study fit changes.
