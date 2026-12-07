# X137 progress

## Current state

- State: part 1 (X168-F5). Plan rev 3 (reviews 1, 2 remediated). Implementation review 1 (fix then
  merge) remediated in 038e4660: learners get a copy of a read-only input (`owned`). Docs done
  (docs impact passes, docs build green). Shadow run: 54 modules, 1,954 passed; every counted
  branch reached except non-C logits (fast-suite witness). Before/after ladder in progress.
- Branches: cleverly-tmle `claude/project-thread-4ejr6p` @ 85d53b9a; plans
  `claude/project-thread-4ejr6p` (plans PR #1409).
- Open PRs: plans #1409. None in cleverly-tmle yet (opens after the ladder and E).
- Running jobs (scratch, lost on restart; the driver skips finished cells):
  `/tmp/x137/ladder/drive.py` lanes A and B; results `/tmp/x137/ladder/{before,after}/<cell>/record.json`,
  summary `/tmp/x137/summ2.py`. Still to run: hz-p20, hz-n300k, im/hz-p300 (one warm repeat
  at 300k hazard and p = 300), then lane C alone (pooled R0 both, single-fold 100k, n_jobs = 4,
  8 intervals) and a 3-pair time pilot on an idle machine.
- Results so far (largest warm fit, designs above data, before -> after; all estimates equal):
  pooled 10k/30k cross-fitted im 92 -> 32/26, hz 123 -> 29/23; single-fold 10k/30k im 78 ->
  24/32, hz 119/127 -> 33/29; node-wise hz 14-17 -> 11-12.5, im 10-16 -> 11-15 (unchanged
  within noise), p = 20 im 39 -> 39. Time: hazard node-wise about 9% slower after (R0 215 ->
  234 s, 30k 49 -> 54 s); to be profiled and judged by the pilot.
- Open decisions: none.
- Next step: finish the ladder, profile the hazard slowdown, E on X168-F6 (#1021, open), evidence
  file, then the cleverly-tmle PR.

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-07: part 1 claimed (X168-F5). Baseline R0 on b8768726: iterated mean 11.1 designs (0.90 GB above data), hazard one step 14.2 (1.14 GB). Prototype A-C bit-identical; plan rev 1 written.
- 2026-12-07: plan reviews 1 and 2 remediated (rev 3); code @ 3b9fc051; baseline R0 pooled: iterated mean 7.11 GB (88.0 designs), hazard 9.82 GB (121.5).
