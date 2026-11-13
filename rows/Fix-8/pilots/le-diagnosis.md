# LE diagnosis: the untrimmed LTMLE/SDR under-coverage in `option-ratio-trim`

Run 2026-11-13. Code: cleverly-tmle `claude/project-thread-vd8dst` at `d13f18e`, from a detached
worktree with its own venv, one BLAS thread. Script: `pilots/le_diagnosis.py`. The law, learners
and fit settings come from the study (`tests/studies/_option_trim_law.py`):
`{ltmle,sdr}_in_sample_right_untrimmed` and `{ltmle,sdr}_in_sample_right_trim95`.

Question: the registered run reads coverage 0.884/0.898 and SE ratio 0.910/0.921 for the default
untrimmed LTMLE/SDR fit at n = 2,000, with no bias (reported cells, not gated). Is that a
finite-sample effect or a defect in the variance?

## Verdict

**The under-coverage is finite-sample. The variance is not defective.**

- Coverage climbs to nominal as n grows: 0.887, 0.915, 0.934, 0.946, 0.943 for LTMLE at
  n = 2,000 to 32,000. The mean SE converges to the true EIF SD, with n * mean(SE^2) going
  5.84, 6.05, 6.20, 6.23, 6.23 against Var D = 6.25.
- The sampling variance of the estimate is at the EIF variance at every n, and the error is
  centred. With the true EIF SD as the SE, coverage is 0.945 to 0.952 in every cell.
- What is short is the plug-in variance estimate at small n. The cause is the tail of the
  weights. About 0.2% of units carry 64% of Var D, and at n = 2,000 a sample holds about 4.5
  of them. D has kurtosis 634.
- Neither trimmed fit covers better. The trim-0.95 fit covers 0.72 to 0.75 at every n, with
  SE ratio 0.55 to 0.58. That gap does not shrink with n, so the trimmed plug-in SE really is
  invalid. The package already withholds `std_error` on trimmed fits.

## Design

| n | multiple | draws | seeds |
| --- | --- | --- | --- |
| 2,000 | 1 | 2,000 | the study's `sample_seed(rep)`; the first 1,600 are the registered draws |
| 4,000 | 2 | 2,000 | `10_000_000 * 2 + rep` |
| 8,000 | 4 | 2,000 | `10_000_000 * 4 + rep` |
| 16,000 | 8 | 2,000 | `10_000_000 * 8 + rep` |
| 32,000 | 16 | 1,000 | `10_000_000 * 16 + rep` |

Each draw fits all four settings. Wall time was 26.7 min with 4 workers on a shared machine
(43 CPU-min). Coverage is at the 95% level. The registered cells read the same intervals.

The exact EIF variance is `eif`. It comes from one-dimensional quadrature over W of the three
orthogonal terms of D = Q1 - psi + R1 (Q2 - Q1) + R2 (Y - Q2). Quadrature gives 6.249998 (SD
2.5000) and Monte Carlo on 4e6 draws gives 6.2427. `exact_limit` reports the same curve SD,
2.5000, for both untrimmed settings.

## Coverage and variance by n

Columns: `cov` is the coverage with the fit's SE, `cov(eif)` with the true EIF SD / sqrt(n), and
`cov(emp)` with the empirical SD of the estimates. `SE/SD` is mean SE over empirical SD.
`n Var` is n times the empirical variance and `n SE^2` is n times the mean squared SE, both
compared with Var D = 6.25. `skew` is the skewness of the estimates. The MC SE of coverage is
0.005 to 0.007 (0.007 at n = 32,000).

| est | n | cov | cov(eif) | cov(emp) | SE/SD | n Var | n SE^2 | bias / SD | skew |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LTMLE | 2,000 | 0.887 | 0.952 | 0.954 | 0.920 | 6.42 | 5.84 | -0.010 | 0.31 |
| LTMLE | 4,000 | 0.915 | 0.945 | 0.948 | 0.950 | 6.45 | 6.05 | 0.035 | 0.20 |
| LTMLE | 8,000 | 0.934 | 0.951 | 0.951 | 0.984 | 6.27 | 6.20 | -0.008 | 0.09 |
| LTMLE | 16,000 | 0.946 | 0.953 | 0.952 | 0.996 | 6.21 | 6.23 | 0.024 | 0.17 |
| LTMLE | 32,000 | 0.943 | 0.947 | 0.943 | 1.013 | 6.05 | 6.23 | -0.026 | -0.10 |
| SDR | 2,000 | 0.898 | 0.948 | 0.952 | 0.930 | 6.52 | 6.08 | -0.010 | 0.32 |
| SDR | 4,000 | 0.921 | 0.944 | 0.947 | 0.957 | 6.49 | 6.17 | 0.036 | 0.20 |
| SDR | 8,000 | 0.936 | 0.950 | 0.950 | 0.985 | 6.31 | 6.26 | -0.006 | 0.09 |
| SDR | 16,000 | 0.946 | 0.954 | 0.953 | 0.997 | 6.24 | 6.26 | 0.024 | 0.17 |
| SDR | 32,000 | 0.944 | 0.946 | 0.943 | 1.013 | 6.06 | 6.25 | -0.026 | -0.10 |

At n = 2,000 these draws reproduce the registered reading: 0.887/0.898 against 0.884/0.898,
and SE ratio 0.920/0.930 against 0.910/0.921. The variance estimate's shortfall
6.25 - n SE^2 roughly halves when n doubles at first (0.41 to 0.20 for LTMLE), then falls to
0.02 by n = 16,000. Two things widen the gap at small n. One is the low variance estimate. The
other is a sampling variance about 3% above the first-order value (6.42), with right skew
0.31. Both vanish with n.

## Weight tail

The weights are bounded. The largest cumulative ratio, at W = 0 on the path A1 = 1, L2 = 0, is
1 / (0.047 * 0.924 * 0.119 * 0.924) = 207. Most of Var D still comes from very few units
(4e6 Monte Carlo draws with the true D):

| cumulative ratio above | P(unit) | share of E[D^2] | expected units at n = 2,000 |
| --- | --- | --- | --- |
| 50 | 2.3e-3 | 0.64 | 4.5 |
| 86 | 8.9e-4 | 0.43 | 1.8 |
| 122 | 3.6e-4 | 0.24 | 0.7 |
| 170 | 9.6e-5 | 0.09 | 0.2 |

D has kurtosis 634. The relative SD of the sample variance of D is about sqrt(633 / n): 0.56 at
n = 2,000 and 0.14 at n = 32,000. Its distribution is right-skewed, so the typical sample
underestimates Var D, and the plug-in IC variance inherits that.

The draws show this directly. Over draws, the correlation of SE / EIF-SE with the sample's
largest true cumulative weight is 0.40 at n = 2,000, then 0.36, 0.31, 0.26 and 0.15 at
n = 32,000. The median sample maximum is 122 at n = 2,000 and 197 at n = 32,000, against the
sup of 207. Split into within-n terciles of that maximum (LTMLE; SDR is the same to 0.02):

| n | tercile | median max weight | SE / EIF-SE | RMS error / EIF-SE | coverage |
| --- | --- | --- | --- | --- | --- |
| 2,000 | low | 86 | 0.82 | 0.94 | 0.895 |
| 2,000 | mid | 122 | 0.93 | 1.03 | 0.880 |
| 2,000 | high | 170 | 1.04 | 1.07 | 0.885 |
| 8,000 | low | 138 | 0.93 | 0.96 | 0.939 |
| 8,000 | high | 197 | 1.03 | 1.04 | 0.931 |
| 32,000 | low | 185 | 0.98 | 0.96 | 0.940 |
| 32,000 | high | 204 | 1.01 | 1.00 | 0.958 |

Samples that miss the tail get a smaller SE and a smaller error, so coverage at n = 2,000 is
not concentrated in one tercile. The loss is spread across draws, and it closes as each sample
starts to hold the tail units. A re-run of the 2,000 draws at n = 2,000 with the fit's own
estimated weights gives the same picture: median estimated maximum 122.2 against the true
122.1, and coverage 0.892, 0.896, 0.871 by tercile for LTMLE.

## The trimmed fits

No trimmed fit covers better than the untrimmed fit. In the registered run, trim 0.95 reads
0.72 to 0.75 (`trim_point`, all four cells) and trim 0.99 reads 0.874/0.876 against the
untrimmed 0.884/0.898 (`trim_reported`). The registered cells that do cover near nominal are
the W-blind *untrimmed* necessity positives, 0.920/0.929. If "better coverage" meant those,
they are not trimmed fits.

On the same draws as above, correct Q, trim 0.95 (threshold median 4.44 at n = 2,000 against
the population 4.4506):

| est | n | root-n SD untrimmed | root-n SD trimmed | trimmed root-n plug-in SE | cov trimmed (plug-in) | cov trimmed (untrimmed SE) | cov trimmed (own emp SD) | trimmed bias / SD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LTMLE | 2,000 | 2.53 | 2.01 | 1.16 | 0.740 | 0.946 | 0.956 | -0.005 |
| LTMLE | 8,000 | 2.50 | 2.04 | 1.17 | 0.736 | 0.973 | 0.953 | -0.002 |
| LTMLE | 32,000 | 2.46 | 2.02 | 1.17 | 0.728 | 0.987 | 0.948 | -0.008 |
| SDR | 2,000 | 2.55 | 2.05 | 1.16 | 0.732 | 0.946 | 0.959 | -0.007 |
| SDR | 32,000 | 2.46 | 2.05 | 1.17 | 0.727 | 0.985 | 0.951 | -0.009 |

- With correct Q the trimmed estimator is centred and about 20% less variable: root-n SD 2.02
  against 2.50, which is below the EIF SD. The trim does not shrink the variance of the
  outcome-regression estimate, and at this law that does not cost bias.
- Its plug-in SE converges to the exact-limit curve SD of the trimmed score, 1.1728, which is
  58% of the estimator's actual root-n SD. So plug-in coverage sits at 0.73 at every n. This is
  a variance defect, and it is the expected one. Trimmed targeting solves the trimmed score,
  so the outcome regression's estimation error stays first order on the trimmed share (module
  docstring of `_option_trim_law.py`, plan 2.5), and the trimmed-weight IC omits that term.
  The package withholds `std_error` on trimmed fits for this reason, and the study reads the
  trimmed cells as point-only.
- The trimmed estimate with the untrimmed fit's SE over-covers (0.946 to 0.987), because that
  SE describes a more variable estimator.

The weight tail therefore does explain what trimming changes: it removes the units that carry
most of Var D. But trimming does not improve coverage, so there is no coverage gain to explain.

## For the registration

- Narrate the untrimmed LE reading as finite-sample: weights up to about 200, kurtosis of D
  about 600, coverage 0.89/0.90 at n = 2,000 rising to 0.94 by n = 16,000, SE ratio to 1.00.
  Cite this note. No roadmap item for a variance defect is needed.
- A G01/G23 limit could state it as a sample-size condition: with cumulative weights in the
  hundreds, n must be large next to the IC's kurtosis before the Wald interval is calibrated.

## Script note

The first full run wrote the cumulative *probability* prod(g c) (`fit.cumulative`) into the
estimated-weight columns `max_w`, `q99_w` and `mean_w2`, instead of its reciprocal on the
followers. Its `true_*` columns, and every psi and SE, are correct. The tail tables above use
the `true_*` columns, plus the corrected n = 2,000 re-run (`run <dir> 4 1 draws_k1.parquet`).
That re-run uses the same seeds, so its psi and SE match. The committed script is the corrected
version and adds the `weights` subcommand.
