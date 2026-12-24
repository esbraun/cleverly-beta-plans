# X314 independent D and W extension

**Decision 1 remains open.** Only D EY1 flags in the independent block. Its SE ratios are below one, opposite to the selected pilot. All four fresh coverage intervals contain .95. The old pilot offers no registered verdict or clearance of the [hold](row.md).

This reading uses the [completed summary](https://github.com/esbraun/cleverly-beta-plans/blob/a153ba6c72fd45e33493bced597f86e3eceb52cf/rows/X314/extension-data/pilot/summary.json) at plans `a153ba6c72fd` (SHA-256 `9b26c40dd320688bd415633a61f240058673f51eae768fed47d0a361d842d0ee`), library `e8935ffeb594`, and [the extension protocol](extension.md). Only the independent 6,400 draws per law at n = 8,000 inform confirmation. The original 400 triggered selection and the 6,800 pool includes them. Tables use EY1 then ATE throughout.

## Direction and precision

Entries give covered draws and mean / median SE divided by empirical SD on the inference scale (logit EY1, identity ATE). Every D and W draw in each block was unlabelled under all four rules. Thus all and final-unlabelled give identical readings, with fresh exact 99% yield lower limit .99917. Empty sparse subsets remain unresolved. D reported supported and W experimental throughout the fresh block.

| Target | Original 400 | Fresh 6,400 | Pool 6,800 |
|---|---|---|---|
| D EY1 | 379, 1.0158 / 1.0161 | 6046, .9745 / .9744 | 6425, .9768 / .9767 |
| D ATE | 384, 1.0262 / 1.0261 | 6050, .9841 / .9839 | 6434, .9865 / .9863 |
| W EY1 | 380, 1.0190 / 1.0195 | 6055, .9901 / .9899 | 6435, .9917 / .9916 |
| W ATE | 386, 1.0318 / 1.0310 | 6095, .9915 / .9915 | 6481, .9938 / .9938 |

Fresh 99% intervals use exact counts and the recorded 10,000 valid paired resamples. No required D/W calibration leg was unresolved.

| Target | Coverage | Mean ratio | Median ratio | RMS ratio |
|---|---|---|---|---|
| D EY1 | .9369–.9518 | .9524–.9972 | .9523–.9970 | .9525–.9972 |
| D ATE | .9376–.9524 | .9618–1.0073 | .9616–1.0070 | .9619–1.0074 |
| W EY1 | .9384–.9531 | .9677–1.0131 | .9675–1.0131 | .9677–1.0132 |
| W ATE | .9451–.9589 | .9703–1.0143 | .9703–1.0142 | .9704–1.0144 |

All four ratio directions reversed. D EY1 passes the descriptive band checks yet excludes one on mean, median and diagnostic RMS in both identical populations. On the original scale its mean ratio is .9747 [.9525,.9974], median .9746 and RMS .9748. The discrepancy survives changing scale. Its 6046/6400 coverage (.9447) meets the count requirement for interpretation but leaves nominal coverage plausible. Smaller departures remain possible elsewhere.

## Two-cell benchmark and paired W diagnostic

For both laws the cell masses are .7 and .3, treatment probabilities .25 and .75 and both arms have conditional means .2 and .8. The oracle influence variance for EY1 is .16 × (.7/.25 + .3/.75) + .21 × .6² = .5876. For ATE the conditional contrast is zero and the residual variance is .16 × (4 + 4/3). Dividing by 8,000 gives 73.45 and 106.67 in millionths. This benchmark assumes the true functions.

Fresh original-scale errors and SEs below use thousandths, variances millionths. Mean squared SE is squared RMS ratio times empirical error variance. SE ranges give the 2.5th and 97.5th percentiles.

| Target | Mean error | SD | Mean SE | SE range | Error variance | Mean squared SE |
|---|---|---|---|---|---|---|
| D EY1 | .048 | 8.801 | 8.578 | 8.315–8.848 | 77.46 | 73.60 |
| D ATE | .028 | 10.506 | 10.338 | 10.043–10.633 | 110.37 | 106.91 |
| W EY1 | −.008 | 8.649 | 8.563 | 8.296–8.830 | 74.81 | 73.35 |
| W ATE | −.005 | 10.403 | 10.314 | 10.023–10.605 | 108.22 | 106.41 |

D EY1's empirical variance exceeds the oracle by 5.5% while mean squared SE is within .3% of it. Mean error is only .0055 SD and the median ratio tracks the mean. The signal is in the observed spread. Aggregate moments cannot distinguish sample fluctuation from additional finite-sample variation or establish an estimator defect.

On the same W errors the main-only inference mean ratios were .5998 / .6459 originally, .5837 / .6221 fresh and .5846 / .6234 pooled. Fresh main-only intervals are [.5704,.5973] and [.6088,.6363]. Including the correction raises the paired point ratios by .4064 and .3694. The summary gives marginal intervals only. This contrast concerns the SE calculation on fixed estimates.

## Outer exits and returned scores

At the pinned library revision the alternation in `src/cleverly/estimators/targeting.py` checks tolerance, stalls when neither objective nor worst relative score improves enough, and otherwise caps after 50 rounds. Closing updates precede the returned score check. All D and W final flags were true, including original D's one cap and W's 386 caps and one stall. The original tolerance counts were 399 and 13. The pooled cap / stall / tolerance counts were 18 / 0 / 6782 and 6492 / 13 / 295. A true flag alone cannot establish that the outer state settled.

Fresh columns give mean error, error SD, median SE and median interval width in thousandths on the original scale, then covered count. Every exit stays in its denominator.

| Exit | Count | Median rounds | EY1 | ATE |
|---|---|---|---|---|
| D cap | 17 | 50 | .98, 8.83, 8.55, 33.54, 16 | 1.95, 12.10, 10.38, 40.68, 16 |
| D tolerance | 6383 | 7 | .05, 8.80, 8.58, 33.64, 6030 | .02, 10.50, 10.34, 40.54, 6034 |
| W cap | 6106 | 50 | .07, 8.64, 8.57, 33.59, 5781 | .06, 10.42, 10.32, 40.48, 5811 |
| W stall | 12 | 37.5 | 4.69, 8.59, 8.83, 34.61, 11 | 7.32, 6.33, 10.50, 41.22, 12 |
| W tolerance | 282 | 42 | −1.89, 8.72, 8.50, 33.35, 263 | −1.73, 9.95, 10.26, 40.27, 272 |

Fresh absolute maxima across arms for mean / reduction were at most 1.00e−12 / 6.40e−13 in D and 1.00e−12 / 3.70e−13 in W. D mechanism peaked at 9.99e−11. W has no mechanism score under its guard. Across equations the maxima divided by returned SE were below 1.3e−8 in D and 1.3e−10 in W. Both blocks had zero D/W warnings, crossings or fallbacks. D's tolerance stratum alone shows almost the same EY1 spread. W caps dominate even with small closing scores. Strata are selected by the fit and the small groups are imprecise. Neither comparison identifies a cause.

## Unchanged controls and sparse ladder

Each original setting retained 400 reports. The summary records zero numerical failures and fallbacks and 20 bypasses per setting in each independent block. The only crossings were 84 in SW tolerance exits. The summary's `exit_strata` retains every flag-by-exit table including singleton strata and its `groups` entries retain both scales and each rule's subsets.

| Setting | Cap / stall / tolerance | False final flags | Warned draws | Covered EY1 / ATE |
|---|---|---|---|---|
| Dprimary | 1 / 0 / 399 | 0 | 0 | 377 / 380 |
| Dnegative before scaling | 2 / 0 / 398 | 0 | 0 | 383 / 381 |
| DA | 1 / 0 / 399 | 0 | 0 | 380 / 384 |
| L | 9 / 107 / 284 | 1 cap, 38 stalls | 1 | 357 / 320 |
| S4000 | 2 / 354 / 44 | 1 cap, 175 stalls | 392 | 334 / 364 |
| S | 4 / 204 / 192 | 108 stalls | 207 | 372 / 372 |
| S16000 | 2 / 4 / 394 | 0 | 0 | 381 / 380 |
| SW | 61 / 1 / 338 | 1 stall | 0 | 380 / 376 |

Dprimary original-scale standardized biases were −.0122 / −.0048 and mean ratios 1.0101 / 1.0008. Scaling Dnegative by .70 gave 337 / 339 covered, with upper 99% coverage limits .8863 / .8907 and both ratio upper limits below .785. L ATE standardized bias was −1.087 [−1.217,−.958]. DA inference mean ratios were 1.029 / 1.052.

Every sparse ladder and SW final label fired for both targets. S and SW each added 400 over the calibrated rule, with exact lower limit .9868 for 400/400. No final-unlabelled sparse calibration estimate is available. Inference mean / median ratios were 1.080 / .757 and 1.558 / 1.351 at S4000, 1.213 / .813 and 1.448 / .841 at S, .979 / .970 and .983 / .972 at S16000, and 1.041 / 1.054 and 1.002 / 1.009 at SW. These small blocks do not establish undercoverage.

S's 108 false flags had median four rounds and 94 warned draws. Absolute mean and reduction scores stayed below 9e−13 but the mechanism maximum across arms had median .000066 and peak .237, reaching 2.80 / 1.55 SE. Median SEs were .085 / .159 and maxima .318 / .404, versus median .051 / .052 and maxima .064 / .064 for tolerance. Even the 96 true-flag stalls reached .375 / .375. Covered counts were 102 / 104 for false stalls, 87 / 88 for true stalls, 180 / 177 for tolerance and 3 / 3 for caps. Extreme SEs extend beyond final misses. The summary cannot pair individual extremes with individual equation residuals or resolve the solver concern.

## Historical 4,400 projections only

The archived conditional union lower bounds assume numerical reports and paired audits. At target the calibration family / joint bounds were .97475 / .97471. Plugging in fresh D/W and the unchanged controls gave .49405 / .49221. All / final-unlabelled plug-in bounds were .8021 / .7979 for D EY1, .9640 / .9627 for D ATE, .9906 / .9901 for W EY1 and .9934 / .9931 for W ATE. Only D EY1 fell below .90. Its all-draw mean and median miss terms were .0983 and .0995 versus .000038 for coverage. Summing dependent misses can be conservative.

These figures freeze pilot centers and omit predictive center uncertainty. The archived Dprimary EY1 calculation used logit bias −.01657 and ratio 1.00950 instead of the required original-scale inputs above. Its primary and joint results are historical only. No corrected projection, new sizing, registration decision or rev 4 evidence follows from this reading.
