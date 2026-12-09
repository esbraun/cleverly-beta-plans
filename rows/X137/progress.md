# X137 progress

## Current state

- State: part 1 merged (cleverly-tmle #1026). Part 2a (X163-F9 serial) on cleverly-tmle
  `claude/project-thread-4ejr6p` @ 9bd704f0: R0 2.82 designs, R1 5.51 designs (line 8), guard
  recheck 1.37 to 3.38 under 3.5 with no constant change; PR opening now, merge on green.
  Part 2b (X168-F5 residuals (a), (c); plan `plan-f5-residuals.md` rev 1, written to Eric's 12-09
  decision: node-wise cells judged against 8 designs + the result's own retained per-node records)
  on cleverly-tmle `claude/x137-part2b` (built on 2a; E1-E5 committed). Probes in `part2b/`.
- Part 3 (added 12-09 by the coordinator): X165-F11 (major, memory) at 1M rows: BlipProjection
  ~38 GB (4.19 GB at R0, 7.2-9.8 designs), SNMM ~15 GB, learned regimen ~19 GB. Evidence
  `audit-evidence-X165.md` (plans #1498). Not started; planned after part 2b.
- Branches: cleverly-tmle `claude/project-thread-4ejr6p` (2a), `claude/x137-part2b` (2b); plans
  `claude/project-thread-4ejr6p`.
- Running jobs: pooled A/B for 2b (`part2b/pooled_ab.py`, cloud scratch /tmp/x137, short; rerun
  on restart).
- Open decisions: none.
- Next step: merge 2a; finish 2b A/B (bit-identity), measure 2b vs 2a (`part2b/retained.py`,
  `peak_probe.py`), Opus review, runner brief for the 2b ladder; then part 3.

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
