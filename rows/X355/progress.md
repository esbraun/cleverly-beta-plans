# X355 progress

## Current state

- State: built and reviewed once; the fixes of the review are on the branch. Waiting for the independent review and for the replay of the registered studies.
- Branches: `claude/project-thread-wxqcm9` in cleverly-tmle.
- Open PRs: none yet.
- Running jobs: none outside the session. [studies/replay.py](studies/replay.py) runs in the session, study by study.
- Open decisions: none.
- Next step: finish the replay (plan section 5), write `studies.md`, close the independent review's findings, open the PR.

## What differs from the plan

- The rule runs once, on the finished estimates of a draw, and not inside `make_estimate`. The cluster count then sets the variance and the reference first, and a contrast still reads the status its levels had before the rule. That earlier status is stored as `design_status`.
- The gradient of a derived quantity comes from the slopes of its delta method. No second stack was needed.
- One reason text covers every estimator, IPW included.
- The roadmap item is F46.
- The share of units at risk stays unweighted, as the shipped one is. The observation weights enter through the effective sample size of the threshold only.
- An estimate with the new status reads `experimental` in the support table. It read `supported` on the settings of row `G62.three_node` until `_support.py` looked at the status.
- The test on a fitted policy (T6) waits for [X362](../X362/scope.md). Today every unit gets the policy of fold 1 there. If X362 merges first, this row adds the test.
- An estimate that the rule withholds keeps the record of its jackknife or replicate refits, so that contrasts and restricted means can be formed.

## Checks run

- The share against a second implementation, and against the move of a refit whose prediction is changed in the empty history, for each row of the plan's tilt table, both coefficient cases, bounds, trims, folds and the hazard paths.
- 63 mutations of the source, among them each one of the plan's section 4 that has a place in the code. All are caught. Five needed a new test first: the events of a second cause on the hazard paths, the level of a censored unit at a tilt, levels with opposite signs, the bounded end, and the bounded weight in a coefficient.

## Log

- 2026-12-28: code, tests, docs and the roadmap item built.
- 2026-12-28: [implementation review](implementation-review.md): 1 blocker, 5 majors, 5 minors, 2 nits. Every blocker and major is fixed with a test.
