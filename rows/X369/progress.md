# X369 progress

## Current state

- State: parked for Eric's choice between three options ([check](independent-plan-read-rev3-check.md)). [Plan](plan.md) rev 4 is written for the recommended one.
- Branches: none in cleverly-tmle. The trial of the rule is [held.patch](probes/held.patch), against `3e2fe8ff`.
- Open PRs: none.
- Running jobs: none.
- Open decisions: hold the policies and warn, withhold the interval, or leave the jackknife as it is.
- Next step: the choice. Then, for rev 4, a check that condition (a) of 2.3 closes the blocker, and the build from [held.patch](probes/held.patch), [converge.patch](probes/converge.patch) and [oracle.py](probes/oracle.py).

## Log

One dated entry per step, newest last.

- 2026-12-28: row opened.
- 2026-12-30: claimed for the plan. Finding repeated on main `3e2fe8ff`: .5177 against .0557.
- 2026-12-30: plan rev 1. Each refit keeps the full fit's policies. Tried on a copy: .0664 in the example, 1.07 to 1.10 times the true SD at 30 clusters where the target settles.
- 2026-12-30: all review scripts run again, all six findings confirmed. New probes: [ties.py](probes/ties.py) (coverage near a tie) and [oracle.py](probes/oracle.py) (T1 as a script). Plan rev 2. X393 opened.
- 2026-12-30: second round checked, every Python script but `price.py` run again. New probe [own_choice.py](probes/own_choice.py). Hold set.
- 2026-12-30: plan rev 3. Library fits declared and pushed before the draws ([declaration](probes/library-ties-declared.md)): all limits pass. The convergence step tried on a copy.
- 2026-12-30: closing read of rev 3 checked, all findings stand. New probe [modifier.py](probes/modifier.py). Plan rev 4.
