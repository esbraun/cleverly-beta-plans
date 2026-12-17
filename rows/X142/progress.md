# X142 progress

## Current state

- Part 1 (9v: X179-F4, X179-F7): plan `plan-part1.md` (rev 3.1, plans #1644), code PR
  cleverly-tmle #1184 (branch `claude/x142-part1`), measurements `part1-measurements/`.
  Results: point history at 100k x 100 from 1,232 to 443 MB above the fit and 8.6 to 5.7 s;
  3.8 KB/row (was 11.6); plan only 58 MB (was 1,226); LTMLE R0 history 387 to 256 s (0.66 x),
  plan stage 127 to 7 s; coverage test 1,540 to 664 MB. Misses: plan stage 7 s against 5 s (4.5 s
  is the history windows built twice, outside 9v), H-L memory target (the factor Q alone is about
  2 designs). Study moved: none (dose supplement replay exact).
- Decided (Eric, card 2026-12-16 14:58Z): the history check's stated, bounded cost is accepted;
  F7 closes with part 1. No part 1b.
- Part 2 (9aa, density hazard table fill, X136/X156 evidence): DONE. Plan `plan-part2.md` rev 2.1
  (plans #1652); cleverly-tmle #1187 merged 2026-12-16 (c6c7c4bb); measurements
  `part2-measurements/`: fill 7.0x faster, table byte-identical, R0 overhead 199.6 to 34.1 s.
  Fix-table 9aa closed. Claims no part of 9z.
- 9y (point MTP classifier-ratio memory, X143-C12/9y): DONE. Plan `plan-9y.md` rev 3.1
  (plans #1654); cleverly-tmle #1189 merged 2026-12-16 (369ba1eb); measurements
  `9y-measurements/`: M-100 4.94 to 2.15 designs, M-1M 5.6 GB HWM (about 14 GB before),
  estimates identical. Fix-table 9y closed.
- 9ab (vector point MTP whole designs, X143-C12d): DONE. Plan `plan-9ab.md` rev 2.1 (plans
  #1659); cleverly-tmle #1190 merged 2026-12-16 (49e97c4d); measurements `9ab-measurements/`:
  100k 4.34 to 2.24 designs, 1M 5.6 GB above the frame (was about 12.3 GB), estimates
  byte-identical; 30k fit time +11% (0.5 s, row gathers from F-ordered covariates; +3% at 100k).
  Fix-table 9ab closed.
- Part 3 (point `max_memory_bytes` for continuous treatments, X136's handover): plan
  `plan-part3.md` rev 4.1 (plans #1663). Term pilot passed (`part3-pilot/term-pilot.out`, all
  four traced cells under 1.0). Code PR cleverly-tmle #1192 (branch `claude/x142-part3`), CI
  running. Calibration: 17 A4 cells via `point_mtp_route.py` (records in
  `external-review/.../evidence/X136/A4-calibration/C-*.json`, specs and summary in
  `part3-measurements/`); every checked record at or under its prediction, MARGIN 1.35 and
  FACTOR 2.0 unchanged. Deviations: C-d300 at 300k x 20, C-d100-j3 as C-d50-j3 (15 GB machine).
  Implementation review NOT READY (one major: earlier draws' MSM arrays), all findings taken.
  DONE: cleverly-tmle #1192 merged 2026-12-16 (7deec9b9).
- Follow-up noted by part 2 review 1: learner copies (R1 CatBoost at 33.8 designs) and a
  ScreenedLearner route are outside part 2's table claim; part 3 or 9z re-baselines them.
- Open PRs: cleverly-tmle #1194 (9z Part C, branch `claude/x142-9z-c`).
- Running jobs: none.
- 9z (X158-F9): plan `plan-9z.md` rev 4.1, READY after four Opus reviews (this plans PR).
  Re-baseline at 100k x 17 bins in `9z-pilot/`: MSM 260 s and 27.8 designs; curve 1,155 s
  (learner 17 s) and 22.4 designs, its peak the density's hazard table (5.9 GB). Open decision:
  Eric's card (2026-12-16) on a memory-line allowance for the table and the node predictions, as
  for X137 and X168-F5; work proceeds on the recommended option. Parts: A (one gather per fold,
  64 MiB chunk), C (curve budget counts the table; study route takes `max_memory_bytes`), B (MSM
  lazy node arms, row-tiled targeting).
- 9z Part A DONE: cleverly-tmle #1193 merged 2026-12-17 (f34ccbcf). 10k x 100 pilot: curve 132
  to 34 s, MSM 34 to 22 s; tests at rtol 1e-12 against the frozen path (OpenBLAS rounds by
  address, so byte identity is not promised); in-sample MSM keeps its per-design path.
- 9z Part C: cleverly-tmle #1194 (review READY). The curve's check runs after the fold draw in
  `fit` and `planned_fits`: max(density phase `max(k M, reading + 2 kept)`, node phase
  `kept + node_memory`) against `max_memory_bytes` or the free memory; `NODE_MEMORY_BUDGET`
  removed; study route passes `Runtime(max_memory_bytes=)`.
- Next step: merge #1194 on green; then 9z Part B (branch from main after #1194).

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-16: X136 handed over a point shift reading (binned density, 13.5 designs at 50k x 100, `n_jobs=1`): `audit-evidence-X136.md`.
- 2026-12-16: part 1 plan reviewed three rounds (READY rev 3.1, plans #1644); implemented, two
  implementation review rounds; measured (`part1-measurements/`); PR cleverly-tmle #1184.
- 2026-12-16: cleverly-tmle #1184 merged (part 1); fix-table 9v closed; Eric accepted the history
  check's stated cost (card).
- 2026-12-16: part 2 plan rev 1 (pilot `part2-pilot/`); review 1 NOT READY (three majors, five
  minors, two nits; text only); rev 2 applies it. Review 2 READY with minors; rev 2.1 takes them.
- 2026-12-16: 9y planned (three plan reviews, plans #1654; fix-table 9ab added), implemented,
  implementation review taken, measured (`9y-measurements/`).
- 2026-12-16: part 2 plan READY (plans #1652); implemented, implementation review READY, measured
  (`part2-measurements/`); PR cleverly-tmle #1187.
- 2026-12-16: 9ab plan rev 1, review 1 NOT READY (1 major, 4 minors, 3 nits); rev 2 takes them;
  review 2 READY WITH NITS (2 minors, 3 nits); rev 2.1 takes them. 5k pilot record `9ab-pilot/snap5k.out`.
- 2026-12-16: cleverly-tmle #1187 merged (part 2); fix-table 9aa closed.
- 2026-12-16: 9ab implemented (cleverly-tmle #1190, two review findings taken), measured
  (`9ab-measurements/`), merged; fix-table 9ab closed.
- 2026-12-16: part 3 planned: rev 1 to rev 4.1 over four reviews (model terms for the hazard
  table, knot reading, kept density, classifier stack, block and step arrays); READY.
- 2026-12-16: cleverly-tmle #1189 merged (9y); fix-table 9y closed.
- 2026-12-16: part 3 term pilot passed; implemented; calibration run (17 cells); implementation
  review taken; PR cleverly-tmle #1192.
- 2026-12-16: part 3 merged (cleverly-tmle #1192, 7deec9b9); one CI fix (the guard counts a
  non-policy declaration as one branch and leaves its refusal to the fit).
- 2026-12-17: 9z Part A merged (#1193; one CI fix: the mixed-node reader allow-list swaps
  `RowDesign._gather` for `RowDesign.dtype`). Part C implemented, review NOT READY (settings
  table column, `planned_fits` lost the check, refusal text), fixed, READY; PR #1194.
