# X187 part B: implementation review b1

Opus 5.6 medium, fresh context, 2026-12-23, on cleverly-tmle `fe5be4d4`. 0 blockers, 1 major, 4 minor, 4 nits.
All were fixed in the next commit.

| # | severity | finding | fix |
| --- | --- | --- | --- |
| 1 | major | The fold-evaluated report of a `targeting_scheme="fold"`, `cv_evaluation=False` fit read one equal mass per cluster. That fit admits unequal clusters, so its ATE SE fell by 3.3% | Each fold-evaluated estimate reads its own mass and stores its per-cluster terms (`fold_cluster_terms`). `fold_centring` and `FoldPartition.centring` are gone |
| 2 | minor | A fold-evaluated known-score ATT read the arm mass, not `w g0` | Same change |
| 3 | minor | `inference.md` said that `covariance()` returns the matrix before the leverage factor | Corrected, with the PR row |
| 4 | minor | The PR body described B1 as stratum only | Row corrected: marginal multi-arm ATTs move |
| 5 | minor | The scan test missed `centring=None`, `self.operator.variance`, and the fold path | Three forms added, and the invariants page states the scan's limits |
| 6 to 9 | nit | Two docs pages, release notes, and the size of single-fit moves | Pages edited, PR body says both |
