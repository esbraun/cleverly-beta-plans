# X136 audit evidence from X151 (point sampling designs)

X151 measured the point TMLE on each sampling design with the X145 harness on cleverly-tmle
`7fec4e78`, 4 cloud cores, about 15 GB. Data: the harness point law at p = 100 (355 design
columns). Route: `rows/X151/probes/sampling_route.py` (designs `weights`, `cluster`,
`two_phase_declared`, `two_phase_fitted`, `case_control`, `replicate_brr`, `replicate_jk1`),
learner L0, cross-fitted ATE. Figures are warm medians of 3. Cells marked LOADED in the harness
log ran beside another job on the same machine; their times are upper bounds.

## Chokepoints in scope

No X136 chokepoint is specific to these designs. The design code (weights, the cluster curve
sums, the two-phase tilt and its phase-one regression, the case-control rescaling, the replicate
variance) adds at most a few seconds over the plain weighted fit at 100k x 100, and its memory
stays under one design copy.

## R0 (100k x 100, L0)

| design | wall s | learner s | overhead s | peak GB (baseline) | fits / planned |
| --- | --- | --- | --- | --- | --- |
| weights | 7.1 | 1.0 | 6.2 | 1.34 (0.98) | 20 / 20 |
| cluster (2,000 clusters) | 7.2 | 1.0 | 6.3 | 1.34 (0.71) | 20 / 20 |
| case-control | 7.1 | 1.0 | 6.1 | 1.34 (1.05) | 20 / 20 |
| two-phase, pi declared | 12.2 | 1.4 | 10.8 | 1.42 (0.81) | 60 / at most 70 |
| two-phase, pi fitted | 13.3 | 1.6 | 11.6 | 1.42 (0.82) | 70 / at most 80 |
| replicate BRR, linearized | 2.3 | 0.1 | 2.2 | 1.46 (1.22) | 6 / 6 |
| replicate JK1, linearized | 7.0 | 0.9 | 6.1 | 1.56 (0.98) | 30 / 30 |

The design (X, 100k x 355 float64) is 0.28 GB; every peak is within 0.7 GB (2.5 designs) of
its baseline. `planned_fits` is exact where it says so; on two-phase it reports an upper bound
(`exact=False`), and the counted fits fall inside it.

## Replicate refit route at R0 (findings review 1)

`rows/X151/review-probes/refit.py 100000 100 100`: JK1 with 100 PSUs and 100 replicate columns,
p = 100, in sample, GLM learners (linear outcome by arm, logistic treatment), cleverly-tmle
`7fec4e78`, one run, not a warm median. `replicate_variance="refit"`: 122.9 s wall, peak RSS
1.05 GB for the process (linearized and refit runs together), `planned_fits` "at most 303", SE
0.00652 against 0.00649 linearized. Pass: no threshold near; the refit route costs about one point
fit per replicate column, as planned.

The BRR R0 cell in the table above is cross-fitted with `strata=`, so it ran on 2 PSU-balanced
folds rather than the default (X151-F9); its 2.3 s and 6 fits are those of a 2-fold fit, not
comparable to the 10-fold cells.

## Ladders (L0, overhead exponent, wall minus learner)

| design | n slope 10k to 300k (largest rung) | p slope 20 to 300 (largest rung) | peak at n = 300k |
| --- | --- | --- | --- |
| cluster | 1.15 (1.05) | 1.00 (1.05) | 3.32 GB, 1.8 GB above baseline (2.1 designs) |
| replicate JK1 | 1.18 (1.01) | 0.98 (1.01) | 4.03 GB, 1.7 GB above baseline |
| two-phase, pi fitted | 1.25 (1.23 on the rerun) | 1.10 (1.37) | 3.65 GB, 1.8 GB above baseline |
| weights | 1.25 (1.19 on the rerun) | 1.09 (1.35) | 3.31 GB, 1.8 GB above baseline |

The p slopes stay under the 1.5 threshold, and every n slope under 1.3. The first ladder read
largest-rung n slopes of 1.39 (two-phase) and 1.31 (weights) while the composition fuzzer shared
the machine; a rerun of their 100k and 300k rungs read 1.23 and 1.19 (overhead 13.7 to 53.1 s and
7.1 to 26.4 s; the 300k cells still marked LOADED, so these are upper bounds). The rerun imported
cleverly-tmle `7fec4e78` plus the X151-F2 replicate-type check, which touches neither route.
Peak memory at n = 300k sits about 1.8 GB above baseline (2.1 copies of the 0.85 GB design);
linear extrapolation gives about 6 GB above baseline at n = 1M, under the 8 GB threshold.

## Not X136 chokepoints

- Overhead at R0 is 6 to 12 s against a learner time of 1 to 2 s with L0; with CatBoost (R1) the
  same overhead is a small share. No threshold is near.
