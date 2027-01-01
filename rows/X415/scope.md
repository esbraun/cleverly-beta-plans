# X415 scope: one battery of invariances for every estimator

Opened on 2026-12-31 from an assessment of how the bugs of December were found. Eric adopted it the same day.

**Why.** Many confirmed defects are a broken invariance: the same data, written another way, gives another answer. Each was found alone, by a
reviewer who thought of that input, and got its own plan, repair and tests.

| the change that should change nothing | rows |
| --- | --- |
| units or coding of a covariate, basis or score | [X351](../../archive/closed/2026-12-28-X351.md), [X356](../../archive/closed/2026-12-31-X356.md), [X372](../../archive/closed/2027-01-01-X372.md), [X381](../../archive/closed/2026-12-31-X381.md), [X388](../../archive/closed/2026-12-31-X388.md) |
| the unit of time | [X404](../X404/scope.md) |
| rows of weight 0 | [X382](../../archive/closed/2026-12-31-X382.md) |
| the order of the rows | [X410](../X410/scope.md) |

**What exists** at cleverly-tmle `810f4aeb`. `tests/unit/test_invariants.py` checks two exact invariants (swapped arms, an outcome that does not
depend on the arm) for the average-effect estimands of the point-treatment TMLE. Many more tests check one invariance of one feature, for example in
`test_weighted_estimand.py` and `test_projection_leverage.py`. No table was found that runs the same changes over every estimator. **The plan starts by confirming that**, with a list
of estimator by change that marks what is covered, by which test, and what is not. If most of it is covered, close the row with that list.

**What to build.** One parametrized module that fits each public estimator on a small seeded sample, then again after each change, and compares the estimate, standard error,
interval, status, label or caution, and warnings:

1. shift and rescale a covariate, a working-model term, the outcome and the time grid, each mapped back;
2. recode a binary or categorical variable;
3. shuffle the rows, and the clusters;
4. remove the rows of weight 0; multiply all weights by a constant;
5. rename the arms.

**Decide in the plan.** Which learners make a comparison fair: tree and penalized learners read units themselves, so use learners that do not, or fixed nuisances. How folds follow a
shuffle: assign them by subject. The tolerance: relative to the standard error, wide enough for rounding between library versions. Which combinations are refused, and stay a refusal on both sides.
Include designs where a rule is near its threshold, because X381, X388 and X410 fail only there and an ordinary sample passes.

**Acceptance.** Every public estimator is in the table or has a reason beside it. Undoing the repair of X382, X388 or X356 makes the battery fail, shown once by mutation. The module stays inside
`tests/ci-budget.json`. A defect that it finds gets its own row with its severity, and is marked in the table as a known failure that names the row.

**Not in scope:** a new study, or a repair of what the battery finds.
