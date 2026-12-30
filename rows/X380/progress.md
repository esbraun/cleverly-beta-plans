# X380 progress

## Current state

- State: [plan rev 2](plan.md) awaits independent challenge. No library changes, open PRs or running jobs.
- [Severity](rank.md) stays S2. The [first](confirmation.md) and [second](confirmation-2.md) rules failed. Do not build either.
- The [third rule](confirmation-3.md) passed [all eight designs](results-3.md). The test is closed. All three sets of draws are used.
- [Feasibility and limitations](feasibility.md) include a counterexample to exact unbiasedness and the numerical limit on recoding.
- [Study dispositions](studies.md) include the S-l3 cost and the discrepancy in X54's configuration counts.
- Next step: independent challenge of the plan before library code. No review has run on this revision.

## Log

One dated entry per step, newest last.

- 2026-12-29: row opened.
- 2026-12-30: claimed; the five draws reproduced; two causes found, of which the scope names one.
- 2026-12-30: plan rev 1 drafted, with a symmetric root and a cap of 5, chosen on six designs.
- 2026-12-30: its test on six fresh designs failed clauses 1 and 2. The rule is not to be built.
- 2026-12-30: the coordinator, not Eric, chose to plan a second rule. Its test was declared and pushed before its draws (`38c2d798`).
- 2026-12-30: the second rule failed clauses 1, 2 and 3. The row stops with it and waits for a fresh planner.
- 2026-12-30: scope corrected with the size on main and the reason why the severity stays S2.

- 2026-12-30 07:12 UTC: reproduced 33547 at `3447345d`. [Severity check](rank.md) before choosing a rule, six designs of 2,000. S2 stands.
- 2026-12-30 07:45:38.764 UTC: [Third rule frozen](confirmation-3.md), SHA-256 `35FAE7368512B245E6C98604FB45118896591D5ABBB172D68EFAB73B17F4C159`. No fresh draw yet. Wait at least three minutes.

- 2026-12-30 07:48:45 UTC: started `probes/confirm3.py` lanes 0, 1, 2, each sequential. The 187-second wait preceded the first launch. Resume the same lanes at the same base and signature. The saved prefixes are `probes/test3-N.npz` for zero-based design N. Only `confirm3.py read` scores the complete set.

- 2026-12-30 10:28 UTC: [one read](results-3.md) after all three lanes exited 0. All four limits pass on every design, 32,000 draws, 7.324 CPU-hours. No restart, redraw or replacement. The [declaration](confirmation-3.md) is unchanged.

- 2026-12-30 10:48 UTC: [study counts and timings](studies.md). Two full property tables scanned. Both few-cluster summaries counted and samples refitted. Only the pending S-l3 verdict needs a rerun.
- 2026-12-30 10:55 UTC: [rev 2](plan.md) ready for independent challenge. The frozen file and three probe hashes still match. The eight compressed local checkpoints are ignored by git. [Results](results-3.md) are the single reading. No library changes. The form check found zero errors and five unrelated missing archive commits.
