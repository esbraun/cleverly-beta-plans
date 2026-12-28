# Batch G review response

All seven findings reproduced on `512c6212f2e` and are accepted. X255 had
no finding. Only the memory forecast changes in library code. A budget can
admit or refuse a different fit. Fitting, intervals, support and random
streams are unchanged.

## X194 — Qualify the representer (minor)

With 2,000 binary observations (seed 11), adjustment W1 through W3 and
fit seed 7, direct weights gave ATE 0.2160700512, RZ01, experimental,
sparse_arm_plugin. Analytic weights with a logistic treatment learner
gave 0.2182795235, T02.binary, supported, influence_curve. The capabilities
guide now limits the statement to the default direct weights and qualifies
intervals by convergence and eligibility. Both results stand.

## X297 — Stabilize the optimizer test (minor)

On the 300-row seed-1 witness, logistic tolerances 1e-4 and 1e-5 gave
0.2352531921 and 0.2352604997, about 31 assertion tolerances apart.
At 1e-10 and 1e-12 both gave 0.2352617762. The test now sets 1e-10
and checks that reference. All four runs had 140 calls, 139 converged
and penalties 0.75, 1.25, 0.75, 0.75. The path, convergence, warning
and penalty checks remain. No default changed.

## X298 — Memory measurements

Bytes above prepared data, one job, two folds, seed 0. The forecasts
include 1.35 times the largest phase. Warm tracemalloc peaks vary slightly
between runs. The probe recorded unit batch sizes during the fit.

| Design | Before | Peak before | After | Peak after | After / peak |
| --- | ---: | ---: | ---: | ---: | ---: |
| JK1, one draw | 9,344,592 | 399,192 | 572,498 | 397,048 | 1.44 |
| JK1, two draws | 9,582,192 | 568,550 | 777,698 | 568,344 | 1.37 |
| 1,000 clusters of six, 18 terms | 60,532,013 | 23,348,477 | 36,870,423 | 23,348,071 | 1.58 |
| 1,000 singletons, 12 terms | 25,656,221 | 27,033,129 | 35,505,821 | 27,032,163 | 1.31 |
| 1,600 singletons, 20 terms | 53,784,000 | 55,377,923 | 73,014,912 | 55,376,604 | 1.32 |
| 10 strata, four arms | 18,887,040 | 25,705,373 | 36,590,400 | 25,707,277 | 1.42 |
| 20 strata, two arms | 23,733,540 | 30,396,271 | 43,588,800 | 30,395,537 | 1.43 |
| 10 strata, two arms, log ratio | 18,109,440 | 23,169,809 | 29,548,801 | 23,171,432 | 1.28 |
| Unequal bootstrap, 510 rows | 1,119,971 | 874,977 | 1,999,307 | 873,676 | 2.29 |

### Replicate band (blocker)

Eighty JK1 columns give 79 reference degrees of freedom and preclude
the band. Dropped the unreachable 6,641,920-byte workspace. Both fits now
pass at 1,000,000 bytes with no band. The tests compare preview and admission.

### Packed clusters (blocker)

The six-row case packed 147 and 118 units per block. Use the same whole-unit
packing as correction for the pooled and stratum solves. The row limit of
882 no longer sizes the roots. The fit passes at 40,000,000 bytes with a band.

### Stratified targeting (major)

The four-arm case holds 24,000,000 bytes in the input, scaled and stacked
collections alone. Count the marginal bundle too. The log ratio can retain
the previous stack and the stratum designs. See the plan for the separate
targeting and correction peaks.

### Singleton clusters (major)

The largest batches contained 1,000 and 718 units respectively. Count two
reductions across the packed units and up to 18 matrices per unit in the
active solve group, including previous maps and roots and the dropped
directions branch. The plan lists the arrays. Compare the row tile separately.

### Bootstrap size (major)

An independent check of draw 435 gave 3,000 rows and 9,600,000 bytes for
the covariates alone, above the old 9,550,538-byte forecast. The new forecast
is 231,328,538 bytes. It allows 50 × 510 = 25,500 rows per active worker,
including 81,600,000 bytes of covariates, without generating any draws.
The extreme case tests preview and the IID comparison. No full 1,000-draw
fit was needed. The small six-draw fit has one cluster of 20 and 49 of 10,
so the bound allows 1,000 rows. Both memory pages explain why unequal
cluster sizes can exceed a factor of two.

Nine of ten new cases failed before the repair. Only the small bootstrap
already covered its trace. The tests require coverage within 2 times the
peak, or 2.5 for that bootstrap. These are case-specific checks, not an
RSS guarantee.
