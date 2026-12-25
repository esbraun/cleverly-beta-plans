# X140 progress

## Current state

- State: parts A and B are written, reviewed twice and fixed at cleverly-tmle `6ec8c3c8` (`implementation-review.md`, `implementation-review-2.md`). The acceptance runs are next: `acceptance/brief.md`. Plan rev 7.
- Branches: cleverly-tmle `claude/project-thread-96g4e3`. It holds a merge of X137's branch at 394c8a57 (hazard walk), so X140 merges after X137.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Pins: `python -m tests.unit._ctmle_search_pins --exact` compares 27 point searches with the numbers recorded at the baseline. All are equal. Do not record the file again.
- Next: the run-only thread for `acceptance/brief.md` (at most about 30 core-hours); then the price calibration and the memory guard check, docs and the PR. Rerun `--exact` and `tests/unit/test_survival_ctmle_search_speed.py` after main is merged in.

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
- 2026-12-25: repeat review: merge after fixes, one minor and one nit, fixed at `6ec8c3c8`. Acceptance scripts tried at a twentieth of n: every result equal, survival searches at 0.46 to 0.49 of the baseline time.
- 2026-12-25: price recalibrated (`price/`): terms for a trial and for its censoring predictions, and one Newton law each for treatment and stacked censoring fits (review 3), held-out cell 0.80 to 1.16 of its price, check at n 100,000, w 100 0.86 to 1.31. The example of 20 horizons there falls from about 12,000 to about 2,000 core-hours. Docs pages of plan section 7 edited, except the roadmap text, which waits for the acceptance numbers.
- 2026-12-25: memory guard repeated on its 25 cells (`guard/README.md`): all covered, constants kept, stated factor 1.9 to 2.1. The survival guide's four measured rows were run again with `price/guide_table.py`; at horizons 10 and (5, 10), where three rows make the old table's solve counts exactly; the 20-column row makes 10,765 against 10,763 printed, and so does the baseline code, path by path (`price/guide_table.out`).
- 2026-12-25: implementation review 3 (price, guard, docs) had two majors, both fixed (`implementation-review-3.md`).
- 2026-12-25: acceptance read (`acceptance/reading.md`): results equal, every primary limit met; one secondary limit (A-greedy wall time) missed by timing noise. Next: merge main once X137 (cleverly-tmle #1319) is on it, repeat the pinned checks, open the PR.
