# X337 progress

## Current state

- State: the code, its tests and the docs are written and pushed. The implementation review is running.
- Branches: cleverly-tmle `claude/project-thread-mf2t03` at `9d41f90b`, merge base with main `36006ebb`.
- Open PRs: none. Draft body: [pr-body.md](pr-body.md).
- Running jobs: none.
- Open decisions: plan section 9, each with a default.
- Next step: fix the review's findings, then hand the commit to the independent review. Support-row labels move last, after X330 is on main (`_support_rows.py` derivative rows, G27, G39 and their tests).

## Decisions made while building

- The root check tests the solved endpoint first, then 40 Newton steps from the start. It drops columns that are zero on every fitting row.
- Predictions after a step are not clipped to the 1e-12 guard. A C-TMLE floor is cached per set of rows.
- A discrete modifier is a design column with at most 20 distinct values.
- The fixed pair at .9995 stays under "auto" for the pooled fit before a node (the blip projection), whose outcomes are scaled moments, and for treatment mechanisms in the incremental mediation loop.
- Hazard groups are the followers of each regimen, weighted by policy probability, and on held designs each observed baseline level. A bounded node uses event means on the raw scale. The joint stack takes the widest of its two pairs.
- The likelihood check of the hazard walks also runs at an explicit number.
- Mediation: an explicit number skips the root check. The incremental loop checks once, after its last pass. Strata do not exist there.
- A constant arm cell explains a fit without a root per estimate. Otherwise every estimate of the solve takes `separated_score_plugin`. When one fold of a fold-specific fit has no root, the fit reports `converged=False` and a warning, and keeps its interval.
- The floor of a working model stacked over cells is the smallest over the cells, so it can differ from the per-regimen fits in the start clip.
- The four missing-outcome comparisons with R `tmle` pass .9995. The other comparisons with R `tmle` at its default stay on "auto" until the screen of plan 5.2 shows whether a draw clips. A leg that moves gets the number.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-25: triage, pilots and plan rev 1.
- 2026-12-25: plan review answered with pilots; plan rev 2.
- 2026-12-25: repeat review answered with pilots; plan rev 3.
- 2026-12-25: second repeat review answered; plan rev 4.
- 2026-12-25: third repeat answered; plan rev 5 sent for independent review.
- 2026-12-25: independent review answered with pilots; plan rev 6.
- 2026-12-25: review of rev 6 answered; plan rev 7.
- 2026-12-25: repeat review of rev 7 answered; plan rev 8.
- 2026-12-25: code, tests and docs pushed at `9d41f90b`; implementation review started.
