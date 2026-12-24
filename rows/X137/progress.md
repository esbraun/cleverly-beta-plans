# X137 progress

## Current state

- State: plan phase done. `plan-remaining.md` rev 5 covers what is left: `GLM` by row blocks, the
  baselines' curves, `from_long_panel`, memory guards, the hazard walk's score scale. Four plan
  reviews; the last found no blocker or major (`plan-remaining-review-4.md`). The audit findings
  are all merged (#1026, #1097, #1130, #1140, #1143).
- Not statistical, so no early-challenge number. If a result moves past the plan's section 4
  tolerances, that part stops and the row joins the trial.
- Branches: none. Open PRs: none. Running jobs: none. Open decisions: none.
- Eric's memory line for IPSI and SDR: 8 designs plus fold-mechanism records (12-11, #1143).
- Next step: implementation on a new cleverly-tmle branch from main, in the order of plan section 7
  (A, B, C, E, D1, D2). `remaining/glmpatch.py` and `remaining/walkproto.py` are working prototypes
  of parts A, B and E; multinomial and `interactions > 1` fits have none. Check the X140 row for
  open work in `collaborative.py`, `methods.py` and `_memory_guard.py` first.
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
