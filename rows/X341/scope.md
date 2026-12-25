# X341 Measure the plain omitted-variable limits with tree and boosting learners

Opened on 2026-12-25 from the independent review of X326 Part B ([check](evidence/x326-independent-review-check.md)). Not triaged.

## Finding

The rows `ovb_limit` of a plain cross-fitted bound (study `ovb-limit-plain`) license a tree, a forest, boosting or a network on the covariate cap p^2/n and the rate condition alone. No cell of the study ran one. The row's sentence says so.

A probe at n = 2,000, 10 covariates, cf_y 0.3 and cf_d 0.2, 95% limits (error of a coverage about .012 to .015):

| learner | fits | ATE | ATC |
| --- | ---: | --- | --- |
| boosting for both models | 400 | 0.94 | 0.89 |
| a forest for the treatment | 261 | 0.92 to 0.95 | 0.89 to 0.90 |

The study's band is 0.92 to 0.98, so the ATC limits look short, by a small and uncertain amount. The default library was not run.

## What to settle

1. Whether these learners should lose the license until a study covers them, or a study should measure them first. Removing it only narrows a label.
2. If a study: which learners, laws and sizes, with the default library among them.

3. Whether the answer also holds for the learned-rule rows (`_lr_rows`) and the cross-fitted tilt rows (`_tilt_rows`), which
   license a tree or boosting on the covariate cap in the same way ([X328](../../archive/closed/2026-12-25-X328.md), repeat review of rev 6).

## Smaller items of the same review, for the same change

- An identity step before a two-knot spline is counted as 21 columns and spans 10 (S5). It errs on the safe side.
- Limits at a benchmarked strength cover the bound at the numbers used, and 0.75 to 0.92 for the strength in the population (F1). X326 states this. A variance that includes the benchmark would be a method of its own.
