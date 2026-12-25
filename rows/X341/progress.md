# X341 progress

## Current state

- State: [plan.md](plan.md) rev 1 is written and waits for its plan review. No code yet. The code is built on X328, which must merge first.
- Branches: none in cleverly-tmle.
- Open PRs: none.
- Running jobs: two probes in the planning session's container, the default library on cell C5 (100 fits) and forests on tilted intervals. They add lines to [summary.csv](evidence/summary.csv) and carry no decision.
- Open decisions: none.
- Next step: the plan review.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-25: the reported coverage is confirmed with 4,000 fits: .885 and .905 for the 95% ATC limits with boosting, against .95 with the true nuisance functions.
- 2026-12-25: X328 asked that this row own the learned-rule and tilt rows too, because its caps on columns let the same learners through. Adopted: one rule for every row with that cap.
- 2026-12-25: plan rev 1: narrow the label, no repair, no study.
