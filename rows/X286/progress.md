# X286 progress

## Current state

- State: implemented on cleverly-tmle `claude/project-thread-mfhln5`, reviewed with no blocker or
  major ([impl-review.md](impl-review.md)), all three findings fixed. It needs no study.
- Open PRs: cleverly-tmle 1282, body in [pr-body.md](pr-body.md).
- Running jobs: CI on that PR.
- Open decisions: none.
- Next step: hold the merge until cleverly-tmle 1281 has merged (merge queue: 1273, 1269, 1277, 1279,
  1280, 1281, then this PR). Then merge main in, push once if that is needed, merge when every job is
  green, and close the row. Do not push only to catch up with main before that. X321 waits for the merge.

Read plan.md alone. The reviews explain why a rule is as it is; their remediation tables point to it.
`probes/repro.py` shows the fault on main and should show it gone afterwards.

## Log

- 2026-12-23: finding confirmed on main `8777b6397e22`; plan written, reviewed three times, rev 4.
- 2026-12-23: implemented, reviewed, PR 1282 opened. The changed test modules also pass with PR 1273 merged in.
