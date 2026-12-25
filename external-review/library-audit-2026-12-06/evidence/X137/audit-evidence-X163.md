# Audit evidence from X163 (LTMLE end of study) for X137

Row X163 of the 2026-12-06 library audit, scale cells (plan section 4) on the audit harness.
Route `external-review/library-audit-2026-12-06/evidence/X137/X163-scale/ltmle_route.py:build`: `CausalStudy(...).estimate(RegimeContrast(always
vs never))` through `LongitudinalTreatment`, every setting at its default (10 folds, 5 nodes, 100
baseline covariates plus 10 time-varying per node, binary outcome, censoring, moderate overlap,
categoricals as codes). cleverly-tmle `7fec4e78`, 4 cloud cores, `n_jobs=1`, BLAS at one thread.
L0 is the instrumented near-free learner, so wall minus learner time is library overhead.
Warm medians of 3 repeats (R0) or one warm fit (ladders). Cells marked LOADED in the records ran
beside other work; R0's figure repeats within 10% on a quiet run (n100000 cell).

## L0 cells

| cell | n | p | wall s | learner s | overhead s | peak GB | peak above data, designs | fits / planned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R0 | 100,000 | 100 | 47.5 | 5.5 | 42.3 | 1.19 | 5.8 | 200 / 200 |
| n10000 | 10,000 | 100 | 3.2 | 0.7 | 2.5 | 0.56 | 6.9 | 200 / 200 |
| n30000 | 30,000 | 100 | 10.5 | 1.6 | 8.9 | 0.62 | 6.5 | 200 / 200 |
| n100000 | 100,000 | 100 | 43.5 | 4.9 | 38.6 | 1.22 | 6.1 | 200 / 200 |
| n300000 | 300,000 | 100 | 142.8 | 14.5 | 128.2 | 3.03 | 5.8 | 200 / 200 |
| p20 | 100,000 | 20 | 21.9 | 4.8 | 17.2 | 0.73 | 5.7 | 200 / 200 |
| p300 | 100,000 | 300 | 103.9 | 5.3 | 98.6 | 2.31 | 5.9 | 200 / 200 |

Overhead exponent in n: 1.18 overall, local 1.17, 1.22, 1.09 (largest rung 1.09). In p: 0.63
overall, local 0.48 and 0.88. "Designs" is the widest history design, 8 x n x (history width + 1)
bytes (125 MB at R0).

## Against the plan's thresholds

- Overhead at R0, 42 s: below the 2-minute major floor whatever R1's learner time turns out.
- Memory: 5.7 to 6.9 designs above the data, under the 8-copy line, 1.2 GB at R0 (the 3 GB line is above the input).
  Linear extrapolation of the n ladder to n = 1M, p = 100: about 7 GB above the data (5.8 x 1.25
  GB), about 9.4 GB whole process, under the 8 GB-above-input line but close to it.
- Growth: n exponent 1.09 at the largest rung (line 1.3); p exponent 0.88 (line 1.5).
- `planned_fits` equals the counted fits in every cell (200).

No threshold is crossed by the L0 cells.

## CatBoost (L1) and default cells

Run under the X163 runner brief (archived with the row, `archive/INDEX.md`) at cleverly-tmle `b90d68cc`, 4 cloud cores, BLAS at one
thread, CatBoost 500 iterations, none loaded. Records in `external-review/library-audit-2026-12-06/evidence/X137/X163-scale/ladder-A/` and
`ladder-B/` (moved from `rows/X163/` at the row's close; each record keeps the route path it ran
with). Warm medians of 3 repeats, except R2 (its 45-minute cold fit passed the 30-minute
warm limit, so one cold fit) and default (stopped at the 5 h budget). Memory is RSS, and PSS over
the process tree for `n_jobs=4`; GB is 10^9 bytes.

| cell | setting | status | wall s | learner s | overhead s | peak GB (max of all fits) | above data, designs | fits / planned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | `n_jobs=1`, CatBoost 4 threads | completed | 1306.5 | 1246.6 | 60.3 | 1.67 | 8.3 | 200 / 200 |
| R1 tl4 | R1 under `thread_limit(4)` | completed | 1328.3 | 1263.6 | 64.8 | 1.67 | 8.4 | 200 / 200 |
| R1 jobs4 | `n_jobs=4`, CatBoost 1 thread | completed | 1309.9 | 1288.1 | 21.7 | 3.36 | 21.8 | 200 / 200 |
| R2 (p = 300) | as R1 | completed (cold) | 2699.3 | 2615.2 | 84.1 | 3.23 | 8.2 | 200 / 200 |
| default | default `SuperLearner` everywhere | timed out at 18,000 s | - | - | - | 1.38 | - | - |

Against the plan's thresholds:

- Overhead: 60 s at R1 and 84 s at R2, far under max(2 min, 0.5 x 1,247 s). The R1 overhead is
  R0's 42 s plus 18 s, so the library adds little time around CatBoost.
- Threads: `thread_limit(4)` changes nothing (CatBoost already ran on 4 threads), and `n_jobs=4`
  with one-thread CatBoost gives the same wall time as one fit on 4 threads: no oversubscription,
  and no gain.
- Memory: R1 (8.3 designs), R1 tl4 (8.4) and R2 (8.2) cross the 8-copy line by 2% to 5% (every warm repeat of R1 is over 8; its cold fit read 7.5); 5.8
  designs are the library's copies (L0 above), the rest CatBoost's pool and model. `n_jobs=4`
  crosses the 8-copy line (21.8; 2.72 GB above the input, under the 3 GB line). Filed as
  [X163-F9](../../external-review/library-audit-2026-12-06/findings/X163-F9.md), major, owner
  X137 (serial; chokepoint 1 above) with X136 (`n_jobs`, as X150-F8).
- Usability of defaults: with CatBoost the route is usable (22 min at R1). With its default
  learners it is unusable (no fit within 5 h), and nothing states the cost before the fit runs:
  [X163-F10](../../external-review/library-audit-2026-12-06/findings/X163-F10.md), major, owner
  X138.

## Where the overhead goes (profile of R0, one cold fit, 55.6 s under cProfile)

| function | calls | cumulative s |
| --- | --- | --- |
| `LongitudinalData.covariate_history` | 140 | 23.6 |
| `numpy.nan_to_num` (inside history and design builders) | 317 | 15.3 |
| `numpy.hstack` | 180 | 9.7 |
| `sequential.outcome_design` | 100 | 16.6 |
| `data.history_design` | 40 | 8.6 |
| `sequential._retention_factor` | 5 | 8.7 |
| `_nuisance.fit_on_rows` (excluding the learner) | 200 | 9.1 |

The history is rebuilt for every (fold, regimen, node) and copied twice (`hstack`, then
`nan_to_num`), which is X137's chokepoint 1 measured at the audit's reference size: about half
of the R0 overhead with a free learner. With CatBoost the learner time dominates, so the share
falls, but the copies set the memory figures above.
