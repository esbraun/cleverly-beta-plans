# X310 stage 2 complete: `SequentialDR` and `LongitudinalIPSI` are settled, `BlipProjection` goes on

Read 2026-12-24 at the run commit `feec0717` ([reading](stage-2.json)): every row drawn so far, with the adaptive first looks of brief 3 (797 CPU-h on Google,
107 VM-hours, about USD 14). All 18 controls hold. Earlier readings: [stage 1](stage-1.md), [`LTMLE`](stage-2-cloud.md), [`TMLE`](stage-3-tmle.md),
[repeats](repeat-tmle-ltmle.md).

| cell | two folds: excess | two folds: coverage (ten folds) | five folds: excess | state |
| --- | --- | --- | --- | --- |
| `sdr:ad` | 0.08, 0.11 | 0.949, 0.947 (0.952, 0.956) | 0.00, 0.00 | done: two folds a defect, five folds pass |
| `ipsi:ad` | 0.02, 0.07 | 0.948, 0.940 (0.949, 0.950) | 0.00, 0.01 | done: two folds a defect, five folds pass |
| `blip:ad` | -0.01 to 0.04 | 0.943 to 0.952 (0.944 to 0.953) | 0.00 to 0.02 | second look needed: excess open at two and five folds |

**Outcomes at n = 500**

| estimator | two folds | five folds |
| --- | --- | --- |
| `TMLE` | not shown to cover | pass |
| `LTMLE` | K defect | pass |
| `SequentialDR` | K defect | pass |
| `LongitudinalIPSI` | K defect | pass |
| `BlipProjection` | open; "no K defect" is out of reach since `blip:cs` | open in `blip:ad`, passed in `blip:cs` |

With adaptive learners the two-fold defect is smaller than with the saturated fits of the `cs` cells (0.29 and 0.30 for `sdr:cs`, 0.09 and 0.17 for
`ipsi:cs`), but it is there in both. The K defect comes from the coverage clause of the `cs` cells; in the adaptive cells that clause is undetermined.

**Calibration.** `ipsi:ad` and `blip:ad` are calibrated. `sdr:ad` reads over-conservative on its second estimand at ten and five folds: the SE ratio is
1.044 with an interval of 1.017 to 1.072, against the band's 1.07. The declaration has no route for that cell, so it was a defect suspect.
Diagnosed, no defect found: with the exact curve as a control variate (its SD from 60,000 samples) the ratio is 1.036, 99% interval 1.023 to 1.049, at ten folds
and 1.035, 1.021 to 1.052, at five, inside the band. The reading comes from the noise of 5,000 draws on top of a standard error about 3.5% too
large, and the interval covers at 0.956. The registered reading stays as the declared rule gives it, with this diagnosis beside it.

**Failed fits.** One `sdr:ad` and seven `blip:ad` samples had a class with one member and could not be split into two folds. No other fit failed.

**Next.** The second look of `blip:ad` ([brief 6](../runner-brief-6.md)) and the repeated two-fold fit of `SequentialDR` and `LongitudinalIPSI`
([brief 7](../runner-brief-7.md)).
