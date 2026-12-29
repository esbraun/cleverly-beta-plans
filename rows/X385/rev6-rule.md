# The rule that the challenge rejected

Copied from X345 plan rev 6, section 2.2a, so that the plan of X385 has the starting point in one place. **Do not build it.** [scope.md](scope.md) says what was wrong with it. "Line 12" and the like mean section 3 of that [plan](https://github.com/esbraun/cleverly-beta-plans/blob/5f530580/rows/X345/plan.md), whose section 5 holds the floor procedure and whose T14a to T14f hold the tests.

## The rule of X345 rev 6

This section reads every fit whose curve holds a residual term at the last node: the iterated-mean recursion and the estimators of lines 12 and 13. A hazard fit is unchanged: X347 and X343 own its cells and its coefficients.

Each reported horizon has a last node, whose target is an observed outcome: the end-of-study outcome, the repeated outcome of that time, or on a survival fit the event of the cause among the rows at risk. Take the rows of that node with a positive weight and a nonzero clever covariate, and split them by the treatment received there. A **constant level** holds one outcome value by the tolerance of 2.2.

**The whole node is constant** (one level or several, all with the same value). `constant_node_plugin`, for every outcome and any value. In reach of the boundary-node supplement (`_boundary_reach` returns `None`) a yes/no outcome keeps the shipped supplement of the pooled cell, down to one unit. `boundary-node-ltmle` measures that case.

**Some level varies, or two levels are constant at different values.** The estimate then reads a constant level for a part of its curve only. What that part hides depends on the outcome.

*A yes/no outcome or event.* The size of a missed value is known, so its variance has a bound, and the question is whether it matters. For a constant level $\ell$ with $m_\ell$ units let

$$ \sigma_\ell^2 = \min\{\hat\sigma^2,\ 3/m_\ell\}, \qquad \hat V^s = \frac1{n^2}\sum_u \Bigl(\sum_{i\in u}\sigma_{\ell(i)}\,|\eta_i|\Bigr)^2, \qquad s = \frac{\hat V^s}{\hat V^s+\hat V}. $$

$\eta_i$ is the coefficient of row $i$'s outcome residual in the curve of the estimate, over its constant levels; $u$ runs over the independent units; $\hat V$ is the reported variance; and $\hat\sigma^2$ is the mean squared outcome residual over the rows of the node outside the constant levels. A route that stores no targeted prediction (the baselines) uses the outcome less its mean over those rows. With no varying row $s=1$. This is the sizing that X343 ships for a silent set, with its two shares and with no netting, because one node is read.

An `LTMLE` in reach of the supplement adds it for each constant level of six units or more. It is the shipped one with the level as its cell: $s_m^2=\hat h(1-\hat h)$, $\hat h=1-(\alpha/2)^{1/m}$. That is the largest variance for a risk up to $\hat h$ only while $\hat h\le 1/2$, which at 95% means six units. So the condition in code is $\hat h\le 1/2$, not a count. Then two shares decide:

| share | over | decision |
| --- | --- | --- |
| $s_1$ | every constant level, with $\hat V$ before the supplement | above .01 the estimate reads `experimental` |
| $s_2$ | the constant levels without a supplement, with $\hat V$ after it | above .10 the estimate takes `constant_node_plugin` |

At $s_1\le .01$ the label does not change, and the small supplement stays.

*A cost.* The size of a missed value is free, so no share bounds what the level hides. Any constant level gives `constant_node_plugin`. One exception: a level of one or two units counts only when more than one unit, and at least 5% of the units of the node, hold its value (X343's `_COMMON_VALUE`). One row always has one value, and on a continuous outcome that says nothing.

**A contrast** has its own $\eta$, the difference of the two regimens' coefficients, and its own share. Two regimens that agree on the varying rows leave a contrast that reads little but the constant level: in one law the contrast covered .447 where the regimen's mean covered .933. It also takes a withheld status, or the label, from either mean, as contrasts do today. A row that both regimens read counts once, with the larger $\sigma_\ell$.

**A coefficient of `LTMLE(msm=)`.** When all followers of a regimen hold one value at a horizon, a coefficient whose projection row is nonzero there takes `constant_node_plugin`. The rule of X343 withholds 77 of 78 such coefficients in the probe of two and four regimens. The other one is shown and does not cover. A level of a regimen that mixes levels is left to X343.

**What the probes show** (one node, n = 400, a dynamic rule that treats a share of the rows; 1,500 draws a law, and only the draws with a constant level; `LTMLE` and `SDR` agree):

| outcome, treated share | draws | estimate | plug-in covers | rule | with the supplement |
| --- | --- | --- | --- | --- | --- |
| yes/no, .50, rare | 215 | mean | .605 | 215 over .10 | 1.000 |
| yes/no, .50 | 254 | mean | .843 | 254 over .10 | .965 |
| yes/no, .30 | 244 | mean | .869 | 244 over .10 | .963 |
| yes/no, .10 | 567 | mean | .947 | 119 over .10, 448 between | .963 |
| yes/no, .10, larger risk in the level | 438 | mean | .941 | 431 over .10, 7 between | .972 |
| yes/no, .10 | 567 | contrast | .935 | 567 over .10 | .986 |
| yes/no, .04, mostly under six units | 255 | mean | .933 | 13 over .10, 242 between (.94) | too few units in 243 |
| yes/no, .04, mostly under six units | 255 | contrast | .447 | 253 over .10 | too few units in 243 |
| cost, 1,000 with probability .005, .50 | 930 | mean | .000 | withheld | none |
| cost, 1,000 with probability .02, .10 | 1,023 | mean | .000 | withheld; by the share 762 would be shown | none |
| normal, .02, one row in the level | 297 | mean | .936 | not a constant level | none |

The two cost rows are why a cost takes no share. X343 sizes a cost by the other rows' values; that would show all 930 and all 1,023.

**The separation check stays apart.** `_separated` (`lest:7139`) skips the times that `constant_nodes` returns, because a node with one value over all its rows has no finite solution by construction. A node with one constant level and one varying level does have a solution, so its unsolved step must be reported. `constant_nodes` therefore keeps its meaning and its two other readers, and the new facts live in a function of their own (line 12). This answers the second question of the build.

