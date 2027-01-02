# X441: review of the build and the study design

2027-01-02, `codex/x441` at 9bad9410. **Clear, both. No change asked for. The study can run on this head.**

## The rule

- **Only the risk of one arm moves.** 2,496 estimates of 432 fits, under the head before the change (fee6d1a3) and under
  this one ([parity3.py](evidence/build-review/parity3.py)): four laws of 1,000 rows, each in sample, in clusters of
  four, with weights (some zero), with five stacked folds and with repeated splits. 180 readings of `ey0` and `ey1`
  change. No `ey_obs`, `ate`, `rr`, `or`, `par` or `paf` does, to the last bit. No point, status or label changes, and
  no interval narrows.
- **The number is right.** A separate implementation with the closed form `S'·sqrt(ncx2.ppf(1−α, 1, (D/S')²))`, written for
  the plan review, gives the same intervals: the largest difference is 2e-16.
- **The citation holds.** Armstrong and Kolesár (2018), section 3.2, equation 22: cv_α(t) is the 1−α quantile of |N(t, 1)|,
  and the half-length is cv_α(worst-case bias / sd) · sd. The page says that only this normal calculation carries over,
  and gives no coverage guarantee. Both are right: here the shift comes from the data, and is no bound fixed beforehand.
- **The changed tilt test is right.** No allowance applies at a tilt other than zero, so the reported spread has a step at
  zero by design. The test now compares the curves there, and the full spread at zero by itself.
- 340 tests of the nearest files and 12,610 of the static tier pass in a full checkout.

## The study

- The design is the one the plan review asked for: five deciding cells of 16,000, two of 4,000 for the widths, and the old
  rule as a control that must fail in cell 0. 88,000 tasks and 736,000 outputs.
- All 112 smoke fits ran through the real command, shards and merge on a clean tree, with no loss. The seven
  hashes of the brief match this head.
- The launcher takes at most three indices in one command, so the eight shards need three commands under one label. The
  split does not change.

## After the study

The pages and the release note still say that results are pending. They follow with the reading.
