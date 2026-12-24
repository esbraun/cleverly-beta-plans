# X310: plain `TMLE` at five folds (`five-fold-cvtmle`)

Rev 2, 2026-12-24. Scope: [registration-plan.md](../registration-plan.md), section 6. The declaration itself is the docstring of
`tests/studies/five_fold_cvtmle.py`; this page says why.

- cleverly-tmle branch `claude/project-thread-nlzuqf`, cut from `claude/x310-two-fold` at `6ca18fa2`. Declaration commit `668ac528` (rev 1 was `fc26b38e`).
- Reviews: [first](design-review.md) (two should-fix, fixed), [repeat](design-review-2.md) (run as is).
- Files: `tests/studies/five_fold_cvtmle.py`, `five_fold_cvtmle_properties.py`, `tests/canonical/five_fold_cvtmle/`, `tests/unit/test_five_fold_cvtmle_design.py`.

## What it is

`canonical-cvtmle` and the `default_fit` cell of `default-simultaneous-bands`, with `N_FOLDS = 5`. Laws, truths, GLM learners, bounds, split, margins, gates and
property families are the same objects or the same calls; `fold_policy` is left out. The 17 primary rows include the risk ratio and the odds ratio. No comparator. New: seeds and sizes.
Any cross-fitted fit that is not a stacked fit on one plain five-fold split stops the run.

What it is for: `T02.binary` and `T02.continuous` go from ten folds to five in `_support_folds.py`, and with them five-fold plain ATE fits and cross-fitted `rank_exposures`.
The registration thread makes that change. Every claim of the two rows has a cell here: point and Wald (primaries, properties), ratios (primaries), band (joint cell).

## Sizes

A pilot of 1,000 draws a cell on its own seeds ([pilot.py](pilot/pilot.py)) gave the values that the design test projects from. The test sums the chance of a red row
over 32 of the 33 gated rows (the reported-SE slope is left out: its Monte Carlo error is negligible), which bounds the chance of any red row whatever their dependence.

| | draws | `canonical-cvtmle` |
| --- | --- | --- |
| each primary law, n = 1,000 | 4,000 | 1,600 |
| robustness, root-n, null, power, overfitting cells | 4,000 each | 400 to 1,200 |
| calibration cell, n = 2,000 | 10,000 | 2,400 |
| joint band and its control, n = 1,000 | 6,000 | 2,400 |

Whole study passes with probability above 0.999 at the pilot's values, and at least 0.98 with every pilot value one standard error closer to its gate at once.
The canonical sizes would not reach 0.90: the calibration and null cells alone give less.

## Red reading, declared before the run

Every cell is gated and no red is expected. A red calibration cell is a finite-sample red only under the rule in guide/studies.md ("Red cells"); any other red is a defect suspect.
The primary `binary` rows and the two `default_fit` cells bear on `T02.binary` alone, the primary `continuous` rows on `T02.continuous` alone, and every other property cell on both.
A row goes to five folds only if every cell that bears on it passes, by `passed` and by `property_passed`. A finite-sample red counts as a red here.
Publication is `reporting`, so a red result is published red.

## Pilot, as read

Primary rows: standardized bias at most 0.053, coverage 0.942 to 0.964, SE ratio 0.987 to 1.063. Calibration cell: SE ratio 1.013 (99% interval 0.958 to 1.075, too wide at 1,000
draws to pass), coverage 0.951. Joint band 0.956, pointwise control 0.877. The tree arm has a standardized bias of -0.31; the ten-fold study has -0.29, and the family gates its SE ratio and
coverage gain, not its bias.

## Cost

The pilot took 8.5 minutes on four cloud cores. The declared run is 68,000 fits, about 45 minutes on the same machine.

## For the registration thread, after a pass

From the first review, which set both rows to five in a copy of `src`; every estimate, the band and `rank_exposures` then read supported at five folds.

- `_support_folds.py`: `T02.binary` and `T02.continuous` to 5. Cite `five-fold-cvtmle` in the `evidence` of both rows, and its band cell in `BAND_CELLS["T02.binary"]`. No test notices if
  these are forgotten, because the bare cell names already resolve in the ten-fold studies.
- `POINT_RATIOS["T02.binary"]` holds one study. Left alone, a five-fold ratio would cite the ten-fold study.
- The docstring of `exposure_ranking_support` and the tests in `test_support_fold_axis.py` that pin ten.
- The study joins `registry.registered()` and needs its page, `five-fold-cvtmle.md`.
