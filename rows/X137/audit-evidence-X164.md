# Audit evidence from X164 (SDR, repeated outcome) for X137

Row X164 of the 2026-12-06 library audit, scale cells (plan section 4) on the audit harness.
Route `external-review/library-audit-2026-12-06/evidence/X136/probes/sdr_route.py:build` with `repeated=true`: `CausalStudy(...).estimate(
RegimeContrast(always vs never))` through `SDR` on a repeated outcome, every setting at its
default (10 folds, 5 nodes, 100 baseline covariates plus 10 time-varying per node, binary outcome,
censoring, moderate overlap, categoricals as pandas `category`, so one-hot encoded).
cleverly-tmle `7f92b9e2`, 4 cloud cores, `n_jobs=1`, BLAS at one thread, none loaded. Records in
`rows/X164/scale/ladder-A`, `ladder-B`, `ladder-C` (runners B and C on Haiku 5.5, A on Sonnet
5.5). L0 is the instrumented near-free learner. Wall, learner and overhead are warm medians of 3;
CatBoost cells are one cold fit each, because each passed the 30-minute warm limit. "Designs" is
the widest history design, 8 x n x 416 bytes (415 columns: 355 one-hot baseline + 50
time-varying + 10; 333 MB at R0, 890 MB at p = 300). GB is 10^9 bytes.

## L0 cells

| cell | n | p | wall s | learner s | overhead s | peak GB | above data, designs (max of warm fits) | fits / planned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R0 | 100,000 | 100 | 411.8 | 12.9 | 398.9 | 3.17 | 6.2 | 500 / 500 |
| n10000 | 10,000 | 100 | 27.6 | 2.1 | 25.5 | 0.58 | 5.8 | 500 / 500 |
| n30000 | 30,000 | 100 | 117.0 | 5.1 | 111.9 | 1.21 | 6.9 | 500 / 500 |
| n100000 | 100,000 | 100 | 416.0 | 13.9 | 402.1 | 3.07 | 6.0 | 500 / 500 |
| n300000 | 300,000 | 100 | 1291.2 | 41.6 | 1249.7 | 8.43 | 5.8 | 500 / 500 |
| p20 | 100,000 | 20 | 126.7 | 14.0 | 112.7 | 1.51 | 8.5 | 500 / 500 |
| p100 (runner C) | 100,000 | 100 | 524.2 | 25.2 | 499.0 | 3.09 | 6.0 | 500 / 500 |
| p300 | 100,000 | 300 | 1800.8 | 32.0 | 1768.9 | 6.78 | 5.0 | 500 / 500 |

Fitted overhead exponent in n 1.14 (local 1.35, 1.06, 1.03); in p 1.02 (local 0.92, 1.15).
Runner C's p100 repeats R0 25% slower on another machine; the p ladder is read within runner C.

## CatBoost (L1) cells

| cell | setting | status | wall s | learner s | overhead s | peak GB | above data, designs | fits / planned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | `n_jobs=1`, CatBoost 4 threads | completed (cold) | 3608.4 | 3170.0 | 438.4 | 3.29 | 6.4 | 500 / 500 |
| R1 tl4 | R1 under `thread_limit(4)` | completed (cold) | 3884.9 | 3243.8 | 641.1 | 3.24 | 6.4 | 500 / 500 |
| R1 jobs4 | `n_jobs=4`, CatBoost 1 thread | refused by the memory guard before any learner | - | - | - | - | - | - |
| R2 (p = 300) | as R1 | completed (cold) | 11,261.1 | 8604.9 | 2656.2 | 7.82 | 6.2 | 500 / 500 |

## Against the plan's thresholds

- Overhead: R0 399 s against max(2 min, 0.5 x R1 learner 3,170 s) = 1,585 s: pass (R1's own
  overhead 438 s; R2 2,656 s against 4,302 s). R0's 399 s against LTMLE's 42 s on X163's route
  is not one cause: 2.5 times the fits (500 against 200), 2.7 times the width (one-hot against
  codes), and about 1.4 times per fit per column, on another commit (`7fec4e78`); not profiled.
  Within SDR the p ladder shows overhead roughly proportional to width (132, 416 and 1,112 columns:
  113, 499 and 1,769 s).
- Growth: fitted n exponent 1.14 (line 1.3; local 1.35 between 10k and 30k), p exponent 1.02
  (line 1.5). `planned_fits` equals the counted fits in every cell (500).
- Memory: R0 and R1 are under the 3 GB line (1.85 GB warm, 2.13 GB cold above the data) and the
  8-copy line (5.6 warm median, 6.4). A straight line through the 100k and 300k cells gives 17.4 GB
  above the data at 1M x 100 (19.0 on maxima, about 16.4 on a power fit), over the 8 GB line; p20
  holds 8.4 designs (warm median), over the 8-copy line. Filed as
  [X164-F6](../../external-review/library-audit-2026-12-06/findings/X164-F6.md), major, owner
  X137 (serial), with X136 (`n_jobs`).
- Two parts, from a fit across the p ladder (not profiled): about 4.6 copies of the design plus
  about 0.40 GB at 100k that does not scale with p (0.40 + 4.6 x 0.333 = 1.92 GB at p100, 1.90
  measured). The fixed part sets the p20 breach; the width sets the 1M one. X163's LTMLE route held
  5.7 to 6.9 designs on integer codes, so the two are not comparable on width; whether LTMLE on
  one-hot data also breaches is open. X137's history-memory work (chokepoint 1) should take this
  route as a cell with F6's pass line.
- Memory guard: R1 jobs4 is refused at a predicted 28.3 GiB against a 12.4 GiB budget (the memory
  available), and the message says the shape lies outside the calibrated range (414 design
  columns, censoring), so the prediction is an extrapolation. From the serial cell, four workers
  might hold about 4 x 2.1 GB plus the data, about 10 GB (estimate; not measured: each worker also
  holds its own design and training rows). Not a finding (the plan's guard line covers only a
  refusal of a fit that completes in 15 GB with an explicit `max_memory_bytes`). Coverage gap:
  `n_jobs=4` is unmeasured at R1 on this route.
- Default library: not attempted at R1. Probe p06's 325.6 s at n = 2,000, 3 nodes, 5 folds
  suggests well over 4 h at R1 (inference). SDR joins X163-F10 (LTMLE default library, no
  cost statement; owner X138), which states its cost for the longitudinal routes.
