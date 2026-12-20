# X148-F7 clustered fold challenge

Library pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. This review addresses
only the promoted clustered case of [X148-F7](../../library-audit-2026-12-06/findings/X148-F7.md).
The earlier repeat and learned-rule questions and the adaptive TMLE degrees of
freedom in X148-F11 are distinct. At plans `3fc1353fc3cf4f8e45a870898e4ce3a24f758929`,
`rows/X148/fixes/F7/review-1.md:3–9` identifies p4 as scratch at library
`5910890f`. The target was a covariance diagonal disagreeing with the fitted
variances and a direct arm difference with 1.133 times the ATE variance.
`rows/X148/fixes/F7/plan.md:46–63` specifies the within-fold repair.
The four-fold fixture reconstructs that test from pinned
`tests/unit/test_cv_targeting.py:879–948`. The five-fold case changes only V.
Neither establishes exact replay of p4.

## What the first two records show

The [initial probe](../probes/R/cluster_fold.py) compared the public numbers
with a raw fold covariance. In [both outputs](../runs/R/cluster-fold.jsonl)
only `full_matrix`, `reported_vs_oracle` and `contrast_vs_oracle` failed.
Both retained the correct partition for all four estimates. Each of the 40
clusters stayed whole, with 10 or 8 clusters per validation fold. There were
no warnings. Diagonal relative errors against reported variances were at
most 4.45e−16. The ATE and difference agreed in point, curve (largest row
error 2.23e−16 or less) and variance. The contrast/ATE variance ratio was
0.9999999999999998 in both cases.

| V | ATE | Raw ATE variance | Reported ATE variance | Direct difference variance | Largest absolute public vs raw covariance gap |
| --- | --- | --- | --- | --- | --- |
| 4 | 0.12866021 | 0.00187374717 | 0.00211308970 | 0.00211308970 | 0.00027570476 |
| 5 | 0.13959465 | 0.00197987407 | 0.00223314766 | 0.00223314766 | 0.00029417399 |

The three fitted estimates reported `supported` on `T10.fold_evaluated`
with `clustered-unequal-cvtmle`. Both records list equal clusters, a 40-cluster
minimum for this row, the rate condition, and the X151-F5 conservatism caveat.
The user difference reported `experimental`, no row or evidence, with the
explanation that the row licenses no derived estimate. All four supplied
`influence_curve` inference. This check records those labels. It does not
validate evidence scope, coverage, the nuisance fits or the point estimate's bias.

## Why the raw reference differs

1. The estimand is the marginal difference of arm means E[Y(1)] − E[Y(0)].
   The point estimate averages the fold plug-ins with weights 1/V. Each
   stored curve already includes n/(V n_v), here one. The raw covariance B
   sums J_v times the sample covariance of cluster totals within each fold
   and divides by n². The original unordered pair formula gives exactly B.
   See `docs/technical-reference/cv-tmle.md:57–79`,
   `src/cleverly/estimators/tmle.py:11152–11234` and
   `src/cleverly/inference/cluster.py:355–378,502–560`.
2. The fitted report then calls `_with_leverage` at
   `src/cleverly/estimators/tmle.py:4833,4872–4936`. For one arm in these
   unit-weight complete data, h is its observed indicator divided by the bounded
   fitted arm propensity. Set t_j to the sum of h² in cluster j. The factor uses
   C=(Σt_j)²/Σt_j² while the label uses R=(Σh²)²/Σh⁴. The two-arm estimate
   takes the smaller count of each kind. With treatment varying within
   clusters, m=1+(2+2.4207294103470627)/max(C,1.01). This correction applies
   even when the sparse-arm label does not. See
   `docs/technical-reference/inference.md:223–289` and, under `src/cleverly/`,
   `_inference_status.py:188–209`, `estimators/_arm_leverage.py:293–321,404–414`,
   `inference/influence.py:1165–1212,1425–1468,3082–3099`.
3. The public covariance is D B D with D=diag(√m). The derived contrast first
   combines the two arm curves with d=(1,−1), then applies the shared factor
   to dᵀ B_arms d. Here it must equal the corrected ATE variance. See
   `src/cleverly/inference/results.py:666–691,758–763,854–898` and
   `src/cleverly/inference/influence.py:3003–3028,3709–3713`.
   A manual quadratic form using the public arm matrix can differ. The phrase
   “read from the same matrix” in `docs/technical-reference/inference.md:444–446`
   applies to the common raw B. The same page explicitly explains both corrections
   and the resulting inequality at lines 359–364. No new statistical finding
   follows from that manual comparison. A cross-reference there could clarify
   the wording.

## Independent challenge

The [follow-up brief](../briefs/R-fold-challenge.md) keeps the literal repeat
and the [separate reconstruction](../probes/R/fold_challenge.py) distinct.
The second calculation uses centered cluster outer products and raw fitted
propensities. It never divides a reported variance by the raw result to obtain
an expected multiplier. The original global-centering controls would move the
ATE and arm difference by +16.87% at V=4 and +6.98% at V=5. Applying the same
factor to both global and fold references preserves these relative gaps.
The challenge also tests omission of scaling and the clustered allowance.

Pending the independent worker records, withhold final arithmetic clearance.
