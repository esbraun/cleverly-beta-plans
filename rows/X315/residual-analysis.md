# X315 residual failure analysis before sizing results

Read with [execution risks](execution-risk.md) and [pilot](safety-pilot.md).
Library f56f55498c6. These arguments identify mechanisms and conditions
to inspect. No pilot observations, hazard estimate or acceptance decision.
Paths below are under src/cleverly or tests as named.

## Logistic targeting

Conditional on mixed outcomes within each full arm, finite offsets and
positive finite weights, the pooled logistic fluctuation has a finite
optimum for the indicated mean and conditional contrasts. For each
nonzero direction choose a nonzero coordinate. On the corresponding
own-arm rows only that coordinate is active and its coefficient is
positive. Mixed outcomes force a contrary row along either sign, ruling
out separation and ensuring full rank. This argument uses the actual
coordinate structure for means, multi-ATT and binary ATC in
fluctuation/submodel.py:464–501,523–546,1069–1182,1189–1214. It includes the shared
reference for law 17. Pooled targeting in estimators/tmle.py:2089,
10258–10314 needs no mixed validation subcell. The category bounds
already cover missing outcomes by arm under these assumptions.

Finite optima do not establish solver convergence. Newton backtracking,
pseudoinverse and reduced steps still require the relative score check
in fluctuation/iterative.py:721–760,1399–1419,1438–1513. Across at most
288,000 standard normal entries per inherited dataset the probability of
any absolute entry above 9 is at most 2 × 288000 × φ(9)/9, below
6.59 × 10⁻¹⁴. On the complement pair products have magnitude at most 81.
This bounds inputs only. See tests/studies/sparse_arm_support_laws.py:89–125
and cluster_mass_concentration_laws.py:256–266.

## Curve and weight degeneracy

For the iid fits with targeted 0 < Q < 1 and 0 < g ≤ 1, the own-arm
mean score, apart from a constant, is Q + (Y − Q)/g. This is at least
one on an event and at most zero on a nonevent. Subtracting the other
bounded Q for ATE keeps the two signs apart. For ATT and ATC use
conditioning-arm rows. After multiplying by a positive fixed share and
removing constants, the terms are Y − Qref or Qarm − Y. For law 22 use
conditioning-arm rows of the same initial weight .8, so centering and
alignment subtract equal amounts. The probability that either outcome
is missing from either arm among these rows is at most
4 exp(−1120 × .5 × .5 × .2788848) < 5 × 10⁻³⁴. This uses independent
weights, marginal assignment .5 and the outcome lower bound. These
conditions exclude a constant iid curve in exact arithmetic. They do
not bound cancellation of cluster sums on law 15 or numerical rounding.
See inference/influence.py:4895–4912,6127–6182, targets/base.py:87–109
and utils/bounds.py:89–99.

In each calibration level of mass M, a carrier contributes wᵢ/sᵢ
to the sum B of those positive terms. Thus wᵢ/(sᵢ B/M) ≤ M before
the upper cap. With automatic capping the bound becomes the maximum
of M and wᵢ divided by the largest representable number below one.
The corresponding odds weight is positive and bounded above by the
inverse weight. This holds for the pair shares and both minima.
Positive normalized carrier masses give effective counts between one
and the number of units, including after aggregation by cluster.
See estimators/_propensity_calibration.py:259–287,327–345,452–520,
552–615 and inference/influence.py:1356–1375,1689–1711,1763–1791. Numerical
ties, flag precedence, correction and df still need actual records.

## Law 16 separated-low veto

Suppose every fitted low score is strictly below every high score for
arm 1. An all-low final level implies the first final level is all low.
It ends on an original isotonic block boundary because minimum-count
merges never split a block. The first level rate cannot exceed the
all-low rate. Later original blocks have higher means and the prefix
of a last partial block through a score boundary has mean at least
that of its block. Unequal binary unit-weight rates differ by at least
1/8000², larger than the equality tolerance. See
estimators/_propensity_calibration.py:55,96–102,155–218.

Let L and H be treated counts in 5,600 low and 2,400 high rows.
Outside L ≥ 91 or H ≤ 1999 the low rate is at most 90/5600,
below 2000/(8 × 8000), itself no greater than the guard threshold.
The binomial relative-entropy tail bounds at probabilities .0065 and
.9 are at most 2.417 × 10⁻¹³ and 7.114 × 10⁻²³ respectively.
The resulting escape bound adds the probability that fitted ordering
fails. The true ordering alone cannot bound that term. Even with
interleaving an all-low level of at least 3,000 rows forces a veto
on the same count event. Inspect score ranges, screens and separated_low
from tests/diagnostics/x315_safety/fits_nuisance.py:91–110 and
fits_guard.py:282–313. Keep the mandatory escape stop.

## Empirical limits

The historical sparse registered-report.txt:20–29,38–42,221–230
reports zero errors, but tests/studies/sparse_arm_support_laws.py:253–254
suppresses warnings and sparse_arm_support.py:1331–1341 counts exceptions.
For example scale_rigidQ has 1,992 supported out of 2,000. Zero recorded
exceptions cannot establish zero warnings or the new joint hazard.
Pilot fits_nuisance.py:146–177 retains iteration and warning information
and group indicators, not individual targeting score residuals.
Inspect failures and diagnose any numerical stop separately. Check
actual nonpositive variances, absent counts, label changes, derived
no-op checks, warnings, and the most extreme measured inputs.
Retain the distinction between concordant sparse status and a transition.

The conditional 5 × 10⁻⁷ alternative still depends on unmeasured numerical
and model assumptions. Evaluate the prespecified higher-rate sensitivities
and require independent review of applicability before choosing any vector.
