_Independent review, 2026-12-25 (UTC). Row X336, cleverly-tmle 36006ebb...afbc610f. The text below is unedited._

# Verdict — Request changes

**4 blockers · 2 major · 1 minor**

The full-rank replicate correction has a sound algebraic core. I found problems at the numerical rank boundary, in two downstream inference paths, and in the constant-cell check. The new tests leave some of the central claims insufficiently protected.

## Findings

### 1. Blocker — A discarded variance direction can receive an ordinary interval

`src/cleverly/inference/_projection_leverage.py:537–553, 685–708`

**Input.** Two highly correlated coordinates, such as the risks of two nearly identical external scores. Consider an equal-weight JK1 design whose working totals for the two coordinates are

\[
X,\qquad (1+10^{-8})X+10^{-6}Z,
\]

where \(X\) has unit variance spread across 40 PSUs and \(Z\) has unit variance concentrated in one PSU, independently of \(X\). Take pieces that solve no equation, so \(E_1=V_A\).

**Failure.** The standardized target has an eigenvalue ratio of approximately \(2.5\times10^{-13}\). Line 539 drops that direction. The variance of the difference is approximately \(1.0001\times10^{-12}\). Its retained component has variance approximately \(1.0001\times10^{-16}\).

The discarded direction does not enter `unseen`: that matrix is built through `half`, which has already zeroed it. The no-design-variance check also passes because JK1 has \(A_{gg}=1\). Finally, `dfs()` normalizes the surviving component and counts the dense \(X\) direction.

The resulting standard error can be roughly **100 times too small**, with a reference determined by the wrong units. This is precisely the type of cancellation that a paired score comparison can expose.

**Confidence:** High for the matrix counterexample. I could not run the corresponding end-to-end score fit.

**Smallest fix:** Preserve the discarded part of the target eigendecomposition in `unseen`, in original coefficient units. Compare its contribution with the independently calculated variance of each requested combination before normalizing `turned`. Add a near-cancelling two-coordinate test with different unit concentrations.

### 2. Blocker — Refitted contrasts can silently revert to the first-order variance, or fail depending on argument order

`src/cleverly/inference/replicate.py:1020, 1047–1050`  
`src/cleverly/inference/results.py:601–613, 699–701, 946–950`  
`src/cleverly/inference/cluster_jackknife.py:696, 733–735`

**Input.** Fit a saturated categorical projection with a thin reference level in two PSUs and two other levels in many PSUs. Use `replicate_variance="refit"`. Request the difference between the two non-reference levels. Each treatment-coded slope reads the thin reference level, but their difference cancels it.

**Failure.** `refit_estimates()` collects refitted values only for coefficients that individually supply inference. The withheld slopes consequently have records marked `"refit"` with no covariance or gradient.

`_status_before_deciding()` deliberately permits a combination to recover inference when the thin component cancels. That is appropriate here. But `_replicate_arguments()` sees the absent covariance and requests a linearized variance. The stored curves are first-order curves under refit, so the recovered contrast gets neither its requested refit variance nor the corrected linearized one.

There is also an ordering defect. With a withheld coefficient followed by a shown coefficient, `shared_replicates()` accepts the missing covariance. Reverse the order and it refuses the same inputs as belonging to different fits.

The jackknife similarly omits withheld full-sample coefficients from its covariance.

**Confidence:** High.

**Smallest fix:** Retain the refit values and covariance for coefficients withheld solely by the full-sample deciding-unit check, wherever their refitted point estimates are valid. Make covariance compatibility symmetric. Refuse a derived refit interval when its required covariance is unavailable. Test both input orders and a dense cancellation against explicitly combined refit values.

### 3. Blocker — General simultaneous bands bypass the new degrees-of-freedom cap

`src/cleverly/inference/multiplier.py:1047–1065, 1208–1221, 1654`  
`src/cleverly/inference/replicate.py:861–879`

**Input.** Use the thin `V` coefficient from the new `mixed` fixture. Its replicate design has 20 degrees of freedom and its own reference has between 4 and 10. Pass the estimate to `simultaneous_bands()` with `band_reference="t"`.

**Failure.** `_replicate_bands()` uses `estimate.replicate.df`, which now deliberately holds the full design count. The capped value is in `estimate.reference_df`.

For a single coefficient with 5 deciding degrees of freedom, the limiting 95% critical value is therefore approximately 2.086 instead of 2.571. The reported band is about **19% narrower** than the coefficient's interval.

The normal-band safeguard checks `deciding_df`, which `with_linearized()` explicitly clears on replicate estimates. Calling the general band function directly can therefore bypass the cap altogether.

The new band test at `tests/unit/test_replicate_projection_fits.py:209` exercises `ProjectionCurve.band()`, a different implementation that correctly reads the grid's own reference. The fit's default band suppression also does not protect direct calls to the general function.

**Confidence:** High.

**Smallest fix:** Use the estimate's effective `reference_df` in `_replicate_bands()`. Extend the normal-band safeguard to replicate coefficients whose reference has been lowered. Test the general single-member and repeated-fit band paths against the coefficient interval.

### 4. Blocker — Changing the units of a score can hide a constant cell from its intercept

`src/cleverly/effect_curves.py:2917–2931`  
`src/cleverly/estimators/tmle.py:12175–12181`

**Input.** A binary score taking values \(0\) and \(5\times10^{-11}\), with a constant binary outcome in one arm at score zero. Both arms vary at the other score value. Use many observations at each value.

**Failure.** The new score check delegates to `_coefficients_on_constant_cells()`, whose tolerance is relative to the maximum entry of the **entire** inverse design matrix. Here that matrix is

\[
\Phi^{-1}=
\begin{pmatrix}
1&0\\
-2\times10^{10}&2\times10^{10}
\end{pmatrix}.
\]

The threshold is 2. The intercept's loading of 1 on the bad cell fails the comparison, even though that cell completely determines the intercept.

The same score coded as \(0,1\) correctly withholds it. The empty-cell machinery already uses a coefficient-relative calculation. The constant-cell machinery does not.

There is a related numerical problem at this scale in `_pooled_targeting.py:64`, where the unscaled score column can be dropped from the fluctuation span. The score assessment does not reject that input before constructing its calibration.

**Confidence:** High for the erroneous cell classification. Moderate for the exact final interval on this extreme-scale input.

**Smallest fix:** Compare each inverse row against its own scale, preferably using the same loading calculation as `Unread.loads()`. Normalize the numerator columns before deciding their rank, or explicitly refuse an unresolved calibration direction. Add rescaling tests for both affected and unaffected coefficients.

### 5. Major — The joint-reference experiment assumes the independence it needs to establish

`src/cleverly/inference/_joint_reference.py:110–124, 183–239`  
`tests/unit/test_replicate_projection_leverage.py:445–457`  
`docs/technical-reference/inference.md:1057–1066, 1102–1105`

**Input.** Unequal observation weights with equal working residual variances. Even a fitted weighted intercept illustrates the problem. Take two independent unit-variance errors and weights 1 and 2.

Then

\[
\hat b=(e_1+2e_2)/3,\qquad
\operatorname{Cov}(\hat b,e_1-\hat b)
=\frac13-\frac59=-\frac29.
\]

**Failure.** The fitted residuals and coefficient error are dependent under this working law. More generally, the relevant covariance vanishes when the pull matches the variance share, \(P_g=V_gV^{-1}\). Unequal analysis weights need not satisfy that identity.

The new simulation implements the marginal law of the corrected covariance and integrates an independent numerator. Its size test uses `weighted=False` and explicitly generates `beta` independently of the residuals. That validates the calculation under its independence assumption. It cannot establish the assumption for the broader weighted designs reached by the implementation.

The existing unequal-weight caution describes earlier simulations. It does not establish the new replicate reference for those designs.

**Confidence:** High for the dependence calculation and test limitation. I cannot quantify the resulting size distortion without a study.

**Smallest fix:** State the independence condition and describe the replicate joint law as an approximation outside it. Add a weighted regression check that derives the coefficient errors and residuals from the same primitive errors. Include unequal PSU weights within strata.

### 6. Major — The route tests can pass with a missing or duplicated variance correction

`tests/unit/test_replicate_projection_fits.py:325–351, 381–388, 479–494`  
`tests/unit/test_score_silent_cells.py:124–135, 219–250`

**Input.** Keep the deciding record intact but substitute the first-order curve on the hazard, SDR, IPSI or blip route. Alternatively, multiply the reported jackknife variance by a further leverage factor while preserving the curve.

**Failure.** The route test checks statuses, design degrees of freedom and reference counts. Those are computed from the deciding record and survive the curve substitution.

The refit test checks the mean of the retained curve and, for replicates, a stored linearized diagnostic. It never independently reconstructs the reported variance from refitted values. The interval check multiplies the estimate's own standard error by its own quantile, so an incorrectly widened variance passes.

There are two related gaps in the score tests:

- The explicit calibration comparison is guarded by `if scale == "difference"` even though the test is parametrized over both scales.
- The two-valued constant-cell calibration test runs only on the difference scale. The parametrized five-valued test explicitly expects calibration to pool the cells.

The matrix-level tests are considerably stronger, but they cannot detect a downstream route selecting the wrong curve.

**Confidence:** High.

**Smallest fix:** For each route compare a reported variance against an independently assembled replicate quadratic form of the expected corrected curve, including a design where the uncorrected answer differs materially. Reconstruct jackknife and refit variances from their stored refitted values. Complete the log-ratio calibration oracle and parameterize the two-value constant-cell test.

### 7. Minor — The replicate documentation overstates exactness for calibrated weights

`docs/technical-reference/inference.md:871–890, 1014–1017`  
`src/cleverly/inference/_projection_leverage.py:593–602`

**Input.** A PSU with two positive-weight rows, replicate multipliers \(0.5,1.5\), full-sample centring, and curve contributions \(1,-1\).

**Failure.** The mean multiplier is 1 and the unit total is zero. The unit-level form therefore gives zero deviation. The actual row-level replicate deviation is \(-1\), before normalization.

The later limitations section correctly mentions the different calculations. The earlier displayed identity and unconditional expectation claim read as applying to these designs too.

**Confidence:** High.

**Smallest fix:** Qualify the displayed identity and expectation claim where they first appear. Exactness requires multipliers constant within each unit, or an equivalent condition on its curve contributions.

## Checked and found sound

- **Section 2 algebra — no finding** for a full-rank target with independent working pieces and unit-constant multipliers. The two negative cross terms, shared positive term and symmetric whitening correction agree with the derivation. The implementation includes pieces solving no equation and uses the replicate design's centre and scale.
- **Hand calculation — no finding.** For four equal independent units fitting an intercept, arranged in two JKn pairs, the form has two blocks \(\left(\begin{smallmatrix}1&-1\\-1&1\end{smallmatrix}\right)\). With unit residual variance, \(V_A=4\). The per-unit leverage factor is \(\sqrt{4/3}\), giving \(E_1=16/3\). The additional correction is \(\sqrt{3/4}\), which restores 4. The two nonzero form eigenvalues are 2 and 2, giving \(\nu=2\). This correctly distinguishes three effective deciding units from four sampled PSUs.
- **Design construction — no finding** in the algebra for JK1, JKn, BRR, Fay and realized bootstrap columns. A common positive finite-population multiplier cancels from the degrees-of-freedom ratio. Certainty units with genuinely unchanged multipliers contribute zero to the form.
- **Score risk calculation — no finding** in the difference-scale signs, log-ratio loss derivatives, paired cancellation, joint plug-in covariance, four-corner remainder or union of silent patterns. The positive-weight and observed-outcome masks are present. The stated normal-approximation coverage at a bias of 0.25 SE is 94.281%.
- **Ordinary readers — no finding** in the inspected coefficient p-value path, linearized same-design contrasts, effect-curve grid reference, one-term heterogeneity test, or minimum-reference rule across repeats. The score assessment refuses both requested variance options before fitting.
- **Point estimates — no finding** of a changed estimating equation in the reviewed diff. I found no additional double application of the correction on the ordinary linearized path.

## Could not check

I performed a read-only source review and short standard-library numerical calculations. I did not run the library, tests or studies. I could not empirically verify coverage, runtime behavior of the extreme-scale examples, serialization round trips, or numerical equality across all longitudinal and repeated-fit routes. I also could not establish an end-to-end natural example of unnecessary dense widening beyond the refit and cancellation failures above.

I excluded the unfinished section 5 study and its associated evidence and grid rows from the findings.