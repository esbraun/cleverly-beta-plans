# The third run: two studies read without their pair stage

By the independent reviewer, 2027-01-01. Driver `26ad463f`, BASE `edd7cb45`. The run fitted both screens in full (8,000 and 11,200 draws, 5.73 CPU-hours). Both studies then stopped in the pair stage, so the driver has no verdict for them. This page reads them from the finished screens.

## Why they stopped

Draw 354 of `learned-rule-optimal-regret` (`regret_limits`, `weak_effect`) and draw 131 of `learned-rule-fold-covariance` (`constant_effect`). With the rule on, the estimate has the status `constant_arm_cell_plugin`. With it off it has `separated_score_plugin`, an older check that BASE has. So the reader refuses the draw on both sides, for two reasons. Rule 8 of the [withheld-draw ruling](../withheld-draws/README.md) covers one reason on both sides only, and the driver stops, as it should on a case nobody had ruled on.

**Ruling.** Such a draw is a flagged draw. It counts as a miss and as left out, like any draw the rule hides. That is the careful side: main hides the interval as well, so this row takes nothing from a user there. If a gate turns on such draws alone, say so beside the verdict.

The pair stage exists to show that the rule is the only thing that changes a flagged draw. [off.py](off.py) did that check for every flagged draw of both screens, 12 and 65: the same sample seeds each time, and with the rule off the interval is either shown or hidden by `separated_score_plugin`. No other error came up.

| study | flagged | shown on main | hidden on main too |
| --- | --- | --- | --- |
| `learned-rule-optimal-regret` ([output](optimal-regret-off.out)) | 12 | 8 | 4 |
| `learned-rule-fold-covariance` ([output](fold-off.out)) | 65 | 43 | 22 |

## learned-rule-optimal-regret: all gates hold

[gates.py](gates.py) reads the gates with the driver's own sampled rule. All 9 are closed in both readings ([output](optimal-regret-gates.out)). None of their draws is flagged. The 12 flagged draws are in cells that are only reported. Nothing is left to fit.

## learned-rule-fold-covariance: read, six gates turn as misses, none left out

- The same reading closes 9 of 48 gates and leaves 39 open. That reading assumes the 99% upper bound of the flag rate and the worst choice of lost draws.
- [screen_rate.py](screen_rate.py) gives the likely answer. It loses the flagged draws of the screen and the same share of the rest, at random, five times ([output](fold-screen-rate.out)). **Left out**, every gate holds. **As misses**, ten turn in all five: two `constant_effect__none`, two `no_effect_500_rows`, three `strata`, two `levels` and `five_splits`. `stacked` turns in three of five. This is an estimate, not a verdict.
- The random choice is fair only if flagged draws cover about as often as others. In the gates and limits that read the value of the learned rule, the flagged draws' committed intervals cover 103 of 110 times (.94; several intervals share a draw). So the rule hides intervals here that are about as good as the rest. It hides about 4% of them with strata, 3% with levels, 1.5% with five splits and 1% or less elsewhere.
- Fitting every registered draw costs about 110 CPU-hours, most of it for streams without a flag or with one in 400. [fold_extend.py](fold_extend.py) fits the eight streams with a rate near 1% or more, or with a gate of 2,000 draws: first priced at 23 CPU-hours with a cap of 30. The last stream has 99,600 draws and needs about 12 more hours, so the cap was raised to 45 on January 1, before its full reading (only the screen had been read). It repeated 548 draws of the screen, all flagged ones among them, with 0 differences. The other streams are reported with their screen rate and bound. Their gates are not called exact.
- **All eight streams are done** (23:08 UTC, 172,800 draws beside the 3,200 of the screens, 36.6 CPU-hours under the cap of 45, all exit codes 0). [fold_cells.py](fold_cells.py) refits every flagged property draw on the built package and keeps the status of each estimate, because the rule hides an estimate, not a draw. [fold_cells_read.py](fold_cells_read.py) then reads the 16 gates ([output](fold-gates.out)). Left out, all 16 hold. As misses, 6 turn:

| gate | draws | hidden | as misses |
| --- | --- | --- | --- |
| `no_effect_500_rows`, `value` / `none` / `all` | 30,000 | 433 (1.4%) | holds / turns / turns |
| `strata`, `value` / `value_w2_0` / `value_w2_1` | 12,000 | 42 (0.4%) / 211 (1.8%) / 236 (2.0%) | holds / turns / turns |
| `levels`, `value_z0` / `value_z1` | 8,000 | 197 (2.5%) / 70 (0.9%) | turns / holds |
| `clusters_200`, `value` | 8,000 | 34 (0.4%) | holds |
| `stacked`, `value` | 8,000 | 27 (0.3%) | holds |
| `five_splits`, `value` | 8,000 | 115 (1.4%) | turns |
| `constant_effect`, `value` / `none` / `all`, and both contrast gates | 100,000 | 478 (0.5%) | all hold |

- The random trial expected ten turns. The exact reading gives six: both `constant_effect` gates, `strata__value` and `levels__value_z1` hold.

The three ledgers must name this cost beside their sum.
