# X332 Decide whether the learned rule's value needs a label for unsettled fold rules

Opened on 2026-12-25 by [X331](../X331/plan.md), sections 0 and 1. Not triaged.

## Finding

The interval of `ey_learned_rule` reads `supported` (row `T39`, `src/cleverly/_support_rows.py`) also where the fold rules do not settle, because effects are small or zero. There the learned value's error has a part that its SE does not hold. The row's limits name the condition (C3), and nothing in the fit shows the user that it fails.

## Evidence

[regret.csv](../X331/evidence/regret.csv), column `covers_learned`, n = 2,000 with 2 covariates, 10 folds, correct outcome model, known mechanism. U is the share of rows on which a fold's rule could go either way ([X331 plan](../X331/plan.md), section 2).

| law | U | coverage of the two-sided 95% interval | draws |
| --- | ---: | ---: | ---: |
| the study's law | .12 | .948 | 5,824 |
| half its effect | .26 | .935 | 2,336 |
| weak effect, blip .15 W1 | .46 | .906 | 6,352 |
| no effect | .50 | .890 | 4,720 |

## What to settle

1. Whether the label of `ey_learned_rule` and `ate_learned_rule` reads U, or whether the value reads `experimental` at every fit. The [check of X331's challenge](../X331/independent-plan-review-check.md) shows that no limit on U has a floor: the fits that pass it are often the ones that miss. Judge it by the standard of X331 plan section 2b, where the owner chose `experimental` at every fit for the optimal value (2026-12-25).
2. Whether a variance that holds the extra part is possible instead, which would be better than a label.
3. A contrast of a learned rule with a regime that it copies in every fold reads 0 with interval [0, 0] and no p-value, and reads `supported`. X331 settles it for `ate_optimal_rule`; `ate_learned_rule` was not checked.

It follows X331, which computes U for fits of the optimal rule's value only.
