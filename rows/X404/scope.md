# X404: a restricted mean difference has another interval in another time unit

Found by the build of [X394](../X394/build-report.md) and confirmed in its [review](../X394/independent-review.md).
It is on main too, and X394 does not touch it.

**What happens.** With one grid time below the restriction time, the difference of two restricted means is the risk
difference times the spacing, with its sign changed. At spacing 1 the estimate keeps its two component means and gets
the combined arm intervals (correlated MOVER). At any other spacing it has no component pair and gets a Wald interval.
So the interval in days is not seven times the interval in weeks ([scale.py](scale.py), unclustered, two static plans):

| people, seed | 7 × interval in weeks | interval in days |
| --- | --- | --- |
| 140, 0 | [−0.5432, 1.5923] | [−0.6350, 1.4451] |
| 1000, 1 | [0.1855, 0.9142] | [0.1853, 0.9111] |
| 1000, 2 | [0.6688, 1.4741] | [0.6719, 1.4760] |

The points agree, and both intervals are labelled experimental here. The difference is large only in small samples.

**X334 does not remove it.** The two curves correlate at .005 to .029 here, and X334's plan keeps MOVER for static
arms up to .3.

**The work.** Give a component pair that shares one scale factor the scaled components, or use one method at every
spacing. Check the restricted mean to two or more grid times, which has no pair today. Start after X334 merges, because it changes the same code.
