**Verdict: amend then implement.** The amendments are text only. No further plan review is needed.

Read: plan rev 3 at plans commit `ed024253` (rev 2 was `1e10f3b7`), code at cleverly-tmle `908fdb1e`.
Counts: 0 blockers, 0 majors, 4 minors, 2 nits.

`S`, `I` and `C` are the plan's abbreviations. `R` is `src/cleverly/inference/results.py`. Scripts ran in a scratch directory that is deleted. Each
number states how to get it again.

## The findings of review 2

| finding | fixed | evidence |
| --- | --- | --- |
| 1 major, `D` of a derived contrast | yes, with two gaps (1, 2) | run A: `ClusterReference.reference_df` with the derived curve can be called from the result, gives every reported df exactly, and gives the level difference the df of `ate_regimen` |
| 2 major, licence of `wald_t` | yes, with one gap (3) | run B: every estimate of `spread0`, `spread1` and `packed` matches `G42.clustered`. No estimate of `sizes` does. A thin blip, contrast and level are gated on matching cells |
| 3 major, `dense40` | yes | run C: the pass probability at 0.940 is 0.624 at 20,000 fits and 0.993 at 60,000 |
| 4 minor, status record | yes | the position, noun, `PRECEDENCE`, status table and F28 are named. F28 exists (`docs/roadmap.md:2560`) and already owns the neighbouring statuses |
| 5 minor, two warnings | yes | both are in the code table and the test list |
| 6 minor, rounding at three | yes | `_integral` (`C:1201`) snaps within 1e-9 relative. The test covers 1,000 scales |
| 7 minor, `_g42_clustered` | yes | `_largest` (`cluster_limits.py:62`) takes the largest imbalance and the fewest clusters. 200 of 10, 250 of 8, 250 of 8 and 200 of 10 give 1.00 and 200, today's limits |
| 8 nit, `packed` | yes | section 5 |

## New findings

### 1. Minor: the changed callback of `median_derived` breaks five closures the plan does not list

Section 3 says that `median_derived` "hands its callback the split's index with its estimates". The code calls `function(estimates)` (`R`, in the loop of
`median_derived`). `grep -rn "median_derived(" src` finds five other callers, and each passes a closure with one argument:

- `src/cleverly/estimators/base.py:1132` and `:1246`;
- `src/cleverly/longitudinal/estimator.py:2844`, `:3031` and `:3457`.

With a second argument each raises `TypeError`. `contrast()` and `ratio()` of every repeated fit would fail, with the message renamed "draw 1 of R".
"No other caller passes it" in that row is about `reference_of`, not about this change.

*Fix.* List the five closures in the code table and change them in the same commit, with the docstring of `function`. Or leave `function` as it is
and give `median_derived` a separate keyword that only the SNMM passes. Run the repeat tests of the point and longitudinal estimators.

### 2. Minor: `contrast()` on a fit that is withheld as a whole would raise

`cluster_reference_df` raises below three effective clusters. The callback is described as the call of `reference_df` "when given", with no condition on the status. Section 2
limits the rule to an estimate that shows an interval, but the code table does not repeat that. The listed test uses the mixed fit, whose fit-wide count is at least three, so it cannot fail.

Evidence: one `nf.fit` of the study's outcome law with balanced A2 and `u` SD 1, 51 clusters (one of 1,300 rows, 50 of 14), `numpy.random.default_rng(6)`, split seed 7. Then
`contrast(p[0] - p[1])` of the two levels, and `_cluster_reference(r.data).reference_df("derived", curve)`:

```
giant no_cluster_variance_plugin 2.3532180256500763 contrast today no_cluster_variance_plugin None
plan D raises ValueError a Student t reference needs at least 3 effective clusters; these rows hold 2.4. ...
```

A callback that runs anyway could also replace the fit's status with `few_deciding_clusters_plugin`.

*Fix.* State that `smooth_contrast` calls `reference_of` only when the combined status of the inputs supplies inference. Test `contrast()` on a fit whose own status is `no_cluster_variance_plugin`: the status
stands and no error is raised.

### 3. Minor: a red thin cell would count against `wald` and not `wald_t`

`kinds_of` (`tests/studies/evidence/support_dispositions.py:1577`) says which kind a red calibration cell measures. It reads `wald_t` only for the studies in `T_REFERENCE_SLUGS` and the cells in
`T_REFERENCE_CELLS`. For a cell of the new study:

```
>>> sd.kinds_of(positive("snmm-clustered-thin", "property", "interval_calibration/spread0_first__rule"))
('wald',)
```

Two tests in `tests/unit/test_support_dispositions.py` guard this map. One reads rows that license `wald_t` and not `wald`, the other rows that license `wald` and not `wald_t`.
`G42.clustered` will license both, so neither reads it. The omission passes the suite, and a red thin cell would leave the t licence standing in that ledger.

*Fix.* Add the gated thin cells to `T_REFERENCE_CELLS`. Leave the dense cells and `s2c` as `wald`. Add a test that the thin cells of a row that licenses both kinds read `wald_t`. List both in section 3.

### 4. Minor: the `K_e` limit on the support row is false as worded

The row's limit is to say "no gated cell has a `K_e` below about 3.8". That is the smallest value of `packed`. Six scattered rows sometimes share clusters, so the scattered cells go lower.
Run B gives a smallest `K_e` of 3.41 for the first blip of `spread0`, with 0.15% of fits below 3.8, and 3.30 for level (1,1) of `spread1`.

*Fix.* Write that the gated cells have a typical `K_e` of about 3.9 to 6.4, that at most about 0.2% of their fits fall below 3.8, and that the range from 3 to 3.8 is therefore shown and not measured on its own.
The study can publish the share for each cell.

### 5. Nit: a mean of two correlated levels does not keep "the t it reads today"

It keeps a t, with a different df: 24.9 against 27.6 on 110 clusters, and 19.1 against 20.4 on 50 (run A). The new value is the right one, because it reads the mean's own curve. *Fix.* "keeps a t reference".

### 6. Nit: a full stop is missing

In the `_support_rows.py` row of section 3: "although a t shows from 3 If the study is red".

## Checks with no finding

- **(a) The derived reference.** `data` is on the result and `_cluster_reference(data)` (`longitudinal/estimator.py:5617`) sets no rows, arms or centring by name, so the name of a derived estimate reads the same design as any other.
  The curve is at hand in `smooth_contrast` before `make_estimate`. A ratio, its log transform and the untransformed ratio give one df, because every count is free of the curve's scale. On repeats the transform is applied after the split's result,
  and `transform_estimate` carries the df over. A constant function gives a zero curve and reads the design df without an error.
- **(b) The index.** Apart from finding 1 it is right. `_draw_estimates` (`S:4360`) builds the mappings in the order of `self.repeats`, so the index names the split's record. `with_precedent_status` (`I:4194`) then
  withholds the median when any split's derived status is withheld, and takes the support record of a draw that holds that status.
- **(c) The matcher.** The key has no fold count for a single split, so five folds match, and the row's own limit already says five or more. `spread1` on its new clusters is sound:
  over 18,933 fits the rule covers 0.951, 0.949 and 0.950 for the modifier, contrast and level (1,1).
- **(d) Sizes.** Run C. The nine thin and eight dense gates miss with total probability 0.035 at 0.945, so "at most 0.04" is right. At the prototype's coverages the largest miss is 0.0067, for the `dense40` modifier at 0.940, so
  "less than 0.02" is right. That gate stays the most exposed: at 0.938, one Monte Carlo SE lower, it passes with probability 0.66. The red reading declares what that would mean.
- **(e) Consistency.** Thin gates 2 + 3 + 2 + 2 = 9 and dense gates 4 + 4 = 8. Fits 5 x 60,000 + 20,000 + 5 x 10,000 = 370,000, at 0.12 seconds 12.3 CPU-hours. 8,837 + 2,704 = 11,541. The prototype row of
  `spread1` says which clusters it used. `sizes` had no prototype in the plan. Run B gives 0.956 and 0.955 on it.

## Runs

**Run A.** `nf.fit(nf.CELLS["clustered_equal"], frame, 7)` on the outcome law of section 5 with balanced A2 and `u` SD 1, `numpy.random.default_rng(5)`. "Plan" is
`_cluster_reference(r.data).reference_df("derived", r.contrast(...).influence_curve)`. `None` is normal. For the reported estimates the largest difference between that call and the stored df was 0.0 on both designs.

| `contrast()` of the two levels | 110 clusters: today | plan | 10 of 60 and 40 of 20: today | plan |
| --- | --- | --- | --- | --- |
| difference | 27.6 | `None` | 20.4 | 35.7 |
| `ate_regimen`, reported | `None` | | 35.7 | |
| mean | 27.6 | 24.9 | 20.4 | 19.1 |
| ratio with `scale="ratio"`, `Transform.log()` or neither | 27.6 | 32.4 | 20.4 | 22.4 |

**Run B.** The `draw`, `nf.fit` and `kish_gamma` of `pilot/pilot_laws.py`, without the matrix df, with `spread1` on 250 clusters of 8 and `sizes` as `spread0` on 50 of 24 and 100 of 8. Generator `default_rng([3184, s])`, with
`s` = 1 for every cell and also 21 to 24 for `spread1`, stopped by time at 500 to 580 seconds a stream. The rule is the t at `min(D, d)`, and SE ratio is root-mean-square SE over SD.

| cell | fits | support | estimate | today | the rule | SE ratio | smallest `K_e` | share below 3.8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `spread0` | 4,684 | `G42.clustered` | first | 0.897 | 0.945 | 1.001 | 3.41 | 0.0015 |
| | | | modifier | 0.897 | 0.947 | 1.003 | 3.46 | 0.0004 |
| `sizes` | 4,682 | none | first | 0.900 | 0.956 | 0.997 | 3.40 | 0.0026 |
| | | | modifier | 0.900 | 0.955 | 0.997 | 3.46 | 0.0009 |
| `packed` | 4,782 | `G42.clustered` | first | 0.856 | 0.956 | 0.967 | 3.86 | 0 |
| | | | modifier | 0.858 | 0.955 | 0.965 | 4.01 | 0 |

The Monte Carlo SE of a coverage near 0.95 is 0.003.

`spread1`, support `G42.clustered` in every fit:

| stream `s` | fits | modifier | contrast | level (1,1) | smallest `K_e` |
| --- | --- | --- | --- | --- | --- |
| 1 | 3,981 | 0.9437 | 0.9430 | 0.9465 | 3.30 |
| 21 | 3,650 | 0.9523 | 0.9485 | 0.9499 | 3.66 |
| 22 | 3,858 | 0.9572 | 0.9554 | 0.9559 | 3.66 |
| 23 | 3,693 | 0.9475 | 0.9434 | 0.9426 | 4.54 |
| 24 | 3,751 | 0.9541 | 0.9544 | 0.9533 | 3.67 |
| pooled | 18,933 | 0.9509 | 0.9489 | 0.9497 | 3.30 |

The SE ratios of the streams lie between 0.972 and 1.015. No fit of any cell was withheld. `spread1` lost about one attempt for each kept fit, as the plan says.

**Run C.** For each count k, the 99% Clopper-Pearson limits from `scipy.stats.beta.ppf`, and the sum of `binom.pmf(k, n, c)` over the k whose limits lie in the band.

| gate | true coverage | pass probability |
| --- | --- | --- |
| thin, 60,000 | 0.943, 0.945, 0.946, 0.9465 | 0.7050, 0.9963, 0.99992, 0.99999 |
| thin, 60,000 | 0.95, 0.965 | 1.0000, 0.99999 |
| thin, 60,000, the fit-wide control | 0.92 | 5.8e-101 |
| dense, 20,000 | 0.940, 0.942, 0.945 | 0.624, 0.936, 0.9996 |
| dense, 60,000 | 0.938, 0.940, 0.942 | 0.662, 0.993, 1.0000 |

At 0.945 everywhere: 9 x 0.003695 + 4 x 0.000363 + 4 x 0.0000 = 0.0347.

## Remediation, plan rev 4

| finding | response | section |
| --- | --- | --- |
| 1 minor | adopted: a separate keyword that only the SNMM passes, so the five closures stay as they are | 3, 4 |
| 2 minor | adopted, with a test on the fit withheld as a whole | 3, 4 |
| 3 minor | adopted, with a test | 3, 4 |
| 4 minor | adopted: the row quotes the shares that the study publishes | 3 |
| 5 nit | adopted | 2 |
| 6 nit | adopted | 3 |

The changes are text only, as the review asked, so no further plan review is due.
