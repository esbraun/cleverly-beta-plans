# Widest regression of each registered in-sample longitudinal study

One replicate of each study's primary at cleverly-tmle `40bdbdc3`, 2026-12-23. A regression counts when a longitudinal nuisance routine
fits it on one fold. The ratio is columns per effective row it was fitted on (Kish size of the weights). The last column scales the ratio to the smallest
`n` among the study's calibration cells, as `ratio * n / n_min`. Learners that build their own columns inside (`CellMeans`) count the columns handed to them, and a
constant learner (`DummyClassifier`) counts none. Rows and persons are not told apart here, so a pooled fit reads visits.

| study | primary n | routine and learner | columns / rows | ratio | at smallest n |
| --- | --- | --- | --- | --- | --- |
| `clustered-few-cluster-tmle` | 200 | `_fit_node_regression`, `QuasiBinomialGLM` | 2 / 108 | 0.0185 | 0.037 (n=100) |
| `eliminated-competing-events` | 16000 | `_fit_node_regression`, `CellMeans` | 2 / 91 | 0.022 | 0.022 (n=16000) |
| `separable-effects` | 16000 | `fit_hazards`, `CellMeans` | 3 / 304 | 0.0099 | 0.0099 (n=16000) |
| `survival-ctmle` | 1000 | `_fit_pooled_hazards`, `GLM` | 7 / 1498 | 0.0047 |  |
| `hazard-msm` | 2000 | `fit_hazards`, `InteractionLogistic` | 3 / 700 | 0.0043 | 0.0043 (n=2000) |
| `hazard-mtp` | 2000 | `fit_hazards`, `HazardLogistic` | 7 / 923 | 0.0076 | 0.0076 (n=2000) |
| `hazard-multinode` | 2000 | `fit_hazards`, `HistoryLogistic` | 6 / 1177 | 0.0051 | 0.0051 (n=2000) |
| `hazard-time-varying` | 2000 | `fit_continuation`, `LastL` | 6 / 325 | 0.0185 | 0.0185 (n=2000) |
| `hazard-time-varying-multinode` | 2000 | `fit_continuation`, `LastL` | 4 / 267 | 0.015 | 0.015 (n=2000) |
| `isotonic-binding` | 2000 | `_fit_node_regression`, `LogisticRegression` | 2 / 503 | 0.004 | 0.004 (n=2000) |
| `canonical-ltmle` | 2000 | `_fit_node_regression`, `QuasiBinomialGLM` | 3 / 456 | 0.0066 | 0.0066 (n=2000) |
| `weighted-ltmle` | 2000 | `_fit_node_regression`, `QuasiBinomialGLM` | 3 / 344 | 0.0087 | 0.0087 (n=2000) |
| `canonical-categorical-ltmle` | 2000 | `_fit_node_regression`, `QuasiBinomialGLM` | 2 / 152 | 0.0132 | 0.0132 (n=2000) |
| `stochastic-categorical-ltmle` | 2000 | `_fit_node_regression`, `QuasiBinomialGLM` | 2 / 232 | 0.0086 | 0.0086 (n=2000) |
| `longitudinal-mtp` | 2000 | `_fit_node_regression`, `QuasiBinomialGLM` | 12 / 2000 | 0.006 | 0.006 (n=2000) |
| `vector-mtp` | 2000 | `_fit_node_regression`, `SquaredLogistic` | 6 / 2000 | 0.003 | 0.003 (n=2000) |
| `mtp-boundaries` | 5000 | `_fit_node_regression`, `QuasiBinomialGLM` | 6 / 5000 | 0.0012 | 0.003 (n=2000) |
| `mtp-pricing` | 5000 | `_fit_node_regression`, `QuasiBinomialGLM` | 11 / 5000 | 0.0022 | 0.0055 (n=2000) |
| `mtp-tuning` | 2000 | `_fit_node_regression`, `QuasiBinomialGLM` | 4 / 2000 | 0.002 | 0.002 (n=2000) |
| `mtp-tuning-extensions` | 2000 | `_fit_node_regression`, `QuasiBinomialGLM` | 5 / 2000 | 0.0025 | 0.0025 (n=2000) |
| `mtp-policy-variance` | 5600 | `_fit_node_regression`, `QuasiBinomialGLM` | 7 / 5600 | 0.0013 | 0.0018 (n=4000) |
| `longitudinal-sdr` | 2000 | `_fit_node_regression`, `QuasiBinomialGLM` | 3 / 308 | 0.0097 | 0.0194 (n=1000) |
| `longitudinal-incremental` | 96000 | `_fit_node_regression`, `CellMeans` | 6 / 48000 | 0.0001 | 0.0019 (n=5000) |
| `longitudinal-incremental-dropout` | 80000 | `_fit_node_regression`, `CellMeans` | 6 / 34260 | 0.0002 | 0.002 (n=8000) |
| `longitudinal-msm` | 2500 | `_fit_node_regression`, `QuasiBinomialGLM` | 3 / 281 | 0.0107 | 0.0134 (n=2000) |
| `canonical-ltmle-survival` | 2000 | `_fit_node_regression`, `QuasiBinomialGLM` | 3 / 300 | 0.01 | 0.01 (n=2000) |
| `canonical-ltmle-competing` | 4000 | no counted regression  | | | |
| `longitudinal-repeated-outcome` | 3000 | `_fit_node_regression`, `QuasiBinomialGLM` | 5 / 328 | 0.0152 | 0.0057 (n=8000) |
| `longitudinal-repeated-ipsi` | 8000 | `_fit_node_regression`, `CellMeansBackoff` | 8 / 5569 | 0.0014 | 0.0014 (n=8000) |
| `longitudinal-repeated-sdr` | 12000 | `_fit_node_regression`, `CellMeansOnOutcomes` | 5 / 1148 | 0.0044 | 0.0066 (n=8000) |
| `long-horizon-ltmle` | 4000 | `_fit_node_regression`, `QuasiBinomialGLM` | 3 / 195 | 0.0154 | 0.0154 (n=4000) |
| `long-horizon-categorical-ltmle` | 28000 | `_fit_node_regression`, `QuasiBinomialGLM` | 5 / 230 | 0.0217 | 0.1519 (n=4000) |
| `long-horizon-sdr` | 4000 | `_fit_node_regression`, `QuasiBinomialGLM` | 5 / 207 | 0.0242 | 0.0242 (n=4000) |
| `option-stopping-ltmle` | 2000 | `_fit_node_regression`, `QuasiBinomialGLM` | 3 / 426 | 0.007 | 0.007 (n=2000) |
| `option-ratio-trim` | 2000 | `_fit_node_regression`, `LinearRegression` | 2 / 320 | 0.0063 |  |
| `option-markov-order` | 2000 | `_fit_node_regression`, `LinearRegression` | 3 / 216 | 0.0139 | 0.0139 (n=2000) |
| `point-treatment-survival` | 2000 | `_fit_node_regression`, `QuasiBinomialGLM` | 2 / 462 | 0.0043 | 0.0043 (n=2000) |
| `point-survival-hazard` | 2000 | `fit_hazards`, `LogisticRegression` | 3 / 926 | 0.0032 | 0.0032 (n=2000) |
| `point-survival-curve` | 2000 | `fit_hazards`, `LogisticRegression` | 3 / 909 | 0.0033 | 0.0033 (n=2000) |
| `point-treatment-survival-policies` | 2000 | `_fit_node_regression`, `QuasiBinomialGLM` | 7 / 927 | 0.0076 | 0.0076 (n=2000) |
| `survival-node-bounds` | 2000 | `_fit_node_regression`, `QuasiBinomialGLM` | 2 / 566 | 0.0035 | 0.0035 (n=2000) |
| `known-node-mechanisms` | 2000 | `_fit_node_regression`, `ColumnQuasiBinomial` | 2 / 359 | 0.0056 |  |
| `sequential-baselines` | 8000 | `_fit_node_regression`, `GLM` | 5 / 672 | 0.0074 | 0.0296 (n=2000) |
| `parametric-gformula` | 8000 | no counted regression  | | | |
| `default-simultaneous-bands` | 1000 | no counted regression  | | | |
| `band-t-reference` | 1000 | no counted regression  | | | |
| `full-refit-bootstrap-and-derived-contrasts` | 2000 | `_fit_node_regression`, `CellMeans` | 2 / 118 | 0.0169 | 0.0338 (n=1000) |
| `option-ratio-trim-hazard` | 2000 | `fit_hazards`, `Logistic` | 2 / 1531 | 0.0013 |  |
| `replicate-weight-ltmle` | 2480 | `_fit_node_regression`, `BinaryCellLogistic` | 4 / 353 | 0.0113 |  |
