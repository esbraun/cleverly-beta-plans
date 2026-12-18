# X141 part 2: C2 results (times and peaks)

Run by a Sonnet runner from [brief-c2.md](brief-c2.md) on one 4-core cloud container, 12-18,
one thread everywhere. Baseline: main at f496e7150e. Candidate: cleverly-tmle eb3615903b
(frozen `claude/x141-p2-run`). Records: [c2/c2.jsonl](c2/c2.jsonl), 78 records, no error or
timeout (pushed from plans branch `claude/x141-p2-c2-records` at a182d333). The container
restarted once, at about 16:40Z, during the third pair of `arm-n100000-d3`; the runner reran
that pair from scratch, and the file holds the five complete pairs of every paired cell. Bars:
[plan.md](plan.md) section 6. Predictions recorded before the run:
[evidence/c2-predictions.json](evidence/c2-predictions.json).

Times are the fit's wall time; peaks are `VmHWM` and the high-water mark above the RSS at the
start of the fit (the harness's `peak_above_start`). Paired ratio = candidate / main within one
pair; five pairs, alternating order.

## Paired cells

| cell | ratios | median | bar | candidate VmHWM (main) | result |
| --- | --- | --- | --- | --- | --- |
| arm 2,000 x 3 | 0.58 0.62 0.49 0.63 0.58 | 0.578 | at most 1.10 | 0.28 GB (0.29) | pass |
| arm 8,000 x 3 | 0.32 0.34 0.35 0.34 0.34 | 0.337 | at most 1.10 | 0.30 GB (0.35) | pass |
| arm 30,000 x 3 (pilot) | 0.164 0.161 0.156 0.155 0.161 | 0.161 | at most 1.05 (spread: IQR 0.005, floor 0.05) | 0.47 GB (0.77) | pass |
| arm 100,000 x 3 | 0.134 0.146 0.137 0.133 0.136 | 0.136 | at most 0.5; VmHWM at most 1.5 GB | 0.69 GB (3.52) | pass |
| Shift policy 100,000 x 2 | 0.72 0.72 0.74 0.73 0.73 | 0.733 | at most 1.0; within the prediction | 0.58 GB (3.48) | pass |
| appendix 30,000 x 3, cache kept | 0.48 0.54 0.49 0.49 0.51 | 0.493 | at most 1.0 | 0.65 GB (0.79) | pass |
| appendix, cache forced off | uncached / cached medians 97.6 s / 73.5 s | 1.33 | at most 3 | 0.47 GB | pass |
| RieszLTMLE 30,000 x 3, two nodes | 0.20 0.20 0.22 0.24 0.20 | 0.203 | at most 1.0; within the prediction | 0.44 GB (0.77) | pass |

Main's own walls: 1.1 s, 4.8 s, 60 s, 430 to 509 s, 592 to 628 s, 148 to 158 s, 97 to 111 s.

## Large cells (candidate only)

| cell | wall | VmHWM | bar | result |
| --- | --- | --- | --- | --- |
| arm 400,000 x 3 | 569 s | 1.04 GB | completes within 3 h; under 8 GB; within the prediction | pass |
| arm 1,000,000 x 3 | 3,612 s | 1.93 GB | completes within 8 h; within the prediction | pass |
| arm 1,000,000 x 2 | 150 s | 1.20 GB | completes within 2 h | pass |

## Against the prediction

"Within the prediction": the measured peak above the data at most the prediction, and the
prediction at most `FACTOR` = 2.75 times the peak (the smallest peak of the cell's runs).

| cell | largest peak above data | predicted | predicted / peak | within |
| --- | --- | --- | --- | --- |
| arm 30,000 x 3 | 184.6 MiB | 285.4 MiB | 1.55 to 1.59 | yes |
| arm 100,000 x 3 | 394.0 MiB | 583.5 MiB | 1.48 to 1.54 | yes |
| arm 400,000 x 3 | 733.5 MiB | 1,261.8 MiB | 1.72 | yes (bar) |
| arm 1,000,000 x 3 | 1,528.5 MiB | 3,122.4 MiB | 2.04 | yes (bar) |
| arm 1,000,000 x 2 | 841.2 MiB | 1,486.3 MiB | 1.77 | yes |
| Shift policy 100,000 x 2 | 315.4 MiB | 398.4 MiB | 1.26 to 1.28 | yes (bar) |
| appendix, cache kept | 390.4 MiB | 958.9 MiB | 2.46 to 2.53 | yes |
| RieszLTMLE 30,000 x 3 | 186.4 MiB | 260.5 MiB | 1.40 | yes (bar) |
| arm 2,000 x 3 | 14.1 MiB | 102.6 MiB | 7.3 | over-predicts; no bar |
| arm 8,000 x 3 | 30.4 MiB | 128.2 MiB | 4.2 | over-predicts; no bar |
| appendix, cache forced off | 218.7 MiB | 958.9 MiB | 4.4 | over-predicts; no bar |

No cell exceeded its prediction. At 2,000 and 8,000 rows the guard's fixed term (about 71 MiB)
and the 8 MiB program reserve dominate a small peak, so the prediction is several times the
peak; such fits are tiny and no bar applies there. With the cache forced off the fit holds less
than the guard counts, because the guard assumes the cache the default keeps.

## Deviations from the plan

- The records carry no per-stage `n_columns` and no HiGHS thread count; the harness recorded
  the BLAS thread variables (all 1). The column counts are the plan's (section 6 table), fixed by
  the cells' dictionaries.

## Verdict

C2 passes: every bar of plan section 6 is met. At 100,000 x 3 the fit is 7.3 times faster
and its peak falls from 3.5 GB to 0.69 GB; 1,000,000 x 3 (main runs out of memory already at 400,000 x 3, plan section 6) completes in
an hour at 1.9 GB.
