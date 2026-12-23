# X286 progress

## Current state

- State: implemented on cleverly-tmle `claude/project-thread-mfhln5`, reviewed with no blocker or
  major ([impl-review.md](impl-review.md)), all three findings fixed. It needs no study.
- Open PRs: cleverly-tmle 1282, body in [pr-body.md](pr-body.md).
- Running jobs: none.
- Open decisions: none.
- Next step: PR 1282 merges inside one batch PR with 1273, 1277, 1279, 1280 and 1281, built by the
  thread "Merge six waiting audit fixes together" from head `5b6ad231`. Its own CI was cancelled with no
  failure. Do not push to 1282.
  The fix below is on branch `claude/x286-wide-tilt`, commit `bcfd4141`, for the same batch. Close the row once the batch has merged. X321 waits for it.

Read plan.md alone. The reviews explain why a rule is as it is; their remediation tables point to it.
`probes/repro.py` shows the fault on main and should show it gone afterwards.

## Log

- 2026-12-23: finding confirmed on main `8777b6397e22`; plan written, reviewed three times, rev 4.
- 2026-12-23: implemented, reviewed, PR 1282 opened. The changed test modules also pass with PR 1273 merged in.
- 2026-12-23: handed to the batch merge. The changed test modules pass with main and the other five PRs merged in.
- 2026-12-23: the batch review found that a fit past X237's outcome-model width limit kept its tilt
  licences at gamma -1, 1 and 2 (400 draws, n=1,200, 200 covariates: coverage .900 to .9075, SE/SD .84
  to .86). Fixed in `bcfd4141`: a wide or unread width in the estimate's support reason withdraws
  every nonzero gamma. The batch thread reviews it.
