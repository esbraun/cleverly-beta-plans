# X369 progress

## Current state

- State: [plan](plan.md) rev 6 is built. The [independent review](independent-review.md) and the [second read](independent-review-2.md) are answered ([check](independent-review-check.md), [check 2](independent-review-2-check.md)). On hold until the last repair is checked.
- Branches: `claude/project-thread-bt78xb` in cleverly-tmle, head `8e80980f`, merge base with main `f692d5fe`.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Next step: the independent check of `git diff 9bc7add3 8e80980f`. A session that did not build the change lifts the hold. Then open the pull request (what it must say: [build report](build-report.md)), merge on green CI, close the row.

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
- 2026-12-30: read of rev 6 checked. Limits of the check stated in the plan, this page brought up to date. Hold lifted.
- 2026-12-30: build started from main `efd57bf0`.
- 2026-12-30: built, reviewed once, repaired, main merged in, pushed as `9f9899c2`. Hold set.
- 2026-12-30: independent review checked, all eight findings repaired, pushed as `b620886c`.
- 2026-12-31: second read checked, its one finding repaired, pushed as `8e80980f`.
