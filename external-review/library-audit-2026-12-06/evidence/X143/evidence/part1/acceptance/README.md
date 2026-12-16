# X143 part 1 acceptance measurements (plan section 3)

Run 2026-12-07 11:12-12:27 UTC on one 4-core cloud machine with nothing else running, one BLAS
and OpenMP thread. Baseline is cleverly-tmle `4e57880a` (through `PYTHONPATH`), candidate is
`claude/project-thread-1qxgmk` at `50e0494d`. `run.sh` is the exact driver. Harness cells
(`records/`) give each fit's wall time, with the cold first fit included. Peaks are the harness's
process RSS. `marginal-g2.jsonl` comes from the X176 probe `p02_scale.py`. Paired cells
alternate baseline and candidate.

| cell | baseline | candidate | acceptance | verdict |
| --- | --- | --- | --- | --- |
| `X175-R0-calibration-k1`, 100k x 100 | stopped at 13 GB, 449 s (audit) | median 6.7 s, peak 1.25 GB | completes; peak at most 1.29 + 0.5 GB; wall at most 60 s | pass |
| same, k = 5 | not run | median 9.0 s (1.35x k = 1), peak 1.25 GB | peak within 0.2 GB of k = 1; wall at most 1.5x | pass |
| `X175-R0-simulated`, three pairs | medians 54.6, 57.1, 53.8 s; peak 1.29 GB | medians 51.9, 52.5, 56.0 s; peak 1.29 GB | paired wall and peak ratios in 0.9 to 1.1 | pass (wall 0.92 to 1.04, peak 1.00) |
| calibration control, 10k x 100, k = 3, three pairs | median 69 s, peak 1.71 to 1.77 GB | median 3.3 s, peak 0.56 to 0.60 GB | candidate wall not above baseline + 0.5 s | pass |
| X176 `marginal_g2`, n = 10k, three pairs | 194.5, 186.5, 202.8 s; peak 0.40 GB | 63.4, 73.3, 69.8 s; peak 0.39 GB | wall at most 0.5x; peak not above baseline | pass (0.33 to 0.39x) |
| same, n = 30k | audit measure | 195 s, peak 0.61 GB | reading | - |
| same, n = 100k | censored (about 12.6 h extrapolated) | 787 s, peak 1.37 GB | under 1 h; peak at most 3 GB | pass |
| quantile control, 8000 x 20, tau 0.1 / 0.5 / 0.9, three reps | `QuantileRegressor(highs)` 3.74 / 3.91 / 3.76 s | `_LinearQuantile` 0.21 / 0.15 / 0.21 s, dual path every fit | candidate wall not above baseline | pass |

At 100k the `marginal_g2` time is the default boosted mean and quantile candidates
(`HistGradientBoostingRegressor`). That cost is linear in n and belongs to the learners, not to
the bound; the linear quantile fits take under 2 s of a 10k run.

The 1M x 500 confirmation reading (plan section 3, candidate only) is not run here. One float64
design at that size is 4 GB, and the fit holds several copies, so it does not fit this 15 GB
machine. It is a reading for a larger machine and no acceptance check depends on it.
