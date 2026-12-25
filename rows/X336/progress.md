# X336 progress

## Current state

- State: plan rev 2 written after review 1 (2 blockers, 6 majors, all answered), in a repeat review. No library code.
- Branches: none in cleverly-tmle.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none. The plan's section 9 has three questions with their answers.
- Next step: close the review's findings in `plan.md`, then release the row for the implementation phase.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-25: both gaps reproduced on main, and two more found (the score's risk difference, and thin levels under replicate weights). A prototype outside the repository was piloted. Plan rev 1 written. Scripts and tables are in `probes/`.
- 2026-12-25: review 1 found that the correction counted the leverage twice inside strata. Rev 2 matches it to the design's variance form, and a new pilot supports it.
