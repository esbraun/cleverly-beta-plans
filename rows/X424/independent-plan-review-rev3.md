# X424: reading of plan rev 3

2027-01-01, plan at 403e0f50, library at `ab7b9df6`, cautions at X413's `d78172a3`.

**Verdict: clear, the plan and the study design. 0 blockers, 0 majors, 4 minors. B2 is closed.** Codex's rule is the one I tested in [targeted.py](independent-plan-review/targeted.py), and its replay gives the same counts on my 500 draws of `extrap` with 5 folds: 298 on main, 420 under rev 2, 481 under rev 3.

My clearance of rev 2 failed because I had only tried fits where targeting moves nothing. So this time I looked where the plan does not.

**Ordinary fits** ([ordinary.py](independent-plan-review/ordinary.py)). Three continuous covariates, outcomes missing at random, correct models. Width of the PAF interval against main:

| law | fit | fits | widened | 95% quantile | main covers | rev 3 covers |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2,000 people, 2% events, good overlap | in sample | 80 | 11% | 1.04 | 78 | 78 |
| same | 5 folds | 60 | 8% | 1.01 | 59 | 59 |
| 500, 10%, good | in sample | 80 | 1% | 1.00 | 78 | 78 |
| 2,000, 5%, poor | in sample | 80 | 0% | 1.00 | 79 | 79 |
| 1,000, 10%, poor | in sample | 80 | 0% | 1.00 | 77 | 77 |
| same | 5 folds | 60 | 0% | 1.00 | 58 | 58 |
| 500, 5%, poor | in sample | 80 | 0% | 1.00 | 80 | 80 |
| same | 5 folds | 60 | 0% | 1.00 | 60 | 60 |

The median ratio is 1.000 everywhere, because main already pays the slope. `ref_p2` with 5 folds goes from 55 to 60 of 60.

**AdaptiveIPTW.** With an estimated treatment or missingness model it reports no interval, so the change reaches only known treatment probabilities with complete outcomes. There, with 0.3% untreated in one group ([known.py](independent-plan-review/known.py)), both forms cover 299 of 299 on main and under rev 3, and no interval moves. Holding the correction fixed is acceptable.

**Mixed responders under a wrong outcome model.** All nine such fits carry `poor_overlap`, the six misses included. X413's caution reaches them, though not through `few_events`. This stays a documented limit.

**Study design.** Clear. Truths, focal counts and the line of 3,724 are right. `fold5` and `initial` close the gap that hid B2. `few_slope` must miss the line: main covers .911 over the 3,400 fits that I have, so it passes its check with near certainty.

## Minors, for the build

1. Add one law with continuous covariates to the tests, and check there that the median width is main's.
2. Name the limit for groups without responders in the docs. Conditional coverage there was .92 with 5 folds and 39 of 46 with unequal weights. The move is a fixed bound, and squaring it into the variance leaves too little for the noise. X426's [review](../X426/independent-plan-review.md) tries a sum instead. Do not change X424 for it: coverage over all fits is above the line, and each of these fits carries a caution.
3. The docs sentence on mixed responders should name `poor_overlap`, since `few_events` need not fire.
4. In fits without a responder `few_events` fires and `poor_overlap` is silent (34 of 34 in the law `additive`). My reading, not tested: the addition raises the standard error and so switches that count off. Check at the join with X413 that `poor_overlap` uses the standard error before the addition.

The build comes back to me before the study starts.
