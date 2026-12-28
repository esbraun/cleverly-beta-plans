# X333 check of the independent review, first part

Checked: the [review](independent-review.md) of `e10062d3`, judged at the pull request's head `f7f3e0af` (cleverly-tmle PR 1344), merge base `e5b8b2c1`.
The commit between the two, "Count ranks lost inside a stratum, and fix the review findings", was read in full here, because the review never saw it.
Scripts are the `change_*.py` files in [evidence-review/](evidence-review/). [change-fix.patch](evidence-review/change-fix.patch) was tried on a scratch copy and is not reviewed code.

**0 blockers open, 1 major open, 3 minors, of which 1 is closed. The blocker was real and is closed at `f7f3e0af`. The hold stays until the fix of finding 2 has been read.**

| finding | their rating | verdict | checked severity | new or older | must close before the merge |
| --- | --- | --- | --- | --- | --- |
| 1 a rank lost inside a stratum is not counted | blocker | confirmed at `e10062d3`, closed at `f7f3e0af` | blocker | new | closed |
| 2 a fold's own report counts as a lost working model | major | confirmed | **major** | **new** | yes, three lines and a test |
| 3 the docs overstate the coding claim | minor | confirmed, closed at `f7f3e0af` | minor | new | closed |
| 4 a refit that returns text counts as a rank loss | minor | confirmed | minor | new | recommended, it is in the patch |
| 5 a refusal can name an empty list of terms | minor | confirmed | minor | new | recommended, it is in the patch |

## 1. Ranks lost inside a stratum

The review's case, one rare row in each of two strata, 300 rows, 60 replicates ([change_strata.py](evidence-review/change_strata.py)):

| | failed | counted | interval of the marginal intercept |
| --- | ---: | ---: | --- |
| main | 37 | no count | 1.015 to 1.488 |
| `f7f3e0af`, difference | 37 | 37 | withheld, with the reason |
| `f7f3e0af`, log ratio | 37 | 37 | withheld, with the reason |
| `f7f3e0af`, additive `msm=` | 37 | 37 | withheld, with the reason |

A contrast of the intercept is withheld too. With the new `error=` argument taken out, 12 are counted and both cases of `test_a_stratum_that_loses_the_feature_counts` fail.
The row's [implementation review](implementation-review.md) found it as well. It was a blocker by the row's own terms: R5 exists to withhold this interval, and `progress.md` said that the case was counted.

## 2. A fold's own report

Under fold targeting an additive `msm=` is updated soundly in a fold with no row of the feature. Only the fold's own coefficients fail, after targeting. `MSMSet.subset` now raises the counted class there,
so R5 withholds the interval. The plan's R5 names R2, R3 and the check of the whole sample, and leaves this failure to R4.

One rare row in each of five folds, 60 replicates, three codings ([change_fold_losses.py](evidence-review/change_fold_losses.py)):

| axis | failed | counted at `f7f3e0af` | interval | main |
| --- | ---: | ---: | --- | --- |
| additive `msm=`, all codings | 53 | 53 | withheld | shown |
| difference, 0/1 and 1/0 | 53 | 0 | shown | the same |
| difference, 37.2/41.9 | 0 | 0 | shown | the same |

So one cause gets two answers by the axis, and the reason in the summary is untrue: it says that the rows of 53 of 60 resamples did not identify the model's terms, and they did.

**How often, and does the rule help here?** 300 rows, the feature in 3.5% of them, 5 folds, 385 fits with 200 replicates each
([change_coverage.py](evidence-review/change_coverage.py)). Five more fits lost a replicate to the whole-sample check and are left out. The same draws are read with every replicate, as R4 would keep them, and with the survivors only.
Coverage of the 95% percentile interval, Monte Carlo error in brackets:

| fits | coefficient | survivors | every replicate |
| --- | --- | ---: | ---: |
| 91 with more than half lost | `one` | .956 (.021) | .945 (.024) |
| | `a` | .923 (.028) | .945 (.024) |
| | `V` | .901 (.031) | .934 (.026) |
| 294 others | `one` | .922 (.016) | .922 (.016) |
| | `a` | .905 (.017) | .922 (.016) |
| | `V` | .908 (.017) | .942 (.014) |

The rule takes the interval from 24% of these fits. Among the intervals that supply inference in that group, the survivors covered .956 for `one` (91 fits) and .950 for `a` (80 fits).
Survivors do run narrow, by 4% for `one` and `a` and 16% for `V`, whose interval is a diagnostic in all but one of the 385 fits. The shortfall is no worse where R5 withholds than where it does not.
So this is no wrong number, and the withheld interval errs on the safe side. It is a major because the decision rule differs from the reviewed plan in a quarter of such fits and the reason shown is false.

**Fix tried:** turn the error back into a plain `DataError` where `_fold_estimates` slices the model. The replicate stays failed, as on main, until R4. The new test fails without it (34 of 40 counted).
Over seven fits, fold, pooled and stratified ([change_bits.py](evidence-review/change_bits.py)), every estimate, standard error and draw is bit-identical to `f7f3e0af`. The only interval that changes is the additive fold-targeted one, which returns to main's value bit for bit.
A fit with an interaction still counts its R2 losses (15 of 16).

R4 removes these losses, on both axes, and is the real cure. It waits for the owner's choice, so the fix above should not wait for it.

## 3 to 5

- **3.** The page now names the fits that the tests compare, and says that `DRTMLE` keeps a dependence on the units. Reproduced: 1.2468767 at 0/1 and 1/0, 1.2469127 at 37.2/41.9. `TMLE` agrees to 1e-12.
  The review's second case, a weight of 1e-12, is a conditioning limit of the solver on main too. The page needs nothing for it.
- **4.** A refit that returns `"oops"` three times in five gives `n_unidentified = 3`. Main raises `AttributeError`, and a returned number still does. Only a caller of `run_bootstrap` with its own refit can meet it.
  Fix tried: a private type in place of the text. One and two worker processes give the same draws.
- **5.** `(0, ())` at a gap of 2.3e-6, reproduced. The refusal is right and its text is not. Fix tried: read the terms on the direction of the part outside the span. No verdict changes.

## The last commit, and what the review missed

No blocker or major. Each new test was run with its piece of code taken out or undone, and each failed: the class of the stratum error, rows of weight 0 as informative, an arm of projection weight 0 as
informative and as predicted, the stop over rows of weight 0 (pooled and by stratum), and the coefficient table.

- **`coefficients()`.** On main it raises `KeyError: 'std_err'` when a coefficient has no interval. The commit fixes it for point-treatment and longitudinal fits, and the pull request body says so.
  Only the point-treatment tables have a test. The longitudinal line is the same call; a test there is worth adding and need not hold the merge.
- **The contrast axis under fold targeting**, table in section 2, shows an interval from 7 of 60 replicates at one coding and from 60 at another. This is main's behaviour, the plan gives it to R4, and the body names
  the singular-matrix error that stays. If the owner decides against R4, this case needs its own decision.

The three test modules of the change pass at `f7f3e0af` (214 tests) and with the patch (217).

## Recommendation

Apply the patch, or an equal fix, to finding 2 before the merge. Take 4 and 5 with it, since the patch holds them.

**A repeat is due for finding 2 only**, because its fix changes which intervals are shown ([early challenge](../../guide/early-challenge.md)). It reads that fix and clears the hold. Finding 1 needs none: its fix was
read and reproduced here by a session that did not write it.
