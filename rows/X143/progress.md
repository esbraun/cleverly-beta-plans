# X143 progress

## Current state

- Part 1 (X175-F2 blocker, X176-F2 major): done on cleverly-tmle `claude/project-thread-1qxgmk`
  @ 50e0494d, PR #1048, all reviews clean; waits on green CI (Actions queued), then merge.
  Evidence `evidence/part1/acceptance/README.md`. Plans PR #1442 (this branch) merges with it.
- Part 2 (X181-F4 major, balance over time at 100k): code on cleverly-tmle `claude/x143-part2`
  @ 590cdf76, built on X177's #1046 (`c2677cb7`). Every table value bitwise (frozen oracle,
  `tests/unit/test_balance_time_scale.py`). Plan rev 7 (`plan-part2.md`), reviews 1-6 answered;
  implementation reviews 1 and 2 answered. Gate 3 at 958323b8 missed by 0.23 s on the plot cell
  (memory 0.68 GB, passes); rerun under the X181 owner's median-of-five rule (plan section 4,
  `evidence/part2/gate5.sh`).
- Running jobs: the part 2 five-repeat gate in the cloud session (about 40 min).
- Open decisions: none. If the plot median misses, the drawing time goes to the X181 row.
- Next step: read the gate, plan review 7; open the part 2 PR after #1046 merges.
- For X132: keyless layer rows (a pair with no finite row on one side, or a dropped stratum)
  still count toward the candidates, `e_min` and the family, as before (9 and 17 of 97
  candidates on the part 2 witnesses). Whether they belong in the family is a band-design
  question for X132; part 2 keeps every value.

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-07: claimed; part 1 prototypes (separation row generation, dual quantile LP).
- 2026-12-07: implementation pushed; plan review 1 REVISE; rev 2 written; X181-F4 handed over.
- 2026-12-07: part 2 gate 3 missed by 0.23 s on the plot; X181 owner set the median-of-five rule; plan rev 7, implementation review 2 remediated (590cdf76).
