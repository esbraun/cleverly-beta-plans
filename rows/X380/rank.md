# X380 severity on the shipped fits

At `3447345d2c14550a38615519bbf6ad4a63f2a50f`, [label.py](probes/label.py) reproduces
draw 33547 of `k3_l2_censored_survival` at 12 unequal clusters. For `msm_regimen[q]`
the value is −.041, the standard error 31.304, the reference df 3.8617 and the interval
[−88.20, 88.12]. The inference status is `few_cluster_estimand_plugin`.
The study helper ignores warnings (`tests/studies/few_cluster_longitudinal_msm.py:220-228`).

[rank.py](probes/rank.py) uses the same subject and data, calling its public fit directly
and capturing warnings. It reads each estimate's `support.label`, `supplies_inference` and
`ci` (`src/cleverly/_support.py:239-270`, `src/cleverly/inference/influence.py:3617-3693`).
Each comparison uses the coefficient's median diagnostic standard error over all completed fits
as in [tab2.py](probes/tab2.py). Counts include only finite, supplied intervals.

The first three designs in scope use 30, 40 and 40 clusters here
(`src/cleverly/_longitudinal_floors.py:208,214-215` and
`src/cleverly/_inference_status.py:445-466,789-805`). Raw counts cannot guarantee a label.
The dependence tier reads effective counts (`src/cleverly/_support.py:1157-1195`).
G20 measures an independent sample with static regimens
(`src/cleverly/_support_families/_ltmle.py:327-334`, `_build.py:503-520`).

Draw numbers 50000 through 51999 for each design.

| Cross-fitted longitudinal fit | Clusters | Fitted / 2000 | Shown | Over 5 / 10 / 30 | Fits over 10 | Shown supported |
| --- | --- | --- | --- | --- | --- | --- |
| `k3_l2_censored_survival`, estimated identity | 30 unequal | 1987 | 11901 | 10 / 2 / 0 | 1 | 0 |
| `k3_l3_none_survival`, known identity | 40 equal | 1890 | 11105 | 60 / 17 / 2 | 11 | 0 |
| `k3_l3_censored_end`, estimated log | 40 unequal | 2000 | 9943 | 0 / 0 / 0 | 0 | 0 |

All 123 refusals were `CapabilityError`. The two survival designs had 1/1987 and 11/1890 fits
with a jump above 10. Each such fit emitted `QuasiBinomialSeparationWarning`, one also
`DataWarning` and one also `FutureWarning`. In draw 51468 at 40 equal clusters, slope `t`
was .05329 with standard error .76913 (61.12 times .01258), interval [−2.494, 2.600],
`sparse_arm_plugin`, `experimental`. At 30 unequal clusters draw 51597 gave .06512
with error .18747 (13.91 times .01347), interval [−.341, .471], `few_cluster_estimand_plugin`,
`experimental`.

## Where the label really is supported

[supported.py](probes/supported.py) fits three stacked point-treatment conditional differences,
each at 800 clusters of five, three folds, logistic regressions by arm. This is the count of
T49.clustered (`src/cleverly/_support_families/_projection.py:12-19,82-95,121-140`).
The reference law is `tests/studies/conditional_projection.py:219-227`. The second law
regenerates rarer outcomes. The third also thresholds the modifier at .78.
Each has its own stream. The label comes from the estimate, including in the thin group.

| Law | Fitted / 2000 | Shown | Supported intervals | Supported over 5 / 10 / 30 | Largest multiple supported | Fits over 10, either label |
| --- | --- | --- | --- | --- | --- | --- |
| Reference | 2000 | 6000 | 6000 | 0 / 0 / 0 | 1.176 | 0 |
| Rare | 2000 | 6000 | 6000 | 0 / 0 / 0 | 1.296 | 0 |
| Thin | 2000 | 6000 | 5889 | 0 / 0 / 0 | 1.396 | 0 |

**Keep S2.** No jump in 17,889 supported intervals over 6,000 fits with at least one such
interval. The longitudinal observations at the raw floors cannot give a rate among supported
fits because none carried that label. This check cannot exclude a defect in another supported
configuration. The 12-cluster reproduction also reads `experimental` on a direct fit
(`rank.py reproduce`). At 40 clusters the separation warning reports that the last iterate was
kept. It says nothing about the size of the corrected standard error.

Run `rank.py` separately with 0, 1, 2 and then `table`, and `supported.py` with 3, 4, 5
and then `table`. Both overwrite a small temporary checkpoint at each save.
