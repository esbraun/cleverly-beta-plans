# X319 pilot results

Prototype of the rule in [plan.md](../plan.md), section 2, run on cleverly-tmle `f82cf47f` from 2026-12-23 to 2026-12-24. Prototype code and pilot seeds: these
readings choose the design and license nothing.

## Exact checks

`exact.py`: explicit residual-maker matrices on six designs (rows, weights, a logistic `v`, clusters, unequal clusters with weights, two arms).

| check | result |
| --- | --- |
| expected corrected variance against the truth | equal to 2e-15 in relative terms |
| the same for the uncorrected variance | 0.83, 0.27, 0.79, 0.73, 0.48, 0.15 of the truth |
| recoding the basis | moves nothing beyond 4e-13 |
| against X231's root `(I - L)^(-1/2)` | equal to 1e-13 on the two equal-weight designs, different on the others |
| design df, closed form against the matrix | 6.88 and 6.47, 1.37 and 1.32, 4.08 and 3.81, 3.67 and 3.48, 1.60 and 1.50, 1.21 and 1.20 |

## Laws

n = 2,000. Clusters are 200 of 10. Fits use GLM nuisances. "Known g" is a treatment learner that returns the true probability.

| law | design |
| --- | --- |
| 1 | randomized at 0.5, thin rows at random |
| 2 | confounded treatment, a second continuous modifier X, and a known g of 0.5 that is wrong |
| 3, 5 | law 1 with lognormal weights, log SD 0.75 and 0.5 |
| 4 | law 1, 40 thin rows in five clusters (10, 8, 8, 8, 6) |
| 6, 9 | law 1, thin rows in six or eight whole clusters |
| 7, 8 | the study's binary law at g = 0.4, thin rows in six whole clusters or at random |

## Coverage

Coverage is of the mean estimate, so bias does not enter it. SE/SD is the root-mean-square standard error over the standard deviation. A fit where no thin row
has one of the arms is skipped (the withheld case of the plan): at most 1.7% of fits. The Monte Carlo standard error of a coverage near 0.95 is 0.004 at 3,000 fits.

| estimator | law | thin rows | units | outcome | nuisances | coefficient | fits | today: coverage, SE/SD | rule: coverage, SE/SD | median df | width ratio |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| blip | 1 | 12 | rows | continuous | 5 folds, known g | A2:1:intercept | 2999 | 0.950, 0.989 | 0.950, 0.989 | 1986.1 | 1.000 |
| blip | 1 | 12 | rows | continuous | 5 folds, known g | A2:1:R | 2999 | 0.939, 0.909 | 0.959, 1.003 | 11.1 | 1.070 |
| blip | 1 | 12 | clusters | continuous | in sample | A2:1:intercept | 2997 | 0.941, 0.974 | 0.941, 0.975 | 198.7 | 1.001 |
| blip | 1 | 12 | clusters | continuous | in sample | A2:1:R | 2997 | 0.868, 0.870 | 0.947, 0.978 | 9.2 | 1.397 |
| blip | 1 | 12 | clusters | continuous | 5 folds, known g | A2:1:intercept | 2998 | 0.952, 1.013 | 0.952, 1.014 | 198.9 | 1.001 |
| blip | 1 | 12 | clusters | continuous | 5 folds, known g | A2:1:R | 2998 | 0.891, 0.888 | 0.940, 0.982 | 11.1 | 1.245 |
| blip | 4 | 40 | clusters | continuous | 5 folds, known g | A2:1:intercept | 3000 | 0.957, 1.044 | 0.957, 1.045 | 195.7 | 1.001 |
| blip | 4 | 40 | clusters | continuous | 5 folds, known g | A2:1:R | 3000 | 0.852, 0.890 | 0.966, 1.034 | 4.1 | 1.621 |
| difference | 1 | 6 | clusters | continuous | 5 folds, known g | V | 4000 | 0.858, 0.919 | 0.948, 1.007 | 5.0 | 1.446 |
| difference | 1 | 12 | rows | continuous | in sample | V | 3999 | 0.922, 0.875 | 0.942, 0.934 | 9.9 | 1.101 |
| difference | 1 | 12 | rows | continuous | 5 folds, known g | V | 4000 | 0.948, 0.952 | 0.953, 0.994 | 11.1 | 1.012 |
| difference | 1 | 12 | rows | binary | 5 folds, known g | V | 3934 | 0.830, 0.984 | 0.948, 1.024 | 11.1 | 1.167 |
| difference | 1 | 12 | clusters | continuous | in sample | V | 4000 | 0.878, 0.892 | 0.947, 0.953 | 9.1 | 1.334 |
| difference | 1 | 12 | clusters | continuous | 5 folds, GLM g | V | 3946 | 0.942, 1.196 | 0.978, 1.314 | 8.1 | 1.457 |
| difference | 1 | 12 | clusters | continuous | 5 folds, known g | V | 4000 | 0.908, 0.948 | 0.949, 0.990 | 11.1 | 1.178 |
| difference | 1 | 12 | clusters | binary | 5 folds, known g | V | 3958 | 0.822, 0.958 | 0.942, 0.997 | 11.1 | 1.175 |
| difference | 1 | 24 | clusters | continuous | in sample | V | 4000 | 0.915, 0.946 | 0.937, 0.971 | 19.5 | 1.099 |
| difference | 1 | 24 | clusters | continuous | 5 folds, GLM g | V | 4000 | 0.956, 1.084 | 0.968, 1.116 | 18.8 | 1.108 |
| difference | 1 | 24 | clusters | continuous | 5 folds, known g | V | 4000 | 0.935, 0.997 | 0.954, 1.018 | 21.6 | 1.082 |
| difference | 1 | 30 | rows | binary | 5 folds, known g | V | 3000 | 0.938, 0.986 | 0.950, 1.002 | 29.9 | 1.059 |
| difference | 1 | 40 | rows | continuous | 5 folds, GLM g | V | 3000 | 0.961, 1.035 | 0.961, 1.050 | 38.1 | 0.997 |
| difference | 1 | 80 | clusters | continuous | in sample | V | 3000 | 0.942, 0.992 | 0.944, 0.998 | 59.9 | 1.006 |
| difference | 2 | 12 | rows | continuous | 5 folds, known g | V | 4000 | 0.954, 0.997 | 0.957, 1.041 | 11.2 | 1.013 |
| difference | 2 | 12 | rows | continuous | 5 folds, known g | X | 4000 | 0.962, 1.052 | 0.962, 1.054 | 667.4 | 0.999 |
| difference | 2 | 12 | clusters | continuous | 5 folds, known g | V | 4000 | 0.926, 1.026 | 0.962, 1.071 | 11.1 | 1.178 |
| difference | 2 | 12 | clusters | continuous | 5 folds, known g | X | 4000 | 0.954, 1.030 | 0.954, 1.031 | 166.0 | 1.001 |
| difference | 3 | 12 | rows | continuous | 5 folds, known g | V | 4000 | 0.923, 0.883 | 0.976, 1.007 | 3.8 | 1.429 |
| difference | 3 | 12 | clusters | continuous | 5 folds, known g | V | 4000 | 0.860, 0.872 | 0.976, 0.991 | 3.6 | 1.870 |
| difference | 4 | 40 | clusters | continuous | 5 folds, known g | V | 3000 | 0.849, 0.889 | 0.951, 0.992 | 4.1 | 1.563 |
| difference | 4 | 40 | clusters | binary | 5 folds, known g | V | 2999 | 0.849, 0.896 | 0.944, 1.000 | 4.1 | 1.563 |
| difference | 5 | 30 | rows | continuous | 5 folds, known g | V | 3000 | 0.949, 0.968 | 0.960, 1.000 | 14.1 | 1.017 |
| difference | 5 | 30 | rows | binary | 5 folds, known g | V | 3000 | 0.924, 0.950 | 0.946, 0.981 | 13.9 | 1.144 |
| difference | 8 | 32 | rows | binary | 5 folds, known g | V | 2800 | 0.923, 0.968 | 0.943, 0.985 | 27.4 | 1.064 |
| difference | 8 | 40 | rows | binary | 5 folds, known g | V | 10000 | 0.936, 0.987 | 0.947, 1.001 | 34.7 | 1.050 |
| LTMLE MSM | 1 | 12 | rows | continuous | 5 folds, known g | dur | 2996 | 0.949, 0.987 | 0.949, 0.987 | 1110.0 | 1.000 |
| LTMLE MSM | 1 | 12 | rows | continuous | 5 folds, known g | V | 2996 | 0.873, 0.788 | 0.909, 0.891 | 6.0 | 1.144 |
| LTMLE MSM | 1 | 12 | rows | continuous | 5 folds, known g | dur:V | 2996 | 0.863, 0.748 | 0.906, 0.876 | 5.8 | 1.214 |
| LTMLE MSM | 1 | 12 | clusters | continuous | in sample | dur | 2993 | 0.943, 0.979 | 0.943, 0.980 | 183.4 | 1.001 |
| LTMLE MSM | 1 | 12 | clusters | continuous | in sample | V | 2993 | 0.820, 0.793 | 0.941, 0.899 | 5.2 | 1.645 |
| LTMLE MSM | 1 | 12 | clusters | continuous | in sample | dur:V | 2993 | 0.741, 0.729 | 0.907, 0.871 | 3.8 | 1.922 |
| LTMLE MSM | 1 | 12 | clusters | continuous | 5 folds, known g | dur | 2997 | 0.951, 1.007 | 0.951, 1.008 | 183.7 | 1.001 |
| LTMLE MSM | 1 | 12 | clusters | continuous | 5 folds, known g | V | 2997 | 0.835, 0.838 | 0.912, 0.956 | 5.5 | 1.443 |
| LTMLE MSM | 1 | 12 | clusters | continuous | 5 folds, known g | dur:V | 2997 | 0.804, 0.793 | 0.919, 0.933 | 5.6 | 1.556 |
| LTMLE MSM | 1 | 24 | rows | continuous | 5 folds, known g | dur | 3000 | 0.947, 1.000 | 0.947, 1.000 | 1105.2 | 1.000 |
| LTMLE MSM | 1 | 24 | rows | continuous | 5 folds, known g | V | 3000 | 0.933, 0.968 | 0.941, 1.024 | 12.8 | 1.036 |
| LTMLE MSM | 1 | 24 | rows | continuous | 5 folds, known g | dur:V | 3000 | 0.930, 0.924 | 0.940, 0.995 | 12.8 | 1.050 |
| LTMLE MSM | 1 | 48 | rows | continuous | 5 folds, known g | dur | 3000 | 0.948, 0.997 | 0.948, 0.998 | 1091.1 | 1.000 |
| LTMLE MSM | 1 | 48 | rows | continuous | 5 folds, known g | V | 3000 | 0.956, 1.006 | 0.959, 1.032 | 27.1 | 1.006 |
| LTMLE MSM | 1 | 48 | rows | continuous | 5 folds, known g | dur:V | 3000 | 0.950, 0.984 | 0.953, 1.018 | 27.2 | 1.014 |
| LTMLE MSM | 4 | 40 | clusters | continuous | 5 folds, known g | dur | 3000 | 0.949, 1.022 | 0.949, 1.023 | 180.8 | 1.001 |
| LTMLE MSM | 4 | 40 | clusters | continuous | 5 folds, known g | V | 3000 | 0.822, 0.875 | 0.942, 1.013 | 3.8 | 1.682 |
| LTMLE MSM | 4 | 40 | clusters | continuous | 5 folds, known g | dur:V | 3000 | 0.823, 0.839 | 0.957, 0.992 | 3.8 | 1.719 |
| LTMLE MSM | 6 | 60 | clusters | continuous | 5 folds, known g | dur | 7000 | 0.951, 1.006 | 0.951, 1.007 | 178.4 | 1.001 |
| LTMLE MSM | 6 | 60 | clusters | continuous | 5 folds, known g | V | 7000 | 0.849, 0.901 | 0.942, 1.006 | 5.0 | 1.461 |
| LTMLE MSM | 6 | 60 | clusters | continuous | 5 folds, known g | dur:V | 7000 | 0.851, 0.885 | 0.953, 1.005 | 5.0 | 1.482 |
| LTMLE MSM | 9 | 80 | clusters | continuous | 5 folds, known g | dur | 4000 | 0.951, 1.010 | 0.951, 1.011 | 176.5 | 1.001 |
| LTMLE MSM | 9 | 80 | clusters | continuous | 5 folds, known g | V | 4000 | 0.892, 0.945 | 0.952, 1.022 | 7.1 | 1.298 |
| LTMLE MSM | 9 | 80 | clusters | continuous | 5 folds, known g | dur:V | 4000 | 0.897, 0.948 | 0.955, 1.039 | 7.2 | 1.313 |
| log ratio | 1 | 30 | rows | binary | 5 folds, known g | V | 3000 | 0.983, 1.384 | 0.991, 1.112 | 27.5 | 1.070 |
| log ratio | 1 | 64 | rows | binary | 5 folds, known g | V | 3000 | 0.968, 1.008 | 0.970, 1.016 | 63.4 | 1.008 |
| log ratio | 4 | 40 | clusters | binary | 5 folds, known g | V | 2999 | 0.878, 0.912 | 0.970, 1.020 | 4.0 | 1.578 |
| log ratio | 6 | 60 | clusters | binary | 5 folds, known g | V | 3000 | 0.900, 0.925 | 0.968, 1.009 | 5.3 | 1.404 |
| log ratio | 7 | 60 | clusters | binary | 5 folds, known g | V | 4000 | 0.892, 0.940 | 0.967, 1.025 | 5.4 | 1.399 |
| log ratio | 8 | 32 | rows | binary | 5 folds, known g | V | 2800 | 0.978, 1.014 | 0.992, 1.032 | 30.3 | 1.063 |
| log ratio | 8 | 60 | rows | binary | 5 folds, known g | V | 4000 | 0.970, 1.015 | 0.972, 1.024 | 60.7 | 1.009 |
| MSM | 1 | 12 | rows | continuous | in sample | a | 3000 | 0.949, 0.988 | 0.949, 0.988 | 1981.5 | 1.000 |
| MSM | 1 | 12 | rows | continuous | in sample | V | 3000 | 0.934, 0.919 | 0.956, 1.006 | 7.4 | 1.124 |
| MSM | 1 | 12 | rows | continuous | in sample | a:V | 3000 | 0.918, 0.873 | 0.948, 0.979 | 9.9 | 1.157 |
| MSM | 1 | 12 | rows | continuous | 5 folds, known g | a | 2998 | 0.956, 1.013 | 0.956, 1.013 | 1987.0 | 1.000 |
| MSM | 1 | 12 | rows | continuous | 5 folds, known g | V | 2998 | 0.920, 0.892 | 0.941, 0.962 | 7.4 | 1.067 |
| MSM | 1 | 12 | rows | continuous | 5 folds, known g | a:V | 2998 | 0.930, 0.870 | 0.943, 0.953 | 11.1 | 1.063 |
| MSM | 1 | 12 | clusters | continuous | in sample | a | 3000 | 0.954, 1.009 | 0.954, 1.010 | 198.8 | 1.001 |
| MSM | 1 | 12 | clusters | continuous | in sample | V | 3000 | 0.879, 0.900 | 0.954, 0.990 | 7.0 | 1.424 |
| MSM | 1 | 12 | clusters | continuous | in sample | a:V | 3000 | 0.875, 0.890 | 0.954, 1.000 | 9.1 | 1.398 |
| MSM | 1 | 12 | clusters | continuous | 5 folds, known g | a | 1000 | 0.945, 0.997 | 0.946, 0.997 | 198.9 | 1.001 |
| MSM | 1 | 12 | clusters | continuous | 5 folds, known g | V | 1000 | 0.849, 0.858 | 0.928, 0.927 | 7.0 | 1.318 |
| MSM | 1 | 12 | clusters | continuous | 5 folds, known g | a:V | 1000 | 0.885, 0.846 | 0.936, 0.925 | 11.1 | 1.234 |
| MSM | 4 | 40 | clusters | continuous | 5 folds, known g | a | 3000 | 0.947, 1.002 | 0.948, 1.002 | 195.7 | 1.001 |
| MSM | 4 | 40 | clusters | continuous | 5 folds, known g | V | 3000 | 0.832, 0.874 | 0.943, 0.993 | 3.9 | 1.625 |
| MSM | 4 | 40 | clusters | continuous | 5 folds, known g | a:V | 3000 | 0.842, 0.872 | 0.953, 1.008 | 4.1 | 1.614 |

## Notes

- *Log ratio, 30 rows, law 1.* One near-separated draw drives the SE ratios 1.384 and 1.112. Without the extreme draws they are 1.076 and 1.096.
- *Longitudinal shortfall at 12 scattered rows* (`diag.py`, 900 fits). By the fewest thin followers of a regimen:

  | fewest followers | share of fits | coverage of duration V under the rule |
  | --- | --- | --- |
  | 0 | 0.09 | 0.857 |
  | 1 | 0.34 | 0.809 |
  | 2 | 0.41 | 0.951 |
  | 3 or more | 0.15 | 0.993 |

- *Effective thin rows*, median: 27.4 for 32 rows at g = 0.4, 37.8 for 44 rows, 34.1 for 60 rows with log SD 0.35.
- *The rule can narrow a rare interval.* The corrected standard error is more than 0.5% below today's in 0.1% of LTMLE MSM fits, 0.05% of blip fits and no difference projection.

## How to run

Python 3.13 with cleverly at the commit above. In this directory, with an empty `out/`:
`python laws.py SEED REPS LAW THIN CLUSTERED BINARY CROSSFIT KIND`, where CROSSFIT is 0 (in sample), 1 (five folds, GLM g) or 2 (five folds, known g) and KIND is
`em`, `lr`, `msm`, `blip` or `lmsm`. `read.py REGEX` prints the readings, `table.py` the table above, `exact.py` the exact checks, `passp.py` the pass probabilities of the gates, and
`diag.py SEED` writes the counts of the diagnosis.
