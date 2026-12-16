# X170 C1 calibration: the point walk's single-core rate

Measured 2026-12-16 on a 4-core cloud container, one BLAS thread, cleverly-tmle branch
`claude/project-thread-8jhxx3-x170` with S1 and S2, default `ContinuousSurvivalTMLE((0.5, 1.0, 2.0))`
(default Cox library), p = 10 covariates. `run_cal.sh` ran `x170_cal.py n p J` per cell;
`jobs.jsonl` reruns the 8,000-unit cell with `JOBS=2` and `JOBS=4`. `x170_phases.py` is the
profiler used to split phases; `c1_check.py` checks the price before the fit.

| n | J | kept times G | walk + final (s) | fit wall (s) | s per (n G J) |
| --- | --- | --- | --- | --- | --- |
| 2,000 | 2 | 742 | 2.9 | 7.1 | 0.98e-6 |
| 4,000 | 2 | 1,479 | 21.0 | 29.5 | 1.78e-6 |
| 6,000 | 2 | (earlier run, profile only) | | | 1.15e-6 |
| 8,000 | 2 | 2,978 | 73.0 | 96.1 | 1.53e-6 |
| 12,000 | 2 | 4,479 | 137.0 | 179.0 | 1.27e-6 |
| 4,000 | 1 | 922 | 4.0 | 10.4 | 1.08e-6 |

Mean 1.3e-6 (`_walk_cost.POINT_SECONDS`); spread factors (0.7, 1.5) cover the cells with
margin. The rate varies with the number of accepted steps and halvings (4,000 x 2 took 4 steps
and 7 halvings). Largest cell: 12,000 x 4,479 x 2 = 107.5 M cells (`POINT_CALIBRATED_CELLS`).

n_jobs at 8,000 x 2: walk 73.0 s (1 thread), 70.0 s (2), 69.5 s (4). No meaningful speedup, so
the price passes no `speedup`.
