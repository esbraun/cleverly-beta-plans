_Independent review of the second pass, 2026-12-24. Row X326 Part A, cleverly-tmle commits `e9bc7c70f880..cc6681e850d2`. The text below is unedited._

**Verdict — Changes requested.** The ellipse construction has a sound regular-case argument, but the numerical maximization breaks two of its central guarantees.

**2 blockers · 2 major · 1 minor**

## Findings

### 1. Blocker — The numerical maximum can move inward with both level and strength

`src/cleverly/sensitivity/_limits.py:79–86`, `tests/unit/test_moved_mean_limits.py:316–366`

**Input.** Take a lower outer limit with \(\hat\psi=.02\), \(SE_\psi=.014\), \(SE_b=.4b\), correlation of the directed moves \(-.9\), no margin and a normal reference. Set \(SE_{\rm end}=\sqrt{.014^2+(.4b)^2-1.8(.014)(.4b)}\).

**Calculation.** Reproducing the angle calculation gives these results at level .95.

| Bias \(b\) | Selected angle | Half-width | Distance from estimate |
|---:|---:|---:|---:|
| .02224688 | 1.287961 | .008100408 | .030347288 |
| .02224689 | 2.485652 | .008099769 | .030346659 |

Increasing strength moves the lower limit **inward** by approximately \(6.29\times10^{-7}\).

At the second bias, the feasible angle 1.287961 gives .008100409, already greater than the reported maximum. The carried floor is only .007002784.

The same failure occurs at fixed \(b=.02224688\) when the critical value increases from 1.644853627 to 1.644854. The reported half-width decreases from .008100408 to .008099765.

The initial grid has two competing local maxima. `_farthest` refines only the larger sampled value, which can belong to the smaller actual maximum. The switch introduces a discontinuity and defeats the convexity argument used for the robustness root. Reflecting the mean to .98 gives the upper-end counterpart.

**Confidence:** High.

**Smallest fix.** Refine every competing local maximum on the initial grid, including periodic boundaries, and take the largest refined value. Add both counterexamples as regression tests against an independently maximized objective. The existing widely spaced grids miss this failure.

### 2. Blocker — Zero combined bias uncertainty bypasses the carried floor

`src/cleverly/sensitivity/_limits.py:164–165`, `tests/unit/test_moved_mean_limits.py:230–247, 723–735`

**Input.** Five splits with identical mean points .5 and bias points .1. Use the following per-split standard errors, with orthogonal component curves where both errors are positive.

| Split | Mean SE | Bias SE | End SE |
|---|---:|---:|---:|
| 1 | .01 | 0 | .01 |
| 2 | .01 | .04 | .041231 |
| 3 | .01 | .04 | .041231 |
| 4 | .03 | 0 | .03 |
| 5 | .03 | 0 | .03 |

The median rule gives \(SE_\psi=.01\), \(SE_b=0\), and \(SE_{\rm end}=.03\). These are valid component variances under the stated median operator.

At .95 the mean's own distance is .016442605. The early return reports this distance, although the required floor is **.049327816**. Making the three zero bias errors arbitrarily small and positive restores the floor, producing a discontinuity at zero.

The zero-error test explicitly supplies `end_std_error=OWN`. The tiny-error repeated-split test stops just short of the failing boundary.

**Confidence:** High for the operator and helper failure. I could not establish how frequently fitted models produce the exact boundary.

**Smallest fix.** Separate zero strength from positive bias with zero combined bias error. In the latter case retain at least the carried floor and the limiting excess adjustment. Add the five-split witness and its positive-error limit.

### 3. Major — The first-order equivalence claim is too broad

`../plans/rows/X326/plan.md:103–106`, `src/cleverly/sensitivity/_limits.py:117–119`, `docs/technical-reference/inference.md:206–214`

**Input.** Use the repeated-split test's own example \(SE_\psi=.02\), \(SE_b=.03\), \(SE_{\rm end}=.004\). Multiply all three errors by \(n^{-1/2}\), holding the points fixed.

The implied directed correlation is

\[
\frac{.004^2-.02^2-.03^2}{2(.02)(.03)}=-1.07.
\]

After clipping, the linearized ellipse has maximum \(z|.03-.02|/\sqrt n\). The floor is \(z(.004)/\sqrt n\). Their maximum is therefore **2.5 times** the claimed first-order width, even as \(n\) increases.

The conservatism is consistent with the plan's weaker test criterion at line 190. The claim that both distances equal \(zSE_{\rm end}\) to first order is false without further conditions.

Even on one split, the relative expansion requires nondegenerate end variance. At exact cancellation the linear term vanishes while the nonlinear distance can remain positive. Rare-outcome sequences also require the logit displacement to tend to zero.

**Confidence:** High.

**Smallest fix.** State the regularity conditions for relative equivalence, including an interior fixed mean, vanishing relative component errors and nondegenerate end variance. For combined splits, establish asymptotic compatibility of the component errors or claim only the first-order lower bound. Add a shrinking-error test below the triangle inequality.

### 4. Major — The paired evidence gate needs the covariance of the two estimates

`../plans/rows/X326/plan.md:289–291`

**State.** The probe refits a subset of the committed draws, then adds the estimated coverage change to the full committed coverage. The plan specifies the two variances but omits their covariance.

Let \(X\) indicate old coverage, \(Y\) new coverage, \(D=Y-X\), \(N\) the committed size and \(m\) the probe size. For independent draws and a fixed subset,

\[
\operatorname{Var}(\bar X_N+\bar D_m)
=\frac{\operatorname{Var}(X)}N+
\frac{\operatorname{Var}(D)}m+
\frac{2\operatorname{Cov}(X,D)}N.
\]

The covariance generally differs from zero. For example, with old coverage .95, only gains, and gain probability .01, it equals \(-.0095\). With \(N=1600\) and \(m=1000\), the two-variance calculation gives SE .00629 versus .00526 with covariance.

There is also a boundary problem when the probe observes no discordances. Plugging in zero variance for the change treats its population probability as known.

**Confidence:** High on the variance calculation. Medium on its impact because I could not inspect the excluded probe materials.

**Smallest fix.** Specify and test the joint variance using the paired contingency table, including uncertainty at zero discordances. Check that taking all draws reduces to the variance of the new coverage itself. Reassess any decision close to a band edge.

### 5. Minor — The documented ellipse is unbounded at perfect correlation

`../plans/rows/X326/plan.md:99`, `docs/technical-reference/inference.md:186–195`

**Input.** Set \(\rho=1\) or \(-1\), including either clipping boundary reached by combined splits.

The written inequality reduces to \((x-y)^2\le0\) or \((x+y)^2\le0\). This describes an entire line, whereas the implementation optimizes over the finite segment with \(|x|\le z\). On the unbounded line the outward bias movement can be unbounded even with the tangent continuation.

**Confidence:** High.

**Smallest fix.** Define the ellipse as the image of the closed unit disk under the correlation factorization, or explicitly state the limiting segment at \(|\rho|=1\).

## Checked and found sound

- **Estimand, signs and scales — no finding.** The fixed-strength end and its signed influence curve agree. Both outer ends use the increasing side of the bias term. The inner sides and shorter-side offset caps have the intended signs.
- **Exact optimization theory — no finding under regular conditions.** Nested feasible regions give level ordering without a margin. On one split, the exact outer objective is a maximum of increasing affine functions of strength, and the carried-distance argument preserves convexity. Finding 1 concerns the implementation of that maximum.
- **Critical values and degrees of freedom — no finding.** The helper obtains the reference from the estimate and uses its one-sided normal or Student quantile.
- **Variance routing — no finding.** The component and end errors use the same variance operator and leverage correction. The fold rescaling, cluster route, centring and median-end construction are consistent with their existing rules.
- **Zero strength and stopping margins — no finding for the ordinary one-split case.** The zero-strength branch restores the matching interval. The margin is added as the change in transformed distance outside the maximum. The plan correctly excludes general level nesting with a margin.
- **Poor overlap and very few outcomes — no additional finding.** The tangent bounds exponential growth and the withheld-interval diagnostic route remains separate. Neither device establishes nominal finite-sample coverage for sparse outcomes.
- **Support labels and unchanged paths — no new finding in the reviewed diff.** I found no changed registry or reporting logic that independently expands support. The ordinary plain-bound registry decision belongs to Part B. The binary differences, ordinary continuous outcomes and marginal bounds retain their existing routes.
- **Diagnostic truth and coverage signs — no finding.** The quadrature expressions for the arm means, residual variance and representer norms agree with the declared laws.

## Could not check

- Actual paired-probe results, coverage decisions, and the requested committed-row replay. I did not access excluded materials or run studies.
- Runtime behavior across every serialized result, derived contrast, summary and plot. I reviewed the available routing statically.
- The frequency of the numerical and exact-zero counterexamples in production fits. The counterexamples establish failures of the stated mathematical and implementation guarantees.

I made no changes and ran no test suites or studies.