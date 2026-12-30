# X380: the test of the second rule

Written and pushed on 2026-12-30 before any of these draws was made. The first rule failed its own test ([confirmation.md](confirmation.md)).

**The rule** ([proto2.py](probes/proto2.py)). The symmetric root of the first rule, with its factor held at 10 in place of 5. The share `s` of an estimate's
working variance that the cap takes out is put back: its standard error is divided by `sqrt(1 - s)`. The interval is withheld when `s` is over 10%, or, as on main, when over
1% lies in directions that one unit sets alone. Both constants were chosen on the draws of the first two sweeps, where this rule meets all four clauses: worst fall of coverage .0040, at most
.63% withheld, largest standard error 9.4 times the median in an identity design. So a pass there says nothing, and these margins are not wide.

**Designs** ([confirm2.sh](probes/confirm2.sh)), 4,000 draws each, draw numbers from 30,000. No sweep of this row has used any of the six longitudinal designs.

| fit | design | clusters |
| --- | --- | --- |
| cross-fitted, estimated, identity | `k2_l2_censored_survival`, unequal | 10 |
| the same | `k3_l2_censored_survival`, unequal | 12 |
| cross-fitted, known, identity | `k3_l3_none_survival`, equal | 18 |
| cross-fitted, estimated, identity | `k2_l3_none_competing`, unequal | 18 |
| cross-fitted, estimated, logit | `k3_l2_none_competing`, unequal | 18 |
| cross-fitted, estimated, log | `k3_l3_censored_end`, unequal | 10 |
| point fit, stacked folds, known, `msm_identity` | `unequal_share` | 8 |
| point fit, stacked folds, estimated, `msm_logit` | `unequal_arms` | 8 |

The counts are 18 where a trial of 12 draws (numbers from 90,000, only the number of fits read) refused most fits at 12 to 14. The two point designs were read before at 6 to 10 clusters, on 12 draws
each with other numbers.

**Clauses.** Limits 1, 2 and 4 are those of the first test. Each is read in every design against the fits of `main`, over the intervals that main shows:

1. The coverage of each coefficient falls by at most .005. With 4,000 draws the noise of such a difference is about .0015.
2. At most 1% of the intervals shown today are withheld.
3. In the identity-link designs no standard error passes 10 times its median. In the point design with the identity link, which the first test did not have, an error whose first-order value also passes
   10 times its own median does not count, since no correction makes it.
4. No more standard errors pass 30 times their median than on `main`.

A design needs 2,000 fits to be read. **If any clause fails in any design, this rule stops too**, and the row goes to a fresh planner. Nothing is redrawn, moved or left out after reading.

## Result

Not read yet.
