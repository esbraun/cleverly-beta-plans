# X387: a wider interval in place of none for a yes/no outcome

Opened on 2026-12-30 from question 1 of the [X385 plan](../X385/plan.md). The coordinator chose this order, the fix first and this row after it. It is not Eric's decision, and Eric can change it until the build of X385 merges.

**What is lost.** X385 withholds the interval of every mean that reads a treatment level with one outcome value. For a yes/no outcome many of those intervals cover. Today's interval, on draws with such a level ([price.py](../X385/probes/rev1/price.py)):

| law | mean covers | contrast covers |
| --- | --- | --- |
| a tenth treated, risk .05 against .2, n = 400 | .963 | .933 |
| 2% treated, risk .1 against .2, n = 1,000 | .963 | .950 |
| 2% treated, risk .1 against .4, n = 1,000 | .945 | .957 |
| 5% treated, risk .05 against .3, n = 1,000 | .952 | .970 |

Today's interval cannot simply come back: with half treated it covers .83 to .84, and .61 when events are rare.

**The idea.** Add the largest variance that the level can hide. The risks that a level without an event leaves possible satisfy $\prod(1-p_i)\ge\alpha/2$. The largest $\sum c_i^2p_i(1-p_i)$ over them has a closed form for any risks and weights. With equal weights and six units or more it is the shipped $\hat h_U(1-\hat h_U)$.

**First numbers**, on saturated means only ([widen.py](../X385/probes/rev1/widen.py)):

| law | today | with the bound | its standard error |
| --- | --- | --- | --- |
| a tenth treated | .948 | .973 | 1.11 times |
| half treated | .827 | .933 | 1.20 |
| one row of weight 40 and risk .5 among 400 | .000 | 1.000 | 11.44 |
| six rows with weight 30, risk .5 | .000 | .124 | 3.80 |

**To settle**

1. The last law still fails. Such a level appears there in .016 of draws. Decide whether such levels stay withheld, and by what rule.
2. A contrast needs the bound at its own coefficients. Adding the bounds of its two means is not shown to be enough.
3. Clusters, and which fits: only those with one residual times one known coefficient at the visit.
4. A cost stays withheld. Its missed value has no known size.
5. It is a new interval, so it needs a registered study with its design review.
