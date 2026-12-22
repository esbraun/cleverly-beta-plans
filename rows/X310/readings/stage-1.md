# X310 stage 1: what the correct cells show

Read 2026-12-22 at the run commit `feec0717` from the four shards on plans `claude/x310-run-2-ckpt`
([reading.json](stage-1.json)). 93 CPU-h. n = 500, correctly specified nuisances, 12,000 draws a cell.

**Controls.** All 18 return their declared verdicts, so the instrument holds. One control draw of `blip:cs` was refused
(1 of 14,000, the known refusal).

**Cells.** Excess is the extra error variance over ten folds. The margin is 0.04.

| cell | two folds: excess | two folds: coverage (ten folds) | five folds: excess | state |
| --- | --- | --- | --- | --- |
| `tmle:cs` | 0.03 | 0.955 (0.958) | 0.01 | done: every gate passes, calibrated |
| `ltmle:cs` | 0.22, 0.23 | 0.956, 0.953 (0.968, 0.967) | 0.02, 0.02 | two folds a defect; five folds open |
| `sdr:cs` | 0.30, 0.29 | 0.954, 0.945 (0.968, 0.964) | 0.04, 0.03 | two folds a defect; five folds open |
| `ipsi:cs` | 0.09, 0.17 | 0.947, 0.931 (0.956, 0.947) | 0.01, 0.01 | done: two folds a defect, five folds pass |
| `blip:cs` | -0.02 to 0.05 | 0.926 to 0.943 (0.921 to 0.948) | 0.00 to 0.02 | open at both |

At two folds the standard error falls short of the error for `LTMLE` (ratio 0.88), `SequentialDR` (0.86) and `LongitudinalIPSI` (0.87). The
declared outcome of `ipsi` from its `cs` cell is therefore "K defect", and its two-fold fits stop at the adaptive first look.
No estimator has an outcome yet: each needs its adaptive cell.

**Calibration at ten folds follows the declared routes.** `ltmle:cs` and `sdr:cs` read over-conservative with ratios of at most 1.095
(declared: at most 1.12). `blip:cs` reads *n defect* on its first estimand only, with coverage 0.921 and an SE ratio of 1.01 (declared: at least 0.88, and
0.93 to 1.07). `tmle:cs` and `ipsi:cs` are calibrated.

**One reading looked at.** `ipsi:cs` reads *K effect* at five folds on its second estimand, although every five-fold gate passes. One
draw of 12,000 (11880) makes the interval of the SE ratio wide: 0.906 to 1.018. Without the three largest errors the ratio is
1.005 instead of 0.978, and the coverage is 0.948. The verdict stays as read. That draw is also among the largest errors at two folds and not at
ten, so it is a rare unstable five-fold fit, not a shift of the whole distribution.

**Failed and withheld fits.** `blip:cs` lost 54 of 60,000 two-fold fits, all to a singular or near-0-or-1 censoring model, and
none at five or ten folds. The largest withheld share is 0.6% (`sdr:cs` at two folds). Every share is below 1%.

**Reported cells.** With known mechanisms every coverage interval lies within 0.940 to 0.958, at every fold count. Under the sparse
present-treatment law, `LTMLE` and `SequentialDR` withhold the standard error of 18% of ten-fold, 26% of five-fold and 52% to 54% of two-fold
fits.

**Next.** Second looks of `ltmle:cs`, `sdr:cs` and `blip:cs`, and the first looks of the adaptive cells
([brief 2](../runner-brief-2.md), [brief 3](../runner-brief-3.md)).
