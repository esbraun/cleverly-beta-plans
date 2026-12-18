# X142 part G1 measurements (plan rev 3.1, Part G1)

Idle 4-core cloud machine, 2026-12-18, `OMP_NUM_THREADS=1`, nothing else running. Base = G2 head
(`claude/x142-g2` 341b650f); head = `claude/x142-g1` ebe6599b.

## Kernel cells (`run.sh`, `cov.py` from ../G2, `cells.jsonl`)

```
mem 20000x50:   peak 14.09 -> 14.09; global stat and p equal; local = same three values, points 1 and 3 swapped
mem 40000x100:  peak  9.19 ->  9.19; global equal; local points 1 and 3 swapped
mem 100000x100: peak  8.24 ->  6.21; global equal; local equal
mem 300000x100: peak  8.22 ->  5.08; global equal; local points 1 and 3 swapped
setup (1 draw) 100k x 100: base s [8.06, 8.27, 8.97] head [6.94, 6.86, 7.01]; head/base 0.83
small 10k x 20, 199 draws: head/base 1.02 (0.44 s)
```

- Peak at 100k x 100 and 300k x 100: 6.21 and 5.08 designs. Gate: at most 6.5. Pass.
- 20k x 50 and 40k x 100: unchanged (the spline basis dominates there). Gate: no regression. Pass.
- The global statistic and p-value are bit-equal in every cell. The local tests read the same
  three rows; the sign rule fixes which end is "point 1", so on three of four cells points 1
  and 3 trade places (the old SVD's sign was arbitrary).
- 1M x 100 was not run (the baseline's full SVD holds U, n x p, plus the standardized copy).
- Extrapolation to 1M x 500 (recorded, not run): G1's own arrays are the Gram (p^2 = 2 MB), one
  standardized block (BLOCK_ROWS x p = 33 MB) and the score vector (8 MB). The baseline held a
  standardized copy (4 GB) and U (4 GB). The coverage test's peak at 1M x 500 is then the
  projection's Q (about 4 designs, n c with c the spline basis width) plus the design: G1
  removes 2 designs (8 GB) at that size. Time: the Gram is n p^2 = 2.5e11 flops in BLAS-3
  blocks, against the SVD's n p^2 plus its U.

## Study replay

`replay.py` from ../G2 at 3 replicates (21 keys) on base and head (`replay-x142g*.jsonl`):
every global p-value, statistic, flag and row is equal. Only the local p-values move (on
Q-drop 0 and 1, Q-ok 1) and the timings. The committed rows of `learner_assessment_dose` and
`learner_assessment_longitudinal` carry no local value, and the local tests never flag, so no
committed row of those studies moves.

`learner_assessment_dose_supplement` (the declared supplement, all 1,200 keys, `--jobs 4`, 8
minutes) on head: every one of the 1,000 replayed keys matches its committed rows (0 misses,
`supplement-replay-g1.csv`). The registered local rates move (`supplement-summary-g1.csv`
against `supplement-summary-main.csv`):

| reading | main | G1 |
| --- | --- | --- |
| Q-ok n 1000 local_pvalue_1 | 2 (0.010) | 5 (0.025) |
| Q-ok n 1000 local_pvalue_2 | 5 (0.025) | 4 (0.020) |
| Q-ok n 1000 local_pvalue_3 | 4 (0.020) | 1 (0.005) |
| Q-drop n 1000 local_pvalue_1 | 113 (0.565) | 111 (0.555) |
| Q-drop n 1000 local_pvalue_2 | 121 (0.605) | 121 (0.605) |
| Q-drop n 1000 local_pvalue_3 | 115 (0.575) | 117 (0.585) |
| Q-ok n 4000 local_pvalue_1 | 48 (0.240) | 45 (0.225) |
| Q-ok n 4000 local_pvalue_2 | 48 (0.240) | 46 (0.230) |
| Q-ok n 4000 local_pvalue_3 | 42 (0.210) | 45 (0.225) |

Every other summary line is equal. Since registered numbers move, the supplement regenerates in
G1's PR (plan: design review, then a runner). This run was a replay on a working copy and is not
the registered run.
