# X336 Intervals that rest on an arm without information

Fix · priority not set: the coordinator or Eric ranks it · found by the last check of X319

## Evidence

Code at cleverly-tmle `482e8188` (PR 1316). The law: 2,000 rows, a binary outcome, a two-valued score or modifier `S`, and almost every row at `S = 1` treated. Learners are in-sample logistic regressions.

- *A constant arm in `assess_score()`.* With one untreated row at `S = 1`, `calibration[S]` covers the truth in 0 of 60 samples, and with 2 or 3 such rows in 37% and 45%. On one shared sample `cate_projection[S]` is withheld as `constant_arm_cell_plugin`, and the calibration is shown. X319 withholds the calibration when the arm is empty (`_corrected_calibration` in `effect_curves.py`). The score route has no counterpart of `_coefficients_on_constant_cells` in `estimators/tmle.py`.
- *An empty arm under replicate weights.* With no untreated row at `S = 1` and 40 JK1 replicates, `calibration[S]` covers in 0 of 60 samples. The correction does not run on a replicate design, so the check of empty cells does not either. The check reports the same gap for `cate_projection[S]`.

Both were repeated on main and are real. The plan found two more gaps beside them, the risk difference of a score and thin levels under replicate weights ([plan.md](plan.md), section 0).

## First step

X319 is merged ([PR 1316](https://github.com/esbraun/cleverly-tmle/pull/1316), [the rule](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/inference.md#leverage-of-a-projection-coefficient)). It added `empty_cells` and the deciding units. Repeat the probes, then plan.

A small point that X319 left, for the same change or any later one: the fast evidence test of `projection-thin-cells` recomputes the gate values of one pair of readings in four, and the weekly run recomputes only the verdicts. A test marked `verification` can compare all of `gates.csv`.

## Acceptance criteria

- A calibration coefficient that reads a constant arm of a binary outcome takes the status that the projection coefficient takes.
- Under replicate weights, a projection or calibration coefficient that reads an empty arm has no interval, and the other coefficients keep theirs.
- Each fix has a test that fails without it. The plan checks the other routes that take replicate weights.
