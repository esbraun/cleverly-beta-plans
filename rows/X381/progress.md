# X381 progress

## Current state

- State: built, reviewed and repaired. [Review](independent-review.md).
- Branches, PRs and running jobs: cleverly-tmle PR 1382 (branch `claude/project-thread-sm9yay`, head 61dc5f82), which replaces PR 1380.
- Open decisions: none.
- Next step: green CI, merge, close the row.

## Log

- 2026-12-29: row opened.
- 2026-12-30: reproduced S1 at 3447345d and isolated the rank loss.
- 2026-12-30: exact-law comparison passed for ordinary difference scores. The joint log interval moved even with true nuisances.
- 2026-12-30: separate log calibration lost an ordinary supported fit. Stopped and recorded the [witness](probes/loss.py), neighbouring routes and study footprint.
- 2026-12-30: decision on what the repair must deliver.
- 2026-12-30: Second attempt reproduced S1 and passed the exact point check. The [paired rate probe](probes/log_rate.py) disproved the requested rate for fixed wrong regressions.
- 2026-12-30: decision corrected; the row is free for its third plan attempt.
- 2026-12-30: third attempt: requirement corrected, [probes](probes/third/README.md) run, plan rev 1 written.
- 2026-12-30: independent review: stop. All nine findings confirmed. Second trial and [probes](probes/fourth/README.md), plan rev 2 on the merge of X345.
- 2026-12-30: second review: amend. All six findings confirmed. The refusal of a lost difference, its sweep and coverage, the strict replay comparison, plan rev 3.
- 2026-12-30: closing read of rev 3: one blocker, confirmed. The lost part is read in standard errors, [attacked](probes/fifth/laws.md) in 19 laws, plan rev 4.
- 2026-12-30: read of rev 4: closed. Three minors of wording written in, hold lifted.
- 2026-12-31: final reading of the repairs: one blocker, confirmed. Back to the rule of 0d8a2302 with a refusal where no standard error exists, cf59a67b.
- 2026-12-31: short reading clear; the minor is a test, added in 61dc5f82. Hold lifted.
