# X328 Decide whether registry rows need a cap on covariates squared over n

Opened on 2026-12-24 by the X326 plan (section 9, last question). Not triaged.

## Finding

A registry row caps the adjustment columns as a share of the rows, p/n (`covariates_per_row_max`), and most rows set no `n_max`. For the ends of the
omitted-variable bound with cross-fitting, the bias in standard errors grows with the strength times p/sqrt(n), not with p/n
([X326 plan](../X326/plan.md), section 2, "Finite-sample bias"). So at a fixed p/n cap the bias that a row admits grows with sqrt(n), and
a large fit can sit inside a row whose cells never measured it. X326 caps p^2/n on its own rows, which bounds both.

## Evidence

[X326 pilot.csv](../X326/evidence/pilot.csv): GLM nuisances, multiplier .274, 10 folds. Largest bias over the five estimands, both outcomes and both ends, 450 to 750 draws a fit (error of a bias about .04 to .05 SE):

| n | p | p/n | p/sqrt(n) | largest bias, SE |
| ---: | ---: | ---: | ---: | ---: |
| 2,000 | 5 | .0025 | .112 | .107 |
| 2,000 | 10 | .0050 | .224 | .122 |
| 8,000 | 20 | .0025 | .224 | .127 |

At .707 the same three fits have .171, .235 and .247: the second and third share p/sqrt(n) and agree, while the first and third share p/n and do not. At .274 the
draws are too few to separate them. No fit was run above n = 8,000, so the growth past it is theory, not measurement.

## Rows it may reach

Line numbers are cleverly-tmle `92073d3d`, `src/cleverly/validation/_interpretation.py`. Triage confirms each on current main.

- **Most likely:** the cross-fitted learned-rule limits, `_lr_rows` (`:3145`), p/n at most .0015 or .001, n >= 2,000, no `n_max` in the scope. Their cells have p/sqrt(n) of
  .045 to .067. The row reaches .224, the largest value of the pilot, at about n = 22,000 (.0015) or 50,000 (.001).
- **Less likely:** the in-sample limits, `_sg_scope` (`:2805`), p/n at most .001. In sample, the optimism of the fit offsets most of this bias.
- **Not measured here:** the other rows with a p/n cap (`:1826`, `:2034`, `:2157`, `:2256`, `:2360`, `:2452`, `:2680`, `:3206`, `:3454`). They license other statistics. The pilot says nothing about them, and
  each needs its own argument before a cap changes. Rows with an `n_max` are bounded already.

## What to settle

1. Which of these rows can admit a fit whose bias in standard errors is well above that of its cells.
2. For each, whether a cap on p^2/n at its cells' largest value is right, or an `n_max`. A cap only narrows a label, so it needs no new study. A wider claim does.

X326 Part B adds the axis `covariates_squared_per_row_max`, so the code of this row comes after it.
