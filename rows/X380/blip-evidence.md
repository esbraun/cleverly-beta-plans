# X380's defect in `BlipProjection`, on 500 independent rows

From X310, 2026-12-30, on cleverly-tmle main `fcae02df`. The scope asks to check rows as well as clusters, and blips.

3,000 draws of the study cell `blip:cs` (`tests/studies/two_fold_laws.py`, binary outcome, three periods, `CellMeans` outcome model, no clusters, no weights), fitted at two folds (five splits), five and
ten. The same draws fitted before the leverage correction have no standard error over 5 times its median.

| folds | shown | over 5 / 10 / 30 medians | withheld |
| --- | --- | --- | --- |
| 2 | 84,651 | 89 / 54 / 32 | 3.3% |
| 5 | 17,009 | 20 / 16 / 9 | 2.8% |
| 10 | 17,028 | 18 / 9 / 6 | 2.7% |

- 50 of 24,500 fits (0.2%) have one over 10 medians.
- The worst: draw 227, two folds, split 1. The coefficients of `A2` have standard errors of 2,452, 4,519 and 3,300 against 0.19 before, with degrees of freedom of 12, 31 and normal. The intervals are shown and read
  `experimental`. Draws 2720 (split 1), 2543 (split 3) and 450 (split 3) are of the same kind.
- To refit one: `laws.fit(cell, laws.draw(cell.law, study.seed("gated", "blip:cs", draw)).frame, folds, study.seed("gated", "blip:cs", draw, folds, split), 1)` at the study commit `feec0717`, with main's `src` first on the path.
- The cause was not traced to a piece. Which of the two causes in the [plan](plan.md) acts here is open.
