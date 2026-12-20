# X148-F7 clustered fold challenge

**Close the clustered arithmetic challenge.** The X148-F7 variance mismatch
did not reproduce on the V=4 reconstruction or its V=5 variant. The initial
comparison omitted the documented X151-F5 arm leverage correction. No new
finding. Exact replay of historical p4 remains unverified.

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

## Worker results and decisions

The [worker environment](../runs/wave-r-fold-challenge.txt) records the library
pin above and plans `d1af8c7e379ab27ce97a11060549e178813dd3ad`. The coordinator
verified the three packets preserved at `e1dea86a510`. Both parts exited zero,
with empty stderr, no warnings and two ordered records each. The
[literal repeat](../runs/R/fold-repeat.jsonl) matches the original file byte
for byte (SHA-256 `4cf8b678040df97a23b52a5b402637857f083a1cd369adc72725727887ff57e9`).
It reproduces the three failed raw comparisons and all original labels.

The [independent results](../runs/R/fold-challenge.jsonl) pass all ten checks
and all four controls in each case. Both raw matrices match the original pair
calculation. With the independently reconstructed multipliers, every entry of
the public three-name matrix and its two-mean selection, each reported
diagonal and the direct difference variance agree to the declared tolerance
of 1e−15 + 1e−12 times the absolute reference.

| Case | ATE and difference multiplier | Expected difference variance | Observed difference variance | Global-centering control variance | Decision |
| --- | --- | --- | --- | --- | --- |
| V=4 reconstruction | 1.1277347003 | 0.00211308970001 | 0.00211308970001 | 0.00246953290326 | No recurrence |
| V=5 variant | 1.1279240889 | 0.00223314765657 | 0.00223314765657 | 0.00238901324531 | No recurrence |

Both the global ATE and global arm difference miss by the percentages above.
Omitting the correction or its within-cluster allowance alone moves every
tested variance beyond the 0.1% control threshold. For both V values, the
control arm has the smaller effective cluster and row counts and sets the
two-arm factor. The treated arm factors are 1.1228071055 and 1.1224405541.
Consequently the manual public-matrix calculation yields 0.99819348 and
0.99823360 times the direct contrast variance. The quadratic form for
ATE − EY1 + EY0 is zero to rounding on B and 9.91e−9 and 1.18e−8 on D B D.
These are the documented consequences of individual versus shared scaling.
They do not change the direct ATE and contrast agreement.
