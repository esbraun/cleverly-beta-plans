# X381 progress

## Current state

- State: [plan rev 4](plan.md) answers the [closing read of rev 3](independent-plan-read-rev3.md) ([check](independent-plan-read-rev3-check.md)). An independent review of one rule is left, the refusal of a lost difference.
- Branches, PRs and running jobs: none. The trial is [prototype.patch](probes/fourth/prototype.patch), against cleverly-tmle `fcae02df`.
- Open decisions: none. The fallback, if that review finds the rule wrong, is in the last line of the log in [row.md](row.md).
- Next step: check that review by running its scripts. With the rule accepted and the hold cleared, the build can start.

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
