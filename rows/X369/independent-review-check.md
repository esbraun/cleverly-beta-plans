# X369: check of the independent review of the change

The [review](independent-review.md) read cleverly-tmle `9f9899c2`: 5 blockers, 1 major, 2 minors, and no wrong number in the cluster jackknife. All eight stand. They are repaired in cleverly-tmle `b620886c` (main `9a4ef451` merged in). The repairs alone are `git diff 75722fa0 b620886c`.

| # | finding | check | repair |
| --- | --- | --- | --- |
| B1 | one cross-fitting split given to `refit` passes `n_folds=1`, so replicate refits fit the policy again | `randomstep.py` now ends in the refusal before the step runs | `_refuse_refit_splits` in `estimator.py` reads the realized splits, before any policy is fitted. The point `TMLE` with `cross_fit=False` took the same split (tried), so it has the same refusal |
| B2 | the one-split control ran only under the lowered fold floor | read, true | the test uses 20 sampling units and five-fold splits, which no floor stops. Its positive control is `Folds.single(data.n)`. A five-fold split is refused with zero calls of the step |
| B3 | two comparisons pass when every refit failed | with the policies not held, both now fail | `complete()` in the test module requires no failure and finite values on both sides. The round-trip test uses it too |
| B4 | T1 takes its expected covariance from the library | with the library's covariance times 4, 14 tests now fail | the test writes the covariance out itself |
| B5 | two first-order claims are too strong | both counterexamples are right | `inference.md`: the variances "can differ", with the case where they agree. The folds' errors "can depend on each other" if the choice is linked to the errors, and an independent choice does not cause the loss. The bounded inverse derivatives and both remainder rates of the plan's 2.3 are stated |
| M1 | the sentence reaches risks before the fitted visit | `early.py` now gives `[0, 1, 0, 0]` for `LTMLE` and `SDR` | `policy_tie_labels` compares the first fitted visit with categories to the horizon of each fit behind an estimate. New test on both sides of that horizon: risk, difference, its stored copy, ratio, restricted mean |
| m1 | a truncation replay keeps the sentence of the fit's own interval | `replay.py` now gives the sentence exactly where the replay shows an interval | the replay runs `policy_tie_labels` too, which now also takes the sentence away. New test in both directions, and at the fitted bound |
| m2 | the guide leaves out where the jackknife is available | true | `longitudinal-plans.md` names clustered `LTMLE` fits with categorical treatments. `inference.md` says that mixed visits have the default variance only |

**Do the tests see the repairs?** Each was taken out of a copy, and the test module was run: policies not held, 22 failures; covariance times 4, 14; horizon not read, 2; replay without the step, 2; replicate refusal off, 1.

**Checks at `b620886c`.** Static tier 12,260 passed. mypy and ruff clean. Docs build with `-W` clean. 610 tests passed in the seven related modules. One line changed after that run (the new step works beneath the width record), and the modules it touches passed again.

**Asked of the short read.** Only the repairs: is each finding closed, and does any repair open something new? The hold stays until then. The session that built the change does not lift it.
