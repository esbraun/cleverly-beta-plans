# X140 progress

## Current state

- State: plan rev 4 in `plan.md`; it answers `plan-review-3.md` (1 blocker) and is in repeat review. Part A is cleared to start. Every scope chokepoint was checked at cleverly-tmle `eccc61e2`.
- Branches: none in cleverly-tmle.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Next step: remediate the plan review, then hand off to the implementation phase.

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-24: chokepoints checked, pilots run (`probes/`), plan rev 1 written.
- 2026-12-24: plan review 1: amend then implement. Rev 2 decides every pass on shipped scores; `probes/rule_decide.py` finds no difference.
- 2026-12-24: plan review 2: amend then implement; Part A may start. Rev 3 drops warm starts, uses the shipped mechanism fits, an absolute contender band and a one-sweep Newton iteration.
- 2026-12-24: plan review 3: amend then implement; Part A and B3 may start. Rev 4 replaces the approximate trial score by one with today's bits (`probes/exact_common.py`).
