# X315 independent post-pilot review

Sizing only. Hold acceptance pending forecast and diagnosis. Independent
§9 read of 320a40177d7a, library f56f55498c6 before X313. No pilot
integrity stop or established defect. No stochastic acceptance gate.
The [manifest](sizing/pilot/manifest.json) and [summary](sizing/pilot/summary.json)
hashes and link verified, with 3,600 distinct recorded hashes and the
declared single law 17 fit-seed repair. No errors, prefix stops, parity
discrepancies, safety or clustered label mismatches or Guarded changes
in support, refusal or status. Individual nuisance and warning records
are not in the aggregate. The conditional execution rate remains an
assumption. Total 4,373.199 draw CPU seconds, 395,366,126 draw bytes,
662.035 wall seconds to verification. The first archive is 64,303,902 bytes.

## Calibration and controls

| Law | ATE covers | EY1 covers | Supported each |
| --- | ---: | ---: | ---: |
| 11 | 385 | 383 | 399 |
| 12 | 387 | 387 | 400 |
| 13 | 388 | 386 | 400 |
| 14 | 388 | 386 | 399 |
| 15 | 389 | 384 | 400 |

All 99% ratio intervals include one. Watch law 12 dispersion with lower
limits .8981 and .9079. All 15 bootstraps retained 2,000 readings each.
Finite-pair ratios ATE/EY1 were .84292/.83783 on 11 and .84351/.83835
on 15, 400 pairs each. Joint support was 399 and 400 respectively.
Both controls show their intended signal.

Law 16 vetoed all 400, including 335 separated-low draws. No ATE or EY1
support. EY0 covered 374 of 400. Law 17 activated 244 times, ATT covers
375 and 381 of 400 unchanged. Both laws remain reporting only.

## Paired changed subsets

| Law and target | Both | Only baseline | Only Guarded | Neither | Near floor | Mean all-draw width decrease |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 21 EY2 | 352 | 1 | 0 | 20 | 244 | .001629 |
| 21 ATE2 | 351 | 0 | 0 | 22 | 244 | .001485 |
| 22 ATT | 258 | 2 | 0 | 6 | 66 | .002332 |
| 22 ATC | 251 | 1 | 0 | 9 | 66 | .002197 |

Law 21 activated 375 times. Other targets covered 383, 390 and 384 of
400. Unrestricted 160 promoted 24 per rare target. Law 22 activated 361
times. ATT and ATC supported 379 and 381 respectively. Unrestricted
promoted 20 and 19. Median carrier K was 114.91/115.42 versus pooled
264.62/263.51. The support veto matters.

Every changed discordance favored baseline. ATT net loss .00752 exceeds
the .005 reference, SE .00531, conservative 99% interval [−.0220,.0375].
Total-discordance and conditional-direction tails .288 and .25 do not
resolve this. ATC loss .00383 and EY2 .00268 also exceed the symmetric
design center. Require adverse sensitivity, diagnosis and the declared
independent precision extension wherever the projected plug-in pass is
below .90. No automatic retry, certification or safety claim.
