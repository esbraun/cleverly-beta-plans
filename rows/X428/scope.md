# X428: the clustered PAR and PAF when few responders decide a group

Opened on 2027-01-01 from the [second reading of X424's plan](https://github.com/esbraun/cleverly-beta-plans/blob/92424c8d4b9485fd06262dce9357f92331706a6f/rows/X424/independent-plan-review-rev2.md).

**What is wrong.** On independent rows the interval of `par` and `paf` adds a variance for outcomes that few responders may have hidden. With cluster ids the code skips it (`inference/results.py:1133`), and nothing takes its place.

**Size**, on cleverly-tmle `ab7b9df6` ([clustered.py](https://github.com/esbraun/cleverly-beta-plans/blob/92424c8d4b9485fd06262dce9357f92331706a6f/rows/X424/independent-plan-review/clustered.py), n 2,000, missing outcomes, ids for groups of four independent rows, 300 fits per law):

| law | label | fits | PAR covers, no ids | PAR, ids | PAF, no ids | PAF, ids |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `few` | supported | 300 | 1.000 | **.310** | .897 | **.340** |
| `ref_p2` | experimental | 273 | 1.000 | .905 | .927 | .853 |
| `ref_p2` | supported | 27 | 1.000 | .111 | 1.000 | .074 |

With an ordinary number of responders the clustered fits cover .947 and .930 (300 fits, law `ordinary`).

**To settle**

1. Which count a cut uses when rows of one cluster share outcomes: clusters with a responder, not rows.
2. The credit is the clusters' summed residuals, not the rows'.
3. Use X424's replacement of the risk for the PAF.
4. The same exit skips replicate designs and fits with a t reference. Measure them.
5. Withholding the interval first, where a cut has few responding clusters that agree, if the repair takes more than a day. This withholds a wrong interval and is not a change of label only.
6. X426 covers ratios and means. Agree with it on one shared function.
