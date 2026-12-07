# X137 progress

## Current state

- State: part 1 (X168-F5) in its PR. cleverly-tmle #1026 open (CI running after a test fix,
  94d9e00f). Ladder done: `evidence.md` has every cell, the 1M extrapolations and the F5
  disposition with residuals (a), (b), (c); X168-F5's finding carries the disposition.
- Branches: cleverly-tmle `claude/project-thread-4ejr6p` @ 94d9e00f; plans
  `claude/project-thread-4ejr6p` (restarted from main after #1409 merged).
- Open PRs: cleverly-tmle #1026; this plans PR once the time pilot lands.
- Running jobs: `/tmp/x137/pilot/run.sh`, 3 alternated pairs of hazard R0 (before b8768726,
  after the final code); records `/tmp/x137/pilot/{before,after}{1,2,3}/record.json`.
- Open decisions: none.
- Next step: add the pilot to `evidence.md`, merge #1026 on green (merge commit), tell the
  coordinator, then part 2 (residuals (a) and (c)).

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-07: part 1 claimed (X168-F5). Baseline R0 on b8768726: iterated mean 11.1 designs (0.90 GB above data), hazard one step 14.2 (1.14 GB). Prototype A-C bit-identical; plan rev 1 written.
- 2026-12-07: plan reviews 1 and 2 remediated (rev 3); code @ 3b9fc051; baseline R0 pooled: iterated mean 7.11 GB (88.0 designs), hazard 9.82 GB (121.5).
- 2026-12-07: review 4 remediated; guard refit on 86 cells reads 1.35 to 3.28 (held-out 1.48 to 2.49); cleverly-tmle e33db266.
- 2026-12-07: ladder lanes B and C done (pooled R0 7.25 -> 1.78 GB iterated mean, 9.88 -> 1.67 GB hazard); evidence.md written; cleverly-tmle #1026 opened.
