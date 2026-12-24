_Codex cross-review, 2026-12-23. Row X313, commits `b6a1b230...837c7446`. Model gpt-6.3-astra, medium effort, 3.8 minutes. The text below is unedited._

# Verdict: Changes required

**4 blockers · 5 major · 1 minor**

The clustered correction removes the intended discontinuity in the main calculation. Two fold-evaluated paths use the wrong inputs, repeated splits can lose a required label, and the evidence integration is incomplete.

## Blockers

### 1. Fold-evaluated PAF uses the pooled outcome risk

`src/cleverly/estimators/_arm_leverage.py:433,460`  
`src/cleverly/targets/builtin.py:667–687`

**Input:** A clustered, fold-evaluated TMLE with complete binary outcomes and two equally sized validation folds whose observed risks are 0.2 and 0.8.

The fitted population attributable fraction averages the fold-specific fractions. The reference-arm residual consequently has slopes −5 and −1.25 in the two folds. `arm_counts` computes the natural-course risk once over the full sample and assigns both folds slope −2.

The residual contribution to the variance is therefore misallocated between the arm and plug-in components. Its squared coefficient in the first fold is 4 instead of 25. This affects both the multiplier and the degrees of freedom.

The nonlinear-target refusal at `tmle.py:4588` includes RR and OR but permits PAF. The dense fitted-estimate tests at `test_clustered_leverage.py:366–370` omit fold-evaluated PAF.

**Confidence:** High.  
**Smallest fix:** Carry the fold-specific PAF slopes into the residual totals and working covariance. Add a dense test with unequal observed risks. Alternatively, refuse this composition until its correction is implemented.

### 2. Known-score ATT and ATC use the wrong fold scales in the covariance

`src/cleverly/inference/influence.py:3675–3676`  
`src/cleverly/inference/cluster.py:1134–1155`

**Input:** A fold-evaluated known-score ATT with two folds of three equal clusters each, equal treated counts per cluster, and declared treatment probabilities 0.2 in one fold and 0.6 in the other.

The residual totals correctly divide by observed treated mass. The code then replaces the arm's averaging shares with the declared propensity's centring shares. `ClusterForm` reconstructs the covariance scales from those replacement shares.

For the flat treated arm, the correct fold scales are `(1, 1)`. The reconstructed scales are `(2, 2/3)`. With uniform treated residual shares, the arm's level becomes

\[
\frac{2^2+(2/3)^2}{2}=\frac{20}{9}
\]

instead of 1. The arm-only moment df becomes approximately 2.44 instead of 4.

`test_clustered_leverage.py:393–431` checks the stored totals but stops before checking the covariance. The dense helper at line 289 also reads the centring scale for this calculation.

**Confidence:** High.  
**Smallest fix:** Store the residual averaging scales separately from centring shares. Use the former for \(D_c\) and the latter for \(H\). Extend the existing known-score test through the factor and both df calculations.

### 3. Repeated splits can discard the count-floor label

`src/cleverly/inference/influence.py:3616–3624`  
`src/cleverly/estimators/_arm_leverage.py:1077–1084`

**Input:** A repeated clustered arm estimate with adequate row counts in every draw. One draw has a cluster leverage count of 1.8 and a small residual contribution relative to its plug-in contribution. Another has count 2.5 and a larger residual contribution.

The combined record retains only the arms of the draw with the largest multiplier. `record.concentrated` subsequently examines those retained arms alone.

For example, a concentrated arm with factor 2 and residual variance equal to 1% of base variance produces multiplier 1.01. A nonconcentrated arm with factor 1.5 and residual variance equal to 80% of base produces 1.40. The latter wins, erasing the first draw's concentration.

The minimum row count remains adequate, so neither label condition fires. A fit eligible for a supported classification can retain that classification, including downstream copies and ratios.

The repeated test at `test_clustered_leverage.py:633–647` checks the maximum multiplier and minimum df but omits this independent label condition.

**Confidence:** High.  
**Smallest fix:** Aggregate concentration independently across draws and retain the smallest leverage count for the explanatory note. Test a concentrated draw whose multiplier loses.

### 4. The new evidence is unregistered and the replacement sparse-arm study cannot run

`tests/studies/evidence/registry.py:801–805,959–964`  
`tests/studies/sparse_arm_support.py:470–472,2707–2710`

**State:** The reviewed checkout.

The new study defines its record and commits its tables, but `registered()` neither imports nor returns `clustered-arm-reference`. Its declared evidence page is absent. Consequently the registered evidence machinery cannot enforce its verdict.

The sparse-arm revision also retains `PENDING["ct_label"]`. The ordinary registered run exits unconditionally, although plan §9 records acceptance of that exact decision and the inputs already contain the 40,000-fit reference shares.

The roadmap removes the clustered exception from F45 while F44 still describes the old failed evidence. The change contains no replacement sparse-arm run. The existing red-cell ledger still lists 109 `X313-few-cluster-width` cells.

**Confidence:** High.  
**Smallest fix:** Register the new study, publish its actual verdict and diagnosis, remove the resolved run guard, and complete the revised sparse-arm evidence and ledger updates before closing the exception. Keep unfinished reruns explicitly pending.

## Major

### 5. The stated Bell–McCaffrey match is for a different variance when the bound binds

`docs/technical-reference/inference.md:607–626`  
`src/cleverly/inference/cluster.py:1160–1185,1206–1230`

**Input:** Two residual components that substantially cancel in the reported curve, such as an ATT-minus-ATE contrast.

The reported variance is the minimum of two quadratic forms. `_moment_df` computes moments of the first, unbounded form. The minimum is generally not a quadratic form and does not have those moments.

For example, take residual terms 1 and −0.9, both factors 2, and no plug-in term. Omitting the common divisor, the base is 0.01, the additive variance is 1.82, and the reported variance is 0.02. The df calculation still uses the additive form.

The plan acknowledges that the bound does not enter the df. Its claim that the calculation matches the reported variance nevertheless survives in the implementation and documentation. The dense test reproduces the same approximation.

**Confidence:** High.  
**Smallest fix:** Describe \(d_1\) as a working moment match to the unbounded form. State the additional approximation when the bound binds and the missing cross-arm covariance assumption for overlapping inputs. Add a binding-bound witness that distinguishes the two forms.

### 6. The covariance derivation lacks conditions required for exactness

`docs/technical-reference/inference.md:592–606`  
`src/cleverly/inference/cluster.py:1059–1072`

**Input:** Logistic targeting with heterogeneous fitted outcome probabilities, or a calibrated variance propensity different from the propensity used for targeting.

The claimed residual projection

\[
R_g=U_g-\ell_g\sum_h U_h
\]

is exact for the corresponding linear weighted least-squares projection. For a logistic fluctuation, its linearization also contains the fitted Bernoulli derivative \(Q_i(1-Q_i)\). Even with equal clever covariates, fitted risks 0.1 and 0.5 give derivative shares approximately 0.265 and 0.735, whereas the implemented leverage shares are 0.5 and 0.5.

A different propensity in the reported curve further breaks the exact projection identity. The test helper at `test_clustered_leverage.py:230–241` explicitly accommodates a nonzero residual mean from this difference.

Independent homoskedastic errors alone do not establish the stated identity for every estimator to which the correction is applied.

**Confidence:** High.  
**Smallest fix:** State the fixed-design linear projection assumptions, the normal working law for the moment match, and which targeting and calibration routes use these as approximations. Preserve the empirical evidence separately.

### 7. The sparse-arm exact-label gate skips outranked fits

`tests/studies/sparse_arm_support.py:1158–1176,1883–1891,2019–2027,2161–2167`

**Input:** A fit carrying `few_cluster_plugin` that also falls below the sparse-arm count floor, with the sparse explanatory note accidentally removed.

`label_exact` excludes every outranked fit. The safety check accepts the higher-priority status alone. The share calculation counts every outranked fit as labelled, whether or not the sparse rule actually applied.

Thus removing the sparse note from an outranked fit can leave both gates unchanged. Conversely, an outranked fit above both sparse floors is counted as sparse in the share comparison.

The new clustered-reference study already implements the stronger check in `clustered_arm_reference.py:538–542`, inspecting the shipped status and note. The sparse-arm replacement does not use it.

**Confidence:** High.  
**Smallest fix:** Store the actual sparse status-or-note reading separately from precedence. Compare it with the independently reconstructed condition on every inferential fit and use that reading for the share. Add a mutation removing only the outranked note.

### 8. The arm-mean coverage gate treats paired estimates as independent trials

`tests/studies/sparse_arm_support.py:735–739,1540–1545,2135–2150`

**Input:** A `ct_equal100` replicate whose treated and control means both enter the same count bin.

The arm group concatenates EY1 and EY0 coverage indicators and applies a binomial Clopper–Pearson interval. Both indicators arise from the same fitted propensity, sample, clusters and outcome regression. Their independence is unestablished.

For a boundary illustration, 100 independent fits with perfectly correlated successful arm indicators give 100 independent successes. The 99% two-sided lower endpoint is \(0.005^{1/100}=0.9484\). Counting the two indicators separately gives \(0.005^{1/200}=0.9739\).

The difference can change a gate verdict. The pooled calculation also allows a stronger arm to conceal a weaker one.

**Confidence:** High on the invalid independence assumption, medium on its numerical effect in this law.  
**Smallest fix:** Gate each arm separately, as the clustered-reference study does, or construct the pooled interval by resampling whole replicates and preserving paired membership.

### 9. The carried-evidence proof accepts different runtimes

`tests/studies/sparse_arm_support.py:1711–1726,2069–2078`  
`tests/unit/test_sparse_arm_support.py:569–582`

**Input:** A carried cell whose original Python or numerical-library version differs from the refit's version, with numerical differences below tolerance.

Plan §5.2 requires the refits to use the versions recorded by the committed units. The proof records `runtime_differs` but omits it from `pass`. It also overwrites `runtime` for each selected unit, so earlier discrepancies can disappear.

The unit test deliberately sets the stored Python version to `"x"` and requires a passing proof.

This permits acceptance without satisfying the declared carry-forward condition.

**Confidence:** High.  
**Smallest fix:** Check runtime provenance for every selected unit and fail the carry proof on a mismatch, or explicitly amend the carry criterion before relying on the proof. Reverse the corresponding test expectation if retaining the plan's criterion.

## Minor

### 10. The roadmap gives the wrong count-floor condition

`docs/roadmap.md:2931–2934`

**Input:** Independent rows with variance shares \((0.6,0.2,0.2)\) and unit observation weights.

One row holds more than half the variance, but

\[
A=B=0.44,\qquad 1-2A+B=0.56.
\]

The concentration rule does not fire. The arm factor is \(1.44/0.56=2.5714\), rather than 3.

A majority share is necessary for the concentration condition, but insufficient. The roadmap states the implication in the opposite direction.

**Confidence:** High.  
**Smallest fix:** State the actual inequality, optionally followed by its implication that one row holds more than half the variance share.

## Checked and found sound

- **Estimands and point estimates — no finding.** The changed correction operates downstream of the point estimates.
- **Balanced clustered variance — no finding.** Equal shares give level 1. An arm occupying half of \(J\) equal clusters gives factor \((J-1)/(J-2)\).
- **Dense trace algebra — no finding** under the specified linear working covariance and before the variance bound. The cross-block terms and the \(2K-2\) versus \(2K-1\) distinction are correct.
- **Ordinary stacked residual scaling — no finding.** Outcome range, treatment-arm denominators, PAR sign, stacked PAF slope, RR and OR gradients, and stratum masks agree with the corresponding curves.
- **Critical values and count-floor continuity — no finding** for the ordinary clustered path. The Student quantile, lower df bound and continuous factor cap are consistent with the intended rule.
- **Repeated contrast arithmetic — no finding** for the tested complete records. Removing each draw's correction before median aggregation and applying the combined correction once is sound.
- **Registered-ratio identity checks — no finding** in the examined native-versus-derived comparisons and split-configuration restrictions, subject to finding 3.
- **Committed clustered-reference results — no finding** beyond the predeclared exception. `gates.csv:126` reports the sole failed gate, `site24` ATT below the floor. `counts.csv:121–123` shows coverage 0.9105 below 1.3 and a lower endpoint of 0.9629 in \([1.3,2)\), consistent with the stated diagnosis.
- **Jackknife, replicate variance and zero-strength sensitivity checks — no finding** in the inspected paths.

## Could not verify

- Numerical execution of tests, studies, serialization, plots or summaries. This review was read-only and used hand calculations.
- Independent regeneration of the committed Monte Carlo tables from replicate data.
- The replacement sparse-arm verdict, the 39-cell carry proof, and the planned reruns or paired probes of existing studies. Their completed evidence is absent from the requested change.
- External pilot results or prior reviews. I used only the two permitted intent files and the local library worktree.