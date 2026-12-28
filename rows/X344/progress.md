# X344 progress

## Current state

- State: plan rev 3 is written ([plan.md](plan.md)), after the plan review of rev 1 ([plan-review.md](plan-review.md)), its measurements are in `evidence/`.
- Branches: none.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Next step: plan rev 4, by the [check](independent-plan-review-check.md) of the independent challenge, then a short repeat of the two changed parts.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-27: claimed for the plan phase.
- 2026-12-28: plan rev 1. The pilots found that the tests answer to the columns and not the covariates, that the panel test is far more sensitive, and that the dose bound loses coverage when only its outcome model is wide.
- 2026-12-28: plan review: 1 blocker, 3 majors, 5 minors, 1 nit, all adopted in rev 2. The blocker: the default library mostly fits the narrower model, so the size cells did not run the width they were cited for.
- 2026-12-28: repeat review of rev 2: implement, 5 minors, all adopted in rev 3. The plan waits for its independent challenge.
- 2026-12-28: independent challenge of rev 3, checked: 0 blockers, 1 major, 9 minors. The fix of the dose count was tried on ten fits (`evidence-review/`).
