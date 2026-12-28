# X355 progress

## Current state

- State: built, reviewed, and the replay of the registered studies is done ([studies.md](studies.md)). The two independent reviews are back: `independent-review.md` on branch `claude/x355-independent-review` (`cd2dfa0b`) and `independent-review-shared.md` on `claude/x355-independent-shared` (`9d252a0b`). Their findings are answered in `6ff98ba7`, except the blocker on the coverage of the differences that rev 10 newly shows, which waits for the check. Evidence for it is in studies.md, last section.
- Branches: `claude/project-thread-wxqcm9` in cleverly-tmle, merge base `59921343`.
- Open PRs: cleverly-tmle 1352. Its row-hold check stays red until the hold in [row.md](row.md) is cleared.
- Running jobs: none.
- Open decisions: whether rev 10 stays. If it is dropped, `long-horizon-sdr`, `sdr_policy_k5`, loses 30 of 1,200 intervals and its verdict turns.
- Next step: act on the check of the independent reviews, then merge.

## What differs from the plan

- The rule runs once, on the finished estimates of a draw, and not inside `make_estimate`. The cluster count then sets the variance and the reference first, and a contrast still reads the status its levels had before the rule. That earlier status is stored as `design_status`.
- The gradient of a derived quantity comes from the slopes of its delta method. No second stack was needed.
- One reason text covers every estimator, IPW included.
- The roadmap item is F46.
- The share of units at risk stays unweighted, as the shipped one is. The observation weights enter through the effective sample size of the threshold only.
- An estimate with the new status reads `experimental` in the support table. It read `supported` on the settings of row `G62.three_node` until `_support.py` looked at the status.
- The test on a fitted policy (T6) waited for X362, which merged on 2026-12-28 (cleverly-tmle PR 1354). Today every unit gets the policy of fold 1 there. If X362 merges first, this row adds the test.
- An estimate that the rule withholds keeps the record of its jackknife or replicate refits, so that contrasts and restricted means can be formed.

## Checks run

- The share against a second implementation, and against the move of a refit whose prediction is changed in the empty history, for each row of the plan's tilt table, both coefficient cases, bounds, trims, folds and the hazard paths.
- 63 mutations of the source, among them each one of the plan's section 4 that has a place in the code. All are caught. Five needed a new test first: the events of a second cause on the hazard paths, the level of a censored unit at a tilt, levels with opposite signs, the bounded end, and the bounded weight in a coefficient.

## Log

- 2026-12-28: code, tests, docs and the roadmap item built.
- 2026-12-28: [implementation review](implementation-review.md): 1 blocker, 5 majors, 5 minors, 2 nits. Every blocker and major is fixed with a test.
- 2026-12-28: plan rev 10 built (`452e02c1`) and reviewed, PR 1352 opened, the replay finished: one cell of `few_cluster_longitudinal_designs` turns, by 4 of 8,000 intervals.
- 2026-12-28: the independent reviews: 3 blockers, 3 majors and 3 minors as rated. Two blockers and the majors but one are fixed.
