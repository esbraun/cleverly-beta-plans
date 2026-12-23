# X187 part B: implementation review b2

Opus 5.6 medium, fresh context, 2026-12-23, on cleverly-tmle `62deb1dc`. 0 blockers, 0 majors, 4 minor, 3 nits.

| # | severity | finding | outcome |
| --- | --- | --- | --- |
| 1 | minor | The omitted-variable limits of a fold-evaluated estimate without a learned rule read the pooled centred rule, not its fold-wise variance. This predates the row and also holds at equal clusters | Docstring and PR body say so. The fix is a follow-up |
| 2 | minor | `inference.md` credited the test module with a learned-rule check that it did not hold | Test added |
| 3 | minor | The docs left out the known-score ATT as a case of unequal masses in a fold | Added to both pages |
| 4 | minor | No test failed when a transform left the cluster terms unscaled | Test added |
| 5 to 7 | nit | Size of the fold-evaluated moves, `nan` when one cluster holds an arm, band terms unguarded | PR body, docs and an assertion |

Follow-ups, neither a regression: finding 1, and `fold_evaluated_cluster_refusal` reads the arm mass of a
known-score ATT rather than the declared propensity it averages.
