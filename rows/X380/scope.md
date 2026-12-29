# X380: a leverage correction that inflates a working-model standard error

Opened on 2026-12-29 by X54's study S-l3 ([where](../X54/progress.md)). Checked on cleverly-tmle `15be3f69`.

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

**How often.** In 8,000 draws, the standard error of `t` passes the multiple of its median in this many:

| design, clusters | over 5, auto / .0005 | over 10 | over 30 |
| --- | --- | --- | --- |
| `k2_l2_none_survival`, 11 | 21 / 12 | 10 / 2 | 2 / 0 |
| `k2_l3_none_survival`, 20 | 22 / 11 | 9 / 3 | 3 / 1 |

End-of-study designs have it too. In `k3_l2_censored_end` at 9 clusters (draw 0, log link) one error goes
from 0.27 to 4.19 while its estimate moves by 0.0007 standard errors. So a change of rounding size in a
prediction can create or remove a jump. In-sample fits look safe: three
cells refitted in full at the old limit have no error over 3.4 times the mean. The intervals are too wide,
not too narrow: over 8,000 draws the lower coverage bound of each coefficient moves by at most 0.002.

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
