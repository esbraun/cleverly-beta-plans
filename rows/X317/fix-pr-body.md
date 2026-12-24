<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zq2znnHG1ooSxpCBKe94p8ra)_

## What this changes

Read `_structural_rows` in `src/cleverly/_support_rows.py` first. After #1309 a structural nested mean fit gave one number two labels: `ey_reference` read `supported` and the mean under the all-zero plan read `experimental`, with a reason saying the study never measured it. The two are the same statistic on every fit. The coding of level or dose zero is the zero vector, so each blip term of the level, its curve and its degrees-of-freedom record vanishes. The study scored that statistic with a passing gated interval check in every setup. On the clustered row those checks read the normal interval. The Student t of this mean rests, as it already did for `ey_reference`, on the gated thin cells of the other estimates, and the row now says so.

The seven regimen rows of `G42` now declare the all-zero level. No other label changes. A difference such as `01` against `00` equals one blip only when no baseline feature enters, so it still needs its own check and stays `experimental`.

## Evidence

- `tests/structural_targets.py` scores each `ey_reference` check as the level of the setup's all-zero reference plan, read from the study declarations. The inventory still requires exact equality in both directions, and now also rejects a three-node row without that level or with the level of always.
- `tests/unit/test_structural_support.py` pins the identity the declaration rests on (estimate, standard error, curve, status, degrees of freedom, label) on the two-node, repeated, three-node, categorical, dose, weighted and blip-feature fits, in each split. `tests/unit/test_structural_deciding_clusters.py` pins the shared label on the clustered row, with a t reference and withheld.
- No estimate, interval, curve, threshold or artifact changes, and no study reruns. structural-nested-mean, structural-nested-mean-repeated and snmm-clustered-thin are unaffected: the label is read after estimation.

## Shared tests

A binary two-plan fit is fully supported again, so the two `WIDER_THAN_WIDTH` entries #1309 added are removed. The mixed-label witnesses now use a plan whose difference no study scored (`01` against never).

## Docs

Corrected the target tables, the structural reference page, the two user-guide pages and the text of the model-based-over-time example, which said the study left both plan means unchecked. Its stored outputs are unchanged.

Docs-waiver: docs/technical-reference/index.md: the structural nested mean entry lists studies, comparator results and links, and none of them change
