# X378: two regimens can end with one label

Opened on 2026-12-29 from the [review of batch M](https://github.com/esbraun/cleverly-beta-plans/blob/f4bf3cd3/rows/X358/batch-m-review.md), finding 2, where it was shown on LTMLE and SDR at cleverly-tmle `eafb35a9`. The defect is older than that batch.

**What is wrong.** A policy that is fitted in each fold gets the suffix `", fold average"` on its label after the check that labels are unique. So `x` (fitted) and `x, fold average` (ordinary) pass that check and end with the same label. The dictionaries of the mechanisms, estimates and balance rows keep one of them. The result then shows one estimate where the user asked for two, without a warning, and which one depends on the order of the declaration.

**The work.** Check the final labels, suffix included, before any tuner or learner is fitted, in the preview and in the fit, and refuse a collision with the two declarations named. Look for the same pattern where the point estimators and the working models add a suffix. Test both orders of the declaration on LTMLE and SDR.
