# X361 An arm mean of DR-TMLE with declared probabilities undercovers with flexible reduced regressions

Opened on 2026-12-28 by [X359](../X359/plan.md). Not triaged. Suggested S2: the fits measured have a continuous outcome and trees. Confirm the label they read first.

## Finding

With `treatment_probabilities=` the regression `g_r2` estimates zero, so equation (10) moves the outcome regression along noise. For an arm-mean contrast with tree reductions the interval is then far too short. [armmean.py](../X359/evidence/armmean.py) at cleverly-tmle `6c3037aeb`: law `two`, a wrong outcome regression, in sample, 1,000 rows, 200 draws, nominal 0.95:

| guard | trees, 40 rows a leaf: coverage, SE over spread | cubic |
| --- | --- | --- |
| both (default) | **0.690**, 0.54 | 0.980, 1.11 |
| `("g",)` | **0.795**, 0.67 | 0.965, 1.01 |
| `("Q",)` | 0.945, 0.99 | 0.945, 1.01 |
| none (TMLE) | 0.925, 0.95 | 0.925, 0.95 |

Every fit passes `score_check`, or all but 1%.

## What to settle

1. Whether (10) should be left out for arm means with declared probabilities, as X359 does for projections. The registered known-mechanism study is calibrated with cubic regressions, and there (10) also narrows the interval (spread 0.090 against 0.107), so the change has a price and moves registered cells.
2. Whether the shift form of X359's plan, section 2, fits arm means.
3. The same with an estimated mechanism, whose interval is shown for arm means.
