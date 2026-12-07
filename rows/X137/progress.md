# X137 progress

## Current state

- State: part 1 (X168-F5). Plan rev 3. Implementation reviews 1-4 remediated
  (`implementation-review-4.md`): guard term refitted on 86 cells including 99%-at-risk sets
  (`cal/grid_x137.py`, `cal/fit5.py`), SDR and iterated-mean traced mutation controls, docs.
  Targeted tests pass (guard, pooled guard, survival memory: 219).
- Branches: cleverly-tmle `claude/project-thread-4ejr6p` @ e33db266 (x137-work + main + E +
  refit); plans `claude/project-thread-4ejr6p` (plans PR #1409).
- Open PRs: plans #1409. cleverly-tmle PR opens once the ladder's lane B and C finish.
- Running jobs (scratch, lost on restart; the driver skips finished cells):
  `/tmp/x137/ladder/drive.py`, lane B on hz-p300; then lane C alone (pooled R0 both, single-fold
  100k, n_jobs = 4, 8 intervals) and a 3-pair time pilot. The ladder's after side runs 4cced0c5;
  the later commits change only the guard's prediction and docs, not what a fit allocates.
- Results: `implementation-review-4.md` (guard table) and the summary in the log below.
- Open decisions: none.
- Next step: finish lanes B and C, write `evidence.md` with every cell's verdict and the F5
  disposition (residuals (a), (b), (c)), open the cleverly-tmle PR, merge on green.

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-07: part 1 claimed (X168-F5). Baseline R0 on b8768726: iterated mean 11.1 designs (0.90 GB above data), hazard one step 14.2 (1.14 GB). Prototype A-C bit-identical; plan rev 1 written.
- 2026-12-07: plan reviews 1 and 2 remediated (rev 3); code @ 3b9fc051; baseline R0 pooled: iterated mean 7.11 GB (88.0 designs), hazard 9.82 GB (121.5).
- 2026-12-07: review 4 remediated; guard refit on 86 cells reads 1.35 to 3.28 (held-out 1.48 to 2.49); cleverly-tmle e33db266.
