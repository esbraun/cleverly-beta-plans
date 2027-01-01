# The first run: what its checks read

By the independent reviewer, 2027-01-01, before the last stream (`longitudinal-repeated-crossfit`, 2,000 draws) ended. Driver `1baf1cba`, BASE `edd7cb45`, built package `ed1d27b3`. The driver's own `extend` and `final` still have to run. They will stop `learned-rule-in-sample` and `learned-rule-strata`, which this page explains.

The scripts name the run's folder and two scratch files by paths of the review container. Change those to repeat them.

## Result

**Every gate that the finished streams can decide holds.** [exact.py](exact.py) reads all 110 gates of 14 studies with the driver's `Study.read` and the flagged draws of every registered draw ([output](exact.out)). 106 hold in both readings. Four do not, and for all four the reason is that the driver counts a whole draw as lost when the rule hides any estimate in it. The built package shows which estimate it is.

| gate | driver | on the built package |
| --- | --- | --- |
| `learned-rule-in-sample`, `non_exceptional__declared` and its two controls | 7,162 of 7,200 draws flagged | the interval is shown in all 7,200 draws and covers 6,864 (.953). What the rule hides is the interpolating tree, a control that must fail. It covers 0 times in the 38 draws that still show it ([output](in_sample.out)) |
| `learned-rule-strata`, `binary_steep_weighted_s2__declared` | 272 of 14,800 draws flagged. As misses it turns | hidden in 11 draws. Both readings hold |

[strata_cells.py](strata_cells.py) refits the 828 flagged property draws of `learned-rule-strata` on the built package. [strata_read.py](strata_read.py) reads all its property gates with the hidden estimates: all hold in both readings.

## Study readers that still need the repair

[readers.py](readers.py) runs one withheld draw of each kind through the study code of the built package. Nine studies still raise, so their next full run stops on such a draw. The build must repair them:

`learned-regimen-ltmle`, `learned-rule-compositions`, `learned-rule-cvtmle`, `learned-rule-cvtmle-boundary`, `learned-rule-ep`, `learned-rule-fold-covariance`, `learned-rule-optimal-compositions`, `learned-rule-optimal-regret`, `longitudinal-repeated-outcome`.

The others with a withheld draw record it: `learned-rule-in-sample`, `learned-rule-optimal-value`, `learned-rule-ovb-limits`, `learned-rule-strata` and the three clustered studies. The repair is the one of those studies: keep the estimate and `plugin_std_error`, and write the interval as withheld, not covering. Two of the nine (`learned-rule-fold-covariance`, `learned-rule-optimal-regret`) also meet an older status, `separated_score_plugin`. The same repair covers it. No committed file changes.
