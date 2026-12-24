_Codex cross-review, 2026-12-23. Row X319, commits `ecf4ec94ed9e...f419db36a7e8`. Model gpt-6.3-astra, medium effort, 6.0 minutes. The text below is unedited._

**Verdict — Request changes.** The correction has a sound core, but the reported inference and its evidence do not establish all the claims made for it.

**2 blockers · 4 major · 1 minor**

## Findings

### 1. Blocker — An empty treatment cell can retain a supported interval

`src/cleverly/inference/influence.py:6395` · `src/cleverly/estimators/tmle.py:5424` · `docs/technical-reference/inference.md:716`

**Input.** A difference projection on `(1, V)` with 2,000 observations, 60 with binary modifier `V=1`, all 60 treated. Both treatment arms are well populated overall. Consider a declared mechanism with treatment probability 0.95 in that subgroup and 0.5 elsewhere, and approximately constant outcome variance.

**Failure.** The fluctuation uses a signed contrast column. Within `V=1`, all 60 observed rows contribute to that column, despite there being no observed controls. Its pull matrix retains full rank. With equal contributions within the subgroup, its deciding count is approximately 60, above both the sparse-label floor and the t-reference threshold.

The arm-count check reads the whole treatment arm. Neither check detects the missing subgroup control. An otherwise eligible `T49.known` configuration can therefore retain its ordinary Wald support while the control prediction in that subgroup is entirely extrapolated.

The plan and documentation explicitly claim that such estimates carry the label. The empty-cell test at `tests/unit/test_projection_deciding_units.py:231` exercises an MSM with separate arm columns. That design loses rank in this example. The conditional projection does not.

**Confidence — High.**

**Smallest fix.** Add an arm-specific overlap check for saturated modifier cells, propagate its result to coefficients and combinations that read those cells, and add the same empty-arm witness to the conditional-projection tests. Narrow the general documentation claim until more general bases have an equivalent check.

### 2. Blocker — The joint test simulates a different residual-making operation from the fitted one

`src/cleverly/inference/_joint_reference.py:115` · `src/cleverly/effect_curves.py:391` · `tests/unit/test_joint_reference.py:70`

**Input.** A saturated three-level modifier, four independent observations per level, equal weights, constant Gaussian working variance. Fit an intercept and two nonconstant terms. Test the two nonconstant terms.

**Failure.** The fitted scores have been residualized against all three columns. The reference draws residualize against only the two tested directions. The intercept's contribution to the residual maker disappears.

This matters even under the stated working covariance. For the normalized contrast between the first two levels, the actual corrected sum of squares under the full fit has distribution

\[
S_{11}=\frac{\chi^2_6}{6},
\qquad \operatorname{Var}(S_{11})=\frac13.
\]

With only the two contrast directions removed, the common group-mean direction survives. The simulated reference gives

\[
S_{11}^{\rm sim}
=\frac{\chi^2_6+(2/3)\chi^2_1}{2(4-2/3)},
\qquad \operatorname{Var}(S_{11}^{\rm sim})=0.29.
\]

The two chi-squares in the numerator are independent. The reference understates this component's variability by 13%.

The new size tests construct the residual maker from exactly the columns they test. They cannot detect this discrepancy. The public route explicitly removes the intercept before invoking the reference.

This also affects the claim at `docs/technical-reference/inference.md:739` that the test reads the statistic's own law under the working covariance.

**Confidence — High.**

**Smallest fix.** Simulate the full solved score space, apply its residual maker and correction, then select the tested combinations. Add a finite-design test with an intercept fitted and excluded from the hypothesis. Where the multiple-piece approximation remains, describe and validate it as an approximation.

### 3. Major — Exact unbiasedness does not extend to the variance actually reported

`src/cleverly/inference/_projection_leverage.py:1175` · `src/cleverly/inference/cluster.py:399` · `tests/unit/test_projection_leverage.py:115`

**Input.** An unclustered, equal-weight, intercept-only score piece on \(n\) independent homoskedastic rows.

**Failure.** The correction multiplies the fitted residuals by \(\sqrt{n/(n-1)}\). Their corrected sum of squares has expectation \(n\sigma^2\), as derived. The reported centered variance then divides by \(n(n-1)\).

Consequently,

\[
E[\widehat{\operatorname{Var}}(\bar Y)]
=\frac{\sigma^2}{n-1},
\qquad
\operatorname{Var}(\bar Y)=\frac{\sigma^2}{n}.
\]

At 12 rows this is a variance ratio of 1.091 and an SE ratio of 1.044. The clustered case also retains a recentering term when the corrected scores no longer sum to zero.

The exact-law test checks the uncentered sum of squares. The cluster test separately checks the implementation's recentering algebra. Neither establishes unbiasedness of the reported variance. Indeed, `tests/unit/test_projection_deciding_units.py:327` explicitly expects a difference between independent rows and singleton clusters.

**Confidence — High.**

**Smallest fix.** Either derive the correction for the actual variance operator or limit the exactness claim to the uncentered score sum of squares. Add an expectation check through the production variance operator, including unequal cluster masses.

### 4. Major — A dense contrast of withheld coefficients is incorrectly withheld on few-cluster fits

`src/cleverly/inference/results.py:941-947`

**Input.** Twenty-four equally sized clusters. A modifier's reference level occurs in one cluster. Code the modifier as \(U=1-2V\), so both the intercept and slope read the lone level. Their sum gives the dense level.

**Failure.** Both inputs carry `few_deciding_units_plugin` and a non-null design df, ordinarily 22. `_status_before_deciding` returns the withheld status whenever every selected input is withheld and any design df is present.

`_decided` then skips `derived_deciding` because the inherited status supplies no inference. The contrast never gets its own count. The equivalent curve point takes its own combination and can report an interval.

The existing turned-coding test at `tests/unit/test_projection_deciding_units.py:185` uses 100 clusters, where `design_df` is absent. It misses this branch.

**Confidence — High.**

**Smallest fix.** Preserve the underlying fit-level status independently of the coefficient-specific withholding. Restore that status before checking the combination, including when the design has finite df. Extend the turned-coding test to 24 clusters and compare the contrast with its curve point.

### 5. Major — Repeated longitudinal fits can reject legitimate differences in sparse-count reason text

`src/cleverly/longitudinal/estimator.py:6451` · `src/cleverly/inference/influence.py:4826` · `src/cleverly/inference/influence.py:4986`

**Input.** A repeated cross-fitted longitudinal MSM with an unsolved-score condition and a coefficient whose deciding row counts are, for example, 11, 13 and 15 across the three splits.

**Failure.** `_with_score_verdict` applies `label_sparse_rows` to each draw separately. Its reason contains the draw-specific count. All three estimates have the same sparse status and all three have a t reference.

The subsequent reconciliation handles different statuses and mixed normal/t references. It leaves these three different support records untouched. `median_estimates` compares the complete records and raises `ValueError` because their reasons differ.

The test at `tests/unit/test_projection_deciding_outputs.py:412` passes an empty tuple of repeats. It checks the unprojected copy alone.

**Confidence — High.**

**Smallest fix.** Reconcile count-dependent support records using the smallest deciding count before comparing support records across repeats. Preserve the check for genuinely different configurations. Add a three-draw unsolved-score witness with distinct sparse counts.

### 6. Major — The stated condition for ignoring interaction between fluctuations and projections is insufficient

`docs/technical-reference/inference.md:725-726` · `src/cleverly/inference/influence.py:6394-6413` · `plan.md`, §2, “Nodes do not mix, to first order”

**Input.** A linear difference projection with basis \((1,V)\), \(V\in\{-1,0,1\}\), and treatment probabilities \(0.5,0.2,0.5\), respectively. The propensity depends entirely on the modifier.

**Failure.** Under the linear fluctuation, an intercept update moves the counterfactual difference proportionally to

\[
\frac1{g(V)(1-g(V))}=(4,6.25,4).
\]

This vector is outside the span of \((1,V)\). With equal masses, its projection is the constant 4.75, leaving residual movement \((-0.75,1.5,-0.75)\).

The projection therefore does not absorb the fluctuation, even though the propensity depends on the modifiers alone. The same issue arises for nonconstant link derivatives and sequential designs that do not contain the next node's update.

The separate pull tests verify the individual derivatives. They do not test the omitted cross-piece movement.

**Confidence — High.**

**Smallest fix.** State the actual span-containment condition. Add this three-point counterexample as a nonzero witness and qualify the exactness of the combined correction wherever that condition fails.

### 7. Minor — The dense-width acceptance test permits three times the planned tolerance

`tests/unit/test_projection_deciding_units.py:99-104`

**Input.** A change that increases the dense intercept's SE by 1.2% while preserving the thin coefficient's improvement and every point estimate.

**Failure.** The test passes because it allows a 1.5% change. Section 4 of the plan specifies less than 0.5%. The test also compares SEs, although the acceptance criterion concerns interval width, which can change separately through the critical value.

**Confidence — High.**

**Smallest fix.** Compare actual interval widths against the first-order control at the planned 0.5% tolerance, using a sufficiently dense witness.

## Checked and found sound

- **Estimands and signs — no finding.** The difference and log-ratio projection signs, working-model Jacobians, and subtraction of the DR-TMLE reduced corrections agree with their first-order formulas.
- **Matrix correction — no finding** for fixed working covariance on the estimable score space. The principal-root identity and its behavior under invertible recoding follow from the stated algebra.
- **Weights and masks — no finding** in the observed-outcome mask, weighted fluctuation form, stratum embedding, longitudinal node weights, hazard event covariance and tuner-term separation examined.
- **Scalar reference thresholds — no finding.** The below-three refusal, rounded switch at 40, cross-fitted floor of 24 and in-sample rounded floor of 40 follow the declared rules.
- **Joint-test numerical safeguards — no finding** in the scaled resolution calculation, empirical Bernstein formula, five-look allocation, stopping-rule margin and separate design-df Hotelling floor.
- **Support propagation — no additional finding** in the ordinary coefficient stamps, stored experimental copies, deciding-t band refusal, pointwise curve withholding, score-assessment demotion and plotting paths examined.
- **Existing exclusions — no finding.** Replicate-weight inference, cluster jackknife and the headline fold-evaluated projection refusal remain separate.

## Could not check

- Empirical coverage, type-I error, pilot results, study sizing or the eventual registered evidence. The new study's absence was accepted.
- Runtime behavior, numerical tolerances across platforms, rendered plots and notebook outputs. No tests or studies were run.
- Exhaustive behavior of every estimator composition and serialization route. The findings above come from static tracing and hand calculations.

Only the local worktree, the specified three-dot change, and the two permitted plan files were used. No files were changed.