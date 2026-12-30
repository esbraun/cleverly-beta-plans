# X380 early challenge, question 1

On `3447345d`, [oracle.py](probes/oracle.py) and [choose.py](probes/choose.py) hold the fit,
pull, score, centring, degrees of freedom and main's eligibility fixed. The oracle replaces only
the covariance of the final observed outcome innovation, then runs today's full correction.
All values are standard errors, for the displayed coefficients.

| Design and draw | Term | Main | First order | Oracle | Guard |
| --- | --- | --- | --- | --- | --- |
| k3_l2_censored_survival 33547 | q | 31.30426 | .04672 | .06381 | .08633 |
| same 33467 | q | 10.01408 | .05024 | .05297 | .09284 |
| k2_l2_none_survival 5193 | t | 1.96742 | .01868 | .01578 | .03457 |
| same 598 | t | 1.93267 | .01898 | .01863 | .03507 |
| k2_l3_none_survival 3532 | t | 1.55620 | .00778 | .00679 | .01437 |

Same clusters and fits as [scope](scope.md) and [confirmation 2](confirmation-2.md).
For example, getting 5193 below .30 needs a factor 6.56. The oracle gives 125 and the
guard 57. The guard mixes the corrected curve back toward a scalar multiple of the
first-order curve if any contrast has more inflation than the one-direction benchmark
allows. This is an exploratory check on used draws.

## What is known

Conditional on histories through the treatment, observation and the generating latent effects,
each final observed event indicator is Bernoulli with known probability p. The study generates
the panel effects on stream [seed, 11, 1] and the point effects immediately after cluster sizes
(`tests/studies/clustered_panel_laws.py:331-345,374-404`,
`tests/studies/few_cluster_point_laws.py:300-307,341-375`).
A final risk on a row no longer at risk is deterministic. The columns of the final node
within a cause all read the same event. For a scored design U the conditional score covariance
is p(1−p) U′11′U. The point case has one column. These are variances of innovations with
loadings held fixed. They exclude uncertainty from learning the loadings and integrating out
the latent effects. Neither earlier pseudo-outcomes nor the fitted projection residual
have known conditional laws of this kind. They keep the same working covariance.
No unconditional oracle for a whole fitted estimator is claimed.

## Why a second safeguard is needed

[pilot.py](probes/pilot.py), used numbers 30000 through 30649. In the first and third
longitudinal designs of confirmation 2, the oracle alone still gave 1 and 5 shown errors
above 10 times the median. The maximum was 12.41 and 217.27. Simply clipping the generalized
eigenvalues of corrected versus first-order covariance to the one-direction bound removed
those jumps but lost up to .0126 and .0218 coverage against main. Shrinking toward the
uncorrected covariance can erase the intended small-sample protection. This led to checking
a conservative scalar correction as the fallback on the same draws.

## Selection on used samples only

The first exploratory blend used weight 1/(1+e) for positive excess e in working variance
units. This changed the answer for arbitrarily small excess, including seven of 129 tests of
the old linear map. The selected rule takes the maximum admissible weight min(1,1/e) there.
It preserves main up to one working variance of excess. One of 129 tests still fails
(`tests/unit/test_projection_leverage.py:160-162`, weighted clustered folds, .01516 relative
error). It maps unfitted unit impulses, applies the residual maker afterwards and expects a
linear operator. This remains a test of the linear stage only. The full procedure is nonlinear
and has no general exact unbiasedness property.

[choose.py](probes/choose.py) on used draws 30000–30649, with main's critical values and
recomputed silent shares, gave the following exploratory comparisons.

| Design from confirmation 2 | Main max / median | Selected max | Smallest change in coverage | Withheld count | Largest RMS/SD |
| --- | --- | --- | --- | --- | --- |
| k3_l2_censored_survival | 314.02 | 4.11 | +.00205 | 2 | 1.45 |
| k3_l3_censored_end | 578.84 | 7.28 | +.00275 | 8 | 1.54 |

The less conservative fallback sqrt(3/2) times the first-order curve gave changes −.00420
and −.01578. The scalar benchmark can give wider intervals than necessary. The confirmation
uses actual refits because the clustered reference itself can move. On 33467 holding the
critical value fixed gave [−.44657,.36895] against [−.46266,.38504] on refitting.
The public-fit smoke of [confirm3.py](probes/confirm3.py) also checked matching standard
errors on both causes and on stacked point fits.

## Attack on exactness

[exact.py](probes/exact.py) enumerates all 256 vectors of eight independent ±1 errors,
each with equal probability. Two disjoint terms, no intercept, ordinary least squares.
One term has loadings (15,1,1,1) on the first four rows only, the other has unit loadings
on the other four only. The first has deciding df 1.018, the second 3. The guard acts
on 64/256 sign vectors and its minimum weight on main is .310927. Even with the correct
working covariance, the expected uncentred sum of squared contributions of the second
term rises from its truth .250000 to .307444. With the library's sample divisor the
reported variance rises from .285714 to .351364 on average. The one common weight can
affect a coefficient that does not read the extreme unit. It buys a single joint curve
and coding invariance at a cost. The old linear unbiasedness claim cannot describe the
guarded procedure.

[attack.py](probes/attack.py) uses a direction concentrated on one unit, with spread .002
elsewhere and residuals of order one. At feature noise .01 the SE of the contrast (1, .5)
on main, at first order and after guarding was 3.790/.0791/.195 on single rows,
3.724/.0317/.0647 on clusters, 3.740/.0313/.0639 when the folds cut the clusters,
and 3.214/.0261/.0555 with JK1. These are **diagnostics**, with df about 1. The joint
curve and weight changed by at most 2.4e−9 under recoding or changes of units in the
16 cases. Checks include zero weights, the variance bound, saved curves and the first-order
curve kept under refits.

## Checks after the frozen reading

[bounds3.py](probes/bounds3.py) takes B with every entry 3 and F = T = I in two
dimensions. Neither coordinate signals excess, but their sum gives a = 1/(6−K)
= .38672954. Also checked zero T, the all-zero system, both sides at ±1e−7
and the covariance bound on 600 systems of dimensions 1, 2 and 8. Rotations with
axis scales from 1e−4 to 1e3 changed the fraction by at most 6.7e−16.

There is a numerical limit to the exact recoding argument. Take B = diag(1,6),
F = T = I and recode by congruence with columns (1,0) and (1,e). At e = 1e−4
a changes from .386729540 to .386729532. At 1e−7 the normalized metric loses
the second direction at the declared rank tolerance and a becomes 1. This is
a covariance-level example. No public fit at that conditioning is assumed.
An unresolved contrast has no numerical invariance or bound promised here.

[ordinary3.py](probes/ordinary3.py) on the first 200 draws of each of the three
point laws in [rank.md](rank.md) saw 0 activations in 600 fits, including
600, 600 and 588 supported readings. These are reused draws for checking impact.

With [x380plugin3.py](probes/x380plugin3.py) the two linear-map suites gave
128 passed and the one failure above. Another 436 passed across the suites for
longitudinal pieces, projection deciding outputs and units, replicate projection fits,
silent routes and outcomes, and working-model constant cells. A prototype check
does not establish that each changed route was active. The plan requires those witnesses.
