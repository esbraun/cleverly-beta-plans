# X369 progress

## Current state

- State: [plan](plan.md) rev 5, on hold for item 3.5 and T7. The rest of the plan is final.
- Branches: none in cleverly-tmle. The trial of the rule is [held.patch](probes/held.patch), against `3e2fe8ff`.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Next step: when X393's larger measurement is in, run [open_refits.py](probes/open_refits.py) as [declared](probes/open-refits-declared.md), then rev 6 and a short read of it. Start from [held.patch](probes/held.patch), [converge.patch](probes/converge.patch) and [note.patch](probes/note.patch), which apply in this order to `3e2fe8ff`, and from [oracle.py](probes/oracle.py), [note_scope.py](probes/note_scope.py) and [draws.py](probes/draws.py) for T1, T8 and T9.

## Log

One dated entry per step, newest last.

- 2026-12-28: row opened.
- 2026-12-30: claimed for the plan. Finding repeated on main `3e2fe8ff`: .5177 against .0557.
- 2026-12-30: plan rev 1. Each refit keeps the full fit's policies. Tried on a copy: .0664 in the example, 1.07 to 1.10 times the true SD at 30 clusters where the target settles.
- 2026-12-30: all review scripts run again, all six findings confirmed. New probes: [ties.py](probes/ties.py) (coverage near a tie) and [oracle.py](probes/oracle.py) (T1 as a script). Plan rev 2. X393 opened.
- 2026-12-30: second round checked, every Python script but `price.py` run again. New probe [own_choice.py](probes/own_choice.py). Hold set.
- 2026-12-30: plan rev 3. Library fits declared and pushed before the draws ([declaration](probes/library-ties-declared.md)): all limits pass. The convergence step tried on a copy.
- 2026-12-30: closing read of rev 3 checked, all findings stand. New probe [modifier.py](probes/modifier.py). Plan rev 4.
- 2026-12-30: Eric chose hold and warn.
- 2026-12-30: read of rev 4 checked on the library, all findings stand. Plan rev 5, final. Hold lifted.
- 2026-12-30: hold set for item 3.5 and T7. Check for fitted policies declared, not run.
- 2026-12-30: the declared check ran: no unsound group, so item 3.5 and T7 go. Plan rev 6. New probes: `open_refits.py`, `read_open_refits.py`, `open_refits_bound.py`. The joined fold solve hides the failure of a later fold, passed on to X393.
