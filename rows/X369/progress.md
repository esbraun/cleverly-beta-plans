# X369 progress

## Current state

- State: [plan](plan.md) rev 2 waits for the second and last round of the independent challenge, which reads the amendments only. Round one and its check: [review](independent-plan-review.md), [check](independent-plan-review-check.md).
- Branches: none in cleverly-tmle. The trial of the rule is [held.patch](probes/held.patch), against `3e2fe8ff`.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Next step: that round, then its check, then the final plan. The build starts from [held.patch](probes/held.patch) and [oracle.py](probes/oracle.py).

## Log

One dated entry per step, newest last.

- 2026-12-28: row opened.
- 2026-12-30: claimed for the plan. Finding repeated on main `3e2fe8ff`: .5177 against .0557.
- 2026-12-30: plan rev 1. Each refit keeps the full fit's policies. Tried on a copy: .0664 in the example, 1.07 to 1.10 times the true SD at 30 clusters where the target settles.
- 2026-12-30: all review scripts run again, all six findings confirmed. New probes: [ties.py](probes/ties.py) (coverage near a tie) and [oracle.py](probes/oracle.py) (T1 as a script). Plan rev 2. X393 opened.
