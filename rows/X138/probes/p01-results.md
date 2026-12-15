# p01: one fit of each default-library candidate

`python rows/X138/probes/p01_member_cost.py 10000x355 30000x355` (classification) and
`... 10000x100 30000x100 --task regression`, cleverly-tmle `01179260`-era main (2026-12-07), 4-core
cloud session, BLAS and OpenMP at one thread, the two calls run side by side. Gaussian design.

| task | rows x width | hist_gradient_boosting s | random_forest s | lasso s |
| --- | --- | --- | --- | --- |
| classification | 10,000 x 355 | 7.1 | 36.7 | 13.4 |
| classification | 30,000 x 355 | 14.0 | 155.5 | 39.7 |
| regression | 10,000 x 100 | 1.7 | 122.2 | 0.2 |
| regression | 30,000 x 100 | 3.1 | 481.1 | 0.4 |

The forest is the cost: about n^1.3 in rows, and the regression forest considers every column
at each split (scikit-learn's `max_features=1.0` for regressors), so at 100 columns it is 3x the
classifier at 355. Extrapolated (n^1.3, an extrapolation, not a run) to one training fold of
100k rows: a classification forest about 650 s at 355 columns, a regression forest about
2,000 s at 100 columns. A default Super Learner fit is 5 inner folds plus a refit of each
candidate, so one nuisance fit with a forest costs about 6 forest fits.
