Verdict - Accept the fixed-input timing evidence. No reversals, missing controls or parity failures. No red cells, remediation or re-declaration.

## Scope and checks

The reviewed plans pin 89922917fd93 precedes the first checkpoint 059f96a03a8a. The plan and replay driver are unchanged. The receipts at aedd5fb45f13 are unchanged at 81097b777c21. Baseline B is 8eb4dc1501c8 and candidate C is 06d43aef940e.

I compared each parsed cell with its summary entry, checked the driver and launcher hashes against Git, and compared identity fields excluding task and arm. All match, including source manifest, lock, packages, Python 3.13.18, eight CPUs and six single-thread settings. I recomputed each fit remainder and paired ratio, checked the report encloses its timed components, and recomputed all warm medians, ratios of medians and sensitivities. No workload was run. The review uses compact receipts and the checked validation code. It does not independently inspect private events or establish worker custody.

The reviewed source pins and validation cover the archived binary point law (10,000 rows, 100 covariates, seed 0, 1,000 truth rows), clipped modifiers, difference scale, ten folds, by-arm outcome, L0, one job and no explicit budget. Interactions use 30 mains plus pairs and intercept (466 terms). Linear uses 70 mains plus intercept (71 terms). Each cell planned 30 fits. Four native pairs account for all 120 fits and 120 probability calls per cell, 30 each per pair. No extra learner calls in planning, reports or controls. No warnings recorded.

## Native clocks

Warm medians in seconds over indices 1-3. Components have independent medians. Individual cold and warm clocks remain in [the summary](receipts/summary.json).

| Basis | Arm | Full fit | Learner union | Remainder | Test | Curve | Interval | Full report |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Interactions | B | 4.828002 | .106352 | 4.722155 | 13.566127 | .168646 | .029201 | 13.868868 |
| Interactions | C | 4.892672 | .110410 | 4.782340 | .128919 | .173269 | .029626 | .432719 |
| Linear | B | 1.120762 | .107805 | 1.013030 | .260213 | .066786 | .005245 | .368834 |
| Linear | C | 1.155398 | .109222 | 1.046177 | .011601 | .069020 | .005330 | .120771 |

Test divided by full fit. The last column adds the one-time build and plan clocks to the median fit denominator.

| Basis | Arm | Cold | Warm 1 | Warm 2 | Warm 3 | Warm paired median | Ratio of medians | With setup |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Interactions | B | 2.752224 | 2.783388 | 2.837367 | 2.809884 | 2.809884 | 2.809884 | 2.536210 |
| Interactions | C | .029062 | .026288 | .025904 | .026501 | .026288 | .026349 | .023817 |
| Linear | B | .231292 | .248467 | .231542 | .232175 | .232175 | .232175 | .200177 |
| Linear | C | .021166 | .009734 | .010062 | .010189 | .010062 | .010041 | .008651 |

Every direction list is empty. The interaction test crossed from above fit to below fit. Linear remained below throughout. Setup preserves both conclusions. Candidate Linear cold was slower than its warm tests and stays in the record.

## Last-fit controls and interpretation

| Basis | Arm | Reads in each | Forward scans | Forward seconds | Reuse scans | Reuse seconds |
|---|---|---:|---:|---:|---:|---:|
| Interactions | B | 467 | 467 | 13.452430 | 1 | .127394 |
| Interactions | C | 1 | 1 | .127714 | 1 | .129329 |
| Linear | B | 72 | 72 | .266014 | 1 | .010732 |
| Linear | C | 1 | 1 | .011902 | 1 | .010283 |

All reuse clocks fall below median fit. Both controls retain covariance and solve work, identify only intercept 0 and match the complete native Wald result. Native repeats passed exact equality. Across arms the reported Wald fields and ordered-term digests agree for each basis, including 465 and 70 degrees of freedom respectively. The receipts do not independently compare covariance arrays or exercise multiple draws. Those are separate implementation checks.

Baseline reuse brings both tests close to the candidate clocks. The candidate already scans once, and reuse gives no consistent additional saving. The controls support repeated scans as the source of the observed excess. These sequential observations on one worker with three warm pairs and one control pair per cell support a workload-specific comparison only. They establish no fit speedup, portable timing bound, study throughput or statistical performance claim.
