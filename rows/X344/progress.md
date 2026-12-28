# X344 progress

## Current state

- State: everything is built, reviewed and documented. The study passed every gate, and the four Cox rows hold their new caps.
- Branches: `claude/project-thread-57b0wa` in cleverly-tmle, head `d6455d29`.
- Open PRs: cleverly-tmle 1357, label `full-ci`.
- Running jobs: the CI of 1357.
- Open decisions: none.
- Next step: merge 1357 as a merge commit when every job on its head is green, check main, then close the row and delete the three `claude/x344-s*-ckpt` branches.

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
- 2026-12-28: study done in three shards, about 46 core-hours, all at `009bf1f9`: 30 gated readings pass, no suspect, no width fault. All four Cox rows take the new caps.
- 2026-12-28: final caps, registration and pages reviewed twice (1 blocker, 4 majors, all in the text; caps confirmed), fixed. cleverly-tmle PR 1357 opened.
- 2026-12-28: CI found that the column count stopped every fit of a treatment vector with a dose. The count is now absent there, with a fit as its test. A dose test expected the older reason and names both now. PR 1357 merged as `b0174a1b`.
