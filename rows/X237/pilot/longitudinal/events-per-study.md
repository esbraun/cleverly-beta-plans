# Events per column in one replicate of each registered in-sample study

cleverly-tmle `40bdbdc3`, 2026-12-23. `E` is the smaller of the weighted events and non-events among the rows fitted, and the ratio is `d / (4 E)`. The limit is .02.
Scripts: [scan/events_scan.py](scan/events_scan.py), [scan/point_scan.py](scan/point_scan.py). Only the regression with the largest ratio of each study is shown. A constant learner is left out.

## Longitudinal

| study | n | regression, learner | columns | rows | E | ratio |
| --- | --- | --- | --- | --- | --- | --- |
| `isotonic-binding` | 2000 | `_fit_node_regression/LogisticRegression` | 2 | 503 | 4.0 | 0.125 |
| `long-horizon-sdr` | 4000 | `_fit_node_regression/QuasiBinomialGLM` | 5 | 207 | 31.0 | 0.0403 |
| `hazard-time-varying` | 2000 | `fit_continuation/LastL` | 5 | 360 | 32.1 | 0.0389 |
| `hazard-time-varying-multinode` | 2000 | `fit_continuation/LastL` | 4 | 341 | 25.8 | 0.0388 |
| `long-horizon-categorical-ltmle` | 28000 | `_fit_node_regression/QuasiBinomialGLM` | 5 | 230 | 33.0 | 0.0379 |
| `point-treatment-survival` | 2000 | `_fit_node_regression/QuasiBinomialGLM` | 2 | 586 | 17.0 | 0.0294 |
| `longitudinal-repeated-outcome` | 3000 | `_fit_node_regression/QuasiBinomialGLM` | 5 | 328 | 69.0 | 0.0181 |
| `eliminated-competing-events` | 16000 | `_fit_node_regression/CellMeans` | 2 | 91 | 33.0 | 0.0152 |
| `point-treatment-survival-policies` | 2000 | `_fit_node_regression/QuasiBinomialGLM` | 7 | 927 | 117.0 | 0.015 |
| `canonical-ltmle-survival` | 2000 | `_fit_node_regression/QuasiBinomialGLM` | 3 | 300 | 56.0 | 0.0134 |
| `option-markov-order` | 2000 | `_fit_node_regression/LinearRegression` | 3 | 216 | 57.0 | 0.0132 |
| `long-horizon-ltmle` | 4000 | `_fit_node_regression/QuasiBinomialGLM` | 3 | 195 | 60.0 | 0.0125 |
| `clustered-few-cluster-tmle` | 200 | `_fit_node_regression/QuasiBinomialGLM` | 2 | 117 | 40.0 | 0.0125 |
| `hazard-mtp` | 2000 | `fit_hazards/HazardLogistic` | 7 | 923 | 141.0 | 0.0124 |
| `longitudinal-sdr` | 2000 | `_fit_node_regression/QuasiBinomialGLM` | 3 | 322 | 62.0 | 0.0121 |
| `full-refit-bootstrap-and-derived-contrasts` | 2000 | `_fit_node_regression/CellMeans` | 2 | 118 | 44.0 | 0.0114 |
| `weighted-ltmle` | 2000 | `_fit_node_regression/QuasiBinomialGLM` | 3 | 370 | 71.7 | 0.0105 |
| `point-survival-hazard` | 2000 | `fit_hazards/LogisticRegression` | 3 | 1274 | 76.0 | 0.0099 |
| `known-node-mechanisms` | 2000 | `_fit_node_regression/ColumnQuasiBinomial` | 2 | 359 | 53.0 | 0.0094 |
| `hazard-msm` | 2000 | `fit_hazards/InteractionLogistic` | 3 | 700 | 80.0 | 0.0094 |
| `option-ratio-trim-hazard` | 2000 | `fit_hazards/Logistic` | 2 | 1531 | 54.0 | 0.0093 |
| `canonical-categorical-ltmle` | 2000 | `_fit_node_regression/QuasiBinomialGLM` | 2 | 152 | 61.0 | 0.0082 |
| `option-stopping-ltmle` | 2000 | `_fit_node_regression/QuasiBinomialGLM` | 3 | 582 | 95.0 | 0.0079 |
| `canonical-ltmle` | 2000 | `_fit_node_regression/QuasiBinomialGLM` | 3 | 583 | 96.0 | 0.0078 |
| `option-ratio-trim` | 2000 | `_fit_node_regression/LinearRegression` | 2 | 320 | 65.0 | 0.0077 |
| `hazard-multinode` | 2000 | `fit_hazards/HistoryLogistic` | 5 | 1207 | 163.0 | 0.0077 |
| `replicate-weight-ltmle` | 2480 | `_fit_node_regression/BinaryCellLogistic` | 4 | 353 | 151.7 | 0.0066 |
| `point-survival-curve` | 2000 | `fit_hazards/LogisticRegression` | 3 | 909 | 123.0 | 0.0061 |
| `longitudinal-msm` | 2500 | `_fit_node_regression/QuasiBinomialGLM` | 3 | 763 | 123.0 | 0.0061 |
| `survival-node-bounds` | 2000 | `_fit_pooled_hazards/PooledHazardGLM` | 4 | 9111 | 175.0 | 0.0057 |
| `separable-effects` | 16000 | `fit_hazards/CellMeans` | 3 | 448 | 144.0 | 0.0052 |
| `longitudinal-repeated-sdr` | 12000 | `_fit_node_regression/CellMeansOnOutcomes` | 5 | 1154 | 240.0 | 0.0052 |
| `stochastic-categorical-ltmle` | 2000 | `_fit_node_regression/QuasiBinomialGLM` | 4 | 485 | 207.0 | 0.0048 |
| `sequential-baselines` | 8000 | `_fit_node_regression/GLM` | 5 | 672 | 326.8 | 0.0038 |
| `longitudinal-mtp` | 2000 | `_fit_node_regression/QuasiBinomialGLM` | 12 | 2000 | 973.0 | 0.0031 |
| `survival-ctmle` | 1000 | `_fit_pooled_hazards/GLM` | 7 | 1551 | 588.0 | 0.003 |
| `mtp-pricing` | 5000 | `_fit_node_regression/LinearRegression` | 9 | 5000 | 1026.5 | 0.0022 |
| `mtp-tuning-extensions` | 2000 | `_fit_node_regression/QuasiBinomialGLM` | 5 | 2000 | 678.8 | 0.0018 |
| `vector-mtp` | 2000 | `_fit_node_regression/SquaredLogistic` | 5 | 2000 | 787.0 | 0.0016 |
| `mtp-tuning` | 2000 | `_fit_node_regression/QuasiBinomialGLM` | 4 | 2000 | 715.3 | 0.0014 |
| `longitudinal-repeated-ipsi` | 8000 | `_fit_node_regression/CellMeansBackoff` | 8 | 5569 | 1503.0 | 0.0013 |
| `mtp-policy-variance` | 5600 | `_fit_node_regression/QuasiBinomialGLM` | 7 | 5600 | 1487.0 | 0.0012 |
| `mtp-boundaries` | 5000 | `_fit_node_regression/QuasiBinomialGLM` | 6 | 5000 | 1926.0 | 0.0008 |
| `longitudinal-incremental-dropout` | 80000 | `_fit_node_regression/CellMeans` | 6 | 34260 | 8662.0 | 0.0002 |
| `longitudinal-incremental` | 96000 | `_fit_node_regression/CellMeans` | 6 | 48000 | 23863.1 | 0.0001 |
| `parametric-gformula` | 8000 | none counted | | | | |
| `default-simultaneous-bands` | 1000 | none counted | | | | |
| `canonical-ltmle-competing` | 4000 | none counted | | | | |
| `band-t-reference` | 1000 | none counted | | | | |

## Point

| study | n | row | columns | rows | E | ratio |
| --- | --- | --- | --- | --- | --- | --- |
| `projection-compositions` | 4000 | `T49.in_sample.missing_treatment` | 18 | 2538 | 521.0 | 0.0086 |
| `case-control-known-prevalence` | 2000 | `T-case-control.design-ii` | 5 | 6000 | 160.5 | 0.0078 |
| `two-phase-tmle` | 4000 | `T-two-phase-tmle.case-cohort.fitted` | 3 | 1436 | 115.5 | 0.0065 |
| `ctmle-oat-per-arm-parametric-extensions` | 1500 | `C11.k_arms` | 11 | 1500 | 679.0 | 0.0041 |
| `clustered-in-sample-tmle` | 400 | `T11.in_sample` | 3 | 474 | 215.0 | 0.0035 |
| `ctmle-oat-per-arm-parametric` | 1500 | `C11.binary` | 7 | 1500 | 745.0 | 0.0023 |
| `canonical-tmle` | 1000 | `T01.binary` | 4 | 1000 | 475.0 | 0.0021 |
| `canonical-ctmle-oat` | 1000 | `C03` | 4 | 1000 | 480.0 | 0.0021 |
| `canonical-multi-arm-ctmle-selector` | 1500 | `C02.greedy` | 5 | 1500 | 700.0 | 0.0018 |
| `canonical-multi-arm-ctmle-oat` | 1500 | `C04` | 5 | 1500 | 725.0 | 0.0017 |
| `vector-mtp` | 2000 | `T34` | 5 | 2000 | 765.0 | 0.0016 |
| `learned-rule-optimal-compositions` | 2000 | `T57.in_sample` | 6 | 2000 | 962.0 | 0.0016 |
| `learned-rule-in-sample` | 2000 | `T43` | 6 | 2000 | 974.0 | 0.0015 |
| `option-outcome-by-arm` | 2000 | `T53.in_sample.binary` | 2 | 2000 | 362.0 | 0.0014 |
| `canonical-ctmle-sequences` | 2000 | `C09.lasso` | 5 | 2000 | 890.0 | 0.0014 |
| `known-treatment-mechanism-drtmle` | 2000 | `D06.none_three_arm` | 5 | 2000 | 944.0 | 0.0013 |
| `ctmle-derivative` | 2000 | `C10.in_sample` | 5 | 2000 | 987.0 | 0.0013 |
| `option-stopping-point` | 2000 | `T52.scaled_var.one_step.binary` | 4 | 2000 | 927.0 | 0.0011 |
| `known-treatment-mechanism` | 2000 | `T31` | 4 | 2000 | 947.0 | 0.0011 |
| `canonical-stratified-tmle` | 2000 | `T13` | 3 | 2000 | 699.0 | 0.0011 |
| `canonical-stratified-incremental-msm` | 2000 | `T15` | 3 | 2000 | 657.0 | 0.0011 |
| `canonical-ctmle-selector` | 2000 | `C01.greedy` | 4 | 2000 | 920.0 | 0.0011 |
| `option-treatment-adjustment` | 2000 | `T54.in_sample` | 4 | 2000 | 986.0 | 0.001 |
| `option-patience` | 2000 | `C12.greedy` | 4 | 2000 | 981.0 | 0.001 |
| `policy-point-mtp` | 2000 | `T22` | 3 | 2000 | 795.0 | 0.0009 |
| `stochastic-regimes` | 2000 | `T20` | 2 | 2000 | 996.0 | 0.0005 |
| `deterministic-regimes` | 2000 | `T19` | 2 | 2000 | 942.0 | 0.0005 |
| `projection-methods` | 4000 | `T49.drtmle.known` | 3 | 4000 | 1925.0 | 0.0004 |
| `drtmle-one-wrong` | 4000 | `D06.qg` | 3 | 4000 | 1997.0 | 0.0004 |
| `weighted-tmle` | 2000 | `T06` | 0 | 2000 | 432.9 | 0.0 |
| `multi-arm-mar-drtmle` | 2000 | `D09` | 0 | 1032 | 473.0 | 0.0 |
| `mar-tmle` | 2000 | `T25` | 0 | 939 | 449.0 | 0.0 |
| `mar-natural-course-tmle` | 2000 | `T25` | 0 | 924 | 453.0 | 0.0 |
| `mar-drtmle` | 2000 | `D08` | 0 | 933 | 431.0 | 0.0 |
| `mar-attributable-tmle` | 2000 | `T25` | 0 | 957 | 478.0 | 0.0 |
| `composite-missing-drtmle` | 2000 | `D10.outcome` | 0 | 943 | 470.0 | 0.0 |
| `cde-tmle` | 2000 | `T30` | 0 | 1207 | 480.0 | 0.0 |
| `canonical-multi-arm-tmle` | 1500 | `T08` | 0 | 1500 | 709.0 | 0.0 |

No binary in-sample regression read: `adaptive-iptw`, `band-t-reference`, `canonical-stratified-msm-identity`, `categorical-incremental`, `clustered-few-cluster-tmle`, `ctmle-oat-per-arm`, `ctmle-oat-per-arm-strata-missing`, `default-simultaneous-bands`, `full-refit-bootstrap-and-derived-contrasts`, `incremental-interventions`, `known-score-att`, `learned-weighted-tmle`, `point-msm`, `point-mtp-tuning`, `replicate-weight-tmle`, `shift-policies`.
