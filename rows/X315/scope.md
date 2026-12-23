# X315 Narrow the calibrated variance on well-supported fits

Follow-up to X151-F18 · S3 · method and study · intervals run slightly too wide, never short

## Evidence

The committed draws and the re-run draws at cleverly-tmle `4940e26b`, joined replicate by replicate
(`../X151/fixes/regen/registration/paired_se.py`). Every point estimate is identical, so only the
variance moved.

| study, cell | paired SE ratio, new over old | SE/SD before | after | coverage after |
| --- | --- | --- | --- | --- |
| `multi_arm_tmle3`, four red contrasts | 1.016 to 1.023 | 1.096 to 1.101 | 1.119 to 1.126 | 0.966 to 0.971 |
| `omitted_variable_bound_plugin`, `binary_unbalanced` ATC bounds | 1.014 | 1.035, 1.037 | 1.049, 1.051 | 0.958, 0.959 |
| the same study's other ATT and ATC bounds | 1.013 | 0.994 to 1.024 | 1.006 to 1.038 | 0.950 to 0.957 |

- `case_control_known_prevalence` (added 2026-12-23): on 40 refitted draws the calibration widens the
  design-I mean under no treatment by 6.3% at one control per case and 3.5% at three, and the log
  risk ratio by 3.8% and 2.3%. The mean under treatment moves by under 1%. Three cells read SE/SD
  1.044 to 1.065 with coverage 0.957 to 0.961. This is the largest effect seen, so start with it.
  Evidence: cleverly-tmle `tests/diagnostics/x315_calibrated_variance` (PR 1267). That probe also
  clears the clustered covariate pair of `clustered_unequal_cvtmle` (0.1%), which is X313's.

- `two_phase_tmle` (added 2026-12-23): the three augmented case-cohort cells read SE/SD 1.038 to
  1.039, with 99% upper ends of 1.070 to 1.072 against 1.07 and coverage 0.970 to 0.973. The paired
  SE ratio is 1.026: the calibration adds 1.4% and the leverage factor about 1%. The t quantile also
  grew (median 2.05 to 2.08, against 1.97 before), which coverage sees and SE/SD does not. Eric
  accepted the three as failing rows of a gated study until this row narrows them.
- More than 87% of fits widen, by a similar 1% to 2%. That is a shift, not a few sparse fits.
- In `multi_arm_tmle3` R `tmle3` reads SE/SD 1.093 to 1.098 on the same four contrasts. Most of the
  over-width there is not ours, and the extra 2% crosses the bar (upper end 1.200 to 1.203 against
  1.2).
- The calibration is the cause. On 40 refitted draws of each study
  (`../X151/fixes/regen/registration/isolate_*.py`) the fit with the calibration off returns the
  old standard error to 0.1%, and with it on the new one exactly.
- The excess shrinks with n. At n = 4,000, with 5,000 fresh draws under the study's own red-cell
  policy, the two `binary_unbalanced` ATC bounds read 1.017 and 1.016 and pass (cleverly-tmle
  `tests/diagnostics/x26_red_cells/binary_unbalanced-rerun-reading.csv`).
- Likely mechanism, not checked: a pooled block holds as few as 20 arm rows, and the mean of
  `1/ĝ` over noisy block rates is above `1/g`, by about `(1 - g)/20` in variance at that size.

## First step

Check the mechanism by varying the minimum block on these laws. If it holds, derive a correction for
the noise of the block rates, or a larger minimum block, that keeps the level F18 repaired.

## Acceptance criteria

- The cells above read inside their bands, or the row shows that they cannot and Eric accepts it.
- The sparse laws of X151-F18 keep their coverage on fresh draws. Narrowing here must not reopen
  the shortfall that F18 closed.
