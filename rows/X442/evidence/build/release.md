## Fixes

- With declared treatment probabilities and flexible reduced regressions, a complete-data
  `DRTMLE` fit that uses ordinary targeting can estimate `ey0` when only arm 1 has zero total weight.
- A stratified guarded `DRTMLE` fit now checks for loss of positive weight in a required
  arm within a training fold across all repeats before fitting learners.
