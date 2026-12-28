# X355 progress

## Current state

- State: built, reviewed, checked, and the replay of the registered studies is done ([studies.md](studies.md)). Rev 10 stays ([check](independent-review-check.md)). One change after the check waits for a short independent repeat: the fold weights of a fitted policy with the fold-average target.
- Branches: `claude/project-thread-wxqcm9` in cleverly-tmle, head `f0a75a97`, merge base `a94a4998`.
- Open PRs: cleverly-tmle 1352. Its row-hold check stays red until the hold in [row.md](row.md) is cleared.
- Running jobs: none.
- Open decisions: none.
- Next step: close the findings of the repeat, then merge when CI is green.

## What differs from the plan

- The rule runs once, on the finished estimates of a draw, and not inside `make_estimate`. The cluster count then sets the variance and the reference first, and a contrast still reads the status its levels had before the rule. That earlier status is stored as `design_status`.
- The gradient of a derived quantity comes from the slopes of its delta method. No second stack was needed.
- One reason text covers every estimator, IPW included.
- The roadmap item is F46.
- The share of units at risk stays unweighted, as the shipped one is. The observation weights enter through the effective sample size of the threshold only.
- An estimate with the new status reads `experimental` in the support table. It read `supported` on the settings of row `G62.three_node` until `_support.py` looked at the status.
- The test on a fitted policy (T6) came after [X362](../X362/scope.md) merged. It showed that the share must weigh the folds equally, which the plan did not say.
- An estimate that the rule withholds keeps the record of its jackknife or replicate refits, so that contrasts and restricted means can be formed.

## Checks run

- The share against a second implementation, and against the move of a refit whose prediction is changed in the empty history, for each row of the plan's tilt table, both coefficient cases, bounds, trims, folds and the hazard paths.
- 63 mutations of the source, among them each one of the plan's section 4 that has a place in the code. All are caught. Five needed a new test first: the events of a second cause on the hazard paths, the level of a censored unit at a tilt, levels with opposite signs, the bounded end, and the bounded weight in a coefficient.

## Log

- 2026-12-28: code, tests, docs and the roadmap item built.
- 2026-12-28: [implementation review](implementation-review.md): 1 blocker, 5 majors, 5 minors, 2 nits. Every blocker and major is fixed with a test.
- 2026-12-28: plan rev 10 built (`452e02c1`) and reviewed, PR 1352 opened, the replay finished: one cell of `few_cluster_longitudinal_designs` turns, by 4 of 8,000 intervals.
- 2026-12-28: the independent reviews: 3 blockers, 3 majors and 3 minors as rated. Two blockers and the majors but one are fixed.
- 2026-12-28: docs passage, study drivers that record a withheld interval as a miss, T6 with the fold weights.
- 2026-12-28: the independent repeat is on branch `claude/x355-independent-repeat`, in two parts. Its test gap is closed in `f0a75a97` (tests only) and its text findings in plan sections 2.2 and 18. Open for the check: a fold whose weights are all zero stops with `ZeroDivisionError`, which is older than this change.
