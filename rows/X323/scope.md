# X323 Refuse a derived estimate of a clustered fit that gets no cluster codes

Fix row, found on 2026-12-23 by the review of the batch in cleverly-tmle PR 1285. Priority S2 is proposed: the
standard error is wrong without a warning, but only when a caller of a function in `cleverly.inference.results`
leaves out an argument. The result methods pass it.

## Evidence

At PR 1285 head `70bfde6b15cf`, on a fit of 960 rows in 40 clusters, `transform_estimate` and `smooth_contrast`
called without `cluster=` treat the rows as independent and say nothing:

| fit | variance over the right one | standard error over the right one |
| --- | --- | --- |
| in sample | 0.641 | 0.80 |
| stacked cross-fitted | 0.640 | 0.80 |
| fold-evaluated | `smooth_contrast` is right; `transform_estimate` refuses since PR 1285 | |

This is one sample of one law, so the size will differ elsewhere. The interval is then about 20% too short there.
The behaviour is older than the batch. The docstring says that `None` means independent rows, but the estimate
itself records `n_clusters` below `n`, so the function can tell.

`ratio_contrast`, `linear_functional`, `estimate_covariance`, `median_derived` and `median_covariance` take the
same optional argument. They were not run.

## First step

Run each function that takes `cluster=` without it, on an in-sample, stacked and fold-evaluated clustered fit, and
compare with the call that passes it. List the internal callers that pass `None` on purpose.

## Acceptance criteria

- A call whose inputs record fewer clusters than rows, without cluster codes, raises an error that names the
  argument. Decide in the plan whether a fit with replicate weights or a jackknife variance needs an exception.
- Unclustered fits, and calls that pass the codes, do not change by a bit.
- A test covers each function, and fails when the check is removed.
