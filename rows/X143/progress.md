# X143 progress

## Current state

- Part 1 (X175-F2 blocker, X176-F2 major): MERGED, cleverly-tmle #1048 (c62e7d2d) and plans #1442. Evidence `evidence/part1/acceptance/README.md`.
- Part 2 (X181-F4 major, balance over time at 100k): MERGED as cleverly-tmle #1068 (85d4d087). Code was on cleverly-tmle `claude/x143-part2`
  @ 590cdf76, built on X177's #1046 (`c2677cb7`). Every table value bitwise (frozen oracle,
  `tests/unit/test_balance_time_scale.py`). Plan rev 7 (`plan-part2.md`), reviews 1-6 answered;
  implementation reviews 1 and 2 answered; plan review 7 APPROVE. Gate 3 at 958323b8 missed by
  0.23 s on the plot; gate 5 under the X181 owner's median-of-five rule passes (plot median
  22.32 s vs 24.35 s, 0.68 GB, 100k table digests equal), `evidence/part2/README.md`.
- Running jobs: none. Part 3 gate PASSED
  (`evidence/part3/README.md`). Part 4 gate passed (below).
- Open decisions: D4 (A4's time line).
- Part 3 (point `covariate_balance` at wide p): MERGED as cleverly-tmle #1159 (284e64dd). One
  table copy (gate: 1.06 / 1.07 copies against main's 3.04, 30-35% faster, digests equal;
  `evidence/part3/README.md`). Plan rev 5 (`plan-part3.md`), plan review 5 and implementation
  review 2 APPROVE.
- Part 4 (C2 plug-in nu2 stack): code on cleverly-tmle `claude/x143-part4` @ 479592f3; the
  coordinator opens the PR (draft body ready). Plan `plan-part4.md` rev 3.2 (row S amended by
  `plan-part4-gate-s-ruling.md`); implementation reviews 1 (REVISE, answered) and 2 (APPROVE).
  Gate PASSED 2026-12-16 (`evidence/part4/README.md`): A1 18.8 s, A2 52.7 s, A3, A5, B1,
  C1-C7 (15 keys, worst 1.3e-14, kappa <= 8.8e3), C-scaled and S pass. A4 at p = 300 reads
  104.6 s (0.72 x the fit): it passes the D4-yes line (144.5 s) and is 1.45 x the current
  72.2 s line. D (4 threads, recorded): A1 14.5 s, A2 30.9 s, A4 55.7 s. Open: D4.
- Part 5: C11 and C12 cells (`plan-part3.md` section 7), plans branch `claude/x143-part5`,
  evidence `evidence/part5/README.md`, on cleverly-tmle main 3ca2c22a. Counting probe: every
  named site reached; the placebo band's vector builders got their own cell, C12d. C11 PASS
  (control refit 0.95x the fit, checks 3.98 s, 2.59 designs, ladder 7.36 GB at 1M). C12 under
  the amended rule (`plan-part5-memory-ruling.md`; README amendment, committed before C12a, b,
  d ran): C12a, C12b, C12c, C12d PASS on the increment over one refit (27-46 MB, increment
  ladders <= 0.08 GB at 1M), per refit 0.99-1.06x the fit, no accumulation (growth <= 15 MB).
  Under the original rule each misses the total ladder (12.4-14.25 GB at 1M): the MTP fit's own
  working set (4.94 designs), open under X142 as fix-table 9y. X143 does not report C12 as
  passing the original criterion. C13 stays open under X179-F1.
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
- 2026-12-16: part 4 implementation reviews 1 (REVISE, answered) and 2 (APPROVE); gate run on 479592f3: every cell through C-scaled passes (A4 under D4-yes only); stopped at S on "none edited"; D not run.
- 2026-12-16: S ruled a drafting error (`plan-part4-gate-s-ruling.md`); plan rev 3.2 amends row S; D recorded; gate passed except A4 under the 72.2 s line, pending D4.
- 2026-12-16: part 5 measured. C11 passes; C12c missed the total ladder (the MTP fit's own memory); rule amended per `plan-part5-memory-ruling.md`; C12a-d pass on the increment; the fit's ladder to X142 (9y); part 4 erratum on `psi_nu2` above 1e8.
