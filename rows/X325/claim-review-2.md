# X325 statistical claim review, repeat

**Pass. Finding 1 is resolved. No new findings in scope.**

I reviewed the remediation table in `claim-review.md` at plans `f44286153dc7` and the affected claims in library `18f8199e37ca..29f6e4301360`. This was a static review. I did not rerun tests or studies.

- The refusal in `tmle.py` and the exact strings in `test_fold_evaluated_cluster_refusal.py` now describe possible amplification for the relevant mass, including sums of declared probabilities. Outcome differences alone imply no maximum. The constant-effect example in `cv-tmle.md` makes this concrete. If U = theta M, every positive-denominator ratio equals theta.
- For the stated iid contributions, the second-order term for a fold of size m is (psi Var(M) - Cov(U,M)) / (m E[M]^2). Averaging over folds replaces 1/m by the mean reciprocal fold size. With similarly sized random folds this is about V/J, versus 1/J for pooling. The reference, inference summary and docstring qualify the factor V and allow a zero coefficient. Unequal masses need not produce unequal fold totals.
- Mass weighting reproduces the pooled ratio on the same predictions. The revised account distinguishes the fitted fluctuations and leaves room for pooled bias of order 1/J. It makes no claim of uniqueness or uniform superiority. The redirect promises to avoid the equal-weight amplification. The learned-rule exception preserves equal weighting of fold rules, since mass weighting can change their target.

The changed wording and message pins leave the refusal criterion and numerical calculations intact.
