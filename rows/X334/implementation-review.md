# X334: independent review of the finished change

Read: cleverly-tmle PR 1361 at `b57e86a0e` against main `15be3f699`, [plan](plan.md) rev 14. The study's design has its own [review](design-review.md).

**Verdict: one repair run, then a short second look.** Code: 0 blockers, 1 major, 2 minors. Study: 3 blockers, 3 should-fix. The rule of plan rev 11 to 14 stands. No question on it is open.

## The repair list

Scripts are in [evidence-review/build](evidence-review/build).

### F1, major: the record of a categorical modified policy reads the treatment taken

- Where: `_point_records` in `estimators/tmle.py`, the branch `maps is not None`. For a level that the unit's own component does not assign, `q` keeps `outcome.observed`, the prediction at the treatment the unit took. `order` and `free` leave out the chance to be observed there.
- Why it is wrong: plan section 3, item 6. Each record holds its own prediction for every unit at each level that its policy can give, and the chance to be observed is the one at level a for every unit of the group. Now the order separates the followers of one level from the others by the treatment itself. A block without followers comes first and its whole mass counts.
- Effect: `f1_check.py` compares the record with a static fit of the same learners. Predictions are off by up to .47 and the order chance by up to 240%. The added variance is 43 to 339 times the curve's variance, on 4,000 rows with hundreds of events in every arm, so the interval is 7 to 18 times too long. It should be about 0. The contrasts read `experimental`, and coverage does not fall.
- Repair: predict the outcome at every level of the treatment in a binomial fit with discrete modified policies, and likewise the response chance and the density of an intermediate variable. Carry them beside the policy columns, not inside `outcome.arms`, because the readers of that mapping expect policy codes. Then the record reads level columns, which all components share. Cover folds, `outcome_by_arm`, each level of an intermediate, strata, `cv_evaluation`, retargeting, saved results, and the memory prediction. The outcome columns and every present number other than the added part stay bit-identical.
- Tests: the record's predictions and orders equal those of the static fit at every level with a positive chance, with 2 and 3 levels, with and without missing outcomes, in sample and cross-fitted. One contrast "up" against "stay" with hundreds of events adds 0 or nearly so. `f1_check.py` must exit 0.

### F2, minor: `PolicyRecord.shared` is slow and runs on every read

- On 100,000 rows and three policies, fit, summary and `to_frame()` take 3.4 s, of which 2.3 s is `np.intersect1d` under `_mover_arms` (`tm.py`).
- Repair: when both records hold the same `rows` array, combine the two boolean masks instead. The answer must not change. Test both paths against each other.

### F3, minor: a missing test for the longitudinal order

- In `_regimen_record`, replace the prediction by arm with `step.initial`, which reads the arm taken. All 115 tests of the row's four main files still pass (`mut.py 15`). The code itself is right: `lt.py` and `ident.py` confirm it.
- Repair: a test that fails under this mutation.

### The study module

B1, B2, B3, S1, S2 and S3 of the [design review](design-review.md), and its nits 3 to 5. I checked the evidence for each and take all of them. Laws, sizes, thresholds and truths stay as they are. Two points of the plan are made exact in rev 15: the length gates read the mean of the per-fit ratios, which is the statistic that the prediction of 1.42 came from, and a lost fit counts as a miss on each side and never as a miss of a control.

## What was checked and holds

- **The rule against a separate implementation** (`ref.py`): 80 of 80 completed point fits (`pt.py`), 152 of 160 longitudinal fits (`lt.py`), 272 of 272 separable contrasts (`sep.py`), and three dose contrasts (`dose.py`) agree. In the 8 others the library adds 0 where the reference adds something. The three opened are contrasts whose interval the library withholds, where nothing is meant to be added. The other five were not opened. 32 more point laws were refused by the library.
- **The signed residual parts sum to the curve** on end-of-study, survival, competing-risk, hazard, sequentially doubly robust, censored, weighted, cross-fitted and incremental fits (`ident.py`, `ip.py`), to 1e-10 or better.
- **Revs 11 to 14.** The chance to be observed at level a, the mean over splits, separable effects, fold weights, direct Riesz fits and the calibrated propensity follow the plan. The mutations below cover each of them except the mean over splits, which I read but did not mutate.
- **Mutations** (`mut.py`): 14 of 15 are caught: credit, order before the bound, the three cuts, sum over nodes, the limit of .3, shared rows, the label, the level prediction of a point fit, survival in the separable order, fold weights, the size of the representer, the calibrated mechanism, the omitted retention and the overlap with the boundary-node supplement. F3 is the fifteenth.
- **Bit identity** (`bit.py`, `cmp.py`): 120 estimates of 25 fits on main and on the change. Everything outside the changed contrasts is equal in every bit: means, ratios, continuous outcomes, clustered fits, static contrasts, `att`, repeated splits, bootstrap limits. The contrasts that moved are those with shared rows.
- **Second paths.** Saved and loaded results, `result.contrast()` on a loaded result, the bootstrap flag, bands, covariance and `interval_reference` with a leverage multiplier carry the added part.
- **Shared tests and docs.** Each edited expectation follows from the changed rule. No threshold, seed or gate moved.

## Rulings on the open points of the build

- **Memory prediction.** Most of the margin was there before. The ratio of prediction to peak goes from 2.00 to 2.26 on one node and from 1.78 to 2.15 on paths. The guard is a little more careful and stays an upper bound. Accepted.
- **Interval text `[.027,.077]`** in tables that mix references: accepted.
- **Bound ratio and reach** (X340), the critical value of a band and a studentized bootstrap read the curve's SE alone. The plan asks for that. Accepted.
- **Diagnostic flag of the bootstrap** for a contrast with an added part: right, a bootstrap cannot see that variance.

## Second look, at `e1b1e7ee` and the merge `d68f6ab2`

**Closed: F1, F2, F3, B1, B2, B3, S1, S2, S3 and the nits.** No new finding.

- F1: the nuisance fit predicts the outcome, the response and the intermediate at every treatment level beside the policy columns, and the record reads those. `f1_check.py` exits 0. All added variances there are 0, and the intervals are .023 to .035 long instead of .23 to .42.
- F2: the masks are combined when both records hold the same rows.
- F3: a new test fails under mutation 15.
- `bit.py`: all 120 entries equal those of `b57e86a0e` in every bit.
- Study module: read in full. The gates follow rev 15. The runner completes a smoke run. On 3,690 draws of the 12 cells with a control or a wide interval, with other seeds, every fit takes the new rule and none is withheld, so the stop for a control on another scale should not fire.
- The merge with main keeps the fields of both sides in `longitudinal/_memory_guard.py`.

