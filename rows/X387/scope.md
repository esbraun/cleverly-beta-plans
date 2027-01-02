# X387: a wider interval in place of none for a yes/no outcome

Opened on 2026-12-30 from question 1 of the [X385 plan](https://github.com/esbraun/cleverly-beta-plans/blob/8b4b913bf86e798d9122b8eaa03c108be2819f0e/rows/X385/plan.md). The coordinator chose this order, the fix first and this row after it. It is not Eric's decision, and Eric can change it until the build of X385 merges.

**What is lost.** X385 withholds the interval of every mean that reads a treatment level with one outcome value. For a yes/no outcome most of those intervals cover. The interval that users see today, on draws with such a level ([results](https://github.com/esbraun/cleverly-beta-plans/blob/8b4b913bf86e798d9122b8eaa03c108be2819f0e/rows/X385/probes/rev2/results.md); corrected on 2026-12-30, the first figures used 1.96 standard errors):

| law | draws with such a level | mean covers | contrast covers |
| --- | --- | --- | --- |
| a tenth treated, risk .05 against .2, n = 400 | .45 | .966 | .961 |
| 2% treated, risk .1 against .2, n = 1,000 | .47 | .971 | .984 |
| 2% treated, risk .005 against .4, n = 1,000 | .96 | .947 | .962 |
| 5% treated, risk .05 against .3, n = 1,000 | .36 | .956 | .982 |
| half treated, risk .03 against .2, n = 400 | .08 | .934 | .925 |
| four treated followers of risk .5 among 2,400 | .13 | .619 | |

Today's interval cannot simply come back because of the last line.

**The nearest candidate.** Show today's interval when the level can hide at most a twentieth of the variance, with 1/4 as the largest variance of a row. The standard error is then at most 2.5% short. It withholds the last law and keeps 1,119 of 1,156 means in the third, which cover .948. It gives back no contrast in any law tried.

**The idea.** Add the largest variance that the level can hide. The risks that a level without an event leaves possible satisfy $\prod(1-p_i)\ge\alpha/2$. The largest $\sum c_i^2p_i(1-p_i)$ over them has a closed form for any risks and weights. With equal weights and six units or more it is the shipped $\hat h_U(1-\hat h_U)$.

**First numbers** for the wider interval, on saturated means only ([widen.py](https://github.com/esbraun/cleverly-beta-plans/blob/8b4b913bf86e798d9122b8eaa03c108be2819f0e/rows/X385/probes/rev1/widen.py)):

| law | today | with the bound | its standard error |
| --- | --- | --- | --- |
| a tenth treated | .948 | .973 | 1.11 times |
| half treated | .827 | .933 | 1.20 |
| one row of weight 40 and risk .5 among 400 | .000 | 1.000 | 11.44 |
| six rows with weight 30, risk .5 | .000 | .124 | 3.80 |

**To settle**

0. The shipped supplement for a whole node uses $\hat h_U(1-\hat h_U)$ also with fewer than six units, where $\hat h_U>.5$ and the largest variance is 1/4. With one unit it uses .024. Cap it, or withhold there. Found by the second challenge of X385.
1. The last law still fails. Such a level appears there in .016 of draws. Decide whether such levels stay withheld, and by what rule.
2. A contrast needs the bound at its own coefficients. Adding the bounds of its two means is not shown to be enough.
3. Clusters, and which fits: only those with one residual times one known coefficient at the visit.
4. A cost stays withheld. Its missed value has no known size.
5. It is a new interval, so it needs a registered study with its design review.
