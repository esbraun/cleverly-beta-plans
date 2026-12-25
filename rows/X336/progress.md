# X336 progress

## Current state

- State: the code, its tests and the documentation are done and pushed. The implementation review is running.
- Branches: `claude/project-thread-i9wihp` in cleverly-tmle at `ad5d5bb2`, base main `36006ebb`.
- Open PRs: none in cleverly-tmle. It opens when the study has passed. The body is in `pr-body.md`.
- Running jobs: none.
- Open decisions: none.
- Next step: write the study `replicate-thin-projections` (plan section 5) on the harness of `tests/studies/projection_thin_cells.py`; fix the implementation review; send the fixed commit to the independent review; then the sizing pilot of 20,000 fits a cell, and the declared run.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-25: both gaps reproduced on main, and two more found (the score's risk difference, and thin levels under replicate weights). A prototype outside the repository was piloted. Plan rev 1 written. Scripts and tables are in `probes/`.
- 2026-12-25: review 1 found that the correction counted the leverage twice inside strata. Rev 2 matches it to the design's variance form, and a new pilot supports it.
- 2026-12-25: reviews 2 and 3 confirmed the variance rule and corrected its edge cases and the rule for a score's risk rows. Plan rev 4 is final.
- 2026-12-25: the fourth check of the plan found 1 major and 4 minors. Rev 5 closes them.
- 2026-12-25: code, tests and documentation written. New standard errors, degrees of freedom and statuses equal the prototype's on 24 fits. Paired probes: the risk rows of `score_assessment`, `score_assessment_compositions` and `assess_score_2k` move their median standard error by at most 0.2 percent; 900 replayed rows of four studies without replicates are identical.
