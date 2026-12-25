# X336 Intervals that rest on an arm without information

Fix · priority not set: the coordinator or Eric ranks it · found by the last check of X319

## Evidence

Code at cleverly-tmle `482e8188` (PR 1316). The law: 2,000 rows, a binary outcome, a two-valued score or modifier `S`, and almost every row at `S = 1` treated. Learners are in-sample logistic regressions.

- *A constant arm in `assess_score()`.* With one untreated row at `S = 1`, `calibration[S]` covers the truth in 0 of 60 samples, and with 2 or 3 such rows in 37% and 45%. On one shared sample `cate_projection[S]` is withheld as `constant_arm_cell_plugin`, and the calibration is shown. X319 withholds the calibration when the arm is empty (`_corrected_calibration` in `effect_curves.py`). The score route has no counterpart of `_coefficients_on_constant_cells` in `estimators/tmle.py`.
- *An empty arm under replicate weights.* With no untreated row at `S = 1` and 40 JK1 replicates, `calibration[S]` covers in 0 of 60 samples. The correction does not run on a replicate design, so the check of empty cells does not either. The check reports the same gap for `cate_projection[S]`.

One session measured these numbers in short probes. Repeat them before the plan rests on them.

## First step

Wait for [X319](../X319/plan.md) to merge. It adds `empty_cells` and the deciding units.

## Acceptance criteria

- A calibration coefficient that reads a constant arm of a binary outcome takes the status that the projection coefficient takes.
- Under replicate weights, a projection or calibration coefficient that reads an empty arm has no interval, and the other coefficients keep theirs.
- Each fix has a test that fails without it. The plan checks the other routes that take replicate weights.
