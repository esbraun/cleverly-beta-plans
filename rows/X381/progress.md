# X381 progress

## Current state

- State: [plan rev 2](plan.md) answers the [independent review](independent-plan-review.md) ([check](independent-plan-review-check.md)) and waits for the second and last round, which reads the amendments only.
- Branches, PRs and running jobs: none. The trial is [prototype.patch](probes/fourth/prototype.patch), against cleverly-tmle `fcae02df`.
- Open decisions: none.
- Next step: check the second round by running its scripts. With no blocker left, the build can start.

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
