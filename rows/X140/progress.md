# X140 progress

## Current state

- State: implementation in progress (part A first). The plan phase is done. `plan.md` rev 5 passed `plan-review-5.md` (no blocker, major or minor). Baseline: cleverly-tmle `eccc61e2`.
- Branches: cleverly-tmle `claude/project-thread-96g4e3`.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Next step: the implementation phase, in the order of plan section 8. Pinned baseline tests first, then part A (A4, A1, A2, A3), then B3, then B1 and B2.
- For part B: read X137's state first (both edit `hazard.py`), start from `probes/exact_common.py`, and rerun `probes/exact_check.py` on the merged code.
- After the implementation review: a run-only brief for the acceptance runs of section 5 (at most about 30 core-hours), then the price calibration and the memory guard check, then docs and the PR.

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-24: chokepoints checked, pilots run (`probes/`), plan rev 1 written.
- 2026-12-24: plan review 1: amend then implement. Rev 2 decides every pass on shipped scores; `probes/rule_decide.py` finds no difference.
- 2026-12-24: plan review 2: amend then implement; Part A may start. Rev 3 drops warm starts, uses the shipped mechanism fits, an absolute contender band and a one-sweep Newton iteration.
- 2026-12-24: plan review 3: amend then implement; Part A and B3 may start. Rev 4 replaces the approximate trial score by one with today's bits (`probes/exact_common.py`).
- 2026-12-24: plan review 4: the exact trial score holds in 15,653 more trials; one major on the B-wide limit. Rev 5 defines it.
- 2026-12-25: plan review 5: implement; three nits fixed. Plan phase done.
- 2026-12-25: implementation claimed; part B goes on top of X137's part E, which merges first.
