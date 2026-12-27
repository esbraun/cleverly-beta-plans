# X341 progress

## Current state

- State: implemented. The [implementation review](implementation-review.md) is closed, and the findings of the [independent review](independent-review-check.md) are fixed. A repeat that reads only the isotonic fix is due.
- Branches: cleverly-tmle `claude/project-thread-97kvnt` at `c176e42c14bb`, with main at `45645f68` merged in.
- Open PRs: cleverly-tmle 1332, held until the repeat is closed.
- Running jobs: none.
- Open decisions: none.
- Next step: the repeat review of the isotonic fix, then merge when CI is green, then close the row.

## Differences from the plan

X328 merged after `d17551ff`, the commit that the plan cites (cleverly-tmle PR 1326, row file `archive/closed/2026-12-25-X328.md`), so the line numbers of the plan have moved.

- **The uncounted models are recorded when the fit runs**, in `TMLEConfig.uncounted_models` beside `fitted_columns`, and not read from the live learner. The result keeps the user's own learner, which can change later. A test changes it both ways.
- **A search** is in the set only when every setting that it tries stays without a count. One that can put a linear model in a tree's place has an infinite count, as X328 set it, so it is outside the rows as `uncounted`.
- **The in-sample width fault.** The plan expected an in-sample fit with the default library to name the width alone. Today it names no width: it is outside the row through the Donsker condition, and still is. The test holds the rule on a configuration with a width fault.
- The clause of `limits_descriptive_crowding` is also printed for covariates and columns past the caps of an `ovb_limit` row, as section 3 item 6 says. These fits printed the generic note before.
- 15 tutorials that print these limits were rerun. No stored output changed.
- Bounds, standard errors, limits, robustness values and tilted intervals of 11 fits are equal bit for bit before and after.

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
- 2026-12-25: implemented with tests, docs and the committed probe summary. Every test of the plan has its mutation control. Both reviews asked for.
- 2026-12-27: implementation review closed: no blocker, 2 majors in the docs, all fixed.
- 2026-12-27: independent review checked: 0 blockers, 2 majors, fixed at `c176e42c14bb`.
