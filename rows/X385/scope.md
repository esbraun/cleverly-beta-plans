# X385: one constant treatment level under a regimen that mixes levels

Split from [X345](https://github.com/esbraun/cleverly-beta-plans/blob/8fef39ef9ea0cf538f874fcb1f5d1d7edc37ac8a/rows/X345/plan.md) on 2026-12-29, after the [independent challenge](https://github.com/esbraun/cleverly-beta-plans/blob/8fef39ef9ea0cf538f874fcb1f5d1d7edc37ac8a/rows/X345/independent-plan-review.md) of its plan rev 6.

**What is wrong.** A dynamic, incremental, stochastic or shifted regimen reads several treatment levels at the last visit. When all rows of one level have the same outcome, their part of the variance is missing from the standard error, and the interval is shown. In simulations with such a level:

| outcome | today's interval covers | source |
| --- | --- | --- |
| a cost with a rare large value | 0 of 930, 0 of 1,023 and 0 of 4,022 draws | [levels_sim.py](probes/levels_sim.py), [rounded.py](https://github.com/esbraun/cleverly-beta-plans/blob/8fef39ef9ea0cf538f874fcb1f5d1d7edc37ac8a/rows/X345/evidence-review/rounded.py) |
| yes/no, a sparse high-risk group of four followers | .62 and .66 | [binary.py](https://github.com/esbraun/cleverly-beta-plans/blob/8fef39ef9ea0cf538f874fcb1f5d1d7edc37ac8a/rows/X345/evidence-review/binary.py) |
| yes/no, most other laws | .86 to 1.00, most of them above .93 | [price.py](probes/rev2/results.md) |

These laws were chosen to have such levels. They say nothing about how often a user meets one.

The last line was corrected on 2026-12-30. It first gave 1.96 standard errors in place of the interval shown.

**Also found by the plan** (2026-12-30): the hazard fit of `LTMLE` and a treatment rule at one visit in `TMLE` have the same gap, and the level can be one of an earlier visit. The plan covers all three.

**Severity.** S1: the cost case shows an interval that never covers.

**What is there to start from**

- [rev6-rule.md](rev6-rule.md): the rule that failed the challenge.
- [studies.md](studies.md) and [probes/results.md](probes/results.md): the count of studies under that rule. The counts of constant levels stand. The counts of withheld estimates must be made again.
- X345 ships the check of a whole node, for every outcome. This row extends its function.

**What the challenge settled.** Each point was run again and holds ([answers](https://github.com/esbraun/cleverly-beta-plans/blob/8fef39ef9ea0cf538f874fcb1f5d1d7edc37ac8a/rows/X345/independent-plan-review-check.md)).

1. The share takes the variance of a level from the other rows. Nothing says that the levels have like risks. With .25 in place of that borrowed variance for a level without a supplement, both failing yes/no laws are withheld.
2. No exception for a level of one or two units of a cost. Two equal rounded costs occur often, and their interval covers in none of 4,022 draws. Withholding every such level also hides intervals that cover: about .94 for a normal outcome with one row in the level. The plan must say so, or ask for a range that the user declares as true.
3. The facts about the level must travel to every later contrast, ratio, restricted mean and total, on its own gradient. `contrast()` of 100 times a difference covered in 0 of 1,285 draws.
4. The share of the levels without a supplement is taken against the variance before the supplement. After it, one level's supplement hides another level.
5. The supplement for one level is a bound for a risk up to $\hat h$, not for any risk, nor for unequal weights or cluster sizes. Two stress laws cover .12 and .49 with it.
6. The coefficient of a row must come from each curve's builder. Weight times clever covariate is wrong for the default IPW baseline, for stacked g-computation and for fold averages.
7. The label and its reason must survive the survey step and the replay at other bounds. Both erase them today.
8. The count of studies must include what a contrast inherits from its means: at least three contrasts in `longitudinal-repeated-sdr`, where rev 6 said none.
9. A few-cluster floor rises only at the study's own deciding look (3,000 draws or more), never from 100 or 1,000 draws.
10. A test for separation needs a fit that has separation. A bound that excludes the root is a different failure.

**A simple form to weigh first.** Any constant level withholds the interval, for every outcome, as rev 5 had it. It needs no share, supplement or borrowed variance, so points 1, 4 and 5 fall away. Its price is intervals that cover: with a tenth of the rows treated they cover .93 to .95 today. A more refined rule must show that it earns that price back without a failing law.
