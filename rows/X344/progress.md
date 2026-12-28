# X344 progress

## Current state

- State: the plan is final, rev 5 ([plan.md](plan.md)). The plan review, the independent challenge and both repeats are closed. No library code exists.
- Branches: none.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Next step: a fresh implementation thread starts at plan section 8, step 1. The step-up pilots and the declaration come before the study `calibration-columns` (about 70 core-hours in the cloud, a run-only thread).

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-27: claimed for the plan phase.
- 2026-12-28: plan rev 1. The pilots found that the tests answer to the columns and not the covariates, that the panel test is far more sensitive, and that the dose bound loses coverage when only its outcome model is wide.
- 2026-12-28: plan review: 1 blocker, 3 majors, 5 minors, 1 nit, all adopted in rev 2. The blocker: the default library mostly fits the narrower model, so the size cells did not run the width they were cited for.
- 2026-12-28: repeat review of rev 2: implement, 5 minors, all adopted in rev 3. The plan waits for its independent challenge.
- 2026-12-28: independent challenge of rev 3, checked: 0 blockers, 1 major, 9 minors. The fix of the dose count was tried on ten fits (`evidence-review/`).
- 2026-12-28: plan rev 4 after the independent challenge.
- 2026-12-28: plan rev 5, final. The plan phase ends here.
