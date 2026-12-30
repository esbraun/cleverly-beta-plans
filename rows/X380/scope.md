# X380: a leverage correction that inflates a working-model standard error

Opened on 2026-12-29 by X54's study S-l3 ([where](../X54/progress.md)). Checked on cleverly-tmle `15be3f69`.

**Corrected on 2026-12-30** from the two tests of X380 ([first](confirmation.md), [second](confirmation-2.md)), on cleverly-tmle `3447345d`. The defect is much more frequent
than this page first said, and it has two causes, of which the next paragraph names one ([plan, section 1](plan.md)).

**What is wrong.** X319 corrects each unit's score by `A_g = (V_g W_g^-1)^(1/2)`. `V_g` is the working
variance of the unit's score and `W_g` that of its fitted score. When one unit almost sets a direction
alone, `W_g` is almost 0 there and `A_g` is very large. A direction is dropped only below a share of 1e-10
(`ZERO_VARIANCE` in `inference/_projection_leverage.py`), so `A_g` can multiply a score by hundreds. The
fitted score is not almost 0 in the same direction, because the working variance is `p(1-p)` at a
prediction near 0 or 1 and the row can still have the event.

X337 made this worse. Its data-driven outcome limit lets a prediction go closer to 0 than .0005, so the
working variances get smaller. Estimates hardly move.

**How to see it.** [jumps.py](probes/jumps.py), cross-fitted `LTMLE(msm=)` on risks, identity link:

| design, clusters, draw | limit | standard error of the coefficient of `t` | median over draws | largest norm of `A_g` |
| --- | --- | --- | --- | --- |
| `k2_l2_none_survival`, 11, 5193 | auto | 1.97 | 0.030 | 274 |
| the same | .0005 | 0.036 | | 7 |
| `k2_l2_none_survival`, 11, 598 | auto | 1.93 | 0.030 | 472 |
| the same | .0005 | 0.048 | | 11 |
| `k2_l3_none_survival`, 20, 3532 | auto | 1.56 | 0.024 | 494 |
| the same | .0005 | 0.010 | | 19 |

`t` is a slope of a probability, so an error of 1.97 tells the user nothing. The interval is shown.

**How often, on main.** Six designs of 4,000 draws, not chosen for the defect. Counted over all coefficients that show an interval: standard errors over 5, 10 and 30 times their median.
The last column counts fits with at least one shown error over 10 times its median.

| design, clusters, cross-fitted fit | shown | over 5 / 10 / 30 | over 10 | fits hit |
| --- | --- | --- | --- | --- |
| `k3_l2_censored_survival`, 12, identity | 17,804 | 638 / 373 / 162 | 2.10% | 133 of 3,096 (4.3%) |
| `k3_l3_none_survival`, 18, known mechanism, identity | 12,897 | 592 / 335 / 139 | 2.60% | 128 of 2,349 (5.4%) |
| `k3_l3_censored_end`, 10, log | 13,400 | 524 / 252 / 103 | 1.88% | 139 of 3,587 (3.9%) |
| `k2_l3_none_competing`, 18, identity | 31,858 | 300 / 136 / 43 | .43% | 58 of 2,719 (2.1%) |
| `k3_l2_none_competing`, 18, logit | 26,714 | 207 / 111 / 27 | .42% | 45 of 2,292 (2.0%) |
| `k2_l2_censored_survival`, 10, identity | 23,081 | 88 / 39 / 11 | .17% | 16 of 3,878 (.4%) |

- Three periods are worst. In the first design the root mean square standard error is 16 to 274 times the standard deviation of the estimates.
- The 708 errors over 10 times the median in the first two designs were refitted: each comes with an interval. For a slope of a risk the median width is 7.8 and 7.0 ([shown.py](probes/shown.py)).
- Without the correction no error in the five identity-link designs of that test passes 10 times its median. In the log-link design 4 do.
- Point-treatment fits have the defect too, rarely: 2 of 14,952 shown errors over 10 times the median in a stacked `msm_identity` design at 8 clusters, the larger 39.5 times.

**The first count, in two milder designs.** In 8,000 draws, the standard error of `t` passes the multiple of its median in this many:

| design, clusters | over 5, auto / .0005 | over 10 | over 30 |
| --- | --- | --- | --- |
| `k2_l2_none_survival`, 11 | 21 / 12 | 10 / 2 | 2 / 0 |
| `k2_l3_none_survival`, 20 | 22 / 11 | 9 / 3 | 3 / 1 |

End-of-study designs have it too. In `k3_l2_censored_end` at 9 clusters (draw 0, log link) one error goes
from 0.27 to 4.19 while its estimate moves by 0.0007 standard errors. So a change of rounding size in a
prediction can create or remove a jump. In-sample fits look safe: three
cells refitted in full at the old limit have no error over 3.4 times the mean. The intervals are too wide,
not too narrow: over 8,000 draws the lower coverage bound of each coefficient moves by at most 0.002.

**Severity: stays S2.** By the [audit's scale](../../external-review/external-follow-up-audit.md) S1 needs a wrong or overconfident conclusion with no warning, such as an undercovering interval that reads `supported`.
Here the interval is too wide, coverage does not fall, and the fit checked reads `experimental` on every coefficient, under the status `few_cluster_estimand_plugin` ([label.py](probes/label.py)). That label warns of few
clusters. It does not say that the number is broken: one interval in that fit runs from -88 to 88 for a coefficient of -.04. "A wrong number that reads `experimental`" is S2.

- [Public-fit check](rank.md) at `3447345d`. At 30/40/40 clusters all 19 errors over ten medians read `experimental`. Three additional designs at 800 clusters had 0 in 17,889 `supported` intervals. S2 stands.
- It becomes S1 if an estimate with this defect reads `supported`. Floors registered by S-l3 of X54 before a fix could do that, so S-l3 waits.
- Only few-cluster designs were counted. Nobody has looked for the defect at cluster counts above the current floors, where the label can be `supported`. Finding it there would raise the row.

**What it blocks.** S-l3's pass rule gives each refused fit the largest standard error of the cell. On
`15be3f69` the cross-fitted `k2_l2_none_survival` at 11 unequal clusters fails that rule on all six
coefficients (upper bounds 1.30 to 1.81 against 1.20). It passed before X337 (at most 1.14). So the floors
of the survival and competing-risks designs cannot be registered on today's code. A rerun on it would
record this defect as a cluster count.

**The work.** This is a statistical row: a plan and its independent challenge come before any code.

- Choose what replaces the unlimited factor. Candidates: count a direction as set by one unit alone from a
  much larger share than 1e-10, so that the existing 1% rule withholds the estimate or the direction is
  dropped; or a cap on `A_g`; or a working variance with a floor. State what each does to coverage, because
  the correction exists to widen intervals that are too narrow.
- Check rows as well as clusters, and point-treatment projections, blips and `SDR(msm=)`.
- Show that the registered studies of the correction (`projection-thin-cells`, `replicate-thin-projections`)
  keep their verdicts, or name the ones to rerun.
- Then tell the X54 thread. S-l3 reruns the counts that the fix can move, and registers.
