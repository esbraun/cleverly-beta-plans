# X314 Give DR-TMLE a variance that holds in sparse regions

Follow-up to X151-F18 · S3 · method and study · library roadmap F44 (f)

## Evidence

`861e276f:rows/X151/fixes/F18/step8/drtmle-raw/README.md` and cleverly-tmle PR 1257.

- X151-F18 reads the variance of `TMLE` at a calibrated propensity. `DRTMLE` cannot take that. Its
  mechanism correction already repairs the propensity's level (`1/g - g_r2/g_r1 = 1/g_r1`), so
  calibrating the main term repairs it twice. On an exact law with a wrong propensity, the SD of the
  curve over that of the efficient influence function was 1.010, 0.884 and 0.956 with it, and 1.000
  without it. So `DRTMLE` ships without it.
- The gap that F18 closed for `TMLE` therefore stays open for `DRTMLE`. In 800 unregistered draws of
  the 120-stratum law at n = 8,000 its ATE interval covers 0.929 and its treated mean 0.944. The
  median SE over the SD is 0.84 and 0.85.
- Only 1 of the 800 fits carries the `sparse_arm_plugin` label, because the count is read at the raw
  propensity. At the calibrated one 20% did. So the shortfall is almost always unmarked.
- Some fits have an SE four times the median, so the root mean square SE hides the shortfall. Read
  the median.

## First step

Derive the influence curve when the main term and the correction read one stabilised mechanism.
Check it on the exact laws of `test_influence_gateaux_drtmle.py` in both `q_right` and `g_right`
before any simulation. Compare with a smaller change: read the count for the label at the calibrated
propensity and leave the curve raw.

## Acceptance criteria

- The ratio of the curve's SD to that of the efficient influence function stays 1 on both exact laws.
- A registered study covers a sparse-stratum law and a law with a wrong propensity model, on fresh
  draws, and the point estimate does not move.
- An estimate whose interval runs short on such a law is either corrected or labelled.
