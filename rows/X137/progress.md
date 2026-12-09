# X137 progress

## Current state

- State: part 1 merged (cleverly-tmle #1026). Part 2a (X163-F9 serial) PR #1097 on
  `claude/project-thread-4ejr6p` @ 676f42b4: CI green but for two property-differential shards,
  merge on green. Parts 2b + 2c (X168-F5 residuals a, c; walk restructure per Eric's 07:19Z
  card) on `claude/x137-part2c` (2a merged in, 56e769d9): equivalence 17/17 bitwise, ladder
  judged (`evidence-2bc.md`: every cell and 1M extrapolation met). PR body ready; open after #1097
  merges, merge on green. X168-F5 then closes; X163-F9 serial closes with #1097.
- Part 3 (X165-F11, BlipProjection / SNMM / learned regimen at 1M): attribution at 10k x 100 in
  scratch (/tmp/x137/p3-*.txt; summarised in project memory): BlipProjection 5 node sub-panels with
  materialised baselines (~4.7 designs), SNMM separate outcome/treatment history designs, all
  routes hold cached covariate_history + learner copy + prepared baseline (~2.9 designs floor).
  At width 411 the 1M x 100 8 GB line is 2.4 designs, below that floor: likely an Eric line card.
  Next: rebaseline at R0, plan, card.
- Branches: cleverly-tmle `claude/project-thread-4ejr6p` (2a), `claude/x137-part2c` (2b + 2c;
  `claude/x137-part2b` superseded); plans `claude/project-thread-4ejr6p`, results
  `claude/x137-ladder-2bc` (copied into this branch; prune after merge).
- Running jobs: none.
- Open decisions: none (Eric 12-09 04:48Z and 07:19Z lines recorded in audit README section 4).
- Next step: merge #1097, open and merge the 2b + 2c PR, then part 3.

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
