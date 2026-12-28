# X340 Plan means and contrasts that miss under the 5% clipping line

Fix, S2. Opened on 2026-12-25 from the plan work of X338. Measured on cleverly-tmle `482e8188` (X319).

## Finding

`LTMLE` and `SDR` withhold a plan mean's interval when the cumulative bound clips more than 5% of a visit's scored rows (T1). The line counts rows. It does not read how far a clipped probability lies under the bound, or how far the outcome model has to extrapolate there. On a law where treatment depends strongly on one covariate, a clipped share of 2% already leaves a short interval, and more rows do not repair it.

Two visits, GLM learners, in sample, no working model, the contrast of `always` and `never` ([contrast.py](evidence/contrast.py), design `lin`; its `MEANS` line):

| bound | a0, slope | rows | draws | clipped | withheld | coverage | SE/SD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| .04 | .4, 1.0 | 4,000 | 500 | .02 | never | .896 | .85 |
| .04 | .4, 1.0 | 16,000 | 250 | .02 | never | .912 | .85 |
| 1e-6 | .4, 1.0 | 4,000 | 500 | 0 | never | .930 | .97 |
| .0095 (the default at 4,000) | -.5, 1.0 | 4,000 | 400 | .001 | never | .927 | .97 |
| .0095 | -1, .8 | 4,000 | 400 | .003 | never | .925 | .92 |

A second law, where half of a covariate's range has a rare plan ([contrast_soft.py](evidence/contrast_soft.py), slope 1.2, a0 1.0), misses by more:

| bound | rows | draws | withheld | coverage, SE/SD | coverage of the kept |
| --- | --- | --- | --- | --- | --- |
| .04 | 4,000 | 300 | .157 | .757, .63 | .759 |
| .04 | 16,000 | 100 | .010 | .750, .62 | .758 |
| 1e-6 | 4,000 | 150 | 0 | .880, .92 | .880 |
| 1e-6 | 16,000 | 100 | 0 | .910, .91 | .910 |

With correct cell means for every nuisance the contrast covers .905 at the bound .095 and .945 with no clipping (400 draws, [contrast_exact.py](evidence/contrast_exact.py)).

A working model's slope over the same covariate covers .834 at the first line of the first table and .844 at the second. X338 gives coefficients the plan means' rule, so they follow whatever this row decides.

## Severity: S2

A shown interval covers .76, more rows do not repair it, and under 5% the fit raises no `PositivityWarning`. It is not S1: the estimate is the documented one, and a raised fixed bound carries the label `experimental`, whose text names the remainder. The default bound hardly reaches it on the first law: .925 to .927, near the unclipped .930, which was measured at a0 = .4.

## Where to start

Take a history cell with probability $g$ under the plan, a correct cell mean as the outcome model, and outcome variance $\sigma^2$ in that cell. Averaged over all rows of the cell, its true contribution to the variance is $\ell^2\sigma^2/g$ and the curve reports $\ell^2\sigma^2 g/g_b^2$. A sum over the scored rows, which followed the plan and each stand for $1/g$ rows, needs $\ell^2\sigma^2(1/g^2 - 1/g_b^2)$. So the shortfall depends on how far $g$ lies under the bound, and not on the count of clipped rows. $\sigma^2$ varies by cell and must be estimated. A share of that kind can be computed from the fit. It was not tried. It says nothing directly about a parametric outcome model, whose extrapolation error is another quantity.

## Not covered by another row

- X338 decides which rows a coefficient's share counts, not the 5% line.
- F33 holds an interval that stays valid when the bound binds.
- The registered study `cumulative-bound-rate` measured the line on its own laws, with a floor of .925.

## Acceptance criteria

- A rule, declared before its study, under which the intervals that a clipped fit shows cover, on laws with strong dependence on a covariate, no less than the unclipped fit on the same draws by a declared margin, and at least .925 where the unclipped fit does, and a clipped fit that covers keeps its interval.
- The same rule for means, contrasts and coefficients.
- Or a documented limit with these numbers, if no rule separates the two.

**Amended with plan rev 14, 2026-12-28; it waits for the owner's agreement.** The first line becomes:

- Intervals with a ratio of at least .95 cover at least .925 where the unclipped fit does, and no less than it by the declared margin.
- An interval with a lower ratio is shown only when the clipped part of the population is small. It then covers about .90, and less where a dozen or fewer followers or clusters carry the clipped weight.
- A clipped fit that covers can lose its interval when its outcome model is parametric and right, or when the estimate is on the list of plan section 2a. The docs state this limit.

Coefficients take the ratio without the exemption until X338 derives one.
