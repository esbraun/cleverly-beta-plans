# X359: review of the study design before the third projection-methods run

**Verdict: queue as is, after the repairs below.** 0 blockers left. An [independent reading of the study edits](https://github.com/esbraun/cleverly-beta-plans/blob/778c3c1b/rows/X359/independent-review-study.md) found 1 blocker, 2 majors and 1 minor; all are repaired. No size, seed, margin, gate or law moved.

Read at cleverly-tmle `claude/project-thread-xzw3bv`. Probes and scripts: `evidence-build-review/` (`joint.py`, `diag_v.py`, `rungs_s.py`, `known_pilot.py`). No probe reads a stream of the declared run, except 25 `ctmle_points_4k` draws that were already published.

| gated cell | size | reading of the one-pass fit | pass probability |
| --- | --- | --- | --- |
| `dr_known_4k`, two calibration arms | 5,600 | SE ratio 0.982 and 0.992, 10,000 draws, coverage 0.943 and 0.946 | 0.993 together, pilot error counted |
| `dr_known_three_4k`, three calibration arms | 5,600 | 0.989, 0.975, 0.984, 10,000 draws, coverage 0.948 to 0.952 | 0.965 together |
| `inflated_se` control on `W` | 5,600 | 1.240, 99% lower end 1.21 against 1.07 | above 0.9999 |
| `shrunken_se` and wrong-outcome controls | as registered | unchanged by the fit | above 0.9999 |
| `dr_glm_4k` intercept, conservative | 17,600 | 1.162 (SE 0.011), 5,000 draws, gate 1.07 | above 0.9999 |
| `dr_glm_4k` slope, valid | 17,600 | 1.001 (0.010) | above 0.9999 |
| bias rows of `dr_known_4k` and `dr_both_4k` | 2,400 and 5,600 | at most 0.02 SD (0.026) against 0.25 | above 0.9999 |
| slow rungs, first order | 1,000 | smallest -0.55 SD at 4,000 rows | above 0.9999 |
| growth, intercept and slope | 1,000 a rung | 0.70 and 0.32 SD (2,400 and 1,000 draws) | above 0.9999 and 0.998 |
| `ctmle_points_4k` | 2,400 | the first run's rows to the last bit on 25 draws | same rows as the passed run |
| primary | 2,400 | coverage 0.945 against 0.90 | above 0.9999 |

(Superseded: see "After the last readings", 0.932.) All together: at least 0.955, by the sum of the misses ([joint.txt](evidence-build-review/joint.txt)). `test_the_third_run_passes_as_a_whole` computes it and requires 0.90.

## Findings

1. **Should-fix, fixed.** A control read `std_error`, which refuses when the interval is withheld. Pilot draw 1766 has a row at V = 5.74 with weight 75 that alone decides two coefficients. The library withholds that interval, rightly, and the study stopped with an exception. A declared run of 5,600 draws had a real chance of stopping the same way. The control now reads `plugin_std_error`, as every replicate row does, so the draw stays in the study and its rows count. A test fits that draw.
2. **Should-fix, fixed.** The plan asks the design test for the joint pass probability from probes of the new code. Only the new group had one. At first the slope's growth cell was uncertain (0.93 on 460 draws of the two rungs), so the probes were enlarged at the same sizes. The study docstrings also said that the second run was "this run".
3. **Note.** The pilot interval of the `V` arm, 0.957 to 0.993, excludes 1. The study's rule then asks for a diagnosis before the declaration. The same fit on fresh draws reads 0.974 and 0.968 (`V`, `W`) at 2,000 rows, 0.975 and 0.984 at 4,000, and 0.989 and 0.989 at 16,000 (SE 0.007 to 0.010). The shortfall shrinks with the rows and the interval at 16,000 contains 1. An implementation written for the review from the equations gives the same estimates and curves to 1e-9 standard errors, so no part of the curve is missing. A finite-sample shortfall of about 2.5% is the plausible reading. It lies inside the band of 0.93 to 1.07. The comparison does not check the leverage part of the standard error, and the rise with the rows is small beside the Monte Carlo error, so this is no proof that no defect exists.

Checked and in order: both truths recomputed by quadrature or by a least squares fit on 4 million draws; positivity (4 in 100,000 rows of law two have a probability below 0.05); every seed stream; the first-run check, which now compares the C-TMLE cells alone and passes; the red-cell reading and the publication policy, declared before the run.

## Repairs after the independent reading

1. *The probability left out gates (blocker).* `test_the_third_run_passes_as_a_whole` now counts every gate: each calibration arm alone, the inflated and shrunken controls, all bias rows, the ratio, bias and coverage clauses of `dr_glm_4k`, the three rungs with a new 16,000-row probe, growth, and the three clauses of the primary. It subtracts the sum of the misses, so shared draws need no assumption. Two gates cannot miss: the wrong-outcome witness reads the initial regression, and all 2,400 `ctmle_points_4k` draws return the passed run's rows to the last bit (refitted for this review).
2. *The probe files could be stale (major).* `projection_methods_rerun.parquet` replaces the summary table. It holds every probe draw with its stream, estimate, standard error and interval status, and its module writes it. Tests count the draws, refit the first draw of each probe and compute the three-term pilot summary again from its rows.
3. *Withheld draws (major).* The gate reads the plug-in interval of every draw, as the study always has. After the run, `python -m tests.studies.projection_methods_rerun --issued` counts the withheld intervals of each calibration arm by status, with the coverage of the reported ones and the share that is both reported and covers. The study page prints them.
4. *The diagnosis of the `V` arm (minor)* is now worded as plausible, not proven.

## After the last readings

The study had run and passed when these came. Nothing was drawn again.

1. *The probability still left out checks (blocker).* Added at cleverly-tmle `2db9771c`: the limit of 1% on lost fits in each group, read at the 99% upper limit of a loss rate whose probe lost none; the whole interval of the primary's SE ratio; the SE-ratio check of the six rungs. A calibration arm now reads its measured coverage and the measured error of its ratio, and the shrunken control averages over the error of its ratio. The sum of the misses leaves **0.932**, against the 0.90 the plan asks for. The largest misses are 0.034 (`V`), 0.009 (known intercept) and 0.008 for the lost fits of each of the two larger rungs. `joint.txt` holds the earlier calculation and is kept as history.
2. *Changed probe files could pass (major).* The three files are pinned by SHA-256. The test also reads the exact draw keys, the interval status of the refitted draws and the count of control errors.
3. *Which interval (major).* The gates read the interval each fit forms, normal or Student t. With the normal quantile on every draw coverage is 0.946, 0.940 and 0.946, inside the band. The page and the limits of the new row say that the row covers the normal interval.
4. *Claims beyond the gates (major)* and the minors of both reports are written in: no rate, no "unbiased", 25 gated cells, the target of the second law, and what the printed correction check subtracts.
