# X335 Check the learned regimen's variance for the covariance between folds

Opened on 2026-12-25 by [X332](../../archive/closed/2026-12-28-X332.md), section 1. Triaged on 2026-12-27, below.

## Finding

A cross-fitted `LTMLE` fit of a learned regimen (`LearnedRegimen`, rows `G47` and `G47.three_node`, `src/cleverly/_support_rows.py:8167` at cleverly-tmle `102bf605`) learns each fold's rules on the other folds, as a point learned rule does, and its variance treats the folds as independent.
For the point rule that variance is about a third too small when effects are zero or small, and a `supported` 95% interval covers .89 for the value and .84 for a contrast (X332 plan, section 0). Nobody has measured the regimen at such a law: its studies use laws whose rules settle (coverage .939 over 9,200 draws at two nodes).

## What to settle

1. Whether the interval misses at a law with zero or small effects at one node or at every node.
2. Whether the term of X332 carries over. Its identity needs only that each fold's error has mean zero given the other folds. With more than one node that holds to first order, not exactly.
3. The label, by the standard that X331 and X332 settle.

It follows X332.

## Triage

Checked on 2026-12-27 at cleverly-tmle `0c2e4d0b` with [null_law.py](evidence/null_law.py). **S1**: the interval misses and reads `supported`.

The law of `learned-regimen-ltmle` with every treatment effect set to 0, its own learners, 2,000 rows and ten folds. Over 664 fits the 95% interval covers **.873** (Monte Carlo SE .013). The mean SE is .80 of the estimates' SD, and the bias is under .0001. So the variance is too small, as at the point rule. The label is `supported` (row `G47`).

Settles question 1 for effects of zero at both nodes. Small effects, one node only and three nodes are still open. Statistical.
