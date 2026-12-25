# X331 Say how far the optimal rule's value interval can be trusted as covariates grow

Opened on 2026-12-24 by [X328](../../archive/closed/2026-12-25-X328.md), section 1. Not triaged.

## Finding

The interval of `ey_optimal_rule` with a known treatment mechanism reads `supported` (rows `T46` and `T57`, `src/cleverly/_support_rows.py:1820` and `:2077` at cleverly-tmle `eccc61e2`). It targets the value of the true optimal rule, and
the estimate falls short of it by the regret of the learned rule. With p covariates in a correct parametric outcome model the regret is of order p/n, so its bias in standard errors grows with p/sqrt(n). The study ran 2 covariates at n = 2,000.

## Evidence

[drift.csv](evidence/x328-drift.csv) and [optimal_drift.py](evidence/x328_optimal_drift.py): cell S7's law and fit, noise covariates added, outcome model correct (main terms and their products with treatment), known mechanism, 10 folds.

| n | p | bias, SE | coverage of the two-sided 95% interval | draws |
| ---: | ---: | ---: | ---: | ---: |
| 2,000 | 2 | -.10 | .950 | 1,684 |
| 2,000 | 20 | -.74 | .853 | 754 |
| 8,000 | 40 | -.79 | .849 | 598 |
| 20,000 | 20 | -.25 | .940 | 3,046 |
| 50,000 | 50 | -.41 | .930 | 1,272 |

The value of the learned rule itself (`ey_learned_rule`) has no such bias: at most .02 SE on a law whose rule is constant (`ovb_drift.py`, multiplier 0).

## What limits a fix

The rows say in their `limits` that the interval covers the optimal value "only up to the regret", and that the key reads neither the learner nor n. So the label follows its rules. The question is whether the rules are right here.
`T57.in_sample` already reads n and the outcome model's columns, which is a precedent. The nuisance standard ([science](../../guide/science.md#the-nuisance-standard)) forbids a key on a learner's settings unless a theory condition reads them. X330 splits the support registry, so check the order with it.

## What to settle

1. Whether the label reads p^2/n, or the summary carries a caution, or both.
2. Whether `ate_optimal_rule` and the T57 compositions need the same.
3. Whether the value of the learned rule should be the number the docs lead with when there are many covariates.
