# Batch G independent review

Commits `fcb8fa26a` to `7a83fec0`, read against `45645f68`. "Base" below is `45645f68`.

| # | Row | Severity | Finding | Fixed in the patch |
| --- | --- | --- | --- | --- |
| 1 | X298 | Blocker | A cluster bootstrap with unequal clusters is refused at the default budget although it fits easily. One such fit used 1.23 GB, was forecast at 14.3 GB, and was refused with 13.5 GB free. | Yes |
| 2 | X298 | Major | A log-ratio contrast without leverage correction is forecast below its real peak (0.85 to 0.88 of it at 20,000 to 30,000 rows). Survey fits with replicate weights take this path. | Yes |
| 3 | X298 | Major | Eleven of 23 forecast terms can be removed without any memory guard test failing. | Yes, 10 of 11 |
| 4 | X255 | Minor | The refusal is missing from the Riesz table in `scope-and-refusals.md`. | Yes |
| 5 | X298 | Minor | A stratified fit with normal multipliers can reserve a band that the fit does not build. | No, documented |
| - | X194, X297 | None | The text and the bounds agree with the code. | - |

**Recommendation: merge after fixes.** The patch applies to `7a83fec0`.

## What is sound

- **No reported number changes.** Twenty fits were compared bit for bit with the base, and all agree. The comparison covers estimates, standard errors, intervals, influence curves, bands, labels and bootstrap draws. P-values were not compared on their own, because they follow from the estimate and its standard error. The designs include clusters, strata, replicate weights, repeats, intermediate levels, three arms, log ratio, fold targeting, all three multipliers and both bootstraps. The patched tree also agrees.
- **The forecast is cheap.** It takes 0.006 seconds at 200,000 rows, 0.05 seconds with 50,000 clusters, and 0.09 seconds with 200,000 clusters and ten strata. Its memory is that of the base, except for 9 MB more in the last case.
- **The old forecast really was too low.** For a plain 1,000-row fit it was 0.14 of the traced peak. The new one is 1.39 times the peak.

## Forecast against traced peak

Megabytes above the prepared data, one job, logistic learners, five folds unless stated.

| Design | Base forecast | New forecast | Traced peak | New / peak |
| --- | ---: | ---: | ---: | ---: |
| 200 rows, 3 terms | 0.11 | 1.13 | 0.87 | 1.31 |
| 20,000 rows, 3 terms | 10.5 | 83.9 | 59.0 | 1.42 |
| 200,000 rows, 3 terms, two folds | 101.5 | 178.3 | 104.6 | 1.71 |
| 5,000 rows, 31 terms | 34.7 | 39.3 | 26.1 | 1.51 |
| 3,000 rows, 56 terms with interactions | 58.4 | 40.0 | 27.0 | 1.48 |
| 4,000 rows, clusters of 4, 11 terms | 8.9 | 28.9 | 19.8 | 1.46 |
| 3,000 rows, one cluster of 1,000 | 2.6 | 9.1 | 5.7 | 1.59 |
| 3,000 single-row clusters, 21 terms | 18.6 | 80.4 | 61.6 | 1.31 |
| 5,000 rows, 10 strata, 6 terms | 54.0 | 42.0 | 29.2 | 1.44 |
| 5,000 rows, replicate weights | 3.0 | 2.8 | 1.7 | 1.61 |
| Row bootstrap, 2,000 rows | 1.2 | 10.2 | 7.3 | 1.40 |
| Cluster bootstrap, clusters of 10 | 1.3 | 4.2 | 3.0 | 1.41 |
| Cluster bootstrap, 5 clusters of 100 and 95 of 10 | 1.0 | 16.6 | 2.6 | **6.38** |

Resident memory agrees: 152 MB against a forecast of 224 MB at 200,000 rows, and 245 MB against 335 MB with clusters of four.

Ninety random designs were drawn for the reviewed commit, and 84 of them ran. The forecast was usually 1.1 to 2.2 times the peak. The exceptions are findings 1, 2 and 5, and one fit of 0.6 MB at 0.98.

A further 140 random designs were drawn for the patched tree, and 131 ran. One fell below its peak: 0.74 of 0.3 MB at 300 rows, where small Python objects dominate. That does not matter in practice.

## 1. Blocker: the cluster bootstrap assumes the largest cluster every time

The check gives each worker `J` times the largest cluster size, where `J` is the number of clusters. That needs every one of the `J` draws to pick the same cluster. With 100 clusters the probability is about 100 to the power of minus 100. Unequal clusters are the normal case for hospitals, schools and households.

Forecasts in GB for a 500-replicate cluster bootstrap with six terms. Site sizes are lognormal with log standard deviation 1.

| Data | Jobs | Base | Reviewed | Patched |
| --- | ---: | ---: | ---: | ---: |
| 50,000 rows, 100 sites, 40 covariates | 4 | 1.94 | 4.86 | 2.43 |
| 50,000 rows, 100 sites, 40 covariates | 8 | 3.92 | 10.73 | 5.06 |
| 200,000 rows, 200 sites, 40 covariates | 1 | 0.37 | 3.56 | 0.66 |
| 200,000 rows, 200 sites, 40 covariates | 4 | 3.41 | 27.47 | 5.36 |
| 200,000 rows, 200 sites, 100 covariates | 8 | 13.47 | 139.83 | 22.95 |
| 100,000 rows in households, 40 covariates | 8 | 5.00 | 10.76 | 5.36 |

This was reproduced without setting `max_memory_bytes`. The fit had 200,000 rows, 200 sites, 70 covariates, two workers and four replicates. The reviewed commit refused it: 14.27 GB forecast, 13.5 GB free. The base and the patched tree both ran it, with a peak of 1.23 GB over the process and its workers. The replicate count does not enter the reviewed forecast once it reaches the number of workers.

The default setting therefore refuses a realistic fit that uses less than a tenth of the free memory. An ordinary user meets this with unequal clusters, a bootstrap, and either many rows or several workers. Without a bootstrap, no design that was tried comes near a default budget wrongly.

**Is a worst case defensible?** No. A bound with a stated, tiny risk serves the same purpose. The patch uses a Chernoff bound computed from the known cluster sizes. All replicates together exceed it with probability at most one in a million. It draws no random number and never exceeds the present bound. Exceeding it would only make the forecast low, and would not change a result.

| Cluster sizes | Present bound / n | Patched bound / n (500 replicates) | Largest sample seen / n |
| --- | ---: | ---: | ---: |
| 100 sites | 6.41 | 1.80 | 1.43 |
| 200 sites | 12.28 | 1.80 | 1.42 |
| 1,000 sites, more unequal | 46.73 | 1.60 | 1.33 |
| Households | 3.24 | 1.02 | 1.01 |
| One of 510 and 49 of 10 | 25.50 | 6.50 | 3.50 |
| Equal clusters | 1.00 | 1.00 | 1.00 |

The largest sample is over 20,000 draws, or 300 draws for households.

The example that went from 9.6 MB to 231 MB is the "one of 510" design, which is extreme. The earlier review was right that its samples can hold 3,000 rows. Its remedy asked for sizes from the resampling design, not for the largest cluster every time. The small fit at 2.3 times its peak now stays below 2, and the test limit is tightened to match.

Fits other than conditional contrasts still count `n` rows for each cluster bootstrap worker. That was so before this change and is outside these rows.

## 2. Major: the log ratio keeps its previous submodel

On the log-ratio scale the covariate depends on the coefficients, so targeting rebuilds it in each round. The previous one is still referenced while the next is built (`estimators/targeting.py`, the loop that calls `submodel_at`). The forecast counts this only with strata.

With leverage correction, the later correction phase is larger and hides the gap. Without it, the forecast is too low. That happens with linearized replicate weights, and where no interval is offered.

| Rows, terms, 80 replicate columns | Forecast | Traced peak | Ratio | Patched |
| --- | ---: | ---: | ---: | ---: |
| 20,000, 26 | 40.0 MB | 45.2 MB | 0.88 | not run |
| 20,000, 51 | 72.4 MB | 85.2 MB | 0.85 | 105.4 MB, 1.24 |
| 30,000, 51 | 108.5 MB | 127.8 MB | 0.85 | not run |

The base forecast covered a design of this kind: 272 MB for 30,000 rows, 26 terms and 50 replicate columns. The fix adds the previous submodel, in one statement. The new traced case fails without it.

## 3. Major: about half of the forecast terms are untested

Each of 23 terms was taken out in turn, and the tests of `test_point_memory_guard.py` were run.

- **Caught (12):** row record, cluster record, cluster roots, band, multiplier block, the two replicate-weight rules, bootstrap phase, number of active workers, bootstrap projection work, bootstrap rows, and the level count in the preview.
- **Not caught (11):** the design kept by each draw, earlier levels, pooled curves of repeats, stratified targeting, the extra stratified log-ratio arrays, stratified covariates, the coefficient solve, the row tile, fold totals, the largest cluster in a block, and basis validation.

The margin and the largest-phase rule hide these terms on the traced designs. The patch pins the phases of ten small synthetic designs in which different terms are the largest. All of the uncaught terms except validation are then caught. Validation is still not caught as a member of the maximum. Its own value is now pinned, and it is rarely the largest phase.

## 4. Minor: documentation still needed

- `python -m tests.docs_impact` reports one missing page for the range: `docs/technical-reference/scope-and-refusals.md`. Its Riesz table lists what the method refuses, and X255 adds a refusal. A row is better than a waiver. With the row in the patch, the check passes.
- The planned-count change of X297 needs nothing on that page.
- The patch also corrects the two memory pages for findings 1 and 2.

## 5. Minor: a normal band reserved for thin strata

With six strata and normal multipliers, the forecast reached 3.7 to 5 times the peak on three fits of about 20 MB or less, and 8.2 times on a 2 MB fit in the patched tree. The probable reason is that the fit withholds the band when cells are too thin. The page already says that a reserved band may not be built. The amounts are too small to cause a refusal at a default budget. No change is needed.

## The other rows

**X194.** The default direct fit on 2,000 binary rows reads `experimental` with `sparse_arm_plugin` and an interval for the ATE, the risk ratio and the odds ratio, all on row RZ01. With outcomes missing at random, the ATE matches RZ02, and the risk ratio has the same label and no study row. This is what the pages say. The statement on RZ03 was read and not run.

**X255.** `Targeting`, `None` and a dictionary all failed before with `AttributeError`, with either representer. They are now refused at construction. `RieszTargeting` and a subclass of it still build and fit. Nothing that ran for these types is refused.

**X297.** Optimizer calls were counted on 36 point fits: four data sets and nine settings, with two to five folds and one or two repeats. Every count lies within its bounds. All 12 rows that claim to be exact are exact. Examples are 140 calls for bounds of 24 to 144, and 447 for bounds of 48 to 960. Longitudinal counts were checked by reading and by the existing tests, and were not counted here.

## Earlier review findings

| Earlier finding | State |
| --- | --- |
| X194, name the representer | Closed |
| X297, unstable reference estimate | Closed |
| X298, band charged for replicate weights | Closed |
| X298, clustered blocks overpriced | Closed |
| X298, stratified targeting too low | Closed. The same omission remains for an unstratified log ratio (finding 2) |
| X298, single-row clusters too low | Closed |
| X298, bootstrap workers use the original rows | The low forecast is closed. The repair caused finding 1 |

## The test that failed once

`test_the_pattern_scan_holds_a_block_not_the_design` compares two traced peaks with the size of an 82 MB design. The failure could not be reproduced and its message was not recorded, so the cause is not proven.

- **Not the order or a cache, as far as tested.** The scan peaks at 10.9% of the design every time, cold or warm, against a limit of 25%. The figure is the same on the base. The test passed after the changed memory tests and after two groups of parallel tests.
- **Another thread is the one mechanism shown to break it.** The trace counts allocations from every thread. A thread that allocates 20 MB at that moment raises the reading to 58%. Parallel tests that ran earlier in the same process do leave two pool threads alive.
- **This change does not appear to make it likelier.** It does not touch the scan or the test, and the changed memory tests left only the main thread alive.

## Checks run

- The changed test files and three related ones: 510 passed.
- On the patched tree: the memory guard, Riesz refusal and non-runtime documentation tests, 8,957 passed and 2 skipped.
- Ruff formatting is clean. Ruff reports one error, in `tests/studies/mediation_static_pilot.py`, which the base also has. Mypy 1.19.1 is clean on the six changed library files, and on the two that the patch changes.
- Not run: the full suite, the documentation site build, and any study.

The scripts are `probe.py`, `sweep.py`, `fuzz.py`, `same.py`, `cluster_boot.py`, `rows_bound.py`, `default_budget.py`, `peakwhere.py`, `mutate.py`, `riesz_rows.py`, `x255.py`, `labels.py`, `pattern_scan.py` and `scanwatch.py`.
