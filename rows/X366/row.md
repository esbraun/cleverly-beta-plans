---
priority: S2
title: [A validation fold of weight 0 breaks the fold report of an ordinary fit](scope.md)
status: done; cleverly-tmle PR 1370 merged as `2e70534f`
owner: the reviewing session, until the merge
next: none; X397 is the follow-up
---

## Log

- 2026-12-28: X366 opened, found by X333's implementation review.
- 2026-12-29: claimed in batch N.
- 2026-12-29: ranked S2 and taken out of batch N. With `cv_evaluation=True` the reported ATE, its standard error and its interval are NaN under the status `influence_curve`, and ATT and ATC stop with `ZeroDivisionError` in both modes ([the plan of batch N](https://github.com/esbraun/cleverly-beta-plans/blob/63bd14e092a4d46af44beb8e0366fd2ab3738ef6/rows/X363/batch-n-plan.md), [probe](probes/n366.py)).
- 2026-12-30: claimed for the plan phase.
- 2026-12-30: plan rev 1. A fit whose estimate is a fold average is refused before any learner when a fold has no weight; a fold report beside a pooled estimate is omitted with a warning. The probes found the same `nan` for the natural-course mean alone and in uncounted bootstrap replicates, and crashes in learned rules, ATT and C-TMLE selection; the plan covers them all. No study.
- 2026-12-30: [independent review](independent-plan-review.md) of rev 1: amend, 2 blockers, 5 majors, 3 minors. The [check](independent-plan-review-check.md) confirmed all of them. Hold set. Confirmed majors: C-TMLE checks a later repeat too late; `retarget` does not check the realized folds again; a finite ATT bootstrap interval moves; dropping the rows of weight 0 is not lossless; the advice can lead to an interval of width 0.
- 2026-12-30: plan rev 2 answers all findings. New: a bootstrap that loses every replicate this way keeps its fit, `retarget` checks the folds again, C-TMLE checks every repeat first, and a working model keeps its interval when a fold has no weight. The width-0 interval of singleton folds went to [X391](../X391/scope.md).
- 2026-12-30: [second review](independent-plan-review-repeat.md): both first blockers closed; 1 new blocker, 2 majors, 2 minors, all [confirmed](independent-plan-review-repeat-check.md). Confirmed majors: R6 refuses more finite `retarget` results than the plan said; a bootstrap that fails for mixed reasons names only one. Plan rev 3 removes the blocker's piece (the interval of a working model with a weightless fold stays withheld, now [X397](../X397/scope.md)) and corrects the rest.
- 2026-12-30: Hold cleared by a session that did not write the plan. The diff from rev 2 to rev 3 and the trial patch were read: R7 is gone from sections 1 to 9 and from the patch, which no longer touches the leverage correction, so such a working model stays without an interval, as on main. The two majors and two minors have their answers in the text and in T2 and T3.
- 2026-12-30: claimed for the build, on cleverly-tmle branch `codex/x366`. It starts when the reviews that wait have a place.
- 2026-12-30: built from plan rev 3 on `codex/x366` (`0a4e337e`), cleverly-tmle PR 1370. 33 tests, 24 mutations caught, no number moved outside the rule. On hold for the review.
- 2026-12-30: [independent review](independent-review.md) of the build at `0a4e337e`: 0 blockers, 0 majors, 3 minors, fixed in `cf5ca9e6`. Both open questions of the build are settled without a change of the code.
- 2026-12-30: [`cf5ca9e6` read independently](independent-review-fix.md): approved, 0 blockers, 0 majors, 1 minor. The removed branch can be reached only by setting `repeats` on a finished estimator past its constructor's check; the fit is refused either way, so nothing changes. Hold cleared.
- 2026-12-30: cleverly-tmle PR 1370 merged as `2e70534f` with every CI job green. No study was needed. Follow-ups: X391 and X397.
