# X333 plan: refuse a fold whose rows do not identify the projection

Rev 1, 2026-12-27. Code read at cleverly-tmle `0c2e4d0b`.

## 1. Scope

Ships: one check, before any learner, that refuses a projection the rows it is solved on do not
identify, with a `DataError` that names the validation fold, the term and what to do.

Not statistical. The row changes no estimator, variance, interval, label or fold draw. Every fit it
refuses already fails today with `LinAlgError` or a misleading `DataError`. The one exception is a
fold Gram matrix with a reciprocal condition number below 1e-10 that `np.linalg.solve` happens to
get through: its fold coefficients are rounding noise, and the shipped whole-sample rule already
calls that design unidentified. So there is no section 2a and no independent challenge.

Out of scope: stratifying folds on a rare feature. It reads a covariate to draw the split and
changes estimates, so it would be a statistical row of its own. Pooled targeting already serves
these data (20 of 20 fits in the triage run), so no new row is opened.

## 2. What reaches the failure (scope question 3)

| route | today | after |
| --- | --- | --- |
| `TMLE(effect_modification=, targeting_scheme="fold")`, difference | `LinAlgError` from `EffectModificationSet.project` (`effect_modification.py:769`) through `_fold_estimates` (`tmle.py:10056`) | refused |
| the same, log ratio | `LinAlgError` raised by hand at `influence.py:6892` | refused |
| `TMLE(msm=, targeting_scheme="fold")`, every link, arms or a continuous dose | `DataError` from `MSMSet.subset` (`tmle.py:11128`), "collinear across the arms", no fold, after all learners ran | refused with the new text |
| `TMLE(msm=)`, any targeting, where only rows of weight 0 carry a term | bare `LinAlgError` (identity link from `np.linalg.solve`, logit link from `scipy.linalg.eigh`), because `MSMSet.gram` ignores the observation weights | refused. Same defect, found while planning, fixed here |
| the `effect_modification=` twin of that row | already a `DataError`: `evaluate` weights its Gram (`effect_modification.py:633`) | unchanged |
| `cv_evaluation=True` with either axis | refused earlier (X61) | unchanged |
| strata with fold targeting | refused earlier (`tmle.py:4657`) | unchanged |
| `CTMLE`, `DRTMLE` | refuse fold targeting at construction | unchanged |
| `LTMLE(msm=)` | not reached: no fold solves a fluctuation or a coefficient vector (`longitudinal/msm.py:59-66`, `645-646`) | unchanged |
| `BlipProjection` | not reached: its Gram is checked once per node over all rows (`longitudinal/blip.py:1546`) | unchanged |
| repeats, `split_plan=`, frozen folds, bootstrap replicates | all draw through `_repeat_draws` | each draw checked. A replicate that failed before still fails and is counted as before (`bootstrap.py:905`, `_failures.py` records both error types) |

## 3. Code

1. `src/cleverly/msm.py`: `check_validation_fold_rank(blocks, terms, weights, draws)` beside
   `check_projection_rank`. `blocks` yields `(design, h)` one arm or dose node at a time, `(n, p)`
   and `(n,)`, so a continuous dose holds one node, not the `(n, K, p)` array. It accumulates one
   Gram per validation fold and applies the shipped rule (`_MIN_RCOND`). For the message it also
   tracks each term's range over the fold's positive-weight rows and nodes.
2. `src/cleverly/estimators/tmle.py`: `_preflight_projection_rank(data, folds)`, called in
   `_repeat_draws` right after `_preflight_cluster_validation_folds`. It returns at once unless the
   fit has `msm=` or `effect_modification=`. It checks, in this order:
   - the whole sample for `msm=`, with the shipped text, over the rows of positive weight. It runs
     only when some weight is 0 or the scheme is `"fold"`, so a whole-sample fault keeps its own
     message and is not blamed on fold 0;
   - each stratum for `msm=` with strata, only when some weight is 0, with the shipped stratum text;
   - each validation fold when `targeting_scheme == "fold"` and the draw is not single.
3. Weights. `effect_modification=` uses the observation weights, as `evaluate` does. `msm=` uses the
   rows of positive weight unweighted, as `MSMSet.gram` does, so on positive weights the check
   refuses exactly the folds `MSMSet.subset` refuses now.

Text, condition then alternative:

> `targeting_scheme="fold"` solves the projection inside every validation fold, and validation fold
> 2 does not identify it: its 60 rows hold one value of ['V'], so the terms ['(intercept)', 'V'] are
> collinear there (reciprocal condition number 0).
>
> Use one pooled fluctuation (`targeting_scheme="pooled"`), request fewer folds
> (`CrossFitting(n_folds=...)`), or merge the rare level of the modifier into another.

When no term is constant in the fold the middle clause is "its 60 rows leave the terms [...]
collinear". The intercept is constant by design and is not named as the cause. With zero weights the
text says "positive-weight rows". "Fewer folds" is a remedy for a drawn split fixed by the user's
own setting; the text does not suggest trying seeds, in line with `_POST_DRAW_REMEDY`
(`learners/crossfit.py:137`).

## 4. Tests (`tests/unit/test_projection_fold_rank.py`)

- Both projection scales and `msm=` (identity and logit links): a feature on 6 of 300 rows and a
  `split_plan` or seed that leaves a known fold empty. `DataError`, naming that fold and `V`, with
  learners that raise if called.
- The same data under pooled targeting fits; the same data with a split that spreads the feature fits
  under fold targeting. Mutation control: with the preflight patched out, the first case ends in
  `LinAlgError`, so the test can fail.
- A continuous-dose `msm=` in fold targeting is refused, and the check and `MSMSet.subset` agree on
  which folds are singular over random designs.
- A term collinear in one fold but constant in none takes the second wording.
- A whole-sample collinear `msm=` under fold targeting keeps the shipped text.
- Zero weights: a term carried only by weight-0 rows, whole sample, stratum and one fold.
- `repeats=2` with only the second draw singular is refused.
- Numbers do not move: the existing fold-targeting, MSM and projection tests, unchanged.

## 5. Studies, plots

None. No option, estimand, result class, plot or support key is added.

## 6. Docs

`docs/technical-reference/scope-and-refusals.md` (a row beside the 1-cluster one),
`conditional-effects.md` Refusals, `cv-tmle.md` where it lists the fold-targeting refusals, and the
working-model page's refusal list. Then whatever `tests.docs_impact` lists.

## 7. Open questions

None.
