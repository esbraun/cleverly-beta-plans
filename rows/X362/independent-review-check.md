# X362: check of the independent review of the finished change

2026-12-28. The [review](independent-review.md) read cleverly-tmle `ab5b4c29`. This check was made by a session that wrote neither the change nor the review.

**Result: 0 blockers, 1 major, 1 minor, both confirmed. Take the review's patch unchanged. The fix changes a refusal, so a short repeat follows, on the fix only.**

| finding | review | check | why |
| --- | --- | --- | --- |
| The check for unseen levels reads every fold's policy | major | major, confirmed | `preflight_policy_support` and `_fit_node_regression` pass the stitched plan, so the levels of all folds are required in each fold's training rows. |
| The release note leaves out the `SDR` shape error with `ratio="density"` | minor | minor, confirmed on the review's evidence, not rerun | One sentence in [pr-body.md](pr-body.md), added here. |

## Is the patch right?

- **`LTMLE`** passes `carry_plan`, the fold's own plan, to each regression. The patch checks that plan, and it is the plan whose levels the fold's held-out rows read.
- **`SDR`** already evaluates each fold under its own plan (`sdr.py:527`), so only the first check, before any learner, refused its fits. The patch corrects that one too.
- **The follower masks stay right.** A fitted policy always resolves to a modified policy, and `Plan.support` keeps every present row at such a visit. The masks are therefore the same in every fold.
- **A plan with the population target loses no check.** There `carry_plan` can differ from the main plan only at a dose, where this check returns at once. A regimen that mixes a fitted policy with a population-target cap is refused (`_regimen_target`).

## Tests

On `ab5b4c29` with the new tests alone, 3 of the 4 cases of `test_categorical_fold_level_support` fail, as the review says. With the patch, all 80 tests of `test_fitted_policy.py` pass, and ruff and mypy are clean. A wider run of the longitudinal and policy tests hit my time limit without a verdict, so the wider evidence is the review's 784 tests and CI.

The two older defects in the review have their own rows, [X368](../X368/scope.md) and [X369](../X369/scope.md).
