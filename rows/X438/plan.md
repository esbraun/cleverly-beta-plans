# X438 | Direct differences at a common scale

## 1. Decision before implementation
For D=a−b and fixed finite d≠0, D in [L,U] iff dD is in
[min(dL,dU),max(dL,dU)]. Negative d exchanges the two tail errors.
The curve scales by d and all variance terms by d². Standardized skewness
changes sign on reversal. X385 chooses the skew interval on its eligible
risk difference, so the same interval in new units holds for (2,−2).
Equivariance alone cannot choose the unit method. The unit rule already does.
Unequal magnitudes, a shift, zero and a general nonlinear function are not this
estimand. Keep their own delta method. A local slope alone proves no identity.
Use the existing point and curve checks in risk units with the slope check.
Numerical gradients only identify a scale to numerical precision.
No new deciding rows, pairing, term, support claim or caution. Inherit labels
and warnings (including thin_data / few_events when X413 lands).

## 2. Anchors
BASE 4c56fd8fd264ff713767343037b3dac3031421d0, X385 revised direct pairs.
results.py 1491–1651 prefers exact matches before checking disagreement.
_difference_of_means already orders components by sign. Use that order once.

## 3. Implementation order
1. Recognize scaled differences of two eligible bounded levels or adaptive
   arms at the existing difference classification. Keep explicit linear weights,
   current unit tolerance, transforms and cluster exclusions. Check point and curve.
2. Simplify level_difference. Use signed component order. Share the private
   candidate calculation. Check all stored matches before accepting an exact
   one. Preserve exact raw variance even if disagreement withholds inference.
   Ignore usable ordinary stored differences as vetoes. Keep unrelated refusals,
   record identity including aliases, folds, regret, widening and score offset.
   Reuse stored variance in risk units or recompute with leverage as before.
   Reuse the existing allowance once. Never transfer a bootstrap of another order.
   No second matcher. Defer any point requiring another exception.

## 4. Checks
Red first on BASE. Replace gain(-weight) refusal with exact swapped endpoints.
Exercise both signs and orders at 0.5, 1, 2, 7, both APIs, valid ordinary
sibling, conflicting exact pairs and adaptive reversal. Check hidden variance
against the forward unit calculation. Mutate sign order, a guard, double and
zero hidden variance separately. Run existing guard, bootstrap, band, load,
further contrast, cluster, split, weight, missingness and stratum checks.
Compare unaffected fit and derived outputs including labels, status and warnings
against BASE. Audit replays and retargets where available. No narrower shown
interval except replacing a symmetric scaled difference by its unit method.

## 5. Evidence
Count study readers from committed source without drawing any study key.
No registered cell should move. No study or screen since the unit rule settles it.

## 6. Validation
Static tier, Ruff, mypy, nearby tests and reviewed-function lists within budget.
Compare unexpected failures with BASE. Count physical lines and AST if/for nodes.

## 7. Documentation
Update the inference reference, check the documentation map, tier and time
budget, and supply a release note following repository practice.
