# X336 progress

## Current state

- State: plan final (rev 4) after three reviews. Every finding is answered. The last corrections were checked numerically and not reviewed again.
- Branches: none in cleverly-tmle.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Next step: implement from `plan.md` section 8 in a fresh session. `probes/prototype.patch` holds a working prototype of the variance and the degrees of freedom. After the code, one review by a fresh session and one independent review, both before the study starts.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-25: both gaps reproduced on main, and two more found (the score's risk difference, and thin levels under replicate weights). A prototype outside the repository was piloted. Plan rev 1 written. Scripts and tables are in `probes/`.
- 2026-12-25: review 1 found that the correction counted the leverage twice inside strata. Rev 2 matches it to the design's variance form, and a new pilot supports it.
- 2026-12-25: reviews 2 and 3 confirmed the variance rule and corrected its edge cases and the rule for a score's risk rows. Plan rev 4 is final.
