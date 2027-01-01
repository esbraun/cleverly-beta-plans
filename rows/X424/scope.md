# X424: the PAF interval when few responders share one outcome

Opened on 2027-01-01 from the [independent plan review of X399](../X399/independent-plan-review.md).

**What is wrong.** With missing outcomes, the interval of `paf` adds a variance for outcomes that few responders may have hidden. The possible change of the two means goes through the ratio 1 - B/O by its slopes. The change can be large, and then the slopes understate it.

**Size**, with no tilt, on cleverly-tmle `ab7b9df6` ([untilted.py](../X399/independent-plan-review/untilted.py), in sample, n 2,000):

| law | label | fits | PAF covers | with the ratio's exact change |
| --- | --- | ---: | ---: | ---: |
| `few`: two expected responders among the treated with W=1 | supported | 2,999 | .909 | .990 (1,200 fits) |
| `ref_p2`: two among the controls with W=1 | experimental | 2,623 | .928 | .996 (1,044 fits) |

All misses are on one side. `par` covers .996 or more in both.

**To settle**

1. Lower the label first if the repair takes more than a day ([process](../../guide/process.md#lowering-a-wrong-label-first)).
2. Use the ratio reach that X399 adds for the tilted PAF, at tilt 0. If X399 is not merged, build it here.
3. The PAF without missing outcomes uses the same function. Measure it with few treated rows.
4. Other ratios of two means (`rr`, `or`) use the log scale and other code. Check whether they share the fault.
5. Cross-fitted and repeated fits, and the pooled fold report, which passes one gradient per fold.
