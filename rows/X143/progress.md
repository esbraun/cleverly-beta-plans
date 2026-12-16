# X143 progress

## Current state

- Part 1 (X175-F2 blocker, X176-F2 major): MERGED, cleverly-tmle #1048 (c62e7d2d) and plans #1442. Evidence `evidence/part1/acceptance/README.md`.
- Part 2 (X181-F4 major, balance over time at 100k): MERGED as cleverly-tmle #1068 (85d4d087). Code was on cleverly-tmle `claude/x143-part2`
  @ 590cdf76, built on X177's #1046 (`c2677cb7`). Every table value bitwise (frozen oracle,
  `tests/unit/test_balance_time_scale.py`). Plan rev 7 (`plan-part2.md`), reviews 1-6 answered;
  implementation reviews 1 and 2 answered; plan review 7 APPROVE. Gate 3 at 958323b8 missed by
  0.23 s on the plot; gate 5 under the X181 owner's median-of-five rule passes (plot median
  22.32 s vs 24.35 s, 0.68 GB, 100k table digests equal), `evidence/part2/README.md`.
- Running jobs: none. Part 3 gate PASSED (`evidence/part3/README.md`). Part 4 gate stopped at S (below).
- Open decisions: D4 (A4's time line); the S line of the part 4 gate.
- Part 3 (point `covariate_balance` at wide p): MERGED as cleverly-tmle #1159 (284e64dd). One
  table copy (gate: 1.06 / 1.07 copies against main's 3.04, 30-35% faster, digests equal;
  `evidence/part3/README.md`). Plan rev 5 (`plan-part3.md`), plan review 5 and implementation
  review 2 APPROVE.
- Part 4 (C2 plug-in nu2 stack): code on cleverly-tmle `claude/x143-part4` @ 479592f3 (no PR:
  coordinator hold). Plan `plan-part4.md` rev 3.1; implementation review 1 REVISE answered,
  review 2 APPROVE (3 nits: two fixed in 479592f3, the x26 note is in the draft PR body).
  Gate run 2026-12-16 (`evidence/part4/README.md`, branch `claude/x143-part4-plan`):
  A1 18.8 s, A2 52.7 s, A3, A5, B1, C1-C7 (14 keys, worst 1.3e-14, kappa <= 8.8e3) and
  C-scaled pass. A4 at p = 300 reads 104.6 s (0.72 x the fit): it passes the D4-yes line
  (144.5 s) and is 1.45 x the current 72.2 s line. **Stopped at S:** the four plug-in modules
  pass (506) but two are edited, as section 4 itself requires (W10 to the oracle, `_parts`,
  M16, the theta-edit control); the S line's "none edited" conflicts with section 4. Main's
  unedited modules on the head: 67 fail, all removed-API or hook-signature, none a wrong value.
  D (4 threads) not run. Open: a ruling on S (amend the line to section 4's edits, or another
  remedy), then D; D4 still unanswered.
- Part 5: C11 and C12 cells (`plan-part3.md` section 7). C13 stays open under X179-F1.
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
