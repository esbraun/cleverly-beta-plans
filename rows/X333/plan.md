# X333 plan: refuse a fold whose rows do not identify the projection

Rev 2, 2026-12-28. Code read at cleverly-tmle `0c2e4d0b`.

## 1. Scope

Ships: one check, before any learner, that refuses a projection the rows it is solved on do not
identify, with a `DataError` that names the validation fold, the term and what to do.

The row only refuses. It changes no estimator, variance, interval, label or fold draw, and every fit
it lets through returns the numbers it returns today. So there is no section 2a.

**It does refuse some fits that complete today** (plan review, findings 1 and 7). `LinAlgError` needs a
column that cancels exactly, such as a 0/1 feature. With the same rare level coded 37.2/41.9 the
rounding leaves the fold's Gram barely invertible and the `effect_modification=` fit completes. Its
headline is the whole-sample projection of the stitched fit, and does not depend on the coding, but the
fold's coefficients in `cv_targeting` are noise (0.066, 0.022 and -0.022 at three codings). These fits
already carry no interval, so what is lost is a point estimate. The refusal stands for three reasons:

- whether a fit runs must not depend on how a two-valued modifier is coded;
- `msm=` already refuses the same folds at every coding (`MSMSet.subset`);
- fold targeting reports a projection per fold, and this one does not exist. Pooled targeting, the
  default, fits the same data.

The alternative, to keep the headline and withhold the singular folds' values, on both axes, would
report estimates that are refused now. That is a statistical change with its own challenge, and is not
taken here. The PR body and the documentation say what is newly refused.

Out of scope: stratifying folds on a rare feature. It reads a covariate to draw the split and
changes estimates, so it would be a statistical row of its own. Pooled targeting already serves
these data (20 of 20 fits in the triage run), so no new row is opened.

## 2. What reaches the failure (scope question 3)

| route | today | after |
| --- | --- | --- |
| `TMLE(effect_modification=, targeting_scheme="fold")`, difference | `LinAlgError` from `EffectModificationSet.project` (`effect_modification.py:769`) through `_fold_estimates` (`tmle.py:10056`) | refused |
| the same, log ratio | `LinAlgError` raised by hand at `influence.py:6892` | refused |
| `TMLE(msm=, targeting_scheme="fold")`, every link, arms or a continuous dose | `DataError` from `MSMSet.subset` (`tmle.py:11128`), "collinear across the arms", no fold, after all learners ran | refused with the new text |
| `TMLE(msm=)`, any targeting, where only rows of weight 0 carry a term | `MSMSet.gram` ignores the observation weights. A 0/1 term ends in a bare `LinAlgError`; **at any other coding the fit reports arbitrary coefficients** (identity link: 0.52, -0.16 or -0.34 for one term, by coding). A wrong number, found by the plan review | refused |
| a validation fold with no positive-weight row, either axis | completes, and that fold has no projection | refused, with its own sentence |
| delete-one-cluster and replicate-weight refits | a singular refit fails, or returns arbitrary `msm=` coefficients | the refit is recorded as failed, as other failed refits are |
| a controlled direct effect (`intermediate=`), `planned_fits` | as the first rows | refused: both call `_repeat_draws` |
| the `effect_modification=` twin of that row | already a `DataError`: `evaluate` weights its Gram (`effect_modification.py:633`) | unchanged |
| `cv_evaluation=True` with either axis | refused earlier (X61) | unchanged |
| strata with fold targeting | refused earlier (`tmle.py:4657`) | unchanged |
| `CTMLE`, `DRTMLE` | refuse fold targeting at construction | unchanged |
| `LTMLE(msm=)` | not reached: no fold solves a fluctuation or a coefficient vector (`longitudinal/msm.py:59-66`, `645-646`) | unchanged |
| `BlipProjection` | not reached: its Gram is checked once per node over all rows (`longitudinal/blip.py:1546`) | unchanged |
| repeats, `split_plan=`, frozen folds, bootstrap replicates | all draw through `_repeat_draws` | each draw checked. A replicate that failed before still fails and is counted as before (`bootstrap.py:905`, `_failures.py` records both error types) |

## 3. Code

1. `src/cleverly/msm.py`: `check_validation_fold_rank` beside `check_projection_rank`. It reads
   `(design, h)` one arm or dose node at a time, `(n, p)` and `(n,)`, so a continuous dose holds one
   node, not the `(n, K, p)` array. It accumulates one Gram per validation fold of every draw in one
   pass over the design.
2. The rank rule, `_MIN_RCOND` on the reciprocal condition number:
   - `msm=`: the unscaled Gram over the rows of positive weight, unweighted, as `MSMSet.gram` is. On
     positive weights it refuses exactly the folds `MSMSet.subset` refuses now.
   - `effect_modification=`: the weighted Gram scaled to a unit diagonal, a zero diagonal entry being
     singular. The unscaled number depends on units: a modifier of standard deviation 1e5 passes on the
     whole sample at 1.01e-10 and fails in a well-solved fold at 7e-11. Scaling removes that.
3. `src/cleverly/estimators/tmle.py`: `_preflight_projection_rank(data, folds)`, called last in
   `_repeat_draws`, after the identification refusals and still before any learner. It returns at once
   unless the fit has `msm=` or `effect_modification=`. It checks, in this order:
   - for `msm=`, the whole sample over the rows of positive weight, with the shipped text. It runs only
     when some weight is 0 or the scheme is `"fold"`, so a whole-sample fault keeps its own message and
     is not blamed on a fold;
   - for `msm=` with strata, each stratum over the rows of positive weight, only when some weight is 0,
     with the shipped stratum text;
   - each validation fold, when `targeting_scheme == "fold"` and the draw is not single.

Text, condition then alternative:

> `targeting_scheme='fold'` reports the projection inside every validation fold, and validation fold 2
> does not identify it: the terms ['V'] do not vary over its 60 rows, so the terms
> ['(intercept)', 'V'] are collinear there (reciprocal condition number 0).
>
> Use one pooled fluctuation (`targeting_scheme='pooled'`), merge the rare level of the modifier into
> another, or drop the term.

- Under repeats the fold is "validation fold 2 of repeat 1". With some weight 0 the rows are
  "positive-weight rows".
- A term is named as not varying only when it is 0 at every row and node of the fold with positive
  weight, or is constant there while the design has a column that is constant over the whole sample
  (found by value). The whole-sample constant column itself is not named. Otherwise the clause is "the
  terms [...] are collinear over its 60 rows".
- A fold with no positive-weight row: "validation fold 2 holds no positive-weight row". Its alternative
  is pooled targeting.
- "Fewer folds", which `scope.md` lists, is left out. No count is sure to work, and picking one by
  trial is what `_POST_DRAW_REMEDY` (`learners/crossfit.py:137`) rejects.

## 4. Tests (`tests/unit/test_projection_fold_rank.py`)

Split by a fixed plan or seed whose empty fold is known. Learners raise if called, except where a fit
must run.

- Both projection scales and `msm=` (identity, logit), at the codings 0/1, 1/0 and 37.2/41.9: a
  `DataError` naming the fold and `V`.
- Controls with the preflight patched out: `effect_modification=` at 0/1 ends in `LinAlgError`, and at
  37.2/41.9 completes; `msm=` ends in the old `DataError` that names no fold.
- Pooled targeting fits the same data, and fold targeting fits a split that spreads the feature, with
  the numbers it has with the preflight patched out.
- An income-scale modifier that passes on the whole sample still fits under fold targeting.
- A continuous-dose `msm=` in fold targeting is refused, and the check agrees with `MSMSet.subset` over
  random designs.
- Terms collinear in one fold with none constant take the second wording, as does a design with no
  intercept and a harmless constant column.
- A whole-sample collinear `msm=` under fold targeting keeps the shipped text.
- Zero weights for `msm=` at 0/1 and 37.2/41.9, both links: whole sample, stratum and one fold; and a
  fold with no positive-weight row.
- `repeats=2` with only the second draw singular names the repeat. `intermediate=` and `planned_fits`
  refuse too.

## 5. Studies, plots

None. No option, estimand, result class, plot or support key is added.

## 6. Docs

- `docs/technical-reference/scope-and-refusals.md`, a row beside the 1-cluster one.
- `docs/technical-reference/conditional-effects.md`, Refusals.
- `docs/technical-reference/msm-projections.md:359`, the `"fold"` row, and the zero-weight rule.
- `docs/technical-reference/cv-tmle.md`, where it lists the fold-targeting refusals.
- `docs/user-guide/methods-learners.md:1230` and the `targeting_scheme` docstrings.
- Whatever `tests.docs_impact` lists.

## 7. Open questions

None.
