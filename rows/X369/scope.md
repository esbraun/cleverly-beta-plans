# X369 The cluster jackknife refits a fitted policy

Opened on 2026-12-28 from the [independent review](../X362/independent-review.md) of X362. This page gives the finding and the open question. It is not a plan.

## Finding

`LTMLE(cluster_variance="jackknife")` accepts a `FittedPolicy` at a categorical visit. Each refit leaves out one cluster and calls the user's fitting step again on every fold. A refit can therefore get another policy, and its estimate is then for another target. The jackknife counts that jump as sampling error.

One sample, 60 clusters of 10, four folds. The step sets everybody to level 1 or level 0 by a cut on an effect estimate.

| code | cut | refits with another policy in some fold | estimate | se, influence curve | se, jackknife |
| --- | --- | --- | --- | --- | --- |
| X362's fix, `ab5b4c29` | far from the estimates | 0 of 60 | .4458 | .0627 | .0622 |
| X362's fix, `ab5b4c29` | between the folds' estimates | 21 of 60 | .2802 | .0557 | **.5177** |
| main, `59921343` | between the folds' estimates | 21 of 60 | .4458 | .0627 | .0622 |

Main hides the defect in this example: it gives everybody fold 1's policy, and no refit moved fold 1's. The jackknife row shows once X362 merges. The fit reports an interval and no warning.

Rank S2: a reported standard error can be many times off without a word. The example was built to sit at the cut. How often this happens in practice, and the coverage, were not measured.

## Reproduction

[evidence/probe.py](evidence/probe.py), under a minute. Output on [main](evidence/output-main-59921343.txt) and on [X362's branch](evidence/output-x362-ab5b4c29.txt).

## What the library says elsewhere

- The bootstrap refuses this fit: "Each resample refits every fold's map, so each draw has a different target" (`_refuse_fold_average_compositions`, `src/cleverly/longitudinal/estimator.py`). That function does not read `cluster_variance`.
- The jackknife's conditions in `docs/technical-reference/inference.md`, "Cluster jackknife", exclude a construction that "moves its target with the refit". They do not name a fitted policy.

## Open statistical question

Whether to refuse is not decided. The options seen so far:

1. Refuse, as the bootstrap does.
2. Hold each fold's policy fixed in the refits. The target then stays the same. Whether that jackknife has the right limit for the fold-average target needs an argument or a source.

The answer sets the target of the interval, so this is a statistical row and its plan gets the independent challenge.

## Scope

In: `cluster_variance="jackknife"` with a fitted policy in `LTMLE`. To check: point `TMLE` with the same argument, `replicate_variance="refit"` (it refuses more than one fold, and a fitted policy needs two), and any other refit that calls the fitting step again. A tuned cap needs a dose, which the jackknife refuses. Out: the influence-curve variance.
