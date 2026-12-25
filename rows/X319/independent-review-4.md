_Independent review, last repeat, 2026-12-25 (UTC). Row X319, cleverly-tmle a35d6dd1..91e82a0d, library code. The text below is unedited._

# Verdict — Do not merge as written

**4 blockers · 3 majors · 1 minor**

Keeping the loadings unsquared fixes a real cancellation problem. The remaining problem is that the proposed rounding allowance is neither an upper bound on the numerical error nor a sufficiently small bound on an undetected loading.

The numerical counterexamples below are derived from the implementation and, where indicated, checked with standard-library Python. I could not run the library in this sandbox.

## 1. Blocker — An empty cell can still acquire apparent strength

`src/cleverly/inference/_projection_leverage.py:977–982, 1013`  
`src/cleverly/inference/influence.py:6221–6234`

**Input.** A point MSM with columns `(1, A, V, A·V)`, levels 36.6 and 36.7, and the following rows in order.

| V | A | Rows |
|---|---:|---:|
| 36.6 | 0 | 3,850 |
| 36.6 | 1 | 3,850 |
| 36.7 | 1 | 7,700 |

Take constant score/pull products of one. For example, a propensity of 0.5 and logistic fluctuation slope 0.25 give that product.

**Reasoning.** Write \(M\) for the metric, \(P\) for the pull, and \(B\) for the basis that whitens the metric. `_solve` diagonalizes \(B^\top P B\). Its proposed relative tolerance is

\[
2p\epsilon\,\kappa_2(D^{-1}MD^{-1}),
\qquad D_{jj}=\sqrt{M_{jj}}.
\]

But `_totals` constructs \(P\) by summing row matrices along axis zero. The error of that accumulation depends on the number and order of additions. The proposed bound contains neither.

For the example above, the exact null direction is \(d=(-36.6,0,1,0)\) with the appropriate subtraction of the treated-arm terms, equivalently \(d=(-36.6,36.6,1,-1)\) in the stated column order. I reproduced the row-product accumulation and evaluated the latter direction using scalar Python arithmetic.

| Quantity | Relative strength |
|---|---:|
| Exact empty direction | 0 |
| Accumulated apparent strength | \(7.99\times10^{-8}\) |
| New cutoff | \(2.23\times10^{-8}\) |

The discrepancy is about 3.6 times the cutoff. The matrix products and eigensolve add further numerical error. The point MSM has no independent `empty_cells` scan to recover a missed direction.

The same calculation at 120 and 121, with product 0.96, gives \(1.87\times10^{-8}\) against \(2.41\times10^{-9}\).

The longitudinal regimen MSM has an important second defense. `read_constant_cells()` independently finds the null space of the observed designs, including empty cells. That defense catches these saturated examples.

**Naturalness.** Ordinary modifier values and sample sizes. The exact constant products and row ordering are constructed to expose accumulation error. Ordering by treatment and modifier is quite plausible.

**Confidence.** High that the bound fails on the accumulated products. Medium that this exact public fit returns an interval, since I could not execute its eigensolve or the subsequent correction.

**Smallest fix.** Determine the missing directions from the scored designs directly, using QR or SVD, or add the explicit observed-cell check to point MSMs. Retain the pull calculation for the correction. Add an ordered, larger-sample regression test.

## 2. Blocker — The allowance can excuse a substantial real loading

`src/cleverly/inference/_projection_leverage.py:439–446, 981, 1161–1162`  
`docs/technical-reference/inference.md:798–808`

**Input.** A saturated point MSM with equally frequent modifier levels \(1\) and \(1+1/8192\), the higher level all treated, uniform projection weights and identity link. Ask for the untreated mean at \(1+0.2/8192\).

This is a linear combination with an exact loading of **0.2** on the empty cell.

**Reasoning.** The raw Gram condition number is approximately \(7.36\times10^9\), within the \(10^{10}\) rank limit. The unit-column Gram condition number is approximately \(6.259\times10^9\). Consequently,

\[
r=8\epsilon\kappa \simeq 1.112\times10^{-5}.
\]

For this contrast, in common cell-loading units,

\[
|a|^\top\operatorname{rownorm}(W)
=\sqrt{8192^2+8193^2}+\sqrt2(8192+0.2).
\]

The resulting allowance is **0.25786**. The genuine loading of 0.2 passes. The cap never activates.

The underlying error is that the condition number of the Gram matrix already reflects the near dependence, and the sum of the row norms introduces another large amplification. For these levels the allowance grows approximately cubically in the ratio of the modifier's location to its spacing.

This also distinguishes two paths through the patch. `empty_cells()` uses the condition number of the design itself. `_solve` uses that of the normalized Gram matrix, approximately its square. The latter is especially vulnerable.

**Bias in standard errors.** There is no general finite bound from either constant. The outcome error in the unsupported cell and the informative cells' variance are unconstrained. Even with binary outcomes the standard error can approach zero.

For orientation, suppose a unit cell error and an SE of \(1/\sqrt n\), with the combination size normalized to one.

| Allowance | 2,000 rows | 200,000 rows |
|---|---:|---:|
| \(10^{-8}\) | 0.00000045 SE | 0.00000447 SE |
| \(10^{-4}+10^{-8}\) | 0.00447 SE | 0.04473 SE |

Those reassuring numbers cease to apply when the combination size is large. In the example above, an empty-cell error of 0.5 produces bias 0.1. With variance 0.25 in the observed untreated cell and a quarter of the rows there, the informative contribution has SE \(0.8/\sqrt n\).

| Rows | Bias / SE |
|---:|---:|
| 2,000 | 5.59 |
| 200,000 | 55.90 |

These are illustrative calculations, not measured coverage.

**Naturalness.** The exact dyadic spacing is constructed. Two close levels near one are realistic for normalized measurements. The requested contrast interpolates between them. It is more specialized than the temperature example.

**Confidence.** High in the algebra and the rank calculation. Medium-high in its public-fit consequence.

**Smallest fix.** Compute the loading in a stable cell or orthogonal-design representation. Treat excessive uncertainty in a zero-loading decision as grounds to withhold. In particular, `min(rounding, cap)` does not implement the comment at lines 99–100 that a design too ill-conditioned to establish zero should withhold.

## 3. Blocker — A joint test can still reconstruct the empty cell

`src/cleverly/effect_curves.py:283–292, 389–399`  
`src/cleverly/inference/_joint_reference.py:190–208`  
`src/cleverly/inference/_projection_leverage.py:1375–1380`

**Input.** A three-level saturated conditional projection with the following design, where \(M=2^{26}\).

| Level | Intercept | D | E | Rows |
|---|---:|---:|---:|---:|
| 1 | 1 | −1 | −1 | 131,072 |
| 2 | 1 | 1 | 1 | 131,072 |
| 3 | 1 | \(M\) | \(-M\) | 8 |

Both arms occur at the first two levels. Only treatment occurs at the third. Give the third level total normalized observation weight approximately \(2^{-24}\), and divide the remainder equally between the first two.

**Reasoning.** Let \(b_D,b_E\) be the two tested slopes and \(\mu_j\) the three cell effects. Then

\[
b_D+b_E=(\mu_2-\mu_1)/2,\qquad
M(b_D-b_E)=\mu_3-(\mu_1+\mu_2)/2.
\]

The intercept has zero empty-cell loading. Each slope has absolute loading \(1/(2M)\), or approximately \(2.11\times10^{-8}\) relative to its inverse-design row norm.

The normalized design condition number is approximately \(0.674M\). The allowance is approximately \(7.0\times10^{-8}\). **Both slopes pass.**

The weighted Gram condition number is about \(5.37\times10^8\), so the rank guard does not exclude the construction. With comparable per-row score variance in the groups, the ratio of the small to large slope covariance eigenvalues is approximately

\[
\frac{2(131072/8+1/2)}{M^2}
\simeq7.28\times10^{-12}.
\]

That is above the joint reference's \(10^{-12}\) singularity threshold. There is room for a nonsingular observed covariance as well.

Yet the tested space contains a contrast with unit loading on the empty cell. The per-coefficient checks have no way to detect this after the two slopes pass.

**Naturalness.** Highly contrived basis and weights. This is a counterexample to the claimed sufficiency of the per-coefficient check, not evidence that routine quadratic models commonly fail.

**Confidence.** High in the loading and rank calculations. Medium in the complete public-fit route, particularly the computed working covariance at this conditioning.

**Smallest fix.** Check the tested subspace. For each unread factor, orthonormalize the tested combinations in the whole-design metric and check the resulting unread map, preferably by its largest singular value. Add a test requiring every individual coefficient to pass before asserting that the joint test refuses.

The new joint tests at `tests/unit/test_projection_deciding_units.py:301–332` do not establish this property. Their empty-cell examples can be refused by the individual slopes alone.

## 4. Blocker — A snapshot gate now accepts an unexplained withholding

`tests/unit/test_estimand_floor_snapshot.py:277–281`

**Input.** Change a projected coefficient's status to `few_deciding_units_plugin` in any covered configuration within the asserted cluster limit, even when its deciding count is comfortably above the minimum and it has no unread or lost direction.

**Reasoning.** The new exception checks the name prefix and the total number of clusters. It never checks the coefficient's actual deciding count or whether there is an unestimable direction.

The comment attributes the move to fewer than three deciding clusters. The assertion does not establish that. A mutation that withholds every projected coefficient in these configurations can pass this branch.

This is precisely a gate that can pass for the wrong reason.

**Naturalness.** Any future regression that over-withholds projected coefficients.

**Confidence.** High.

**Smallest fix.** Extend `Reading` to record the deciding degrees of freedom and unestimable share, then require the actual withholding condition. Add a negative control in which the cluster count is small but the coefficient remains estimable.

## 5. Major — The finite-difference allowance can be too small

`src/cleverly/inference/delta.py:875–884`  
`src/cleverly/inference/_projection_leverage.py:439–441`  
`tests/unit/test_projection_deciding_units.py:335–350`

**Input.** A saturated conditional projection at modifier levels 0.001 and 0.002, the second all treated. Coefficients approximately `(1000, 0.5)`. Request the effect at the supported level with `lambda t: t[0] + 0.001*t[1]`.

**Reasoning.** The exact gradient is `(1, 0.001)`, with zero loading on the second level. Using the actual central-difference step rule, scalar Python gives approximately

```text
gradient = (0.9999999999763531, 0.0009999894245993346)
empty-cell loading = -1.05754e-5
```

The allowance is approximately \(3.65\times10^{-8}\). The supported contrast therefore fails the loading check by nearly three orders of magnitude. The design passes the rank check.

Even the smaller example `(1, 0.5)` at levels 0.0001 and 0.0002 gives a spurious loading around \(10^{-6}\).

Central differences have an absolute rounding component of order \(\epsilon |f|/h_j\), as well as truncation error. Neither is uniformly bounded by \(10^{-8}\) times the computed gradient's size.

The new noise test supplies an explicit gradient. It never invokes the numerical differentiation it says it protects. The nearby `NEAR` tests do exercise central differences, but lack the adverse scale combination.

This is a regression against the parent's comparatively permissive squared-share check.

**Naturalness.** Plausible when a modifier is expressed as a small proportion and the outcome is in large units. The exact coefficient values are illustrative.

**Confidence.** High.

**Smallest fix.** Carry a componentwise differentiation-error estimate into the loading calculation, including the scales of the function evaluations and perturbations. Use the actual design vector for linear curve evaluations. Add the unequal-scale example with both numerical and analytic gradients.

## 6. Major — A derived bootstrap can lose an independent diagnostic reason

`src/cleverly/inference/results.py:2308–2318, 2637–2639`  
`src/cleverly/inference/influence.py:531–534`

**Input.** A withheld input whose bootstrap is also diagnostic for an independent reason, such as a boundary node. Form a derived estimate that supplies inference, with no other diagnostic input.

**Reasoning.** The new expression

```python
any(item.diagnostic and not item.withheld for item in kept)
```

discards every diagnostic reason belonging to a withheld input. The result can have `boundary_node=True`, `withheld=False`, and `diagnostic=False`. When it is also above the floor, the display predicate treats the bootstrap range as an interval.

This is distinct from the intended behavior where a dense contrast recovers inference from two coefficients withheld solely because of deciding units.

**Naturalness.** Uncommon composition. Directly constructible through the public summary attachment route. I did not establish that a standard estimator produces all these flags together.

**Confidence.** High in the flag transition, medium in its prevalence.

**Smallest fix.** Preserve diagnostic provenance separately from the withholding flag. At minimum, propagate `boundary_node` as an independent reason for `diagnostic=True`. Test a supplied derived estimate with a parent carrying both reasons.

## 7. Major — The evidence test no longer recomputes every X319 gate it accepts

`tests/unit/test_method_evidence.py:1921–1939`

**Input.** Change a numerical gate value or pass decision for an unselected X319 cell, keeping its committed gate record and published decision consistent.

**Reasoning.** The test now recomputes the selected cells only. For the remaining cells, `decided` comes from the full committed gate file. The final comparison establishes agreement between two recorded decisions for those cells. It does not establish that the replication rows yield those decisions.

The repository already has a verification budget, so sampling in the fast tier is understandable. This particular change removes an existing independent check without showing where its full counterpart is enforced.

**Naturalness.** A stale or incorrectly regenerated evidence artifact.

**Confidence.** High about the reduction in this test's coverage. I did not establish whether another full-tier gate compensates for it.

**Smallest fix.** Keep the budgeted test and retain an explicitly full verification path for the complete gate table. State which tier recomputes every cell.

## 8. Minor — The silent-cell documentation omits a necessary condition

`docs/technical-reference/inference.md:836–838`

**Input.** Three modifier levels fitted by a line. The two outer cells contain outcomes from 1 through 5. The middle cell contains only 1.

**Reasoning.** The extreme-value scan classifies the outcome as having two values, as documented. But the two varying outer cells already span the design. `_silent_directions` returns at line 1463, and the middle silent cell cannot be separated.

The sentence claiming that silent cells at 1 are then withheld under every link is too broad. The preceding discussion of separation does not make the example accurate on its own.

**Naturalness.** Ordinary ordinal outcome and a nonsaturated model.

**Confidence.** High.

**Smallest fix.** Say that *lone or separated* silent cells at 1 are withheld under every link. Also document the rounding cap and distinguish the design from its Gram matrix in the numerical-rule paragraph.

## What I checked and found sound

| Check | Result |
|---|---|
| Unsquared loading factors | **No finding.** The inverse-design factors for saturated projections and the QR/pseudoinverse factors for silent directions have the intended quadratic forms in exact arithmetic. |
| Ordinary two-level longitudinal regimen MSMs | **No finding** for the stated 36.6/36.7 and 120/121 saturated designs. The separate observed-design scan protects the empty cell. |
| Ordinary saturated conditional projections | **No finding** for those same levels. Their explicit cell scan avoids the pull-strength problem. |
| Analytic ratio gradients | **No finding.** The log-risk and log-odds derivatives, including complements, reach the deciding-combination calculation with the correct signs. They remain subject to the general loading tolerance. |
| Replay history labels and design status | **No finding.** The new branches track the original sparse-arm labeling logic. The exact replay comparison still checks retained estimates, cell fits and MSM fits. |
| `BlipProjectionResult.blip()` | **No finding.** It preserves the point estimate and masks all three inferential columns. |
| Registered-link range ends | **No finding.** Reading the declared support covers renamed log and logit links. |
| Ordinary withheld bootstrap attachment | **No finding.** Both the fit and manual attachment mark withheld summaries diagnostic. The dense derived contrast appropriately recovers inference when withholding was the only reason. |
| Separation solver | **No finding.** Checking solver success and continuing through more than two groups address real deficiencies in the parent. |

### Regression-test assessment

Several new tests have a genuine witness against the parent, including the centered small loading, the quadratic joint example, the registered-link endpoint cases and withheld bootstrap flags. The old squared-share rule also explains why the parent can pass the supported-level cancellation examples. Those examples guard against an intermediate regression and do not independently prove the final tolerance.

The direct infinite-rounding test at `test_projection_deciding_units.py:352–356` is particularly weak. An identity-sized loading passes its assertion under almost any remotely small cap. A real loading of \(5\times10^{-5}\) with the same `rounding=np.inf` would expose the difference between the test's claim and the implementation.

### What I could not check

I inspected the requested local diff, its callers, the changed unit tests and the specified review note. I used short standard-library calculations for the accumulation error, condition numbers, finite differences and illustrative bias magnitudes.

I did not import NumPy, SciPy or `cleverly`, execute fits or suites, run studies, or verify the committed study artifacts. In particular, the end-to-end point-MSM and joint-test counterexamples still need execution on the project's numerical backend. No files were changed.