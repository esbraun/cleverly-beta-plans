# X436: independent review of plan rev 1

**Verdict: amend.** 0 blockers, 2 majors, 2 minors. Plan read at `c8759915`. Checks run on cleverly-tmle `c5e25d03` (PR 1413), which holds X421, X422, X423, X429 and X432.

The rule is right, and so are the repairs of the five points in the scope. Both decisions that were left open stand. The majors are about the size of the build, and about a fault the plan saw but ranked too low.

## Major 1. An arm that only rows of weight 0 hold gets a number and a supported interval

The plan's table says that an excluded arm "replaced ate with multi-arm keys". It does more. Three arms, 400 rows, every row of arm 2 with weight 0, five seeds ([script](independent-plan-review/arm_and_count.py)):

| | `ey[2]` | 95% interval | status | true value |
| --- | --- | --- | --- | --- |
| seed 0 | .493 | [.469, .517] | `influence_curve` | .95 |
| seed 1 | .415 | [.391, .440] | `influence_curve` | .95 |
| seeds 2 to 4 | .439 to .579 | as narrow | `influence_curve` | .95 |

The same happens with five folds. `CTMLE` gives the same number under a withheld status. No row with weight has the arm, so the number is the outcome model's guess. The ratio and the difference with arm 0 are shown too. `LTMLE` already refuses this case, with a clear message.

It is worse than S3 and must not wait for this row, so it is now [X437](../X437/scope.md). Take it out of this plan. Its repair is a refusal that names the arm. The plan's own repair (give the excluded rows the code of another arm and drop the arm) would change what the user asked for, and it stores codes that are not the data's.

## Major 2. The build is far larger than the fault

Points 1, 3, 4 and 5 need small local repairs. Around them the plan adds a mask on every estimate, splits drawn again, and new rules for families and level names, over 46,156 candidate lines. That risks more than it repairs. The plan's own witnesses need none of it. Cut it to this:

- **The SE needs one count, not a mask.** The stored curve is exactly 0 on a row of weight 0, on every fit I read. With $m$ rows of positive weight and $u_i = IC_i/N$, the variance after deletion is $\frac{m}{m-1}\left(\sum u_i^2 - (\sum u_i)^2/m\right)$. On 7 estimands this equals the fit on the kept rows to 1e-15, where today's SE is .04% too small. So store $m$ and use it for variance and covariance. No row mask, no matching of domains, no compacting.
- **Clusters need no change on the available routes.** `influence_variance` already leaves out a cluster with no centring mass and a zero curve, and the degrees of freedom follow. 40 clusters with 36, 20, 12 or 8 left give the SE, interval and status of the fit on the kept rows ([script](independent-plan-review/clusters.py)). Repair only the withheld longitudinal SE of the scope's second example, by passing it the centring mass the other routes pass.
- **Do not draw the splits again.** A split drawn over all rows is as valid as one drawn over the kept rows. The .0121 standard errors in the plan are what a new seed does. X421 and X423 compare with fixed folds for that reason. Keep the check that a fold has rows with weight.
- **Leave the outcome's family and the level names as they are.** An excluded outcome of 7 makes the family Gaussian, and the classifier is then refused with a clear message.
- **Leave the sites marked "unseen" alone.** Keep the audit as a list in the plan. A site joins the build only with a pair of fits that differ. The multiplier bands also stay: a zero curve adds nothing to them.

With that the five points fit in one build of ordinary size, and the plan's commits 1 and 2 shrink to one.

## Minor 1. The convention needs its source and its limit

I checked the survey literature. The plan's description of the other convention is right, and so is its choice here.

- West, Berglund and Heeringa (2008), [Stata Journal 8(4), 520-531](https://ageconsearch.umn.edu/record/122618/files/sjart_st0153.pdf): for a subgroup whose size is random, the variance keeps every sampled cluster, also one without a member of the subgroup (p. 523). The estimates are the same either way.
- The [Stata manual](https://www.stata.com/manuals/svysubpopulationestimation.pdf) uses the factor $n/(n-1)$ with all $n$ sampled and warns against analysing the restricted rows. For degrees of freedom it also offers, after Korn and Graubard (1999), the clusters that contain the subgroup less the strata.
- R's [survey package](https://stat.ethz.ch/CRAN/web/packages/survey/vignettes/domain.Rnw) implements a subgroup as weight 0 in the full design.

So a survey analyst who gives weight 0 to "not in the subgroup" expects the full design. For independent rows the two differ only by $\frac{m}{m-1}$ against $\frac{N}{N-1}$, and the plan's choice gives the larger SE. For unstratified clusters the library already counts the clusters with weight, which is again the larger factor and the smaller degrees of freedom. The choice is therefore safe. It would not be for a stratified design, where dropping a cluster changes the centre of its stratum; there the library uses replicate weights, which keep the full design. Say this in the docs, with these sources, in place of the plan's reason "does not declare a sampled cluster". I read these pages through a text extraction, so check the page number before you quote.

## Minor 2. The sampled refutation

Refuse only a lost combination that a policy needs: agreed. Keep the comparison to positive rows on both sides. One more test: a combination held only by rows of weight 0, which a policy needs, must fail in the fit and not first in the refutation.

## What holds

- **Ratios beside 1.** An identity must come from the declaration and never from values close to 1. The plan does that.
- **The refusal on declared chances.** Intersecting the followers with the rows of positive weight is the whole repair.
- **Studies.** No rerun. The five studies with zeros inside replicate refits read the estimate of a refit and not its SE. With the smaller build the two-phase studies do not move either.
