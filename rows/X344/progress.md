# X344 progress

## Current state

- State: the counts, the caps that need no study, the study module, its pilots and its declaration are built. All reviews are answered. The last fix is `repeat-fix.patch`, applied unchanged. The study starts when the hold is gone.
- Branches: `claude/project-thread-57b0wa` in cleverly-tmle, commit `009bf1f9`, merge base `6c3037ae`.
- Open PRs: none. The cleverly-tmle PR opens when the study is committed.
- Running jobs: none.
- Open decisions: none.
- Caps in the code now: panel 7^2/2,000 and dose 9^2/2,000 (final); the Cox tests hold the caps of their committed cells, 3^2/2,000, 7^2/4,000 and 7^2/8,000, until the study passes.
- Pilots (400 fits each) set the switches: NPH .8, NPHc 1.2, CW 1.3, CWc 1.5 (`tests/studies/calibration_columns_pilot.json`).
- Measured cost: about 45 core-hours, three cloud shards of 4 jobs.
- Next step: close the independent review, then start [study-brief.md](study-brief.md), then merge the three shards at the pinned commit. After the study: the final caps and sentences, plan test 8 and the rest of test 9, the registration, the pages of plan section 7, the PR.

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
- 2026-12-28: built steps 1 to 4 of plan section 8. Took in X341, which asks each bound for a column count of the models it squares: the dose row now asks it of its mechanism, and the calibration tests keep the plan's choice (the covariate caps answer for a tree).
- 2026-12-28: both reviews and the repeat closed at `fcc4c4cb`. Study brief written.
- 2026-12-28: independent review answered at `848d8ce6`; main taken in up to `6c3037ae`.
- 2026-12-28: applied `evidence-review/repeat-fix.patch` unchanged as `009bf1f9` (same patch-id) and pinned it in the study brief.
