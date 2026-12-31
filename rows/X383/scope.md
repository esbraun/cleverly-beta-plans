# X383 The few-cluster label of DR-TMLE does not check settings its study fixed

Opened on 2026-12-29 from the [closed X313](../../archive/closed/2026-12-29-X313.md). **S3**: a label is wider than its evidence, and no wrong interval is known (the case of [X364](../X364/scope.md)). An S2 would need a setting that undercovers, an S1 one that does so under an ordinary label.

## Finding

`point_floor_family` in cleverly-tmle `src/cleverly/_inference_status.py` (`3447345d2c1`) picks the clustered floors of cross-fitted `DRTMLE` from four facts: stacked splitting, one fold draw, a declared mechanism and foldwise reductions. So the interval of a fit at or above the floor carries no few-cluster label.

`few-cluster-point-estimands` and `few-cluster-floor-tmle` ran one setup, and the function does not read these parts of it:

| setting | what the studies ran | read by the label |
| --- | --- | --- |
| `guard` | the default, both | no |
| `n_folds` | the study's own count | no |
| `g_bounds` | (0.01, 0.99) | no |
| reduced regressions | linear, linear, logistic by column | no, only that they are foldwise |

The method page says so in one sentence, under "`DRTMLE` positivity".

## Evidence

The check of X313's rerun fitted the ATE on law `unequal_share` with 10 clusters, one ladder count above the floor of 9, 600 draws ([settings.py](settings.py), at cleverly-tmle `ddf513c6afc`). It also found that one draw on `equal10_arms` keeps the ordinary status under each setting.

| setting | coverage | Monte Carlo SE | SD of the estimates | mean SE |
| --- | ---: | ---: | ---: | ---: |
| as studied | 0.933 | 0.010 | 0.286 | 0.282 |
| `guard=("Q",)` | 0.948 | 0.009 | 0.290 | 0.287 |
| `guard=()` | 0.940 | 0.010 | 0.289 | 0.282 |
| `n_folds=3` | 0.943 | 0.009 | 0.288 | 0.395 |
| `g_bounds=(0.05, 0.95)` | 0.942 of the 417 draws it fits | 0.011 | 0.285 | 0.281 |

None undercovers. One law, one estimate and one count do not clear the settings. With 3 folds the mean SE is far above the spread of the estimates.

**Not measured:** other reduced regressions, other estimates, other laws and counts, outcomes that are not binary, and weights. The reduced regressions carry the most risk: [X361](../../archive/closed/2026-12-31-X361.md) measures a coverage of 0.64 to 0.70 for an arm-mean contrast with tree reductions and a declared mechanism. Those fits are not clustered and read `experimental` for another reason. Whether a clustered, foldwise fit with trees reads an ordinary label is not checked.

## To settle

1. Which status and support a clustered fit reads with other reduced regressions, and its coverage. A setting that undercovers raises the severity.
2. For each setting: check it in the family, as `truncation_measured` does for stacked `TMLE`, or show with a study that it does not matter.

Related: X364 narrows the labels of point rows by estimate, and does not cover these settings. X361 is done (cleverly-tmle PR 1391): in-sample and pooled fits with a flexible reduced regression no longer read `supported` with estimated probabilities; foldwise fits are exempt, so this row still decides those.
