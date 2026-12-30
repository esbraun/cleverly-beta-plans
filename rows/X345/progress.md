# X345 progress

## Current state

- State: the [independent review](independent-review.md) is done; its 3 findings wait for one repair run.
- Branches: cleverly-tmle `codex/x345` at `9318aa3d`, on `3447345d`.
- Open PRs: the one of that branch, with full CI. It does not merge before the hold is cleared.
- Running jobs: none.
- Open decisions: none.
- Next step: the repair run with the findings and CI's failures, then the reviewer's check of it.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-25: the gap repeated on main, a prototype run on 17 point routes, and coverage 0 found on longitudinal, mediation, ATMLE and score-check fits. Plan rev 1.
- 2026-12-25: plan review 1: amend. 17 findings, all adopted in plan rev 2, two of them in part.
- 2026-12-25: plan review 2: 4 majors, all adopted in plan rev 3. The supplement per level covers with six units or more and fails below.
- 2026-12-25: plan review 3: 1 major, 6 minors, all adopted in plan rev 4.
- 2026-12-25: plan review 4: no blocker or major. Plan rev 5 is final.
- 2026-12-29: the count of studies stopped the build. No library code.
- 2026-12-29: plan rev 6: shares for a constant level of a yes/no outcome, `_separated` left alone, the count of studies finished with the probes in `probes/rev6/`.
- 2026-12-29: challenge of rev 6: 3 blockers, 9 majors, 3 minors, all confirmed. Plan rev 7. X385 and Fix-22 opened.
- 2026-12-29: second round on rev 7: 1 blocker, 3 majors, 5 minors, all confirmed. Plan rev 8, with the coverage of the returned intervals ([returned.py](probes/rev6/returned.py), [returned_refit.py](probes/rev6/returned_refit.py)).
- 2026-12-30: built. 57 mutations caught, 380 paired refits in 19 studies without a change.
- 2026-12-30: independent review: 0 blockers, 1 major, 2 minors.
