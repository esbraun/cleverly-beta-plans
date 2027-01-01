# X423: two more places count rows of weight 0

Found on 2027-01-01 by the amendment of [X415's plan](../X415/plan.md), at cleverly-tmle `ab7b9df6`. Same kind of fault as [X421](../X421/scope.md) and X382. Replay:
[amend.py](../X415/probes/amend.py), 60 added rows of weight 0.

| place | what reads the rows | effect |
| --- | --- | --- |
| DR-TMLE's stop | the bar for a negligible score falls with the row count (`src/cleverly/estimators/targeting.py:207`, used at `2906`) | ATE moves .000134 SE, and .0016 SE on a three-fold fit. Nothing is left when the bar reads 240 rows instead of 300 |
| the dictionary of `DirectRiesz` | the training rows that set the empirical ranks include rows of weight 0 (`src/cleverly/riesz/direct.py:273`, `dictionary.py:213`) | ATE moves .0189 SE at a matched penalty level. Nothing is left when the ranks come from the original rows, or with a fixed dictionary |

The penalty level of `DirectRiesz` also reads the row count (`riesz/min_distance.py:128`). The repair covers it: at penalty .75 the unmatched fit moves .0076 SE.

**Severity.** S3. It needs rows of weight 0, and the moves are small.

**The work.** Count and rank only rows of positive weight in all three. Take X421's rule in its mask form: the rows stay and count towards n in the variance, and nothing the fit tunes or checks reads them. Start after X421. Look for further callers of `data.n`
in both engines. Other Riesz targets were not tried. Fits without rows of weight 0 stay bit-identical. Delete X415's two known failures.

**Not a fault.** A shuffle moves the cross-validated penalty of `DirectRiesz` by .26 SE, because its inner folds go by row position, as every seeded split does.
