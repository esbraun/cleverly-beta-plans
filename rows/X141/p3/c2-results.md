# X141 part 3: C2 results

The runner (brief `brief-c2.md`) ran every step without an error. Its records are on plans #1705
(`rows/X141/p3/c2/`, `c2.jsonl` with 53 lines, `r0.tar.gz`). The candidate is cleverly-tmle
`727b72c5` and main is `a1c65ead94`. The machine had 4 cores and one thread per library. Each
paired cell ran 5 times per commit; the medians are below.

## Prefix-phase increments (trace mode; bars in `c2-predictions.md`)

| cell | node | candidate | its prediction (`P_run`) | main | main's prediction | main read / predicted | candidate / main |
| --- | --- | --- | --- | --- | --- | --- | --- |
| k4-n30000 | 2 | 197 MB | 222 | 298 | 374 | 0.80 | 0.66 |
| k4-n30000 | 3 | 271 | 295 | 407 | 481 | 0.85 | 0.67 |
| k8-n30000 | 2 | 623 | 697 | 1,858 | 2,361 | 0.79 | 0.34 |
| k8-n30000 | 3 | 857 | 926 | 2,467 | 2,967 | 0.83 | 0.35 |
| k4-n100000 | 2 | 656 | 739 | 995 | 1,246 | 0.80 | 0.66 |
| k4-n100000 | 3 | 904 | 982 | 1,358 | 1,604 | 0.85 | 0.67 |
| k8-n100000 | 2 | 2,081 | 2,323 | 6,213 | 7,870 | 0.79 | 0.33 |
| k8-n100000 | 3 | 2,862 | 3,087 | 8,252 | 9,891 | 0.83 | 0.35 |

All three bars pass:

- Every candidate increment is at or below its prediction.
- Main reads within 0.79 to 0.85 of its prediction, inside the band of 0.7 to 1.3.
- The candidate is below main at every node. The measured ratios (0.66/0.67 at k = 4, 0.33 to 0.35 at k = 8) match the amended predictions (0.59/0.61 and 0.30/0.31) and the 5k probe (0.66 and 0.35).

## Whole fit (time mode; peak above the start)

| cell | candidate time | main time | candidate peak | main peak | guard prediction | prediction / peak |
| --- | --- | --- | --- | --- | --- | --- |
| k4-n30000 | 15.7 s | 16.0 s | 0.51 GB | 0.70 GB | 0.72 GB | 1.41 |
| k8-n30000 | 35.1 s | 42.1 s | 1.33 GB | 3.37 GB | 1.80 GB | 1.35 |
| k4-n100000 | 57.7 s | 60.2 s | 1.59 GB | 2.19 GB | 2.34 GB | 1.47 |
| k8-n100000 | 149.4 s | 176.2 s | 4.30 GB | 11.11 GB | 5.95 GB | 1.38 |
| k8-n300000 | 579 s | not run | 12.73 GB | | 17.81 GB | 1.40 |
| k4-n300000-K2 | 49 s | not run | 2.43 GB | | 3.45 GB | 1.42 |
| k4-n1000000-K2 | 210 s | not run | 7.98 GB | | 11.46 GB | 1.44 |

- Every guard prediction lies between the peak and twice the peak; the factor stated is 2.
- The 1M cell ran because its gate held: the k4-n300000-K2 peak times 10/3 is 8.1 GB, below 13 GB.
- The candidate's whole-fit peak is 0.39 of main's at k = 8 and 0.73 of main's at k = 4.
- The candidate's time is 0.83 to 0.98 of main's.

## R0 (100k × 100, no censoring, L0 learners, three runs per commit)

| route | candidate | main | ratio | bar |
| --- | --- | --- | --- | --- |
| blip, time per fit (median of 12 fits) | 87.2 s | 84.6 s | 1.03 | [0.9, 1.1]: pass |
| blip, peak RSS | 1.90 GB | 1.90 GB | 1.00 | within 5%: pass |
| SNMM, time per fit | 61.0 s | 60.6 s | 1.01 | pass |
| SNMM, peak RSS | 1.24 GB | 1.24 GB | 1.00 | pass |

Nit n3 is settled. On the same spec, SNMM runs 35 s with a peak of 1.91 GB at `7f92b9e2` (#1073), and 61 s with a peak of 1.25 GB at `f1be1d38` (#1206) and later. Learner time is the same on both (6.9 s); the overhead outside the learners grew from 28 s to 54 s. So X165's 33 s figure predates #1140 (X137 part 3 / X165-F11), which gathers history rows block by block; its stated cost of 1.5 to 1.8 times (`structural.py` docstring, structural-dynamic-effects.md) covers the 1.74 times measured here (X142 confirmed, 2026-12-18). Nothing to fix. The docs quote 61 s, the current code.

## Docs

cleverly-tmle `claude/x141-p3` cf33e1d954 adds the measured times:

- the blip projection's Memory: the table above and the R0 time;
- the structural nested mean's Memory: the R0 time.
