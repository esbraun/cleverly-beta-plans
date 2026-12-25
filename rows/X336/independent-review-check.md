# X336: check of the independent review of the change

Reviewed change: cleverly-tmle `36006ebb...afbc610f`. Every finding is judged at `afbc610f`. A session that did not write the change checked them.

**One real blocker: finding 2.** Under `replicate_variance="refit"`, a contrast of two levels that cancels a thin reference level is shown with the wrong standard error (.141 where the refits give .240), or stops with an error when its two inputs are given in the other order. The jackknife has the same fault. At the base the interval was withheld.

**Two majors with small fixes:** finding 3 (bands) and finding 1 (scores that nearly agree).

**The rest is small.** Finding 5 is a sentence: the joint test holds its size with unequal weights, and the base did not.

| # | finding | verdict | reviewer | severity here | known before | when |
| --- | --- | --- | --- | --- | --- | --- |
| **2** | contrasts of withheld coefficients leave the refits | **confirmed, and wider than stated**: natural contrasts stop with an error | blocker | **blocker** | no | before the merge |
| **3** | `simultaneous_bands()` reads the design's degrees of freedom | **confirmed** for direct calls; no fit builds such a band | blocker | major | in part: the plan asks for bands that agree, and only the curve's band was tested | before the merge |
| **1** | a dropped variance direction gets an ordinary interval | **confirmed in real fits**, for scores that differ by less than about 1e-6 | blocker | major | in part: the cut is in the plan, this effect is not | before the merge, one line |
| 6 | route tests pass with a wrong variance | partly confirmed: 3 of 5 gaps are real; the code is right at each | major | minor, tests | in part: 16 surviving mutations were closed, these were not among them | with 2 |
| 4 | the unit of a score hides a constant cell | confirmed only below 1e-10 and above 1e9 | blocker | nit | no | with 2, one line |
| 5 | the joint test assumes independence | confirmed as a sentence; the size is right | major | minor, text | in part: a caution on unequal weights is in the docs | with 2 |
| 7 | the first statement of the replicate identity is too strong | confirmed as a sentence | minor | nit, text | yes, it is in the limits | with 2 |

---

Method: fits through the public API at the merge base, at `afbc610f` and with the tried fix, on the same data. "The base" is `36006ebb`. In-sample fits with 40 sampling units, unless a line says otherwise.

## 2. Contrasts of withheld coefficients under a refit or a jackknife

**Confirmed. Blocker.** The setting is a saturated working model (`msm=`) with a reference level in 2 units, V in 4 units and Z in the other 34. A refit of `effect_modification=` is refused, so `TMLE(msm=)` and `LTMLE(msm=)` are the routes. The slope of V has an interval and that of Z has none. Their difference does not read the reference level.

| V less Z, refit, JK1, one sample | value | SE | df | interval |
| --- | ---: | ---: | ---: | --- |
| base | .631 | | | withheld (`replicate_refit_plugin`) |
| `afbc610f`, Z given first | .631 | **.141** | 3.6 | .221 to 1.040 |
| `afbc610f`, V given first | | | | **`CapabilityError`: "different fits"** |
| with the fix, either order | .631 | **.240** | 3.6 | -.070 to 1.331 |

- **Six samples:** the shown standard error is 58% to 82% of the refits' own.
- **Mixed contrasts:** adding the slope of a dense X to the difference stops with the same error, in both orders tried.
- **Jackknife:** with V shown and Z withheld, both orders stop with an error. The fixed standard error is .593 in the first sample.
- **When all slopes are withheld** (reference in 2 units, both other levels dense), the difference is shown with the first-order variance. The harm there is small: .1390 against .1389 for the refit, .1391 against .1345 for the jackknife.

**Severity.** A thin reference level with a second rare level is ordinary, and both the interval and the error are in the plain use of `contrast()`. The base withheld it.

**Fix, tried.** A coefficient that too few units decide keeps the values of its refits and their covariance. Its own interval stays withheld. A refit that failed, or a design below the floor, is passed on to its contrasts. The check that inputs share one covariance gives the same answer in both orders. The jackknife no longer skips its refits when every coefficient is withheld.

With the reference in 1 unit, one refit has no reference level, so the difference is withheld and names the failed refit, as at the base.

**Test.** The variance of the contrast equals the form of the refitted values, in both orders, for both variances. Two of the refits are run again on their own weights. A second test covers the lost level, and a third the order of inputs.

## 3. Bands called directly

**Confirmed. Major.** `simultaneous_bands()` and `median_bands()` read the design's 20 degrees of freedom. Width of the band of one coefficient over its interval, JKn with 20 pairs:

| units that hold the level | own df | t band | normal band (the default) |
| ---: | ---: | ---: | ---: |
| 3 | 2.3 | **.55** | .52 |
| 4 | 3.2 | .68 | .64 |
| 6 | 6.5 | .87 | .81 |
| 8 | 9.7 | .93 | .88 |
| base, any | 20 | 1.00 | .94 |

- **Clusters:** no gap, at the base or now. Both references are refused there.
- **A fit's own band:** none exists on replicate weights, with either reference. `ProjectionCurve.band()` is right.
- **Refits and repeated fits** have the same gap (.92 for both, with 8 to 9 df).

**Why major and not blocker.** It needs a direct call, and the band is still wider than the base's, because the standard error is larger. The interval beside it shows the smaller df. But the plan promises that bands agree with the coefficients.

**Fix, tried.** The t band reads `reference_df`. This also applies to an arm mean whose leverage cap is lower than the design's count, a gap of the base. The normal band is refused where the coefficient's t quantile is more than 5% above the design's. A dense level (19 against 20) keeps it.

**Test.** The band of one coefficient is its interval, also over 3 splits. `test_t17...` in `test_replicate_weights.py` asserted the old value of 16 for each coefficient, and changes.

## 1. Scores that nearly agree

**Confirmed in real fits. Major.** The paired risk row of S and S plus noise of size d, 1,200 rows, JK1 with 40 units. The table gives the standard error over its true size, which the base has at every d:

| d | difference scale | log-ratio scale |
| --- | --- | --- |
| 1e-2 to 1e-5 | 1.00 | 1.00 |
| 3e-6 | .95 to 1.00, partly withheld | 1.00, partly withheld |
| 1e-6 | .04 to .07, withheld by another check | 1.00, partly withheld |
| 3e-7 to 1e-8 | .04 to .07, withheld by another check | **.06 to .08, shown** in 5 of 8 fits |
| below 1e-8 | .04 to .08, partly shown | .04 to .09, partly shown |

One natural way to get there is a score and its rounded or single-precision copy:

| copy, log-ratio scale | base: SE, interval | `afbc610f`: SE, interval |
| --- | --- | --- |
| 4 decimals | 4.0e-7, -1.0e-6 to 5.8e-7 | 4.0e-7, the same to 1% |
| 6 decimals | 4.3e-9, -1.1e-8 to 6.2e-9 | **2.3e-10, -2.9e-9 to -2.0e-9** |
| single precision | 1.9e-10, -2.7e-10 to 4.9e-10 | **6.1e-12, 9.7e-11 to 1.2e-10** |

**Why major and not blocker.** The error is large, and the row reads as significant. But the two scores then differ by less than any use of them would notice, and a pair that differs by 1e-5 or more is right, or withheld when only a few units differ. A projection cannot reach the cut: a modifier 1,000 from 0 is refused as collinear, before and after.

**Fix, tried.** One line. The variance of a combination that lies outside the kept directions counts as not shown, so the row is withheld. In 228 replicate fits from 1e-4 to 1e-13 on both scales, no wrong standard error is shown any more. The base's numbers do not come back below about 1e-6. That needs another basis for the paired row and is not worth it.

**Left as it is.** Clustered fits show a standard error that is too small below d = 1e-10 (base: right), because the fluctuation drops the direction. That is rounding noise of the score. Nit.

**Test.** The review's matrix example, and the paired row on both scales at five distances.

## 6. Tests that pass with a wrong variance

**Partly confirmed. Minor.** Mutations of the code, against the change's test modules:

| mutation | at `afbc610f` | with the new tests |
| --- | --- | --- |
| first-order curve on `LTMLE` and on the hazard | **not caught** | caught |
| the same on SDR and IPSI | caught by the centring warning | caught |
| the same on the blip | **not caught** | caught |
| the same on a point projection or `msm=` | caught, 4 tests | caught |
| jackknife variance times 1.3 | not caught there; `test_cluster_jackknife.py` catches it | caught |
| refit variance times 1.3 | not caught there; `test_replicate_weights.py` catches it | caught |
| log-ratio calibration: wrong slope | **not caught** | caught |
| log-ratio scale: constant cell of the calibration not read | not caught | no effect, see below |

- **No defect behind it.** Under JK1 each of the five sequential routes gives the clustered fit's variance to 1e-5.
- **The last row is not a gap.** With a constant cell in a score of two values, a log-ratio fit stops with an error: 24 of 24 samples. The suggested test cannot exist. A test now holds the error.

**Fix, tried.** The routes are compared with the clustered fit. The explicit calculation of the calibration covers both scales.

## 4. The unit of a score

**Confirmed at extreme units only. Nit.** A score of 0 and c, with a constant cell at 0 in 1,200 rows:

| c | label of the intercept and the slope |
| --- | --- |
| 1e-9, 1e-6, 1e-4, .01, 1, 100, 1e4, 1e6, 1e9 | both withheld |
| 5e-11 and below | intercept shown |
| 1e10 and above | slope shown |

- **An empty cell** gives the same labels at every unit.
- **The risk row** changes at c = 100. That is right: a score of 0 and 100 has a large error of its own, and the cell matters little beside it.
- **At the base** no constant cell was read, so every unit was shown.
- **At these units the standard errors are wrong too**, at the base as well, because the fluctuation drops a column. I did not touch that.

**Fix, tried.** Each coefficient is compared with its own largest weight. One test with three units.

## 5. The joint test with unequal weights

**Confirmed as a sentence. Minor.** The coefficients and the residuals are dependent when a unit's pull is not its share of the variance. The effect on the size, 1,000 whole fits a design, no effect modification, two tested terms, 40 units:

| weights and level | now: .05, .01 | base, same samples: .05, .01 |
| --- | --- | --- |
| lognormal by unit (.6), level in 8 units, JK1 | .054, .010 | .111, .039 |
| the same, JKn pairs | .045, .010 | .104, .032 |
| lognormal by unit (.6), level in 20 units | .059, .012 | .089, .026 |
| half of the level's units at 6 times the weight | .030, .004 | .176, .074 |
| equal weights, level in 8 units | .052, .007 | .071, .016 |

The simulation error is .007 at .05. In 1% to 9% of the thin unequal samples the test is refused, and they are left out.

**Fix, tried.** The reference page says when the independence holds and that it is an approximation otherwise, with two of these numbers. No code changes. The planned study can hold one such cell.

## 7. Exactness with calibrated weights

**Confirmed as a sentence. Nit.** The limits already say it. With random row factors on the multipliers (log standard deviation .05 and .2), the correction factor of the standard error stays at 1.047 and 1.060 against 1.047 without them. The variance itself reads each row. The first statement now names the condition.

## My own look

**Coverage of the slope of V**, 300 draws, JKn with 20 pairs (BRR gives the same numbers in the thin rows):

| units that hold V | base: cover, SE over SD | now: cover, SE over SD, median df |
| ---: | --- | --- |
| 3 | .807, .79 | .971, .91, 2.3 (26 of 300 withheld) |
| 4 | .830, .83 | .940, .93, 3.6 |
| 6 | .897, .88 | .943, .94, 6.5 |
| 9 | .910, .92 | .933, .95, 9.9 |
| 20, one in each pair | JKn: no interval at all; BRR: .957, 1.00 | .970, 1.03, 19.0 |

- **A dense level** moves by 2.6% in its standard error with 20 units, and an intercept covers as before.
- **Saved and reloaded** results give the same contrast, also with the fix.
- **JKn with a level in one unit of each pair** lost every interval at the base and has them now.

## Recommendation

- **Before the merge:** 2, 3 and 1. The rest is small and in the same patch.
- **Text outside the patch:** none found.

**A repeat of the review is not needed after this fix.** It moves three things, and tests settle each. A contrast under a refit or jackknife equals the form of the refitted values, which the test computes itself. A band of one coefficient equals its interval. The paired row loses an interval that was wrong. No estimate moves, and no interval of a single coefficient. The normal band has one more refusal, which a test covers on both sides. The diagnostic standard error of a coefficient that stays withheld now comes from the refits.

## Tests on the scratch copy

- 12 of the new tests fail on the reviewed source and pass with the fix. The others hold facts that were already true, and catch the mutations above.
- The three modules of the change pass (178 tests). So do the modules on replicate weights, the jackknife, deciding units, bands, score assessment, contrasts, arm leverage, the joint reference, constant cells and the documentation's links and prose.
- `test_band_scale.py` has one failure in this lean checkout, on the reviewed source too. It reads study files that are not on disk.
- Lint and format pass. The type check names no line in the changed files. It ran on the inference package and what it imports, in an environment that gives 25 errors in other files.

## What was not checked

- The registered studies, the full suite, the docs build and the notebooks.
- A contrast of an `LTMLE(msm=)` refit with two thin levels. It uses the same functions.

The tried fix is `fix.patch`, against `afbc610f`. The probes are beside it.

## Remediation

All seven are fixed in cleverly-tmle `f31a0e55`, with the tried patch and its tests, read line by line.

| finding | result |
| --- | --- |
| 2 | fixed. A coefficient that too few units decide keeps its refitted values, and a contrast reads them in either order. One test was added for what the check left open: `LTMLE(msm=)` with two thin levels, under the refit and the jackknife |
| 3 | fixed. A t band reads each coefficient's own degrees of freedom. A normal band over a coefficient that few sampling units decide is refused, and `inference.md` says so |
| 1 | fixed. The part of a variance outside the kept range counts as not shown |
| 6 | fixed. The sequential routes are compared with the clustered fit, and the calibration with an explicit calculation on both scales |
| 4 | fixed |
| 5, 7 | fixed in the text |

The type check is clean over the whole package and the documentation builds. The modules on bands, deciding units, contrasts, leverage, refusals, the joint reference and the documentation pass, except cases of `test_band_rerun.py` and `test_band_scale.py`. Those need the full history and study files that this shallow, lean checkout lacks. CI runs them.
