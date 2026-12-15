# X143 progress

## Current state

- Part 1 (X175-F2 blocker, X176-F2 major): MERGED, cleverly-tmle #1048 (c62e7d2d) and plans #1442. Evidence `evidence/part1/acceptance/README.md`.
- Part 2 (X181-F4 major, balance over time at 100k): MERGED as cleverly-tmle #1068 (85d4d087). Code was on cleverly-tmle `claude/x143-part2`
  @ 590cdf76, built on X177's #1046 (`c2677cb7`). Every table value bitwise (frozen oracle,
  `tests/unit/test_balance_time_scale.py`). Plan rev 7 (`plan-part2.md`), reviews 1-6 answered;
  implementation reviews 1 and 2 answered; plan review 7 APPROVE. Gate 3 at 958323b8 missed by
  0.23 s on the plot; gate 5 under the X181 owner's median-of-five rule passes (plot median
  22.32 s vs 24.35 s, 0.68 GB, 100k table digests equal), `evidence/part2/README.md`.
- Running jobs: none. Part 3 gate PASSED (`evidence/part3/README.md`).
- Open decisions: none.
- Part 3 (point `covariate_balance` at wide p): plan `plan-part3.md` rev 5 (reviews 1-4
  answered; implementation review 1 answered; plans branch `claude/x143-part3-plan`); code on cleverly-tmle `claude/x143-part3`
  (58d1416c; gated at d66d2c42), bitwise on 16 digest fits, review 3's 45 cells and the oracle module
  (`tests/unit/test_balance_point_scale.py`, 71 tests). Main at 100k x 300: 16-18 s, +2.6 GB (3.0
  table copies); one head reading 10.7 s, +0.91 GB (1.06 copies). Gate rule: section 5.
- Part 4 (next): C2 plug-in nu2 stack, 3.1 GB at 100k x 300 on main (`evidence/part3/plugin300.out`).
  Then the C11 and C12 cells (part 5), then close the row. C13 stays open under X179-F1.
- Open PRs: none. Next step: plan review 5 and implementation review 2, then the PR.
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
- 2026-12-07: part 2 merged (#1068); X181 thread told to close fix-table row 11b.
- 2026-12-15: resumed after the pause; part 3 planned (review 1 REVISE, rev 2); C2 measured at p = 300.
- 2026-12-15: resumed after the pause. Oracle tests written; plan review 3 (REVISE, 2 major in the plan's text) answered in rev 4 and code d66d2c42; gate started.
- 2026-12-15: gate passed (1.06/1.07 copies, faster, digests equal). Plan review 4 and implementation review 1 (REVISE, one major each) answered in rev 5 and 58d1416c.
