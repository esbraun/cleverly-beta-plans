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
- 9z Part C DONE: cleverly-tmle #1194 merged 2026-12-17 (95b862a8). The curve's check runs
  after the fold draw in `fit` and `planned_fits`: max(density phase `max(k M, reading + 2
  kept)`, node phase `kept + node_memory`) against `max_memory_bytes` or the free memory;
  `NODE_MEMORY_BUDGET` removed; study route passes `Runtime(max_memory_bytes=)`.
- 9z Part B: implemented on `claude/x142-9z-b` (d39ccd9f; based on Part C). Lazy `NodeArms` /
  `NodeCovariates` (`src/cleverly/fluctuation/node_arms.py`), compact `(K, p)` layout for
  row-constant designs and weights (`msm_layout`), projection, quadrature check and influence
  curve summed over row tiles. B5 count from the traced pilot (`9z-measurements/pilot_*`):
  `8 n K (2 + p_row + 3 w_row)` plus one stratum's and fold's by-row share plus one tile; held
  part measured 0.93 to 1.08. Tiles now sized for the traced arrays (`TILE_ARRAYS` 20,
  projection `3 p`): the density reading ran 2.8x over 64 MiB before. 20k time probe
  (`time-probe-20k.json`): peak 3.1 GB to 0.74 GB, iterative 92 to 101 s, one-step 108 to 91 s.
  Base-vs-head (`identity.json`, rerun 2026-12-17 after review fixes, plan rev 4.3): 24
  study dose fits within 6.5e-12 relative (`quadrature_shift` read at 1e-8 SE, ruling 4.2);
  fixtures at n = 20,000 bit-identical to main with the head at one tile, within 7.3e-12 at
  the default tile (ruling 4.3); main raises on the weight-function fixture (read-only mask,
  fixed in Part B). Opus implementation re-review READY with both rulings accepted.
- 9z Part B DONE: cleverly-tmle #1195 merged 2026-12-17 (62208b6f).
- 9z recalibration on main 62208b6f (`9z-ladder/recalibrate.py`, `recalibration.json`, 59
  cells, tracemalloc against each guard's prediction): every n_jobs = 1 cell 0.53 to 0.96 except
  four misses: MSM 20k default bins, modifier 1.337 and weight function 1.211 (the by-row MSM
  arrays were built before the density fit and sat beside the hazard table); curve 20k default
  bins in sample 1.063 and bins 17 in sample at p = 500 1.047 (density phase unmargined, output
  probabilities uncounted). Plan rev 4.4 adds Part D (D1 defer the MSM build behind
  `MSMSet.precheck`, D2 margin the curve's density phase and count its probabilities, D3 no
  worker term in sample); Opus review READY.
- 9z Part D DONE: cleverly-tmle #1197 merged 2026-12-17 (baa3424c). Recalibration on baa3424c
  (`9z-ladder/recalibration-D.json`): all 59 cells under 1.0, largest 0.971.
- R0 ladder on baa3424c (`9z-ladder/out/`, 17 cells): every line passes except `Z-c100-b17`
  overhead, 219 s (wall 242.1, learner 23.0) against 120 s. MSM 100k overhead 81 s. Exponents
  1.18/1.07 (curve), 1.05/1.00 (MSM). Defaults at 100k refused by both guards. Profile
  `9z-ladder/profile-c100.txt`: 96 s covariate copies per node design, 27 s `_fluctuate`.
- Plan rev 4.6 Part E (plans #1675): E1 node designs by row block (covariates once per slot,
  read-only chunk with retry and sampled byte check), E2 one logit per tile, E3 density read per
  node. Code on cleverly-tmle branch `claude/x142-9z-e`, PR #1198 (implementation review READY).
  Probe on the head: `Z-c100-b17` overhead 72.3 s (wall 87.7, learner 15.5; was 219). Replays
  main against head: curve study 12 fits identical (`9z-measurements/curve-identity-E.json`),
  MSM 3,270 values identical (`msm-identity-E.json`).
- 9z Part E DONE: cleverly-tmle #1198 merged 2026-12-17 (7bd1f3b7).
- Ladder on main 7bd1f3b7 (`9z-ladder/out/`; the 17-bin, p20 and chunk cells rerun, defaults
  kept from baa3424c): overhead at 100k curve 76.0 s (was 219), MSM 52.0 s; 17-bin exponents
  curve 0.83/1.11, MSM 1.04/1.05; peaks unchanged (density phase 6.29 GB above baseline at R0,
  0.39 GB over the 5.9 GB table allowance; post-density curve 1.72 GB, 0.26 over its 1.46 GB node
  allowance; MSM 0.90, 0.09 over 0.81). 1M line from 30k/100k post-density less nodes: curve
  about 0.8 GB, MSM about 0.1 GB.
- R1 on 7bd1f3b7 (CatBoost): curve wall 1,561 s, learner 1,480, overhead 82 s (line 740 s); MSM
  wall 1,212, learner 1,160, overhead 52 s (line 580 s). Peaks: density phase 9.59 / 9.60 GB above
  baseline (3.7 GB over the table allowance, against 3 GB); after the density fit 3.3 GB stays
  resident (0.1 GB at R0); post-density curve 3.62 GB (2.16 over nodes, passes), MSM 3.99 GB (3.18
  over nodes). `9z-ladder/catboost-probe/`: CatBoost keeps its own copy of the training table
  (about 0.8 x the float64 table bytes, the same for float32 input) and its allocator keeps that
  memory after the model is deleted. The R1 excess is that learner copy, which the library does
  not hold and cannot cut.
- Decided (Eric, card 2026-12-17 17:33Z): the R1 lines count the treatment learner's own copy of
  the density table as learner memory. With it, every 9z line passes at R0 and R1. Eric chose the table and node allowance (2026-12-16 card, answered 2026-12-17 17:34Z);
  both amendments are in the audit README section 4. 9z CLOSED (this plans PR).
- Remaining scope (Eric, card 2026-12-18 03:00Z: continue X142): assessment and comparison plan
  in `remaining/` (`assessment.md`, `plan.md` rev 3.1, READY after three Opus reviews). Parts, one
  cleverly-tmle PR each, in order: F (`DoseSecondOrder` feature buffer, bit-identical), G2
  (coverage test statistic from `z`, rtol 1e-10), G1 (default points from a Gram PC; moves the
  registered local p-values of `learner_assessment_dose_supplement`, which replays and may
  regenerate), H (longitudinal guard `pB`/`TpB` term, recalibration). Part I (table-free logistic
  hazard learner): Eric chose an opt-in learner (card 2026-12-18 15:04Z).
- F DONE: cleverly-tmle #1210 merged 2026-12-18 (kernel peak 9.0 to 6.35 designs, bit-identical;
  `remaining/F/`). G2 DONE: #1211 merged 2026-12-18 (2.41x per draw at 100k x 100, rtol 1e-13;
  `remaining/G2/`). G1 DONE: #1213 merged 2026-12-18 (peak 8.24 to 6.21 designs; supplement
  regenerated by a runner, afc54d6384; `remaining/G1/`).
- I-a DONE: cleverly-tmle #1219 merged 2026-12-18 (51bb5d4c5e): `PooledHazardLogistic`, opt-in,
  matches scikit-learn newton-cholesky on the table to 1e-14; 1M x 100 at 40 bins 165 s, 4.9 GiB
  RSS (`remaining/I/scale-1m.json`). Side fix #1226 (history-check rates timed over 0.25 s so a
  CPU quota throttles them like the call; 25cf70e27f).
- H DONE: cleverly-tmle #1228 merged 2026-12-19 (9db9192587): `pB` term (T rule 0.96 to 0.98,
  so `pB`), four continuous families refitted on 708 fitted + 8 checked cells (1.35 to 3.50),
  width cells 1.35 to 3.38 (were 0.70 to 3.06), width bounds 17 to 100; default-library and GLM
  allowances refitted. Fold scripts in `remaining/H/fold/` (plans #1724).
- I-b: grid design `remaining/I/b/design.md` rev 3.1 (three Opus reviews). Grid: 865 of 871
  cells on plans branch `claude/x142-ib-grid` (`remaining/I/b/out/`); six `SDR` T8-F10-B320
  cells at 20,000 units ran out of memory twice on a 15 GiB machine (the guard predicts 30.4 GiB
  and refuses them). Folded in `remaining/I/b/fold/` (README lists the steps): new term `B_n`
  (bins / n, about 0.6 MB per counted bin; without it the 3.5 ceiling was infeasible, cells read
  up to 10.4); fitted 1.35 to 3.50, checked 1.35 to 2.89, resident 1.33 to 2.39, parallel 1.29 to
  2.72, sealed finals 1.76 and 1.95; bounds stop at 100,000 with one box above (LTMLE to 1M, SDR
  to 500k). Implementation review READY WITH MINORS, all eight taken. PR cleverly-tmle #1230
  (branch `claude/x142-ib`), CI running.
- Open PRs: cleverly-tmle #1230; this plans PR.
- Running jobs: none.
- Next step: merge #1230 on green; then X142 is complete: close the row (plans close-row).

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
- 2026-12-17: Part C merged (#1194). Part B implemented; B5 pilot, tile resizing, base-vs-head
  identity script (`9z-measurements/msm_tile_identity.py`) and the 20k time probe done.
- 2026-12-17: Part B review fixes (tile sizing, preallocated blocks, subset term); Opus
  re-review READY; identity rerun passed with rulings 4.2 and 4.3 (plan rev 4.3).
- 2026-12-17: Part E merged (#1198). Ladder and R1 rerun on 7bd1f3b7; every overhead and
  exponent line passes; the R1 peak is over 3 GB by CatBoost's own table copy (probe); card to Eric.
- 2026-12-18: F (#1210) and G2 (#1211) merged; G1 PR #1213; H grid reviewed and its runner requested.
- 2026-12-18: remaining scope assessed on main f1be1d38; comparison plan rev 1 to rev 3.1 over three Opus reviews (NOT READY, NOT READY, READY); card to Eric on a table-free hazard learner.
- 2026-12-18: Part I plan merged (plans #1706); I-a implemented and reviewed (fixes in
  862534e1b1); 1M x 100 diagnostic in `remaining/I/scale-1m.json`.
- 2026-12-19: H folded and refitted; implementation review taken; PR cleverly-tmle #1228.
- 2026-12-19: #1228 merged (H). I-b grid designed (three Opus reviews); runner started.
- 2026-12-19: I-b grid done (865/871), folded, code and review; PR cleverly-tmle #1230.
