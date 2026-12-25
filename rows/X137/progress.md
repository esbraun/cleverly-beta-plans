# X137 progress

## Current state

- State: implementation. Parts A, B, C, E and D2's code are on cleverly-tmle branch
  `claude/project-thread-yxkfho`; `plan-remaining.md` rev 5 is the plan. The audit findings
  are all merged (#1026, #1097, #1130, #1140, #1143).
- Deviations from the plan, all numerical and exact: the g-formula's class derivatives also run
  without a dense Jacobian (3,535 to 640 MB and 87 to 18 s on 20k x 50, 5 nodes, 3 causes). The
  GLM's design blocks are column-ordered and keep the old Gram product, because the row-ordered,
  symmetric one made near-collinear logistic fits fail more often (review 1). A binomial or
  multinomial fit of one block (4,096 rows) now equals the old one bit for bit.
- Memory grids: `memory/`. D1 is final. D2 is refitted after its third review and the check of that
  (design at a policy node counted once, a fixed part per busy bootstrap worker).
- Acceptance and equivalence: `evidence-remaining.md`. Four structural nested mean phases miss the
  1e-9 line because of rounding-sensitive degrees of freedom that main has too; filed in X327.
- Not statistical, so no early-challenge number. If a result moves past the plan's section 4
  tolerances, that part stops and the row joins the trial.
- Branch: `claude/project-thread-yxkfho` in both repositories. Open PRs: none.
- Eric's memory line for IPSI and SDR: 8 designs plus fold-mechanism records (12-11, #1143).
- Next step: refit D2 on the new cells, one more independent review (guard, equivalence cause, ledger
  rows), the PR, CI, merge, close.
- X140 edits `_score_parts`, `_score_block` and `solve_per_horizon` on top of this row and merges
  second; tell its thread if one of them or `_closed_scale` changes after 394c8a57.
- At the close, move `audit-evidence-X157.md`, `-X164.md` and `-X167.md` to the rows that cite them.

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
- 2026-12-11: 2b + 2c merged (#1130, X168-F5 closed); part 3 merged (#1140, X165-F11 closed).
  Part 4 (X157-F6, X164-F6, coordinator 06:42Z): ladder on main and part 4, guard recheck (17 IPSI
  cells, predicted / peak 1.52 to 2.08), Opus review READY; merged as #1143. Row paused for 0.2.11.
- 2026-12-24: remaining parts measured on 0.2.12, plan written and reviewed four times (rev 5).
- 2026-12-24: parts A, B, C, E pushed; review 1 of them (no blocker, 1 major: near-collinear logistic
  fits) remediated in 95610a2b.
- 2026-12-25: D2's guard pushed (394c8a57); review 2: 2 blockers (the g-formula's unit copies and
  g-computation's per-level predictions were not modelled), 3 majors. Both terms added with combined
  cells, the margin kept at 1.35, and every cell measured again.
- 2026-12-25: review 3 and the check of its fixes: no blocker; policy and rule fits in small, wide and
  bootstrap shapes added to the grid. Acceptance runs meet every line. Equivalence: 58 of 62 phases agree.
