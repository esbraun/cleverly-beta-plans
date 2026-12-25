# X341 progress

## Current state

- State: [plan.md](plan.md) rev 2 answers the [first plan review](plan-review.md) and waits for the repeat review. No code yet. The code is built on X328, which must merge first.
- Branches: none in cleverly-tmle.
- Open PRs: none.
- Running jobs: none that a decision waits for.
- Open decisions: none.
- Next step: the repeat plan review.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-25: the reported coverage is confirmed with 4,000 fits: .885 and .905 for the 95% ATC limits with boosting, against .95 with the true nuisance functions.
- 2026-12-25: X328 asked that this row own the learned-rule and tilt rows too, because its caps on columns let the same learners through. Adopted: one rule for every row with that cap.
- 2026-12-25: plan rev 1: narrow the label, no repair, no study.
- 2026-12-25: the plan review found 1 blocker (the learned-rule probe scored the wrong target), 5 majors and 4 minors. The probe was fixed and rerun, and two learner settings were added.
- 2026-12-25: plan rev 2: a row asks for a column count only for the model whose squared error its interval carries.
