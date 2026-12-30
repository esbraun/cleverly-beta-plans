# X310: answers to the repeat independent review

[The report](independent-review-2.md) read `962e6322`: 1 blocker, 4 majors, 1 minor. Every finding was reproduced with [its script](evidence-review/repeat/) and is right. The repairs are commit `2787f4b8` of
cleverly-tmle, one commit after `962e6322`. The repeat of the review reads that commit only.

| finding | repair | test that fails without it |
| --- | --- | --- |
| **Blocker.** `TMLE.retarget` gives one draw of a repeated fit the label of the median | The body is now the private `_retarget_draw`, which the three sweeps inside the library call for every draw before they combine them. The public `retarget`, on a fit that combines several splits, refuses a draw of 2 to 4 folds and labels any other draw as a fit of one split. A fit of one split is unchanged | `test_few_folds.py::test_the_public_retarget_of_one_draw_meets_the_floor` (2, 3, 4 folds) and `..._reads_the_label_of_one_split` |
| The same, on `result.repeats[r].estimates` | **Not changed, please decide.** See below | none |
| **Major 1.** The overfit check of a refit on given splits compares the fit with itself, or fails | The in-sample copy drops the given splits and seeds | `test_few_folds.py::test_the_overfit_gap_of_a_refit_on_given_splits_is_the_gap_of_the_fit` |
| **Major 2.** Longitudinal replays pass the seeds and not the given splits | The result remembers that its fit ran on given splits (`_ran_given_folds`), and `given_splits` hands them to `simulated_confounding`, `random_common_cause`, its preview and the price of the drift check. Every other fit is replayed from its seeds as before, so its numbers do not move | `test_simulated_confounding_longitudinal.py::test_the_replays_of_a_longitudinal_fit_on_given_splits_keep_them` |
| **Major 3.** `check_model().ltmle` is a complete fit on one split of two folds | It is `None` where that split has 2 to 4 folds. The check's `nonparametric` holds the estimates over all splits. The curves stay inside the check | `test_few_folds.py::test_the_structural_model_check_runs_on_a_repeated_two_fold_fit` |
| **Major 4.** 24,500 refitted splits do not belong to 3,000 draws | The spike count was read when 3,500 draws were refitted, the rest on the first 3,000. Read again on the 3,000: **46 of 21,000** splits (51, 16 and 8 standard errors at 2, 5 and 10 folds), and the median ratios are 1.0389, 1.0317 and 1.0304, so the page's percentages stay. No stored fit had one | `test_two_fold_package.py::test_the_page_states_the_probe_of_the_blip_standard_error` ties the splits to the draws |
| **Minor.** T04 says that the label does not check the fold count | Clause deleted, and the evidence page now says that the label covers two folds only | none, text |

## Draw records of a repeated fit

`result.repeats[r].estimates` still holds each draw's estimate with its interval, and a label that is the combined fit's or worse. The repair is text: the docstrings of `RepeatFit` and `LongitudinalRepeat` and the
user guide now say that a draw is an input of the combination, that its interval reads one split, and that its label is the combined fit's.

- The records are what `covariance`, `contrast`, `ratio`, the bands and the truncation replays read, and main carries the report's label onto them on purpose (`carry_support`, `_following_report`). A public copy
  without inference needs a second, private record in `TMLE`, the longitudinal engines and saved results. That is a change to every repeated fit, at any fold count, and not to this refusal.
- For the four refused estimators a draw of 2 to 4 folds reads `experimental` whatever its engine.
- `BlipProjectionResult.node_fit(t)`, which the report does not name, is the same case: an `LTMLE` fit of one split that feeds the projection, kept with its interval at 2 to 4 folds.

If text is not enough, the proposal is a row of its own for records without inference, with X310 merged first.

## Beside the findings

The run of the affected tests found one module from main, `test_estimand_floors.py`, and two few-cluster studies that still fitted one split of 3 or 4 folds. The module fits five, and the studies take the
same exemption as the older ones (`tests/studies/fold_floor.py`). `test_blip_memory_guard.py` fits five folds.

## The reading of the repairs

[The report](independent-review-3.md) read `2787f4b8`: 1 blocker, 4 majors, 1 minor. Repairs in `563bd64b`, which the next reading covers alone.

| finding | answer | test that fails without it |
| --- | --- | --- |
| **Blocker.** `retarget` on one draw of a fit with a supplied split plan drops the plan and reads `supported` | Right, and new with the repair. The copy now holds the draw's own split as a supplied plan of one draw | `test_few_folds.py::test_the_public_retarget_of_one_supplied_split_stays_experimental`, against a fit on that one supplied split |
| **Major.** The in-sample copy of the overfit check keeps `split_plan` | Right. The copy drops it | `test_few_folds.py::test_the_overfit_gap_of_a_supplied_plan_runs` |
| **Major.** Results saved at `962e6322` on given splits replay from their seeds | Reproduced by the reviewer, and no defect: the library keeps no compatibility for saved results (`CLAUDE.md` there, "Compatibility"), and `load` warns on another version. Not repaired | none |
| **Major.** A longitudinal refit on a given in-sample split replays on drawn folds | Right. The replays now decide on the given splits before they look at the seeds, in the surface and in the drift price | `test_simulated_confounding_longitudinal.py::test_the_replays_of_a_given_in_sample_draw_keep_it` (one split, and one beside two of five folds) |
| **Major.** Draw records show the interval of one split | The reviewer decided that they need not hold X310. [X403](../X403/scope.md) takes them, with `node_fit(t)` and `RepeatFit.inference` | none |
| **Minor.** No page explains the refusal and the label of one draw | `cv-tmle.md` says both, and why a sweep still runs. Two pages no longer say that sweeps call the public method, and two say that a seed does not draw a given split | none, text |
| A test of `planned_refits` on given splits is missing | Added to both replay tests | the same tests |
| The 46 of 21,000 cannot be rebuilt from the repositories | Right. X380 (closed, cleverly-tmle #1371) changes these standard errors, so the 3,000 draws were refitted with it: no split of 21,000 is over ten medians, and the median ratios are 1.0390, 1.0317 and 1.0304. When X380 is on main, that refit goes into the library with its keyed rows, and a test reads the page's numbers from them | with that change |
