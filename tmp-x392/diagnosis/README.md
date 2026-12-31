Raw fits behind `tests/diagnostics/x392_withheld_intervals/reading.csv`, one file per version (record, before X392, after X392). Floats are written in full, `nan` where there is none.

Given by the reviewer; check before you use them:
- M2: on the 25,594 estimates with estimated probabilities, before and after X392, estimate, standard error, status and both ends of the interval are exactly equal.
- M1: the six comparisons that drop out are three fits with two coefficients each, and all three versions lose them with the same `DataError`: `tmle_stacked_estimated` on `unequal_share`, 6 clusters replicates 208 and 385, 7 clusters replicate 340.
