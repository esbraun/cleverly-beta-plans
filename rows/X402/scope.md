# X402: the interval of a fold-targeted average effect

Opened on 2026-12-30 from [X397](../X397/plan.md), which found it.

**What is wrong.** With `targeting_scheme="fold"` each validation fold solves its own update, so the residuals of an arm shrink by about one over the number of that arm's rows **in the fold**. The leverage correction of arm means and the average effect (`estimators/_arm_leverage.py`, `arm_leverage` in `inference/influence.py:2011`) reads the arm's rows over all folds together, so it corrects too little.

**Evidence** ([ate.py](probes/ate.py), cleverly-tmle `2e70534f`): ordinary calls, random folds, two arms, one covariate, linear outcome regression, normal errors.

| rows | folds | targeting | fits | true variance | mean reported | covers |
| ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 100 | 10 | fold | 700 | .0472 | .0388 | .923 |
| 100 | 10 | pooled | 700 | .0421 | .0430 | .954 |
| 60 | 10 | fold | 400 | .0797 | .0630 | .932 |
| 40 | 20 | fold | 200 | .1069 | .0647 | .895 |

The Monte Carlo error of the first row is .010. These fits read `experimental`, and so did all 14 fold-targeted fits tried for the label (ATE, ATT, one mean and the risk ratio, yes/no and continuous outcomes, known and fitted treatment chances).

With one row per arm in each of 20 folds and constant regressions the interval covers 125 of 150, since the residuals are 0 and no factor can help.

**Questions for the plan.**

1. The factor with one block of equations a fold, for unequal weights, clusters, ATT, ATC and ratios.
2. When an arm has a single row in a fold, X397's rule (withhold when over 1% of the variance is lost, on a scale that is not shrunk) was [parked](../X397/independent-plan-review-check.md): the scale cannot be read from so few residuals, and the lost part is sometimes replaced by noise in the other term. Start from the full variance instead.
3. Confirm by a scan of the support rows that no `supported` row covers a fold-targeted arm estimate. If one does, this is more urgent.
