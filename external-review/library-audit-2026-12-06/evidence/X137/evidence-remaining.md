# X137 evidence for the remaining parts (A to E)

Baseline cleverly-tmle `eccc61e2`, candidate `37a7d723`. The later X137 commits change the baselines' memory guard, its records and documents only, no estimate. Acceptance lines: `rows/X137/plan-remaining.md`, section 4. Script and records: `rows/X137/acceptance/`.

## Speed, memory and agreement

One BLAS thread, alternating versions, median of the rounds. Peaks are resident growth over the fit.

| cell | wall base s | wall new s | ratio | peak base MB | peak new MB | ratio | designs new | worst relative difference |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gcomp-100000x100 | 98.52 | 36.51 | 0.37 | 758 | 278 | 0.37 | 2.24 | 2.2e-13 |
| gcomp-10000x100 | 7.966 | 5.029 | 0.63 | 114 | 44 | 0.39 | 3.55 | 4.5e-14 |
| gcomp-300000x100 | nan | nan | nan | nan | 841 | nan | 2.26 | nan |
| gcomp-30000x100 | 26.1 | 11.21 | 0.43 | 323 | 108 | 0.33 | 2.89 | 1.8e-12 |
| gform-20000x20 | 111.9 | 19.63 | 0.18 | 609 | 233 | 0.38 | 19.41 | 5.4e-13 |
| gform-5000x100 | 66.87 | 16.13 | 0.24 | 392 | 182 | 0.46 | 29.32 | 1.3e-13 |
| glmb-1000x10 | 0.0007913 | 0.0007662 | 0.97 | 2 | 2 | 0.97 | 18.94 | 0.0e+00 |
| glmg-1000x10 | 0.0005698 | 0.0003996 | 0.70 | 1 | 1 | 1.06 | 15.64 | 7.9e-14 |
| ipw-100000x100 | 106.3 | 40.32 | 0.38 | 614 | 230 | 0.37 | 1.85 | 7.6e-13 |
| ipw-10000x100 | 6.612 | 4.671 | 0.71 | 70 | 46 | 0.66 | 3.75 | 1.9e-13 |
| ipw-300000x100 | nan | nan | nan | nan | 658 | nan | 1.77 | nan |
| ipw-30000x100 | 27.77 | 11.42 | 0.41 | 213 | 103 | 0.49 | 2.78 | 2.5e-13 |
| panel-100000x100 | 22.36 | 3.422 | 0.15 | 461 | 465 | 1.01 | 5.81 | 0.0e+00 |
| walk-T12n4000l1 | 99.06 | 56.36 | 0.57 | 65 | 64 | 1.00 | 402.82 | 0.0e+00 |
| walk-T12n8000l0 | 87.13 | 71.66 | 0.82 | 40 | 40 | 1.00 | 124.39 | 0.0e+00 |
| walk-T3n8000l1 | 1.36 | 1.196 | 0.88 | 35 | 34 | 0.99 | 107.20 | 0.0e+00 |

- Every cell meets its line. The two 300,000 x 100 fits ran on the candidate only, with `max_memory_bytes=15e9`.
- `walk-T12n8000l0` missed its line of 0.8 in the table above (0.82), with other measurements on the machine. The plan asks for an idle one, so both versions ran again alone and read 0.74:

| walk-T12n8000l0 | 81.04 | 59.75 | 0.74 | 39 | 40 | 1.00 | 123.49 | 0.0e+00 |

  A first attempt at that rerun was stopped after one round a side and thrown away, because a diagnostic had been started beside it. It read 78.8 s against 57.9 s.

## Study equivalence

[report.md](https://github.com/esbraun/cleverly-beta-plans/blob/1d7f3c3b926cde32cde52e436c9c4214b039aa89/rows/X327/x137/report.md): ten replicates of every phase on a changed path, `eccc61e2` against `95610a2b`. 58 of 62 phases agree within 1e-9, 31 of them bit for bit. Four phases fail the line, all of the structural nested mean model: `snmm-near-floor` primary and property, `structural-nested-mean` primary, `structural-nested-mean-repeated` primary. Their estimates and standard errors agree within 1e-13 and their `covered` flags are equal, but interval limits move by up to 8.4e-6 relative and a width by 4.3e-5.

The cause is not in X137. The degrees of freedom of the interval count the rows where the influence curve is not exactly 0. For the intercept of a blip with a binary modifier, the curve is zero by algebra on the rows with the modifier at 1, and rounding leaves a varying number of them at about 1e-16 of the largest term. The baseline alone moves its own limits 2 to 10 times more when the rows inside `GLM.fit` are permuted. Counting only rows above 1e-12 of the largest term gives the same degrees of freedom on both versions. The finding is in [X327](https://github.com/esbraun/cleverly-beta-plans/blob/1d7f3c3b926cde32cde52e436c9c4214b039aa89/rows/X327/scope.md). `rows/X327/x137/zero_rows.py` is the check.

Three phases stop on both versions with one message, so they were not compared: `few-cluster-arm-means` and `few-cluster-floor-tmle` property (separation at the replicate cap; their largest fits have 433 and 390 rows, where a logistic fit is bit-identical) and `structural-nested-mean` property (the refusal of one two-fold split).
