# X355: check of the independent repeat on the fold weights

This checks [the repeat](independent-review-repeat.md), by a session that wrote neither the plan, the change nor the repeat. Part 1 read cleverly-tmle `f8848395` against `acdc47f2`, and part 2 read plan rev 11 at `81103bc4`. The findings were reproduced at `f8848395`. The answers were read and run at `f0a75a97` (tests only) and in the plan text of plans PR 3087 (`98d73ed9`). Scripts are in [evidence-review/repeat/](evidence-review/repeat/).

**Result.** Every finding is factually right. No blocker and no major is open. The weights in the code and in the plan are the weights of the estimate. The hold is deleted.

| finding | their rating | verdict | severity here | new or older | must close before the merge |
| --- | --- | --- | --- | --- | --- |
| 1.1 the test passes when the masses sit on the wrong units | major | confirmed | minor: the code is right, and ordinary policies have tests for it | new | closed in `f0a75a97` |
| 1.2 a fold with units and no weight stops with `ZeroDivisionError` | minor | confirmed, and it reaches the point fit too | minor | older, the same on `a94a4998` | no, own row [X375](../X375/scope.md) |
| 2.1 section 18 lacks the inputs of its numbers | major | confirmed | minor: text only, and the numbers are right | new | closed in PR 3087 |
| 2.2 section 2.2 does not say that every fold needs a positive weight | minor | confirmed | minor | new | closed in PR 3087 |
| 2.3 "every sum below" includes working models | minor | confirmed | minor: the fit refuses that combination | new | closed in PR 3087 |
| C1 no test holds the ordinary weights for a cap tuned with the population target | not in the report | found here | minor: the code is right | new | no; a tested test is ready (section 3) |

## 1. The weights are right

- **Section 18's example** ([fold_numbers.py](evidence-review/repeat/fold_numbers.py)). 307, 150 and 143 units are untreated. The share is .14533. `SDR` moves by .14533 per unit of error and `LTMLE` by .13046. These are the numbers of the new text.
- **Other targets** ([population_target.py](evidence-review/repeat/population_target.py)). A cap tuned with `target="population"` also has a plan per fold, with folds of 600, 300 and 300. By hand the pooled share is .1665 and the equal average of the folds is .1513.

| target | share, both estimators | move, `LTMLE` | move, `SDR` |
| --- | --- | --- | --- |
| population | .1660 | .1668 | .1665 |
| fold average | .1522 | .1522 | .1513 |

- **Fits without a fold-average target do not change.** 57 estimates of nine kinds of fit ([bit.py](evidence-review/bit.py)) are bit-identical at `f0a75a97` with the rule's file as it is and as it was at `acdc47f2`: estimate, standard error, curve, interval, status, support and shift.

## 2. The test of `f0a75a97`

Ten errors were planted one at a time in the rule's file ([fold_mutants.py](evidence-review/repeat/fold_mutants.py)).

| planted error | test at `f8848395` | test at `f0a75a97` |
| --- | --- | --- |
| masses in reverse order (the report's case) | passes | fails |
| masses at the other level | passes | fails |
| pooled weights; no weight within a fold; fold size in place of its weight; another fold's weight | fails | fails |
| last visit with pooled weights, without weights, with the weights twice | fails | fails |
| fold weights wherever a plan has folds | passes | passes |

The masses are compared with numbers formed by hand from the frame, for a second policy of each target and on both estimators. The predictions in the expected contrast shift are read from the fit. That is no gap: predictions in reverse order fail two tests in `test_unseen_history_shared.py`.

## 3. C1, the last line of that table

With the condition `plan.fold_average` replaced by "the plan has folds", the 236 tests of the share, the shared visit, the status and fitted policies all pass, and the population target above reads .1521 for a true .1665. [test_population_target.py](evidence-review/repeat/test_population_target.py) closes it. It passes at `f0a75a97` and fails under this error and under pooled weights. It can go in with the next push that this row or X375 makes, and needs no push of its own.

## 4. The fold without weight: its own row

[zero_fold.py](evidence-review/repeat/zero_fold.py), 20 seeds of the shipped splitter, `LTMLE` and `SDR` alike, and the same on `a94a4998`:

| data | folds | fits that stop |
| --- | --- | --- |
| 1 of 10 clusters without weight | 10 | 20 of 20 |
| 1 of 10 | 5 | 0 of 20 |
| 3 of 10 | 10 | 20 of 20 |
| 3 of 10 | 5 | 5 of 20 |

So it needs whole clusters of weight zero and about as many folds as clusters. It gives no wrong number, because the estimate stops before the rule runs. The point fit of a fitted policy stops in the same way (`inference/influence.py:6329`, [zero_point.py](evidence-review/repeat/zero_point.py)), which the report did not see.

It gets [X375](../X375/scope.md) and not a commit in PR 1352, for three reasons. The fault is on main today, and PR 1352 neither causes nor widens it. The fix belongs to the fold-average target of three estimators and not to this rule. A new refusal in PR 1352 would make another repeat due, while the S1 fault stays on main. A longitudinal patch was tried and is kept there.

## 5. The corrected plan text

Sections 2.2 and 18 now state the right rule: equal weight per fold, a positive weight in every fold, the quantities that take the new weights, and working models left out. Section 18 gives the counts, the equal observation weights and which estimator moves by .145, and tells its example from the committed test. All of it agrees with the code and with section 1 above.

## Recommendation

Merge PR 1352 once CI is green. No repeat is due under [early-challenge.md](../../guide/early-challenge.md): since the version that was reviewed only tests and plan text changed, and no estimate, interval, label or refusal did.
