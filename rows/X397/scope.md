# X397: the interval of a working model with a weightless fold

Opened on 2026-12-30 from X366 (closed). It is safe today: the estimate is right and the interval is withheld.

**What is wrong.** With `targeting_scheme="fold"`, `cv_evaluation=False` and `msm=` (or effect modification), one validation fold whose rows all have weight 0 withholds the interval of **every** coefficient, under `few_deciding_units_plugin`. The reason says that fewer than 3 units decide the estimate, which is false when the other folds are well filled. The variance that the library computes is the right one there: .0144576 for the first coefficient, and .0144697 without the rows of weight 0, which is the factor between the two row counts ([working_model.py](probes/working_model.py), whose "trial" now behaves as main).

**Cause.** `_projection_leverage` (`estimators/tmle.py:12104` at `3447345d`) gives the weightless fold a block of its own, and `correct` (`inference/_projection_leverage.py:1559`) reads a block without equations as a direction that no row sets.

**The repair that was tried.** Numbering only the folds with weight gives the interval back. The [second review of X366](X366-second-review.md) showed that it is not enough ([sim.py](probes/sim.py)): when a fold holds about as many rows as the update has terms, the targeted residuals vanish and the variance is too small.

| rows per arm in each fold | folds with weight | true variance | mean reported | covered |
| --- | --- | --- | --- | --- |
| 1 | 2 | 1 | .405 | 116 of 160 |
| 1 | 4 | .500 | .243 | 79 of 100 |
| 2 | 2 | .500 | .665 | 59 of 60 |
| 30 | 4 | .01667 | .01679 | 57 of 60 |

One row per arm in every fold came up in 27 of 10,000 random five-fold splits with 8 rows of weight among 100, and in none with 20.

**Questions for the plan.**

1. Which measure of the residual information left in each fold, in the directions of the score, separates the first two lines from the last two?
2. Does a fold-targeted fit **without** any weightless fold have the same too small variance when its folds are this thin? If it does, that is the more important half of this row.
3. Is the gain worth a new rule, or is a true reason in the text enough?

## What is left

Decided on 2026-12-30, after the [independent review](independent-plan-review.md) of [plan rev 1](plan.md) and its [check](independent-plan-review-check.md): no change of any interval. Documentation only, which is the plan of this row now.

1. **`msm-projections.md`, near line 578.** Say that no check covers a fold with few rows for each term of the model. When every validation fold has about as many rows as its update fits terms, the residuals vanish and the interval can be far too narrow. With one row per arm in each of 20 folds, a 95% interval covers .84 ([mc.py](evidence-review/mc.py), 20,000 draws, uniform errors, constant effect). Advise `targeting_scheme="pooled"`, the default, or fewer folds.
2. **The same page and `cv-tmle.md`, lines 203 and 497.** Give the true reason why a weightless fold withholds the interval: the variance check reads that fold as one it cannot assess. It does not mean that few rows decide the estimate.
3. **The text of `few_deciding_units_plugin`** (`_inference_status.py:1668`, short and long form, and the status table of `inference.md`). Add the cause: a validation fold holds no row of positive weight. Text only, no status changes.
4. **`inference.md`, "Leverage of a projection coefficient".** Say that the lost share is read on the scale of the fitted residuals, so it is understated when few residual degrees of freedom are left.

Done when the pages say this, the docs review is clean and no result changes.
