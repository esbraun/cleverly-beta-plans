# R mid · Continuous-time longitudinal visits

**Partial replay of X171-F5, F6 and F8.** The expensive exact-time call warned before training and named the target change. At 500 people the 80 MB walk discarded every block between passes and returned all 24 estimate and variance pairs unchanged. At 10,000 people both nuisance probes reached their declared stop. No new finding. The 100,000-person walk and the large nuisance-memory comparison remain unverified.

## Sources and controls

[Brief](briefs/R-res-mid.md#L117-L119) · [inventory](R-scale.md#L118-L120) · [driver](probes/R/res_mid_fixed.py#L203-L273) · [environment](runs/wave-rmid-visits-a.txt) · [control](runs/R-res-mid/check-rmid-visits-a.jsonl). Wave `rmid-visits-a` through `4971867aaff` used plans `251857bbd2d5599d0267abddac1e5afbc23a1aac` and library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The coordinator verified 11 transfers. The preflight identifies four harness files at `1ca15c3b195c08bf4dbd2c10f4dee542cc291330` and the following X171 sources.

- [p09 scale cell](https://github.com/esbraun/cleverly-beta-plans/blob/6be4b1c572abcf3934aeef1783d6c581fbd01fdf/rows/X171/probes/p09_scale_cell.py), blob `45976550cbd529c8b10aa0953ae93aea44475391`.
- [p14 nuisance phase](https://github.com/esbraun/cleverly-beta-plans/blob/6be4b1c572abcf3934aeef1783d6c581fbd01fdf/rows/X171/probes/p14_nuisance_phase.py), blob `59e0ce4e5ba1ba76815e890cbb76cb3db5a1d534`.

Debian 12, eight CPUs, 31 GiB reported, no swap, Python 3.13.18, cleverly 0.2.11, six one-thread settings and three native pools each at one. The planted nine-design increase read 8.999512 designs and all three Newton entries registered. All ten status files and GNU exits were zero, with completion markers, live samplers and empty stderr. Warnings were captured on stdout. No sampled child processes or more than three OS threads. The control took 6.15 s of 90 and peaked at 408,608 KiB (418,414,592 bytes).

The [study engine](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/continuous_time_longitudinal.py#L402-L414) used default learners, ten cross-fitting folds, random state 0, regimes always and never, two causes and horizons 10, 20 and 30. All tasks drew the continuous-time law with seed 20261210. Width p includes baseline W1 and W2 and time-varying L. At p = 100 the probes added 97 baseline noise columns with seed 1, AR coefficient 0.5 and the first 29 thresholded to binary. The day variants set `resolution=1` on the same draw. The historical `sample_day` law changes the event process and was excluded. Frame assembly issued a pandas fragmentation warning in each p = 100 task.

## X171-F5 · Advance cost disclosure

[Historical F5](../library-audit-2026-12-06/findings/X171-F5.md) at `4b50873d` concerned missing advance pricing and a usable alternative. The old continuous n = 500, 1,000, 2,000 and 4,000 fits used grids of 981, 1,943, 3,866 and 7,751. The ten days at R0 were extrapolated. Intrinsic growth with units times distinct times was already documented.

At n = 100,000 and p = 100, each [price](runs/R-res-mid/ctprice.jsonl#L7) and [day variant](runs/R-res-mid/dayprice.jsonl#L7) gives the following node rows **for each regime**, in order 0 through 7. The walked cells are rows times the indicated common grid, summed within a regime.

| Resolution | Rows by node, always and never | Times | Cells per regime | Planned retention | Predicted peak bytes |
|---|---|---:|---:|---|---:|
| Exact | 100000, 65098, 37991, 19107, 8387, 3203, 1071, 317 | 196,654 | 46,247,907,796 | Zero at every node | 1,863,437,072 |
| 1 | 100000, 64302, 36563, 17493, 7114, 2465, 700, 168 | 30 | 6,864,150 | Whole at every node | 1,711,085,952 |

Both previews returned **330 as an upper count**. With one distinct positive cap of seven and ten folds, [the count](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/longitudinal.py#L2003-L2079) includes up to 50 cap-specific fits (two hazards, visit, censoring and treatment per fold) and 280 continuations (two regimes × seven nodes × two causes × ten folds). Neither run measured actual fits. Both stopped on entry to the first `_Fit._fit_cap`.

The walk prices sit in serial work at speedup 1, with null `default_core_hours`. The [documented rates](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-longitudinal.md#L366-L383) are 9.1 microseconds per cell plus 6.4 for a rebuilt cell. These reproduce the two prices for both regimes combined.

- **Exact.** 1,433,685 core seconds [1,003,580, 2,150,528], explicitly extrapolated. Preview was quiet. Fit issued one [CostWarning](runs/R-res-mid/ctprice.jsonl#L11) before training, about 400 core-hours [280, 600], 12–25 days at one core. It named the cells, retention and memory, offered width 0.25 with 120 times and a 15-minute walk on these settings, disclosed the changed estimand and mentioned fewer or earlier targets and calibrated parallelism. The [offer](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/longitudinal.py#L2120-L2144) varies grid size using the existing layout. A fresh width-0.25 fit was never timed.
- **Resolution 1.** 124.93 core seconds [87.45, 187.39] for the walk. No cost warning. Both preview and fit warned that 1,341 units changed treatment within a cell and 1,702 visits fell in the event cell. The grid keeps the last visit in a cell, with its treatment acting from the cell end, and drops a visit tied with death. Strict mode can refuse the treatment changes. This is a separate grid from the width-0.25 suggestion.

The two stops establish disclosure and reachability only. Neither walk time, overall learner time, full peak nor a twofold price error can be inferred from these calls. The smaller completed calls did not record separate walk prices.

## X171-F6 · Matched budget and resolution controls

[Historical F6](../library-audit-2026-12-06/findings/X171-F6.md) concerned the old uncapped share of free memory. At 4,000 it reported a peak of 7,688 in the archived RSS units. The R0 cache size was inferred. The [current default](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/_memory.py#L1173-L1203) uses the smaller of 75% available and 2 GiB subject to the streamed working set. [Residency](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/_memory.py#L941-L964) uses a 1.15 allocator margin. The default small calls all fit whole and do not stress the ceiling.

Each p09 fit at p = 3 logged the same layout decision twice, during preview inside fit and subsequent cap preparation. Null residency means whole. Zero means rebuild without retaining blocks. Fit wall and the archived sum of selected learner-fit calls are rounded seconds. The latter wraps Cox, stratified Nelson–Aalen and sklearn logistic fit methods. It does not establish a complete learner interval union or an isolated walk clock.

| Case | Input rows | Grid | Caps always / never | Streamed / whole bytes | Selected | Fit wall / learner calls s |
|---|---:|---:|---|---:|---|---:|
| [ct500](runs/R-res-mid/ct500.jsonl) | 1,181 | 981 | 3 / 4 | 74,916,908 / 172,955,408 | Whole | 21.2 / 3.1 |
| [low500](runs/R-res-mid/low500.jsonl) | 1,181 | 981 | 3 / 4 | 74,916,908 / 172,955,408 | 0 of 6 | 35.4 / 3.1 |
| [day500](runs/R-res-mid/day500.jsonl) | 1,181 | 30 | 3 / 3 | 22,684,464 / 22,492,464 | Whole | 6.9 / 2.3 |
| [ct1000](runs/R-res-mid/ct1000.jsonl) | 2,332 | 1,943 | 4 / 4 | 115,090,648 / 537,711,504 | Whole | 55.1 / 3.5 |
| [day1000](runs/R-res-mid/day1000.jsonl) | 2,332 | 30 | 3 / 4 | 39,544,384 / 39,160,384 | Whole | 14.3 / 4.1 |

At 500, 80,000,000 bytes admitted streaming. The **24 keys, estimates and variance strings match exactly** against automatic memory, including 12 risks, six differences and six ratios. Both recorded four warnings including monotone Cox likelihood and beyond-cap shares 0.099 and 0.065. Day500 had seven warnings including six changed-treatment units, ten dropped visits, Cox separation warnings and beyond-cap shares 0.105 and 0.132. All 500-person labels were experimental. At 1,000, exact warned of 0.065 beyond the never cap. Day1000 warned of 18 changed-treatment units and 26 dropped visits. Both 1,000-person calls returned 24 keys and a mixture of supported and experimental labels. The logs give aggregate label sets only.

[Coarsening](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-longitudinal.md#L385-L415) affects the process, fitted caps and estimates. For example, the 500-person cause 1 risk difference at 30 changed from −0.246049 to −0.220759. Agreement across time scales is not required. No sampling or per-key support verdict follows. The original 2,000-person 400 MB pair, 4,000-person walk, historical day-law series, parallel variants and full R0/R1 calls remain outside this packet.

## X171-F8 · Nuisance phase

[Historical F8](../library-audit-2026-12-06/findings/X171-F8.md) reported 300.9, 658.5 and 2,070.9 added RSS units at 10k, 30k and 100k. Its major rating rested on a 1M extrapolation over 8 GB. The old 100k rise stayed below 3 GB, and the old design multiple stayed below eight. The p14 labels for RSS use MiB, while frame and predicted MB use decimal units.

At 10,000 people both p14 cells used 23,568 visit rows. The narrower variant retained the first 47 of the 97 generated noise columns **after** thresholding, preserving their types. Both completed caps 5 and 6, then reached [default_cutoff](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/longitudinal.py#L2264-L2292) exactly once. Neither hit the continuation sentinel. Each issued the extrapolated 3.6 core-hour walk warning [2.5, 5.4], 19,670 times, 460,592,720 and 462,559,720 cells by regime, at least 11% retention and a 1.74 GiB planned peak. That walk was excluded from both observations.

| Case | Frame bytes | Historical design bytes | Largest observed treatment input, 179 distinct shapes each | Streamed / whole prediction bytes | Wall to stop s |
|---|---:|---:|---|---:|---:|
| [nu100](runs/R-res-mid/nu100.jsonl) | 19,797,252 | 39,405,696 | 23,516 × 205 | 359,348,336 / 47,569,066,448 | 777.7 |
| [nu50](runs/R-res-mid/nu50.jsonl) | 10,370,052 | 20,551,296 | 23,516 × 105 | 321,722,736 / 47,550,253,648 | 375.6 |

The historical denominator uses all visits × (2(p + 4) + 1) × 8. The sampled rises below are about 3.90 and 4.36 such designs, or 7.76 and 8.65 frames. The narrower case exceeds eight frames only. The shape hook records returned treatment matrices and does not count live copies. The [memory model](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-longitudinal.md#L428-L449) has a separate nuisance term. The archived spy gives streamed and whole predictions for the fit, so these two lower observed rises cannot validate the nuisance term in isolation. Neither larger n, a 1M projection nor the historical three-size closure test is available.

## Process and phase readings

Process seconds include startup and data assembly. RSS and PSS are bytes except GNU KiB. The driver records `peak_self` before process exit. The [day500 GNU peak](runs/R-res-mid/day500.time) reached 290,758,656 bytes, slightly above that reading. The fit increment uses sampled fit peak less fit entry. For the five small fits and two p14 probes, fit entry immediately follows data preparation. For the two preflights a separate plan lies between them. The p09 frame and design byte denominators were not recorded.

| Task | Process s / cap | GNU peak KiB | Driver peak_self bytes | Fit entry RSS | Sampled fit RSS / PSS peaks | Above fit entry | Samples |
|---|---:|---:|---:|---:|---:|---:|---:|
| ctprice | 9.03 / 150 | 957,404 | 980,381,696 | 557,404,160 | 962,420,736 / 940,269,568 | 405,016,576 | 16 |
| dayprice | 9.09 / 150 | 956,020 | 978,964,480 | 554,885,120 | 939,692,032 / 943,177,728 | 384,806,912 | 13 |
| ct500 | 26.73 / 150 | 410,364 | 420,212,736 | 271,945,728 | 420,212,736 / 416,899,072 | 148,267,008 | 334 |
| low500 | 40.76 / 180 | 319,888 | 327,565,312 | 272,232,448 | 325,947,392 / 322,721,792 | 53,714,944 | 589 |
| day500 | 12.51 / 210 | 283,944 | 290,099,200 | 272,785,408 | 289,792,000 / 286,675,968 | 17,006,592 | 90 |
| ct1000 | 60.57 / 300 | 787,708 | 806,612,992 | 271,130,624 | 780,165,120 / 776,958,976 | 509,034,496 | 943 |
| day1000 | 19.90 / 240 | 291,856 | 298,860,544 | 272,179,200 | 298,639,360 / 295,612,416 | 26,460,160 | 213 |
| nu100 | 783.32 / 990 | 438,940 | 449,474,560 | 295,829,504 | 449,474,560 / 446,287,872 | 153,645,056 | 13,468 |
| nu50 | 381.00 / 840 | 368,284 | 377,122,816 | 287,014,912 | 376,713,216 / 373,401,600 | 89,698,304 | 6,572 |

After-data RSS was 553,095,168 and 552,890,368 for ctprice and dayprice, giving fit-phase increases of 409,325,568 and 386,801,664. Available memory at fit entry exceeded 32.4 billion bytes in every task. The [sampler](probes/R/res_mid.py#L33-L55) records maxima about every 50 ms. Dayprice reports a slightly higher PSS than RSS maximum, so avoid interpreting these as a synchronized memory decomposition. All five completed fit increments stayed below their selected predictions. The 80 MB setting budgets working arrays, and the interpreter alone already exceeded it. These single cold observations cannot establish growth, speedup, warm time, precise copy counts or large-input feasibility.
