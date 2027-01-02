# X413 progress

## Current state

- State: plan final, rev 3, text comparison done.
- Branches: none in cleverly-tmle.
- Open PRs: none after the one that brings this plan.
- Running jobs: none.
- Open decisions: none that blocks. Section 9 of the plan has two recommendations.
- Next step: the build, from a main that has X352, X385 and X392. It starts with the counts and their study.

## Log

One dated entry per step, newest last.

- 2026-12-31: row opened.
- 2026-12-31: a count for small groups derived and tested, one visit on 51 laws, several visits on 34, and on 7,761 committed cells. Two earlier forms for several visits failed on fresh laws and are recorded in section 2a.
- 2026-12-31: mapping checked against the code at `83bee4ba`. 13 reasons had no home and have one now.
- 2026-12-31: the interval change of X395 cannot travel with a row that must be bit-identical. The plan gives it its own row again.
- 2026-12-31: X395 opened again as its own row, S1. Two uses of the score assessment added to `experimental`, open to the owner until the merge.
- 2026-12-31: first round of the review checked. Nothing disputed. The count was rebuilt (`evidence/rev2/rule2.py`) and run on the library's own inputs: 56 laws of one visit, 42 of several, 12 clustered designs at 8 to 40 clusters. The lines of rev 1 held.
- 2026-12-31: `atoms` left `experimental`, because the review proved the tie rule there. `tied_edge` stays.
- 2026-12-31: second round checked. The finer count failed again, so it is dropped for the two plain counts of the rule, which hold on 63 laws of one visit and 43 of several, the reviewer's among them. X418 opened for the cluster floors.
- 2026-12-31: text comparison answered in `independent-plan-review-check.md`.

## Moved from the row's log

- 2026-12-31: text comparison done, its points corrected. The screens ran again with each count exactly as the plan defines it. No conclusion moved. `heavy_tail` names no check command, after X412's rev 2.
- 2026-12-31: X338 asked for two cautions on limits. A shown interval with a reach of 0.65 or more gets `limits_bind`, now said for longitudinal fits and coefficients. Few followers under a limit gets no caution of its own and is listed as a known limit.
- 2027-01-01: left by X396 and X384, now closed: their screen has 4,000 fits at four thin laws (i = 0 to 999) whose coverage without a caution was never read, because no frozen count existed. They cover .966 to .975 over all fits. The draws are in `git show 1f657493ecfa308da78c513fe89e5940a8a5b6b6:rows/X396/evidence/screen/draws.tar.gz`, and `tests/studies/policy_difference_interval.py` in cleverly-tmle fits them again. Declared gate: coverage of the silent fits at .90 or more, on at least 200 of them. Read it once the counts are final.
