# X140 progress

## Current state

- State: parts A and B are written and tested at cleverly-tmle `952b54d5`; the first implementation review is remediated (`implementation-review.md`, code at `a36ce9bc`) and its repeat is next. Plan rev 7. Baseline: cleverly-tmle `eccc61e2`.
- Branches: cleverly-tmle `claude/project-thread-96g4e3`. It holds a merge of X137's branch at 394c8a57 (hazard walk), so X140 merges after X137.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Pins: `python -m tests.unit._ctmle_search_pins --exact` compares 27 point searches with the numbers recorded at the baseline. All are equal. Do not record the file again.
- Next: implementation review and fixes; then the run-only brief for the acceptance runs of section 5 (at most about 30 core-hours); then the price calibration and the memory guard check, docs and the PR. Rerun `--exact` and `tests/unit/test_survival_ctmle_search_speed.py` after main is merged in.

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
- 2026-12-25: part A: 27 pinned fits equal bit for bit; the traced peak of a discrete search is the same for 14 and 28 positions.
- 2026-12-25: part B: every trial compared with its whole position is equal (14 test designs, and 3,569 more trials with n 200 to 4,000 and T 10 to 20, 481 of them at 4 BLAS threads). Rev 6 drops the node padding.
- 2026-12-25: implementation review 1: two blockers (a lost refusal, a new warning) and three majors, no estimate differs. Fixed at `a36ce9bc`; plan rev 7.
