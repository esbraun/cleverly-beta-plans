# X333 check of the independent review, second part

Checked: the [review](independent-part2.md) of `390cb8f3`, judged at the branch's later head `1c529006`, which takes in X351
(merge base `f8088a90`, called main below). The row's author built a fix while this check ran and has not pushed it:
[part2-whitened-fold.patch](evidence-review/part2-whitened-fold.patch), tried here on a scratch copy of `1c529006`.
Scripts are the `part2_*.py` files in [evidence-review/](evidence-review/). They import the test module, so run them with `src` and
`tests/unit` of the checkout under test on `PYTHONPATH`.

**0 blockers, 2 majors, 4 minors. Both majors are real, new, and closed by the author's patch. The hold stays until the pushed fix has had its repeat.**

| finding | their rating | verdict | checked severity | new or older | must close before the merge |
| --- | --- | --- | --- | --- | --- |
| 1 the solver drops an identifiable direction | blocker | confirmed for the default Newton and linear solves; closed by X351 for one-step and the declared rules | **major** | new here; main has a milder form | yes, the patch |
| 2 the log-ratio loop drops a real column | blocker | confirmed, and wider than reported | **major** | **new**, and a step back from main | yes, the patch |
| 3 a weight of 1e-20 moves a fit with a full report | major | confirmed | minor | older; main moves more | only the PR text |
| 4 six changes to the code that no test catches | major | partly: one still matters | minor | new | yes, one test |
| 5 the warning claims no unique solution for a bad scale | minor | confirmed | minor | new | recommended |
| 6 a docs sentence that X351 made false (found here) | - | - | minor | new with the merge | yes, one sentence |

## 1. An identifiable direction is dropped

Reproduced at `1c529006`. Fold 0 misses `V`, and `U` has spread 1e-6 or 1e-9 there and 1 elsewhere. Adding 1 to `U` must not move its slope.

| fold solve, default `tol` | shift 0 | shift 1 | converged at shift 1 |
| --- | ---: | ---: | --- |
| logistic, spread 1e-6 | -0.0317605 | -0.0317736 | **no**, reported |
| logistic, spread 1e-9 | -0.0317609 | -0.0317735 | yes, silent |
| linear, spread 1e-6 | -0.0218575 | -0.0214149 | **no**, reported |
| `sample_size` or one-step, spread 1e-6 | -0.0317605 | -0.0317605 | yes, right |

- **Size.** Over 20 fits with other seeds and stronger effects the slope moves by a median of 8e-4 and at most 9e-3 standard errors
  ([part2_size.py](evidence-review/part2_size.py)). It is small for a reason: a dropped direction has almost no length on the fold's rows, so its
  unsolved score adds almost nothing to the score of any declared column. That is also why `converged` reads true.
- **Silent?** At spread 1e-9 yes. The only warning is about the missing `V`.
- **On main.** Such a fit raised. With `V` in every fold and spread 1e-9, main and the head give the same wrong move (-0.05513 and -0.05506, converged).
  The patch does not touch that case, because no column of that fold is dependent at the line of 1e-10. It is older and outside the row.

## 2. The log-ratio loop drops a real column

Reproduced: at spread 1e-5 the slope goes from -0.001543 to -0.003231, 0.058 standard errors, and both records say converged.

**Wider than reported.** No fold needs to miss a feature. With `V` in every fold, main gives -0.0061209 at both codings. The head gives -0.0061209 and
**-0.0070779**, converged. So the change makes a fit worse that main gets right. The warning of that fit says that the fold's own report is left out, and that the
estimate "does not use the coefficients of a single fold". It does not say that the estimate moved. Over 20 fits per case the median move is 5e-3 and the largest
0.11 standard errors with a missing feature, and 0.085 without one.

This is beyond the line of [plan.md](plan.md), section 2a, question 4: an estimate that changes with the coding by more than solver tolerance returns the row to refusing.
With the patch the largest move is 6e-12 standard errors, so the line is met again and the decision to report the fit stands.

## How close real data come to these inputs

Not close. The whole sample passes the same Gram rule before any learner, so a fold is hit only when it is far worse conditioned than the sample. The review's data
make one fold's spread 1e5 to 1e9 times smaller than the others'. Designs drawn at random, 300 and 2,000 rows, five folds:

| modifier | smallest eigenvalue of the unit-diagonal Gram matrix, whole sample (line 1e-10) | samples refused | samples with a fold over the line of finding 2 | of finding 1 |
| --- | ---: | ---: | ---: | ---: |
| age and age squared | 8e-4 | 0 | 0 of 800 | 0 of 800 |
| calendar year, 2015 to 2024 | 5e-7 | 0 | 0 of 800 | 0 of 800 |
| year and its square, 1960 to 2024 | 4e-10 | 0 | 0 of 800 | 0 of 800 |
| year and its square, 2015 to 2024 | 2e-13 | all | - | - |
| seconds since 1970, over one week | 3e-9 | 0 | 0 of 800 | 0 of 800 |
| seconds since 1970, over one day | 5e-11 | all | - | - |
| dates written YYYYMMDD, one year | 7e-11 | all | - | - |

All 15 laws, among them heavy-tailed ones, give 0 ([part2_near.py](evidence-review/part2_near.py)). Sparse modifiers do make dependent folds (21% to 46% of the folds at 300 rows), but exactly
dependent ones, which the head solves rightly: of about 60,000 folds, none was near-dependent ([part2_near_rare.py](evidence-review/part2_near_rare.py)). A cohort whose folds are
whole clusters with very different spreads could come closer; that was not tried.

So neither is a wrong result that a user would meet, and neither is rated a blocker. Both are majors, because the number can be wrong in silence, the docs promise the opposite, and finding 2
moves a fit that main solves.

## The fix

The author's patch solves a dependent fold in the whitened basis of X351 (`Whitening`, singular values of the weighted design at 1e-10), for the default Newton and the linear solve, and projects
the log ratio in such a basis. It removes `_SINGULAR_RCOND` and `independent_columns`, so one rule with one line replaces three. It is smaller than the code it replaces (40 lines added, 86 removed) and is the
fix the review asks for. No other patch was built here.

- **It closes both.** Every probe above agrees at both codings: at most 1e-8 standard errors at spread 1e-9 and 6e-12 for the log ratio.
- **Nothing else moves.** 110 fits whose folds all hold the feature (arm means, both contrast scales, `msm=` with two links; 11 settings with weights, clusters, repeats, one-step,
  pooled, bootstrap and the declared rules; two codings) have the same bytes on main, the head and the patch. 8 of them are refusals of `target_weights=True`, the same on all three. With an ordinary missing feature
  the slopes agree to all 12 printed decimals ([part2_bits.py](evidence-review/part2_bits.py)).
- **Tests.** The 211 tests of `test_projection_fold_rank.py` and `test_projection_basis.py` pass with it.
- **The author's open point is rounding.** At spread 1e-9 the shifted linear fit reads `converged=False` with a relative score of 1.3e-8 against its line of 1e-8, and the slope differs by 1.4e-8. The number `1 + 1e-9 z` keeps
  only about seven digits of `z`. Fitting those rounded values without the shift moves the slope by 3e-11, so the rest comes from the raw columns the score is summed in, not from the direction. A flag
  that errs on this side is acceptable ([part2_rounded.py](evidence-review/part2_rounded.py)).

Still missing from the patch: tests that fail without it. They need finding 1 at spread 1e-9 for the logistic and 1e-6 for the linear solve, and finding 2 at 1e-5 with **and without** a missing feature, each
compared across the shift. The paragraph of `msm-projections.md` on "columns that span the others" must follow the new code.

## 3. One weight of 1e-20

Confirmed, and older. The shift moves the logistic treatment coefficient from 1.689 to 1.874 at the head and to 1.472 on main, without a warning on either. At a weight of 1e-16 the two versions are equally wrong, and
from 1e-10 on they agree to five decimals ([part2_tiny.py](evidence-review/part2_tiny.py)). The patch does not change it. `point-treatment-tmle.md` already lists a direction that rests on one row of tiny weight
as a limit. What is wrong is the PR text, "Fits whose folds all identify the projection do not change": add "and its update". No code is needed.

## 4. Changes that no test catches

Repeated at `1c529006`, with the 96 tests of the file:

| change | tests that fail | now |
| --- | ---: | --- |
| no flag in the ordinary logistic solve | 4 | caught |
| no flag under a declared rule | 0 | has no effect since X351 (next section) |
| another cut, 1e-14 or 1e-10 | 0 | the cut goes with the patch |
| flag not reset when folds are stitched | 0 | no effect found: 55 fits have the same bytes, and the stitched submodel is only scored |
| both `cv_evaluation=True` exceptions out | 0 | **matters**: a bootstrap interval of the ATE goes from 1.513 to 1.904 to 1.519 to 1.908 |

The code of the last line is right and only the test is missing. [part2-cv-test.patch](evidence-review/part2-cv-test.patch) adds one that passes at the head and fails with the change.

## 5. The warning about scales

Confirmed at a multiplier of 5,000 and of 1e-5. "The scales of [...] are too far apart in validation fold 0, so the projection has no unique solution" is not true; the solution is unique and its computation is unreliable in those
units. Main raises there. Give that reason its own ending, such as "so its coefficients cannot be computed reliably in these units".

## The merge itself

One line, in `_solve_fluctuation_ruled`: `singular=submodel.singular and basis is None`. **It is right.** The whitened columns are independent, so the plain step is the one to take. The flag is set only for a projection,
whose submodel always has a free basis, and `DRTMLE`, which turns that off, refuses fold targeting. So the expression was false in every solve of 16 fits under the two declared rules, whose slopes agree to 12 decimals at
four codings ([part2_merge_line.py](evidence-review/part2_merge_line.py)). The other conflict, two fields of `Submodel`, keeps both. The patch removes the line.

**6.** The merge left one sentence of the row's docs false: `msm-projections.md`, "One-step and bounded steps read the units of the modifier, with or without such a fold". X351 ended that, and `point-treatment-tmle.md` says so. Delete it.

## Recommendation

Push the author's patch with the tests named above, the test of finding 4, the warning of finding 5 and the three corrections of text (findings 3 and 6, and the log-ratio paragraph). Eric's decision to report the fit and leave out the fold's
values is untouched.

**A repeat is due**, of that commit only. [early-challenge.md](../../guide/early-challenge.md) asks for one when a fix changes an estimate, and this one does. It has no exception for a patch taken unchanged from a check, and here the row's author wrote
the fix, so nobody outside the row has read the final commit or its tests. The repeat can be short: compare the commit with `part2-whitened-fold.patch`, read what differs, and take each new test's fix out once. The hold stays until then.
