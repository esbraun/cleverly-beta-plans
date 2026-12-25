# X340 Plan means and contrasts that miss under the 5% clipping line

Fix, S3. Opened on 2026-12-25 from the plan work of X338. Measured on cleverly-tmle `482e8188` (X319).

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

A working model's slope over the same covariate covers .834 at the first line and .844 at the second. X338 gives coefficients the plan means' rule, so they follow whatever this row decides.

## Severity: S3

The default bound hardly reaches it: .925 to .927, near the unclipped .930. A raised fixed bound carries the label `experimental`, whose text names the remainder. The miss is .90, not .80.

## Where to start

With correct cell means as the outcome model, a clipped row's true contribution to the variance is $\ell^2\sigma^2/g$ and the curve reports $\ell^2\sigma^2 g/g_b^2$. So the shortfall of the variance depends on $\ell^2(1/g - g/g_b^2)$ over the clipped rows, and not on their count. A share of that kind can be computed from the fit. It was not tried. It says nothing directly about a parametric outcome model, whose extrapolation error is another quantity.

## Not covered by another row

- X338 decides which rows a coefficient's share counts, not the 5% line.
- F33 holds an interval that stays valid when the bound binds.
- The registered study `cumulative-bound-rate` measured the line on its own laws, with a floor of .925.

## Acceptance criteria

- A rule, declared before its study, under which the intervals that a clipped fit shows cover at least .925 on laws with strong dependence on a covariate, and a clipped fit that covers keeps its interval.
- The same rule for means, contrasts and coefficients.
- Or a documented limit with these numbers, if no rule separates the two.
