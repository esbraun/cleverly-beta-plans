# X419: withhold an ATT or ATC interval when no one can be in its group

Found by the second plan review of [X412](../../archive/closed/2027-01-01-X412.md), finding 2, and checked on 2026-12-31 at cleverly-tmle `83bee4ba`.

**What happens.** The effect among the treated (ATT) weights people by their fitted chance of treatment. When the treatment model gives everyone a chance of exactly 0, that weight is 0 in total. The fit still shows an interval. The same holds for the ATC with chances of 1. A majority-class learner does this on any data where one arm is the smaller one, and a tree or another classifier that returns 0 for everyone would too.

**How wrong.** 400 data sets of 500 rows, one confounder, a fifth of the people in the group of interest ([script](evidence/zero_weight.py), [output](evidence/zero_weight.txt)):

| estimate | outcome model | coverage, chances all 0 | coverage, logistic treatment model |
| --- | --- | ---: | ---: |
| ATT | right | 0.90 | 0.94 |
| ATT | wrong | 0.65 | 0.96 |
| ATC | right | 0.92 | 0.95 |
| ATC | wrong | 0.56 | 0.96 |

It is not silent: every one of these fits gave a `PositivityWarning` that 100% of the units lie outside the bounds. It needs an unusual learner. So the row is S3.

**To settle**

1. The simplest repair: withhold the interval when the fitted chances of the conditioning treatment add to 0, with that reason.
2. Whether the same check is needed inside a stratum, and in one split of a cross-fitted or repeated fit.
3. Whether a mean or an ATE with an arm whose fitted chance is 0 for everyone needs the same.
