# X310 stage 2, cloud part: `LTMLE` is settled, `TMLE` goes on

Read 2026-12-23 at the run commit `feec0717` ([reading](stage-2-cloud.json)): stage 1's controls and `cs` cells, with the second looks of
`ltmle:cs`, `sdr:cs` and `blip:cs` (48,000 draws in all) and the first looks of `tmle:ad` and `ltmle:ad`. 166 CPU-h. The reported cells are in [stage 1](stage-1.md).
All 18 controls hold.

| cell | two folds: excess | two folds: coverage (ten folds) | five folds: excess | state |
| --- | --- | --- | --- | --- |
| `ltmle:cs` | 0.22, 0.23 | 0.955, 0.951 (0.968, 0.965) | 0.02, 0.02 | done: two folds a defect that under-covers, five folds pass |
| `ltmle:ad` | 0.05, 0.05 | 0.948, 0.950 (0.950, 0.956) | 0.01, 0.01 | done: five folds pass, two folds undetermined |
| `sdr:cs` | 0.29, 0.30 | 0.954, 0.945 (0.968, 0.965) | 0.03, 0.02 | done: two folds a defect that under-covers, five folds pass |
| `blip:cs` | -0.03 to 0.04 | 0.925 to 0.942 (0.919 to 0.947) | 0.00 to 0.02 | done: five folds pass, two folds undetermined |
| `tmle:ad` | 0.07 | 0.958 (0.969) | 0.02 | second look needed: two folds a defect, its coverage clause and five folds open |

**Outcome of `LTMLE`: K defect.** Two folds are not supported at n = 500. Five folds pass every gate in both cells. The clause reads "under-covers"
because two-fold coverage falls more than 0.01 below ten-fold coverage (0.012 and 0.014, SE 0.0006), not because it falls below 0.93.
The SE ratio falls from 1.07 to 0.88. `ltmle:ad` stops at its first look, as declared for a K defect from the `cs` cell.

**`SequentialDR`** has the same state in its `cs` cell, so its two-fold fits also stop at the adaptive first look.

**`BlipProjection`** cannot reach "no K defect" any more, because the two-fold excess of `blip:cs` stays undetermined after its last look: 0.041 against the
margin of 0.04. Its first estimand reads *n defect* at ten and five folds (coverage 0.919, SE ratio 1.00), the declared route.

**`TMLE`.** `tmle:cs` passed. In `tmle:ad` the two-fold estimate has 6.5% more error variance and a shift of -0.10 SE (the pilot had -0.095), yet
its interval covers at 0.958 because the ten-fold interval is over-conservative (ratio 1.06, the declared route, at most 1.12). The defect stands. The second look decides
whether the coverage clause covers, which separates "K sensitivity" from "K defect" and "not shown to cover".

**Failed fits.** One `ltmle:ad` sample could not be split into two folds. `blip:cs` lost 215 of 240,000 two-fold fits and one or two at five and ten folds.

**Next.** `tmle:ad` second look, 15,000 draws ([brief 4](../runner-brief-4.md)).
