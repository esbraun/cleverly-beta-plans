# X323 direct reproduction

Library commit `8eb4dc1501c890fbe451b5a0058a5f97610a2f55`. [probe.py](probe.py) uses a fixed
384-row, 48-cluster binary-outcome fixture, with eight rows per cluster and four
per arm. The fits use logistic regression, in-sample or four cluster-preserving
folds. For the repeated helpers the cross-fitted fits use three independently
assigned splits with seed 42. The in-sample fit has no repeated split, so a
singleton draw sequence exercises the helper arithmetic there. No study,
simulation or bootstrap refits were run.

Run from the plans checkout with the local library virtual environment, setting
`PYTHONPATH` to the absolute path to `cx-x323-lib/src` and running
`rows/X323/probe.py`. The script verifies that the imported `cleverly` is under
that path. The environment lacked required dependency `cloudpickle`; version
3.1.3 was installed in a temporary target and added with `site.addsitedir` before
running the script via `runpy.run_path(..., run_name="__main__")`.

## Variance, covariance and metadata

The table reports omitted-code variance divided by explicit-code variance,
or equality of the covariance matrices. All comparisons emitted zero warnings
(the fit itself emitted its usual binary-outcome-tail warning). Both inputs
record 48 clusters and 384 rows in every single-draw fit.

| Function / case | In-sample | Stacked | Fold-evaluated |
| --- | --- | --- | --- |
| `transform_estimate` log of ey1 | 0.987659 | 1.000162 | ValueError naming cluster |
| `smooth_contrast` ey1 - ey0 | 9.733885 | 9.927389 | 1 |
| `ratio_contrast` ey1 / ey0 | 9.597526 | 9.774956 | 1 |
| `linear_functional` ey1 - ey0 | 9.733885 | 9.927389 | 1 |
| `estimate_covariance` pair | unequal | unequal | equal |
| `estimate_covariance` singleton | unequal | unequal | equal |
| `median_covariance` pair | unequal | unequal | equal |
| `median_covariance` singleton | equal | equal | equal |
| `median_derived` without transform | 1 | 1 | 1 |
| `median_derived` log of ey1 + ey0 | 0.639550 | 0.639747 | CapabilityError (see below) |

For the first four rows, every returned omitted-code estimate reports
`n_clusters=384`; every explicit-code estimate reports 48. On the fold-evaluated
contrast, ratio and linear functional the stored partition is sufficient for
the same variance, but the cluster count is still wrong. In-sample and stacked
covariance matrix entries differ, including when a single name is selected.
For example, the in-sample two-name matrix with omitted codes is

```text
[[1.169580461604e-03, 9.659105488806e-08],
 [9.659105488806e-08, 1.360888648496e-03]]
```

and with the correct codes is

```text
[[0.001184194394, 0.000924249283],
 [0.000924249283, 0.000924249283]]
```

The variance gap in this fixed fixture can go in either direction. For example,
the in-sample contrast has SE 0.05030 with omitted codes and 0.01612 with
explicit codes, while the log-transformed in-sample median has SE 0.04236 with
omitted codes and 0.05297 with explicit codes. These are illustrative
reproductions, not estimates of typical variance bias.

The median callback always passes the codes to the per-draw smooth contrast,
isolating the helper's own argument (as the result methods do). The plain
median returns the same variance and cluster count under both calls because the
callback already did the computation. The singleton median covariance uses
each draw's stored variance directly. The centered transformed medians lose
their cluster count when the outer argument is omitted. The fold-evaluated
transformed median catches the missing-cluster ValueError and rethrows a
CapabilityError about the log transform's domain, even though the draw's
positive contrast value 1.1875 has a finite real logarithm.

The lower-level `covariance_rule` and `shared_partition` helpers returned the same
rule/partition in both variants. A fold partition contains the fit's cluster
codes.

## Bootstrap helpers

A fabricated record of 41 finite, fixed draw values for each input, with a
cluster-resampling BCa summary attached, exercises the acceleration path of
`derived_bootstrap` and its `with_derived_bootstrap` wrapper without running any
bootstrap fit. Both functions return these accelerations (omitted vs explicit).

| Fit | Omitted | Explicit |
| --- | ---: | ---: |
| In-sample | -0.003057254936 | -0.027777777778 |
| Stacked | -0.003062189236 | -0.027777777778 |
| Fold-evaluated | -0.003067727333 | -0.027660129367 |

The two-sided limits coincide at the extremes of these fabricated draws.
Both functions silently read different acceleration when the caller omits codes.
The percentile path does not use the supplied cluster argument, and the
no-bootstrap path returns immediately.

## Callers with no cluster codes

Static inspection of source callers found explicit `cluster=None` in
`estimators/atmle_result.py:520` (ATM result contrast; its estimates set
`n_clusters=n` at lines 1170 and 1322). Mediation's internal effects and its
result covariance, contrast and ratio omit the argument
(`estimators/mediation.py:537,568,628,1385,1389,1435`); their `make_estimate`
calls use independent rows. The continuous-time survival result's contrast
and ratio omit it (`survival/result.py:1449,1552`); the continuous-time bootstrap
engine explicitly declares no clusters (`survival/engine.py:3082`).
Ordinary result callers pass their data's cluster array, which is None for
independent rows, and the helpers forward the supplied argument.
