# X351 One-step targeting of a projection depends on the units of its basis

Opened on 2026-12-28 by X333, whose plan review found it
([plan-review-r3.md](../X333/plan-review-r3.md), finding 5). Not triaged.

## Finding

With `targeting="one_step"`, a coefficient of `effect_modification=` or `msm=` changes with how a two-valued
modifier is coded, although every fold holds the feature. The walk steps along the raw score, so its path
follows the units of the columns. Fold targeting, difference scale, 300 rows, 5 folds, change to the rare value
at the codings 0/1, 1/0, 37.2/41.9 and -1.1/2.3:

| rule | estimates |
| --- | --- |
| default | 0.111, 0.111, -0.002, 0.111 |
| `stopping="scaled_var"` | 0.137, 0.137, -0.000, 0.132 |

By default the walk hits its 20,000-step cap at 37.2/41.9 and says so. Under a declared stopping rule it reports
convergence on a different number.

## What to settle

1. Whether pooled and in-sample fits do the same. The runs above are fold-targeted only.
2. A walk that does not depend on the units, for example along the score scaled by its own spread, or a refusal.
   Either changes estimates, so the row is statistical.
