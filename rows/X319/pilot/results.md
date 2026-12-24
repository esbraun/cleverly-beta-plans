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
| binary residual variance, no weights: against `(I - L)^(-1/2)` | equal to 5e-15 |
| a lone level, rows and clusters, a random coding, 200 designs each | its direction is never kept with the tolerance relative to `V_g`. Relative to `W_g` it was kept in 71 |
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

## Study laws

The laws and cells of plan rev 2, section 5 (`laws2.py`, `proto2.py`): the contrast varies outside the features, and the prototype holds the hazard walk, the binary variance and the joint reference. "Passes" is the predicted chance of the coverage gate with this pilot's own error in it.
In `rows_competing` the pilot's second cause was rarer (logit 0.5 lower) than the study's. 11 of its 1,510 fits are near-separated, and without them the SE ratio of its a V is 0.961. The hazard pieces give back the shipped curves to rounding.

| cell | result | fits | today: coverage, SE/SD | rule: coverage, SE/SD | median df | width ratio | passes at 60,000 | at 200,000 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ins_em` | V | 2250 | 0.926, 0.960 | 0.936, 0.973 | 31.8 | 1.054 | - | - |
| `ins_em` | X | 2250 | 0.949, 1.009 | 0.949, 1.009 | 181.2 | 1.001 | - | - |
| `ins_em` | curve point | 2250 | 0.924, 0.956 | 0.938, 0.972 | 31.0 | 1.058 | - | - |
| `ins_msm` | a | 2250 | 0.954, 1.016 | 0.954, 1.016 | 196.1 | 1.001 | - | - |
| `ins_msm` | V | 2250 | 0.946, 1.026 | 0.950, 1.036 | 44.5 | 1.012 | - | - |
| `ins_msm` | a:V | 2250 | 0.945, 0.995 | 0.948, 1.006 | 57.7 | 1.012 | - | - |
| `packed` | V | 7500 | 0.854, 0.908 | 0.955, 1.015 | 4.1 | 1.563 | 1.00 | 1.00 |
| `packed` | X | 7500 | 0.949, 1.004 | 0.949, 1.005 | 181.2 | 1.001 | - | - |
| `packed` | curve point | 7500 | 0.849, 0.904 | 0.956, 1.016 | 3.9 | 1.598 | 1.00 | 1.00 |
| `packed_blip` | A1:1:intercept | 3000 | 0.949, 0.995 | 0.949, 0.996 | 182.4 | 1.001 | - | - |
| `packed_blip` | A1:1:V | 3000 | 0.840, 0.874 | 0.954, 1.032 | 3.9 | 1.682 | 1.00 | 1.00 |
| `packed_blip` | A2:1:intercept | 3000 | 0.951, 0.997 | 0.951, 0.997 | 192.7 | 1.001 | - | - |
| `packed_blip` | A2:1:R | 3000 | 0.843, 0.894 | 0.950, 1.033 | 4.1 | 1.613 | 0.97 | 0.98 |
| `packed_ltmle` | 1 | 3000 | 0.949, 1.003 | 0.949, 1.003 | 182.6 | 1.000 | - | - |
| `packed_ltmle` | dur | 3000 | 0.951, 1.022 | 0.951, 1.023 | 169.8 | 1.001 | - | - |
| `packed_ltmle` | V | 3000 | 0.895, 0.950 | 0.952, 1.020 | 7.4 | 1.280 | 0.99 | 0.99 |
| `packed_ltmle` | dur:V | 3000 | 0.883, 0.919 | 0.948, 1.008 | 6.9 | 1.322 | 0.88 | 0.93 |
| `packed_msm` | a | 3000 | 0.947, 1.007 | 0.947, 1.008 | 193.1 | 1.001 | - | - |
| `packed_msm` | V | 3000 | 0.835, 0.889 | 0.946, 1.006 | 4.0 | 1.607 | 0.79 | 0.86 |
| `packed_msm` | a:V | 3000 | 0.852, 0.899 | 0.961, 1.035 | 4.1 | 1.606 | 0.98 | 0.99 |
| `packed_ratio` | V | 3000 | 0.897, 0.941 | 0.965, 1.026 | 5.4 | 1.399 | 1.00 | 1.00 |
| `packed_weighted` | V | 7000 | 0.896, 0.938 | 0.952, 1.005 | 6.8 | 1.306 | 1.00 | 1.00 |
| `packed_weighted` | X | 7000 | 0.954, 1.002 | 0.954, 1.004 | 141.2 | 1.002 | - | - |
| `packed_weighted` | curve point | 7000 | 0.894, 0.937 | 0.956, 1.009 | 6.3 | 1.335 | - | - |
| `rows_binary`, 40 rows | V | 3000 | 0.941, 0.981 | 0.949, 0.995 | 35.0 | 1.051 | 0.95 | 0.97 |
| `rows_binary`, 30 rows | V | 10000 | 0.932, 0.993 | 0.950, 1.012 | 25.6 | 1.070 | 1.00 | 1.00 |
| `rows_blip` | A1:1:intercept | 3000 | 0.945, 0.973 | 0.945, 0.973 | 1187.9 | 1.000 | - | - |
| `rows_blip` | A1:1:V | 3000 | 0.941, 0.972 | 0.947, 1.016 | 24.4 | 1.023 | 0.84 | 0.90 |
| `rows_blip` | A2:1:intercept | 3000 | 0.947, 0.994 | 0.947, 0.994 | 1753.5 | 1.000 | - | - |
| `rows_blip` | A2:1:R | 3000 | 0.948, 0.973 | 0.950, 0.998 | 36.4 | 1.009 | 0.96 | 0.98 |
| `rows_competing` | 1, one | 1500 | 0.949, 0.974 | 0.949, 0.974 | 1603.2 | 1.000 | - | - |
| `rows_competing` | a, one | 1500 | 0.943, 0.987 | 0.943, 0.987 | 1432.5 | 1.000 | - | - |
| `rows_competing` | t, one | 1500 | 0.954, 1.010 | 0.954, 1.011 | 1354.9 | 1.000 | - | - |
| `rows_competing` | V, one | 1500 | 0.941, 0.965 | 0.951, 0.977 | 35.1 | 1.044 | 0.93 | 0.95 |
| `rows_competing` | a:V, one | 1500 | 0.949, 0.974 | 0.957, 0.991 | 46.4 | 1.022 | 0.98 | 0.99 |
| `rows_competing` | 1, two | 1500 | 0.951, 1.003 | 0.951, 1.003 | 1512.4 | 1.000 | - | - |
| `rows_competing` | a, two | 1500 | 0.959, 1.031 | 0.959, 1.031 | 1289.5 | 1.000 | - | - |
| `rows_competing` | t, two | 1500 | 0.953, 1.021 | 0.953, 1.021 | 1377.8 | 1.000 | - | - |
| `rows_competing` | V, two | 1500 | 0.938, 0.934 | 0.951, 0.946 | 33.7 | 1.047 | 0.90 | 0.93 |
| `rows_competing` | a:V, two | 1500 | 0.943, 0.820 | 0.951, 0.835 | 42.3 | 1.032 | 0.91 | 0.95 |
| `rows_difference` | V | 7500 | 0.951, 0.968 | 0.950, 0.987 | 27.4 | 0.999 | 1.00 | 1.00 |
| `rows_difference` | X | 7500 | 0.951, 1.005 | 0.951, 1.005 | 1014.9 | 1.000 | - | - |
| `rows_difference` | curve point | 7500 | 0.932, 0.967 | 0.946, 0.986 | 26.8 | 1.068 | 0.92 | 0.97 |
| `rows_hazard` | 1 | 3000 | 0.947, 0.997 | 0.948, 0.997 | 1669.1 | 1.000 | - | - |
| `rows_hazard` | a | 3000 | 0.951, 0.995 | 0.951, 0.996 | 1502.0 | 1.000 | - | - |
| `rows_hazard` | t | 3000 | 0.951, 1.017 | 0.951, 1.017 | 1391.7 | 1.000 | - | - |
| `rows_hazard` | V | 3000 | 0.946, 0.984 | 0.958, 0.996 | 36.2 | 1.039 | 1.00 | 1.00 |
| `rows_hazard` | a:V | 3000 | 0.942, 0.965 | 0.948, 0.981 | 48.4 | 1.017 | 0.88 | 0.93 |
| `rows_ltmle` | 1 | 3000 | 0.957, 1.007 | 0.957, 1.008 | 1365.6 | 1.000 | - | - |
| `rows_ltmle` | dur | 3000 | 0.952, 1.003 | 0.952, 1.004 | 903.7 | 1.000 | - | - |
| `rows_ltmle` | V | 3000 | 0.955, 0.997 | 0.957, 1.013 | 44.1 | 1.001 | 1.00 | 1.00 |
| `rows_ltmle` | dur:V | 3000 | 0.945, 0.986 | 0.947, 1.017 | 29.2 | 1.012 | 0.87 | 0.92 |
| `rows_msm` | a | 3000 | 0.958, 1.013 | 0.958, 1.013 | 1795.4 | 1.000 | - | - |
| `rows_msm` | V | 3000 | 0.956, 0.981 | 0.958, 1.000 | 26.7 | 0.999 | 1.00 | 1.00 |
| `rows_msm` | a:V | 3000 | 0.948, 0.982 | 0.948, 1.005 | 37.2 | 1.008 | 0.88 | 0.93 |
| `rows_ratio` | V | 2250 | 0.960, 0.984 | 0.961, 0.993 | 59.0 | 1.009 | - | - |

sum of misses at 60,000 fits 1.36, at 200,000 0.84

### The joint test

Rejection of the true coefficients at 0.05, on fits of `laws2.py` (`rj.py`). The reference is the working law of plan section 2 (`joint.py`), with 2,000 draws.

| cell | terms | fits | reference, at 0.05 | at 0.01 | chi-square, at 0.05 |
| --- | --- | --- | --- | --- | --- |
| `packed` | 2 | 3000 | 0.0467 | 0.0120 | 0.1033 |
| `packed_joint` | 6 | 3800 | 0.0484 | 0.0105 | 0.1347 |
| `rows_difference` | 2 | 3000 | 0.0507 | 0.0080 | 0.0573 |
| `dense_joint`, 60 clusters of 20 | 6 | 4000 | 0.0508 | 0.0107 | 0.0973 |

Size on exact finite designs with the exact corrected curve, 20,000 samples each and 10,000 for the clustered ones (`joint.py thin`, `dense`, `other`, `few`, `weights`), at 0.05 and 0.01. The reference has 5,000 or 20,000 draws of eight directions:

| design | reference | chi-square |
| --- | --- | --- |
| rows, terms 2, thin 1 of 5 units | 0.0480 and 0.0088 | 0.1134 and 0.0519 |
| rows, terms 5, thin 1 of 5 units | 0.0469 and 0.0094 | 0.1040 and 0.0415 |
| rows, terms 8, thin 1 of 5 units | 0.0496 and 0.0089 | 0.1071 and 0.0432 |
| rows, terms 5, thin 1 of 4 units | 0.0503 and 0.0098 | 0.1207 and 0.0587 |
| rows, terms 5, thin 1 of 9 units | 0.0530 and 0.0093 | 0.0810 and 0.0271 |
| rows, terms 5, thin 2 of 5 units | 0.0469 and 0.0092 | 0.1477 and 0.0708 |
| rows, terms 8, thin 4 of 5 units | 0.0500 and 0.0107 | 0.2051 and 0.1174 |
| rows, terms 8, thin 4 of 4 units | 0.0530 and 0.0092 | 0.2733 and 0.1751 |
| 60 clusters of 4, terms 3 | 0.0507 and 0.0110 | 0.0808 and 0.0239 |
| 60 clusters of 4, terms 5 | 0.0482 and 0.0090 | 0.1024 and 0.0335 |
| 60 clusters of 4, terms 8 | 0.0490 and 0.0103 | 0.1475 and 0.0603 |
| 100 clusters of 4, terms 3 | 0.0506 and 0.0092 | 0.0650 and 0.0152 |
| 100 clusters of 4, terms 5 | 0.0486 and 0.0099 | 0.0801 and 0.0230 |
| 100 clusters of 4, terms 8 | 0.0492 and 0.0100 | 0.1091 and 0.0341 |
| rows, terms 3, all thin, 42 rows each | 0.0517 and 0.0103 | 0.0646 and 0.0156 |
| rows with lognormal weights of log SD 0.5, terms 8, thin 4 of 12 | 0.0384 and 0.0075 | 0.1349 and 0.0522 |
| rows with lognormal weights of log SD 1.0, terms 5, thin 1 of 12 | 0.0147 and 0.0019 | 0.1449 and 0.0621 |
| 24 clusters of 10, terms 4, dense | 0.0495 and 0.0104 | 0.1466 and 0.0648 |
| 24 clusters of 10, terms 2, one on five clusters | 0.0529 and 0.0109 | 0.1308 and 0.0654 |
| 24 clusters of 10, terms 4, one on five clusters | 0.0499 and 0.0103 | 0.1853 and 0.0930 |
| 30 clusters of 10, terms 5, one on five clusters | 0.0492 and 0.0103 | 0.1858 and 0.0916 |
| 38 clusters of 10, terms 6, dense | 0.0504 and 0.0103 | 0.1532 and 0.0649 |
| 38 clusters of 10, terms 6, one on five clusters | 0.0539 and 0.0112 | 0.1936 and 0.0978 |
| 60 clusters of 4, cluster weights of log SD 0.5, dense terms 8 | 0.0407 and 0.0065 | 0.1862 and 0.0801 |
| 60 clusters of 4, cluster weights of log SD 1.0, dense terms 5 | 0.0219 and 0.0031 | 0.2057 and 0.0990 |

The designs under 40 clusters hold the Hotelling bound on the count of clusters less 2.

## Notes

- *Binary variance.* The readings above used the pooled scale of rev 2. With the scale of 1 of rev 3, `rows_binary` at 40 rows reads 0.954 and 1.026 on 3,000 new fits, against 0.949 and 0.995: the same within error.
- *Log ratio, 30 rows, law 1.* One near-separated draw drives the SE ratios 1.384 and 1.112. Without the extreme draws they are 1.076 and 1.096.
- *Longitudinal shortfall at 12 scattered rows* (`diag.py`, 900 fits). By the fewest thin followers of a regimen:

  | fewest followers | share of fits | coverage of duration V under the rule |
  | --- | --- | --- |
  | 0 | 0.09 | 0.857 |
  | 1 | 0.34 | 0.809 |
  | 2 | 0.41 | 0.951 |
  | 3 or more | 0.15 | 0.993 |

- *Why a log ratio runs wide.* On the binary law of the first pilot the correlation of the standard error with the absolute error of the coefficient is 0.60 at 32 rows and 0.45 at 60, against -0.31 for the difference at 40. An interval of 1.96 standard deviations covers 0.944, 0.951 and 0.950.
- *In-sample studies* (20 draws each, `canonical_point_msm` and `canonical_longitudinal_msm`): row counts under 160 in 60 of 60 and 47 of 60 point coefficients at n = 500 and 1,000, and in 40 of 40 longitudinal ones at both. Under 40: none, none, 1 of 40 and none.
- *Share of the projection piece* (`share.py`, medians of six fits): plan section 5.
- *Effective thin rows*, median: 27.4 for 32 rows at g = 0.4, 37.8 for 44 rows, 34.1 for 60 rows with log SD 0.35.
- *The rule can narrow a rare interval.* The corrected standard error is more than 0.5% below today's in 0.1% of LTMLE MSM fits, 0.05% of blip fits and no difference projection.

## How to run

Python 3.13 with cleverly at the commit above. In this directory, with an empty `out/`:
`python laws.py SEED REPS LAW THIN CLUSTERED BINARY CROSSFIT KIND`, where CROSSFIT is 0 (in sample), 1 (five folds, GLM g) or 2 (five folds, known g) and KIND is
`em`, `lr`, `msm`, `blip` or `lmsm`. `read.py REGEX` prints the readings, `table.py` the table above, `exact.py` the exact checks, `laws2.py SEED REPS CELL [THIN]` runs the study laws into `out2/`, `size.py` prints their coverage tables, `rj.py` the joint test, `share.py CELL...` the
shares of the projection piece, `passp.py` the pass probabilities of the gates, and
`diag.py SEED` writes the counts of the diagnosis.
