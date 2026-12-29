# Full independent review of batch M

Reviewed on 2026-12-29: cleverly-tmle PR 1364 at `17c139ab`, against its starting commit `ecfaa552`. Fixes are in `37c31c09`, and `133ce74f` merges main. The first review's reports were opened only after the checks below, except the last fold check of finding 1.

**Verdict: ready to merge once CI is green.** No estimate, standard error, interval, label, warning or bootstrap draw changed in any fit compared.

| severity | count | missed by the first review |
| --- | ---: | ---: |
| blocker | 0 | 0 |
| major | 1, fixed | 1 |
| minor | 1, fixed | 1 |
| nit | 1, corrected in the PR text | 1 |

The limit was a blocker, or more than one missed major. One major was missed, so the limit is not reached.

## Findings

1. **Major, X375, fixed.** The check for a fold without weight read the whole sample only. With `strata=`, a point `TMLE` reports each stratum's average of its own fold means. A fold with weight overall and none in one stratum passed the preview, trained the learners and stopped with the old `ZeroDivisionError`, for a fitted policy and for a tuned cap. The check now reads each stratum. `test_weightless_fold_in_one_stratum` covers preview and fit, and a stratum without weight and one without rows. It fails without the new check. Stratified fits that main accepts are bit-identical. The longitudinal estimators have no baseline strata.
2. **Minor, X370, fixed.** No test failed when a later missing factor replaced the first reason. `test_the_first_missing_factor_gives_the_reason` now does.
3. **Nit, X375.** The PR said that the first refusal differs from main's only where main had called a user's function or a learner. In 10 of 1,440 declarations, each with two faults, main met a fixed shift at a categorical visit first, and the branch names the other fault. Both refusals are true. The PR text now says so.

## What was checked

- **No fit changes.** 23 fits at `ecfaa552` and `17c139ab`, and 24 at main `15be3f69` and the merged head `133ce74f`, three times on each tree: point, `LTMLE` and `SDR`, tuned caps on both targets, fitted and randomized policies, and full-refit bootstraps of working models and regimens, with one and two workers, with and without clusters. Estimates, standard errors, curves, draws, summaries and warnings are equal.
- **Refusals.** 1,440 declarations of `LTMLE` with one or two regimens. 1,342 give the same outcome as main. 88 differ after main had called a user's function (86) or a learner (2). The other 10 are finding 3. None that main accepts is refused, and none that main refuses is accepted.
- **Pinned lists.** The entries lost from `test_planned_fits_parity.py` are earned: the preview now runs those checks itself.
- **X371.** The marks of the fitted summary and of the interval read again agree for point, cross-fitted, stratified, working-model and survival fits, with restricted means and their differences, and with withheld estimates and estimates below the cluster floor. Point and working-model fits were also read after saving and loading. The limits of a restricted difference agree to 1e-14, because two sums order their terms differently. This is older than the batch.
- **X367.** The right side of the balance check equals a hand calculation exactly for a population cap with weights, a policy fitted by fold on `SDR`, and a mixed visit.
- **X370.** The running weight of the cumulative check equals the hand product of ratios for a randomized map. The reasons given at a mixed visit are true.
- **X358.** The allowance covers what the bootstrap keeps. At 48 rows and 1,500 draws the peak is 0.64 (point) and 0.60 (longitudinal) of the forecast. Splitting singleton clusters peaks at about twice what is kept, 27 MB at 100,000 rows, and ends before the refits start.
- **Planted faults.** 15, at least one of my own per row. The tests caught 14 at `17c139ab`, and the other is finding 2. A 16th removes the new stratum check, and is caught.
- **Declined finding 8.** Agreed. Only a user who puts another fit's recipe into a result by hand can reach it.
- **Left-out finding 9.** Agreed. `attach_bootstrap` in `survival/result.py` has one caller, `survival/engine.py:1448`, on a fresh fit.
- **Docs.** The changed pages are true and do not contradict X377 or X378. The refusal table and the policies page now name the strata condition.

## Seen, not part of this batch

With one covariate and a learner that does almost nothing, a point working-model fit without a bootstrap peaks above its forecast (94 MB against 43 MB at 100,000 rows). The same excess at 2,000 rows is on `ecfaa552`. I did not look for the cause, and the peak includes memory that the forecast may not claim to count.
