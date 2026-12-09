# X137 progress

## Current state

- State: part 1 merged (cleverly-tmle #1026, 98d183c2). Part 2a (X163-F9 serial, plan
  `plan-f9-designs.md` rev 3) on cleverly-tmle `claude/project-thread-4ejr6p` @ a825ac9a (main
  7f92b9e2 merged in); implementation review 1 remediated (`implementation-review-f9-1.md`).
- Branches: cleverly-tmle and plans `claude/project-thread-4ejr6p`.
- Open PRs: none yet; the part 2a PR opens once the R1 cell reads under 8 designs and the guard
  recheck is read.
- Running jobs (thread "Finish X137 part 2a", cloud): X163 R0/R1 on a825ac9a's parent
  (`/tmp/x137/run`, harness `cell`, specs `f9/after-R*/spec.json`); guard grid
  `f9/guard/grid_f9.py` before (main 7f92b9e2) and after. A restart kills them: rerun
  `/tmp/x137/run/go.sh` and `/tmp/x137/guard.sh` (both resume or are short except R1, ~1.5 h).
- Open decisions: none.
- Next step: read R1 and the guard grid, open the part 2a PR, merge on green; then part 2b
  (X168-F5 residuals (a) and (c)), which also releases 0.2.11.

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-07: part 1 claimed (X168-F5). Baseline R0 on b8768726: iterated mean 11.1 designs (0.90 GB above data), hazard one step 14.2 (1.14 GB). Prototype A-C bit-identical; plan rev 1 written.
- 2026-12-07: plan reviews 1 and 2 remediated (rev 3); code @ 3b9fc051; baseline R0 pooled: iterated mean 7.11 GB (88.0 designs), hazard 9.82 GB (121.5).
- 2026-12-07: review 4 remediated; guard refit on 86 cells reads 1.35 to 3.28 (held-out 1.48 to 2.49); cleverly-tmle e33db266.
- 2026-12-07: ladder lanes B and C done (pooled R0 7.25 -> 1.78 GB iterated mean, 9.88 -> 1.67 GB hazard); evidence.md written; cleverly-tmle #1026 opened.
- 2026-12-07: part 2a plan rev 1, review 1, rev 2; code 6e35b97d; main-after-part-1 R0 5.20 and R1 8.15 designs (`f9/after-R*`, cleverly eb3b10f7).
- 2026-12-09: resumed in thread "Finish X137 part 2a". Merged main; targeted tests 302 pass. Implementation review 1 (1 major: pre-change pins) remediated in a825ac9a; all six pinned fits bit-identical to 98d183c2 (`f9/pins`). R0 on part 2a, R1 and the guard grid running.
