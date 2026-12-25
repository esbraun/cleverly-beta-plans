_Independent review, 2026-12-25 (UTC). Row X327, cleverly-tmle 36006ebb...f94d0682. The text below is unedited._

# Verdict — Request changes

**7 blockers · 3 major · 1 minor**

The weighted correction has a sound algebraic core. I found failures in its numerical implementation, in the handling of degenerate outcomes and derived estimates, and in the evidence intended to validate it.

## Blockers

### 1. The cluster correction can discard an entire identified coefficient

**`src/cleverly/longitudinal/_structural_leverage.py:321–326`**, `src/cleverly/inference/_projection_leverage.py:1107–1126`

**Input.** Two orthogonal, balanced treatment designs, with residual standard deviations 1 and \(10^{-6}\), independent residuals between nodes, and equal-sized clusters with balanced designs. This can arise when the later history predicts the outcome much better than the earlier history.

**Why it fails.** The row implementation standardizes the residual covariance by node. The cluster implementation passes the unstandardized score covariance to `_unit_roots`, which drops fitted eigenvalues below \(10^{-10}\) times the largest working eigenvalue of the cluster.

With 100 identical balanced clusters of four rows, in the orthonormal basis the diagonal example gives

\[
V_g=4\,\mathrm{diag}(1,10^{-12}),\qquad F_g=0.99V_g.
\]

The second fitted eigenvalue is \(3.96\times10^{-12}\), below the cutoff \(4\times10^{-10}\). Its correction becomes zero. The caller discards the two matrices reporting the lost variance. The final `read` mask cannot restore it.

The largest leverage is only .01. No sole-unit refusal applies. The resulting SE can be zero for an identified coefficient with positive variance.

The exact-variance tests use well-scaled covariances and miss this.

**Confidence:** High.

**Smallest fix.** Standardize the cluster calculation by node, transforming the pull, covariance and scores consistently. Transform back afterwards. Check any remaining discarded variance, and add a test with widely differing residual scales, including singleton clusters.

### 2. Perfectly fitted constant cells can receive ordinary zero-width intervals

**`src/cleverly/longitudinal/structural.py:1139–1152`**, `src/cleverly/longitudinal/_structural_leverage.py:438–440`

**Input.** A balanced two-node factorial design with binary outcome \(Y=A_2\), no predictive baseline variables, intercept-only blips, and nuisance predictions equal to the balanced conditional means. The same example works directly at the estimating-equation level with exactly represented halves.

**Why it fails.** The fitted second blip is 1 and the residuals are zero. All of the second-node treatment cells have constant outcomes. The scan can correctly flag every row, but then:

- The working variance shares are all zero.
- `deciding_clusters_df` returns infinity.
- `events_behind` returns infinity.
- `silent` stays zero because `total > 0` is false.

Consequently, `_sized` has no reason to withhold the coefficient. The corrected curve is zero and the estimate can report an interval of `[1, 1]`.

This is also discontinuous. Tiny numerical residuals can activate the silent-share rule and withhold the same estimate.

`tests/unit/test_structural_few_rows.py:402` explicitly accepts the no-share behavior of the events helper, but there is no corresponding end-to-end test distinguishing a degenerate outcome from a genuinely zero functional.

**Confidence:** High for the equations and reference logic. Exact floating-point cancellation in a particular public GLM fit remains unverified.

**Smallest fix.** When estimated working variance vanishes, separately check whether a nonzero coefficient loading reaches constant-outcome directions. Preserve the exemption for an algebraically zero contrast. Test both cases.

### 3. `check_model()` accepts withheld contrasts on its additional splits

**`src/cleverly/longitudinal/structural.py:5266–5279,5298–5331`**

**Input.** A single cross-fitted result whose tested regimen contrast is shown on the original split, but withheld on one additional split because its deciding count or event share crosses a threshold.

**Why it fails.** The initial status check reads the original report. Inside the additional-split loop, the code checks only the nonparametric estimate's status. It unconditionally takes the structural refit's point estimate and `pure_curves`.

A withheld structural contrast therefore enters both the averaged difference and its covariance. The function can return a Wald statistic and p-value despite the newly documented exclusion of withheld inputs.

The new test at `tests/unit/test_structural_few_rows.py:660` exercises only the original report.

**Confidence:** High.

**Smallest fix.** Check `structural_fit.estimates[name].supplies_inference` inside the split loop, identify the offending split and status in the refusal, and test a withheld second split with the original fit still shown.

### 4. Singleton cluster IDs change the interval of a derived estimate

**`src/cleverly/longitudinal/structural.py:5134–5140`**, `src/cleverly/inference/influence.py:963–974,2866–2884`

**Input.** The existing Gaussian singleton-cluster fixture at `tests/unit/test_structural_deciding_clusters.py:539`, with eight thin rows. Calculate the identity contrast of the modifier, or a difference of levels that gives a thin named regimen contrast.

**Why it fails.** The named estimate correctly receives `deciding_df` in this case. For a derived estimate, `_cluster_reference(self.data)` is nevertheless non-null whenever an ID column was supplied. The code inserts the deciding count into this reference, then asks it for `reference_df`.

That method returns the deciding df when fewer than 40 units decide the estimate. Consequently, the `reference_df is not None` branch is taken even though `clustered` is false.

This changes the actual inference:

- The original estimate can use the skew-widened interval with a capped curve df.
- Its identity contrast gets a symmetric clustered t interval.
- On a binary outcome, it can also lose a smaller curve-based df.

The singleton test compares named estimates only. It never calls `contrast()`.

**Confidence:** High.

**Smallest fix.** Branch on `_is_clustered(self.data)` before constructing the derived cluster reference. For singleton IDs, use the same row-based treatment as the named estimate, accounting separately for any existing whole-fit reference. Compare intervals, tests, p-values and both df fields in the regression test.

### 5. The cancellation rule erases real, estimable contrasts

**`src/cleverly/longitudinal/structural.py:3412–3416`**, `src/cleverly/inference/results.py:1072–1074`, `src/cleverly/inference/cluster.py:188`

**Input.** A continuous-dose node with a well-estimated nonzero linear blip. Specify two permissible interior static doses of 0.5 and 0.5000000001, with identical assignments at the other nodes.

**Why it fails.** For an intercept-only dose blip, the contrast and its curve are exactly

\[
\Delta=10^{-10}\hat\psi,\qquad IC_\Delta=10^{-10}IC_\psi.
\]

The absolute-term bound for the named contrast contains at least

\[
(0.5+0.5000000001)|IC_\psi|.
\]

The new clearing tolerance is \(10^{-9}\) times that bound. Every real contribution to the contrast can therefore be cleared. The point estimate remains nonzero while both the reported and first-order curves become zero.

The same problem applies to user-supplied smooth contrasts with nearly cancelling gradients, even when the user supplies an exact gradient. Rescaling the resulting contrast cannot recover the lost uncertainty.

The tests of a small real entry in `carrying_rows` exercise a different threshold and provide no protection here.

**Confidence:** High.

**Smallest fix.** Form regimen differences from differences of loadings before multiplying by curves. Restrict clearing to cancellations established by the design, or to a numerical error bound. Add a scale-equivariance test comparing a close-dose contrast with the corresponding multiple of the dose coefficient.

### 6. The claimed exact degrees of freedom are false under unequal weights, even for one direction

**`docs/technical-reference/structural-dynamic-effects.md:301–313,346–349`**, `src/cleverly/inference/cluster.py:2558–2575`

**Input.** One scalar residualized treatment column of constant absolute magnitude, independent unit-variance Gaussian errors, and weights \((1,1,1,2)\). Signs of the column can be absorbed into the errors.

**Independent calculation.** The leverage shares are \(h=(1,1,1,2)/5\). The normalized variance shares are \(p=(1,1,1,4)/7\). These are different.

Writing \(q=\sum h_i^2=.28\), the fitted residual variances are

\[
v_i=1-2h_i+q=(.88,.88,.88,.48).
\]

The new scalar correction correctly divides each fitted residual by \(\sqrt{v_i}\). For the corrected sum of squares, however, the actual Gaussian moment-matched df is

\[
d_{\rm exact}^{-1}
=\sum_{i,j}p_i p_j
\frac{(\mathbf1_{i=j}-h_i-h_j+q)^2}{v_i v_j}.
\]

I obtained the following using standard-library Python.

| Weights | Implemented df | Exact df |
|---|---:|---:|
| 1, 1, 1, 2 | 2.00000 | 1.96552 |
| Eleven 1s and one 4 | 2.54135 | 2.47374 |
| Twenty 1s and one 3 | 7.84000 | 7.78246 |

The existing formula assumes that the fitted pull equals the variance share. The whole reason for introducing the new weighted root is that this equality can fail. It also fails in the df derivation.

This does not establish that the approximate df gives poor coverage. It invalidates the stated one-direction exactness and the unrestricted moment-match claim.

**Confidence:** High.

**Smallest fix.** Describe the df as an approximation under unequal weights, state the condition for exactness, and add the weighted scalar calculation to the tests. If exact matching is required, use the actual fitted-score cross-covariances.

### 7. The study's `former` control does not implement the former estimator

**`tests/studies/snmm_few_rows.py:486–511`**, `tests/unit/test_snmm_few_rows_design.py:230–251`

**Input.** Any two-node fit with a nonzero off-diagonal pull, including the `weighted12` first-blip control.

**Why it fails.** I compared this implementation with `_structural_leverage.py` at `36006ebb`.

The former implementation solved an upper-triangular inverse square root, retaining the effect of the later residual on the earlier corrected score. The new study control divides residuals independently by their diagonal factors. Its unweighted branch simply keeps the **new** curve.

For example, take the old row matrix

\[
I-H=\begin{pmatrix}.9&-.1\\0&.8\end{pmatrix}.
\]

Its inverse square root has an upper-right entry of approximately .064. The study's independent divisions give exactly zero there. A residual vector \((0,1)\) exposes the difference immediately.

The tests assert that the unweighted former variance equals today's variance and that the weighted approximation is shorter on average. Both can pass while the former implementation is wrong.

That matters because the control gate is presented as evidence that the change repairs an observed failure of the earlier rule.

**Confidence:** High.

**Smallest fix.** Reproduce the old triangular root in a study-only helper, for both weighted and unweighted samples. Test it against a frozen nonzero-cross-block example. If the intended control is a diagonal approximation, rename it and narrow the evidence claim.

## Major

### 8. The silent-cell decision gate can pass without observing a single positive case

**`tests/studies/snmm_few_rows.py:571–588,654–660`**

**Input.** In `silent_continuous`, suppose a regression defect causes every constant thin-cell sample to raise a classified singular-information or separation refusal. The varying samples return and show their intervals.

**Why it fails.** Refused samples never enter `constant`, `returned` or `mismatched`. Classified refusals incur no gate penalty. The study keeps drawing until it has the requested shown fits.

The resulting decision mismatch is zero. The refusal gate passes. This cell has no coverage or former-control gate. It can therefore pass with **zero observations of the behavior it is supposed to validate**.

The same weakness applies to a change in the law that stops generating constant cells. The synthetic gate tests do not require either outcome class to be represented.

**Confidence:** High.

**Smallest fix.** Require a prespecified minimum number of returned constant and varying cases per decision target. Count attempted constant cases before fitting and report their refusal rate separately. Add a mutation that refuses every constant sample.

### 9. A dense derived blip retains the sparse label of its inputs

**`src/cleverly/inference/results.py:959–963,1112–1119`**, `src/cleverly/longitudinal/structural.py:1276–1282`

**Input.** A binary modifier with a thin but varying reference stratum and a large, well-populated other stratum. The intercept and interaction each receive `sparse_arm_plugin`. Their sum is the treatment effect in the large stratum.

**Why it fails.** `_status_before_deciding` restores the original design status only for `few_deciding_units_plugin`. An input carrying `sparse_arm_plugin` passes its status straight through.

The derived reference correctly calculates a dense count and returns no sparse note. That does not clear the inherited sparse status or its support explanation. The result can say that few rows decide an effect from which the thin stratum cancels algebraically.

The existing tests cover cancellation of withheld inputs and retention of a genuinely thin label. They miss cancellation of labelled inputs.

**Confidence:** High.

**Smallest fix.** Preserve the pre-label design status and recompute the SNMM-specific sparse label from the derived loading. Keep unrelated experimental restrictions. Test the sum alongside its dense direct parameterization, for rows and clusters.

### 10. The study measures joint availability while describing coverage of individual shown intervals

**`tests/studies/snmm_few_rows.py:38–47,577–593`**, `tests/studies/snmm_few_rows_properties.py:85–108`

**Input.** A weighted binary sample on which the first coefficient is shown and the modifier is withheld, or a cost sample on which the modifier and continuous-feature coefficient have different availability.

**Why it fails.** The decision counters correctly count the individual estimates. The coverage readings discard the entire returned sample whenever **any** requested estimate is withheld.

For target \(a\), this estimates

\[
P(\text{covers}_a\mid\text{shown}_a,\text{shown}_b)
\]

where the intended interpretation of shown coverage is generally \(P(\text{covers}_a\mid\text{shown}_a)\).

The distinction matters most for the weighted and rare-event laws, where the withholding decision depends on outcomes and leverage. Joint selection can preferentially exclude difficult samples from a target that would still have been reported to users.

The design test at `test_snmm_few_rows_design.py:254–288` makes both targets fail together, so it cannot detect this discrepancy.

**Confidence:** High on the selection difference. Its numerical size is unknown without the pilot.

**Smallest fix.** Record coverage on every returned attempt for each individually shown estimate, alongside any joint-availability reading needed for paired comparisons. Add a case with discordant withholding.

## Minor

### 11. Several documentation statements omit material conditions

**`docs/technical-reference/structural-dynamic-effects.md:244–249,288–289,324–329`**

Three statements are too broad.

- The exact expectation concerns the uncentered corrected score sum with the working covariance supplied. The actual independent-row variance uses centering and `ddof=1`. The existing test at `test_structural_leverage.py:319–326` explicitly demonstrates the difference. The plug-in residual covariance is also random.
- A fit-wide withholding status keeps the first-order curve. An estimate withheld individually by `_sized` retains the already corrected diagnostic curve.
- `band_reference="t"` does not restore a band over an estimate carrying clustered `reference_df`. `bars_default_band` bars it for either requested reference.

**Confidence:** High.

**Smallest fix.** State these qualifications explicitly and distinguish the diagnostic curve of a withheld parameter from that of an entirely withheld fit.

## Checks with no finding

| Check | Result |
|---|---|
| Stacked estimating equations | No finding. The backward solve, negative residual derivative, upper-triangular Jacobian, and later-stage blocks agree. |
| Weighted root algebra | No finding for nonsingular, retained directions with fixed working covariance. The two subtraction terms and the positive quadratic term have the right signs and normalization. |
| Weighted scalar correction | No finding. In the four-row calculation above, the corrected residual variances are each exactly one under the working model. |
| Ordinary cluster scaling | No finding in the centring-factor cancellation or the use of the cluster's summed pull. The numerical truncation issue is separate. |
| Estimated treatment models | No finding in the fixed-nuisance derivation. It does not account for the fitting leverage of the nuisance learners themselves. |
| Deciding-unit arithmetic | No finding in the implementation of the specified 3-unit refusal, rounded 40-unit switch, half-event rule, or 1% and 10% silent-share thresholds. |
| Empty discrete cells | No finding in the existing discrete identification and training-fold checks. The constant-outcome scan includes the reference design and excludes zero-weight rows. |
| Repeats and saved results | No finding in retaining each split's reference design, taking the smallest deciding df, propagating a withheld split, or storing the outcome codes and flags. |
| Ordinary inference readers | No finding of a second leverage correction in named blips, regimen means, covariance, ordinary pointwise tests, summary spread, or unclustered t-band calculation. |
| Model-check covariance | No finding in deliberately subtracting first-order curves on both sides of the model check. The additional-split status issue is separate. |
| Study truths and seed separation | No finding in the algebra of the declared treatment effects, the fixed rare-row construction, or the separation of declared, smoke and pilot seed roots. |
| Near-floor mutation | No finding. Clearing `deciding_df` for the uncorrected control is necessary and is implemented. |

## What I could not check

I reviewed the requested diff, rev-4 plan, scope, relevant source and tests. I used only short standard-library calculations. I did not modify files, run the suite or a study, or open the excluded review or progress files.

I could not establish empirical coverage, the frequency of the numerical edge cases, the joint probability of passing the study gates, or the actual movement of earlier study verdicts. The plan explicitly reports exploratory measurements used to choose thresholds and laws. The separate evidence seeds support an independent future evaluation, but the diff alone cannot establish the chronology of those choices or that every exploratory draw was excluded.

The known pending study, registration, evidence-page, import, support-row and formatting work is excluded from the finding counts.