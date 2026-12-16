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
- Part 3 (point `covariate_balance` at wide p): MERGED as cleverly-tmle #1159 (284e64dd). One
  table copy (gate: 1.06 / 1.07 copies against main's 3.04, 30-35% faster, digests equal;
  `evidence/part3/README.md`). Plan rev 5 (`plan-part3.md`), plan review 5 and implementation
  review 2 APPROVE.
- Part 4 (C2 plug-in nu2 stack): plan `plan-part4.md` rev 3 (reviews 1-2 answered), prototype
  in `evidence/part4/proto3/` (live copies and fit pickles in the thread's scratchpad `p4/`).
  Main's qualifying path is about 7 h and 20 GB at 100k x 100; the prototype does it in 16 s
  (two arms) and 46 s (three arms) at one thread, about 0.5 copies, agreeing to 1e-13 within
  the kappa <= 1e4 contract domain. Open decision D4 (card in the thread): the no-refit time line
  at p = 300 (90 s against a 72.2 s line, 0.62 x the fit). Next: plan review 3, then code.
- Part 5: C11 and C12 cells (`plan-part3.md` section 7), plans branch `claude/x143-part5`,
  evidence `evidence/part5/README.md`, on cleverly-tmle main 3ca2c22a. Counting probe: every
  named site reached; the placebo band's vector builders got their own cell, C12d. C11 PASS
  (control refit 0.95x the fit, checks 3.98 s, 2.59 designs, ladder 7.36 GB at 1M). C12c MISS
  on the ladder (14.2 GB at 1M against 8 GB; time 0.98x and R0 memory 5.10 designs pass); the
  memory is the MTP fit's own (a plain fit: 4.94 designs, the same 14.2 GB ladder). Stopped for
  a ruling; C12a, C12b and C12d not run. C13 stays open under X179-F1.
- Open PRs: none on cleverly-tmle. Coordinator hold (12-15 21:19Z): no new cleverly-tmle PRs or
  pushes until lifted.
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
- 2026-12-15: part 3 merged (#1159). Part 4 plan rev 3 after reviews 1-2.
