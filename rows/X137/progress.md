# X137 progress

## Current state

- State: parts 1 (#1026) and 2a (#1097, X163-F9 serial) merged. Parts 2b + 2c (X168-F5 residuals
  a, c; walk restructure) on cleverly-tmle `claude/x137-part2c` (main merged in, 32c6ddfd):
  equivalence 17/17 bitwise, ladder judged (`evidence-2bc.md`: every cell and 1M extrapolation met).
  PR body: regenerate from `evidence-2bc.md`; open when the 4-PR CI cap (Eric 12-09) frees a slot,
  merge on green; X168-F5 then closes.
- Part 3 (X165-F11): code on cleverly-tmle `claude/x137-part3` @ 5b9d1cb2 (base c68e26fb).
  Studies pass (`part3/evidence-part3.md`): equivalence 36/36 route cases bitwise at one and four
  BLAS threads, 23/23 slices bitwise after ed08a3c1; ladder 1M two-point extrapolations meet every
  line (blip 14.16 of 22.27 GB, SNMM 2.98 of 11.29, learned 4.03 of 11.02, separable 6.90 of 8.51
  after the row-blocked walk 1c0afbfb; separable rerun bitwise, `cand-1c0a`). Separable guard
  constants refitted on the same 98 + 3 cells (`part3/guard-refit/`). Implementation review: one
  test-only major + minors, remediated in 5b9d1cb2. Costs to state in the PR: SNMM 1.5-1.8x,
  separable 1.29x at 100k / 0.67x at 300k, per-fold regimen history gather.
- Branches: cleverly-tmle `claude/x137-part2c`, `claude/x137-part3`; plans `claude/x137-part3`
  (this work, results branch `claude/x137-part3-results` merged in).
- Running jobs: none.
- Open decisions: none.
- Next step: open the 2b + 2c PR when the 4-PR CI cap frees a slot (body from `evidence-2bc.md`),
  merge on green (X168-F5 closes); then the part 3 PR (body `part3/pr-body-draft.md` + shared-test
  edits + costs), merge on green (X165-F11 closes); close the row.

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-07: part 1 claimed (X168-F5). Baseline R0 on b8768726: iterated mean 11.1 designs (0.90 GB above data), hazard one step 14.2 (1.14 GB). Prototype A-C bit-identical; plan rev 1 written.
- 2026-12-07: plan reviews 1 and 2 remediated (rev 3); code @ 3b9fc051; baseline R0 pooled: iterated mean 7.11 GB (88.0 designs), hazard 9.82 GB (121.5).
- 2026-12-07: review 4 remediated; guard refit on 86 cells reads 1.35 to 3.28 (held-out 1.48 to 2.49); cleverly-tmle e33db266.
- 2026-12-07: ladder lanes B and C done (pooled R0 7.25 -> 1.78 GB iterated mean, 9.88 -> 1.67 GB hazard); evidence.md written; cleverly-tmle #1026 opened.
- 2026-12-07: part 2a plan rev 1, review 1, rev 2; code 6e35b97d; main-after-part-1 R0 5.20 and R1 8.15 designs (`f9/after-R*`, cleverly eb3b10f7).
- 2026-12-09: resumed in thread "Finish X137 part 2a". Merged main; targeted tests 302 pass. Implementation review 1 (1 major: pre-change pins) remediated in a825ac9a; all six pinned fits bit-identical to 98d183c2 (`f9/pins`). R0 on part 2a, R1 and the guard grid running.
- 2026-12-09: R0 on part 2a 2.82 designs, R1 5.51 designs (`f9/2a-R*`); guard recheck read (`f9/guard/guard-table.md`). Part 2b plan rev 1 and E1-E5 code (pooled-hazard row-blocked prediction, in-place logit clip, walk frees rejected candidates, shared read-only held ones and static plans). X165-F11 folded in as part 3.
- 2026-12-09: Eric's lines: node-wise survival = 8 designs + retained records (04:48Z); hazard also
  + 4 n x T x L x J, walk restructured bit-identically (07:19Z; part 2c, `plan-f5-walk.md`).
- 2026-12-09: 2a review follow-ups (676f42b4: plan width check on regimen arms, shared-guard parity).
  2b + 2c ladder and equivalence runs done (`ladder-2bc/`, `eq-2bc/`); `evidence-2bc.md` written;
  F5 and F9 dispositions, TRACKER 9d/9e and audit README amended.
- 2026-12-09: part 3 prototype, plan revs 2-4 against reviews 1-3; block-wise prediction (R2) dropped as not bitwise and not on any peak; finite-flag memo scoped to one fit.
- 2026-12-10: part 3 equivalence (36/36 routes, slices bitwise after the C/F-order fix ed08a3c1)
  and ladder runs; separable missed its 1M line (23.0 GB), walk row-blocked bit-identically and
  its guard refitted (1c0afbfb); rerun bitwise, 6.90 GB meets 8.51. Implementation review
  remediated (5b9d1cb2).
