# X341 progress

## Current state

- State: planned. [plan.md](plan.md) rev 3 answers the [first](plan-review.md) and the [repeat](plan-review-rev2.md) plan review. The [last review](plan-review-rev3.md) found no blocker or major. No code yet.
- Branches: none in cleverly-tmle.
- Open PRs: none.
- Running jobs: none that a decision waits for.
- Open decisions: none.
- Next step: the implementation, once X328 has merged. Start from plan section 3 and check the names against X328's final form.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-25: the reported coverage is confirmed with 4,000 fits: .885 and .905 for the 95% ATC limits with boosting, against .95 with the true nuisance functions.
- 2026-12-25: X328 asked that this row own the learned-rule and tilt rows too, because its caps on columns let the same learners through. Adopted: one rule for every row with that cap.
- 2026-12-25: plan rev 1: narrow the label, no repair, no study.
- 2026-12-25: the plan review found 1 blocker (the learned-rule probe scored the wrong target), 5 majors and 4 minors. The probe was fixed and rerun, and two learner settings were added.
- 2026-12-25: plan rev 2: a row asks for a column count only for the model whose squared error its interval carries.
- 2026-12-25: the repeat review found 1 major and 7 minors, all fixed in rev 3. The learned-rule probe was rerun with a corrected reference curve.
- 2026-12-25: the last plan review: 2 minors and 2 nits, fixed. Plan phase done.
