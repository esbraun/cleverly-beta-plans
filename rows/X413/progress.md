# X413 progress

## Current state

- State: plan rev 2 written, waiting for the second round of its independent review.
- Branches: none in cleverly-tmle.
- Open PRs: none after the one that brings this plan.
- Running jobs: none.
- Open decisions: section 9 of the plan. Question 2, one more use of `experimental` (`tied_edge`), is taken for now and stays open to the owner.
- Next step: the second round, on the amendments only. If it leaves a blocker open, no third round: the simplest safe form of the part, or park it (guide/early-challenge.md).

## Log

One dated entry per step, newest last.

- 2026-12-31: row opened.
- 2026-12-31: a count for small groups derived and tested, one visit on 51 laws, several visits on 34, and on 7,761 committed cells. Two earlier forms for several visits failed on fresh laws and are recorded in section 2a.
- 2026-12-31: mapping checked against the code at `83bee4ba`. 13 reasons had no home and have one now.
- 2026-12-31: the interval change of X395 cannot travel with a row that must be bit-identical. The plan gives it its own row again.
- 2026-12-31: X395 opened again as its own row, S1. Two uses of the score assessment added to `experimental`, open to the owner until the merge.
- 2026-12-31: first round of the review checked. Nothing disputed. The count was rebuilt (`evidence/rev2/rule2.py`) and run on the library's own inputs: 56 laws of one visit, 42 of several, 12 clustered designs at 8 to 40 clusters. The lines of rev 1 held.
- 2026-12-31: `atoms` left `experimental`, because the review proved the tie rule there. `tied_edge` stays.
