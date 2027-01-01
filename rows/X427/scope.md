# X427: a direct retarget drops the sparse-arm correction and label

Found on 2027-01-01 by X374's builder and reproduced in the review of its build. Same on main `f53face3` and on X385's head `91b14ccb`, whose repair covers later transforms and not this path.

**What is wrong.** `TMLE.retarget` at the fit's own settings skips the arm leverage correction and the `sparse_arm_plugin` label. So its interval can be narrower than the fit's and read `supported` where the fit reads `experimental`. No interval is withheld by the fit in these cases: `sparse_arm_plugin` shows its interval with a caution. For a working model or a dose model only the status is lost, and the interval is the same.

**Witness** ([script](evidence/retarget_label.py)): a plain ATE, default targeting, 300 rows, linear learners, 12 samples each.

| design | fit | retarget | `supported` only after the retarget | median width, retarget over fit |
| --- | --- | --- | --- | --- |
| 3% treated, in sample | `experimental`, -0.316 to 0.455 | `supported`, -0.230 to 0.375 | 12 of 12 | 0.80 |
| 3% treated, 5 folds | `experimental`, -0.338 to 0.486 | `supported`, -0.251 to 0.411 | 12 of 12 | 0.81 |
| half treated, in sample | `experimental` | `supported` | 12 of 12 | 0.98 |
| 8 clusters | `few_cluster_plugin` | the same | 0 of 12 | 1.00 |

The intervals in the table are those of the first sample.

**Where.** `estimators/tmle.py:10004`. Its docstring says that the estimates come before the correction and the label (X151-F5), and that a sweep applies them afterwards. `truncation_curve` (`sensitivity/positivity.py:1785`) and the derived risk ratio (`sensitivity/_derived.py:72`) do that through `_retarget_leverage`. A person who calls the public method gets neither, and the label says nothing.

**Severity.** S2. A `supported` label stands on an interval that the fit itself corrects and marks. It is not S1, because only a direct call reaches it, with the saved nuisances passed by hand, and no user guide page shows that call.

**To settle**

1. The likely repair: the public `retarget` applies the correction and the label at the bounds it was given, and `_retarget_draw` stays as it is for the sweeps, which correct after they combine their draws. At the fit's own settings the result then equals the fit's for a single split.
2. What a retarget of one split of a repeated fit should report. It answers for one split, so its counts are those of that split.
3. Other labels that the fit adds after targeting. Few clusters is carried. Check the tail, deciding-unit and replicate labels, and `CTMLE`, `DRTMLE` and the learned rules.
4. X413 recomputes cautions on a retarget. Build on top of it, and check that it does not already close the label half. It does not restore the correction.
