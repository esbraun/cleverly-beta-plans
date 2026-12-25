_Independent review, second pass, 2026-12-25 (UTC). Row X319, cleverly-tmle fixes in f419db36...b5268477. The text below is unedited._

**Verdict — Changes required.** The fixes close the original intercept omission and repeated-score crash, but leave ways to report unjustified inference and introduce a false separation decision.

**Counts — 5 blockers, 4 majors, 1 minor.**

The numerical counterexamples below are analytical constructions. I did not run the library or its test suites.

## Blockers

### 1. The 1% rule can admit an arbitrarily misleading interval

`src/cleverly/inference/_projection_leverage.py:487–490, 523–525, 1324–1325`  
`docs/technical-reference/inference.md:697–704`

**Input.** A saturated difference projection with basis `(1, V − 0.09)`, binary `V`, and no controls at `V=1`. Both arms at `V=0` and the treated arm at `V=1` have plentiful observations and varying outcomes.

The intercept is

\[
\beta_0=0.91\,\tau_0+0.09\,\tau_1.
\]

Its empty-cell share is

\[
\frac{0.09^2}{0.91^2+0.09^2}=0.00968668.
\]

It passes the check. The slope is withheld.

But the missing control mean contributes an **unknown error**, with no bound supplied by this calculation. Two outcome laws can give exactly the same observed data and differ by 0.8 in that missing binary mean. Their true intercepts then differ by 0.072. An interval narrower than that cannot cover both.

With continuous outcomes the discrepancy can be arbitrarily large. With binary outcomes, increasing the number of observed rows can make the interval arbitrarily narrow relative to the discrepancy. Conditional coverage can approach zero.

The same problem applies to a nonzero loading on a divergent logit coefficient, however small its squared share.

**Confidence:** High.

**Smallest fix:** Withhold any combination with a numerically nonzero loading on an unidentified or divergent direction. Reserve the 1% approximation for omitted *variance* contributions under a stated variance model. Add a centered-basis regression test.

### 2. A joint test can reconstruct the missing direction from two individually admissible slopes

`src/cleverly/effect_curves.py:285–294, 358–365, 388–399`  
`src/cleverly/inference/_projection_leverage.py:473–491`

**Input.** Three modifier patterns with contrast values \(a,b,c\), where the third lacks one treatment arm. Use a saturated basis whose fitted coefficients are

\[
\beta_0=a,\quad \beta_1=a-b,\quad
\beta_2=a-1.05b+0.05c.
\]

A concrete design has rows `(1,0,0)`, `(1,-1,0)`, `(1,-21,20)`.

The empty-cell shares of the tested slopes are zero and approximately 0.119%. Both pass. Yet

\[
20(\beta_2-\beta_1)=c-b,
\]

whose empty-cell share is 50%.

The joint Wald statistic tests the entire span of those slopes. Its inverse covariance can amplify exactly the direction that the scalar checks missed. Recoding the same hypothesis to test \(a-b,c-b\) instead causes refusal.

This defeats both the joint withholding claim and invariance to coding. The marginal covariance can be full rank throughout.

**Confidence:** High.

**Smallest fix:** Check the largest unestimable share over the tested subspace, using the generalized eigenvalues of the restricted numerator and denominator forms. Add both codings as paired tests.

### 3. Two bounded linear programs do not find every separable cell

`src/cleverly/inference/_projection_leverage.py:1499–1509, 1525–1556`  
`tests/unit/test_working_model_constant_cells.py:169–204, 237–245`

**Input.** Consider the following signed silent-cell rows in four free coordinates \(x,y,z,w\):

- \(0.5e_x,0.6e_x,0.7e_x\)
- \(0.7e_y,0.8e_y\)
- \(e_z,e_w\)
- \((-1,-1,-1,10^{-5})\)

They can be embedded in an intercept model by adding a varying cell at the origin, fixing the intercept direction to zero. Replicate the silent cells as needed.

Every listed cell is strictly separable. For example, in the original coordinates take \(w=10^4\) and \(x=y=z=0.02\).

After the implementation's column scaling, the norms of the first three columns are approximately 1.449, 1.459 and 1.414. The last signed constraint creates a small shared budget for positive movement in those coordinates.

The first LP maximizes total capped movement. Spending that budget on \(x\) moves three normalized rows, giving a larger return than spending it on \(y\) or \(z\). The second LP, restricted to the rows left behind, favors \(y\) over \(z\). Neither needs to move \(z\).

The code then treats the remaining stationary rows as mathematical equalities and removes directions from `free`. A strictly separable cell has been classified as inseparable even though both LPs succeeded.

The new close-groups test covers two competing groups. The per-cell oracle uses small random integer designs. Neither exercises this construction.

**Confidence:** High.

**Smallest fix:** Continue optimizing over the remaining stationary cells until no further positive movement is possible, with a certified feasibility or dual check before imposing equalities. Test three competing groups and compare against individual feasibility problems.

### 4. The identity-link separation rule withholds ordinary finite least-squares estimates

`src/cleverly/inference/_projection_leverage.py:1397–1405`  
`src/cleverly/longitudinal/msm.py:1294–1295`  
`src/cleverly/longitudinal/blip.py:903–914`  
`docs/technical-reference/inference.md:721–731`

**Input.** Equal-weight doses \(0,1,2,3\), basis `(1,dose)`, observed outcomes \(0,0,1,1\). Each dose can have many identical observations.

This is separated for logistic regression. The identity-link least-squares solution is nevertheless unique:

\[
\hat\beta=(-0.1,0.4),\qquad
\hat y=(-0.1,0.3,0.7,1.1).
\]

The residuals are \(0.1,-0.3,0.3,-0.1\). Their squared sum is 0.20 per copy of the four observations. They do not vanish.

The implementation receives no link argument and applies logistic separation whenever there are at most two observed outcome values. In this example it removes both directions. This includes the identity-only blip route.

The documentation's explicit justification that these residuals still show no variance under the identity link is false. The new `_by_dose` tests actually enforce the link-independent behavior.

**Confidence:** High.

**Smallest fix:** Pass the link and actual projection response into the decision. For identity, retain the check for genuinely independently fitted constant cells. Remove the logistic separation rule unless a separate derivation establishes the relevant zero-variance condition.

### 5. The standalone bootstrap summary republishes withheld inference

`src/cleverly/inference/results.py:2303–2309, 2626–2634`  
`src/cleverly/inference/_summaries.py:527–532, 559–568`  
`src/cleverly/inference/influence.py:522–525`  
`docs/technical-reference/inference.md:1377–1386`

**Input.** An ordinary point TMLE with `n_bootstrap` and a saturated projection slope withheld for an empty arm, with no cluster-floor or boundary-node condition.

The parent estimate's bootstrap is correctly treated as diagnostic by `bootstrap_is_diagnostic`. But `attach_bootstrap` sets the attached summary's `diagnostic` flag solely from the fit declaration and the boundary-node condition. Ordinary TMLE returns `False` for that declaration (`estimators/tmle.py:1966–1986`).

Consequently, `estimate.bootstrap.summary()` sees neither diagnostic flag and can print inferential spread and limits for a number the parent has withheld. The derived-bootstrap constructor has the analogous omission.

The documentation explicitly promises that the field is true in this situation.

**Confidence:** High.

**Smallest fix:** Include the final estimate's `supplies_inference` decision when constructing the attached bootstrap record, including derived records. Test the standalone summary, representation and parent summary together.

## Majors

### 6. Marginal stratified and fold-targeted tests still use the wrong residual maker

`src/cleverly/estimators/tmle.py:691–708, 11145–11163`  
`src/cleverly/inference/_projection_leverage.py:1112–1116, 1142–1159, 1168–1185, 1205`  
`src/cleverly/inference/_joint_reference.py:125–128, 187–210`

**Input.** A marginal difference projection with separately targeted strata, or a fold-targeted projection, with several thin factor levels.

The correction solves the fluctuation separately in each block. The joint reference retains the summed coefficient-level unit variances, losing which equations were fitted independently. Its simulated residual subtracts one common fitted total.

A simple Gaussian working-model example shows the difference. Take a factor level with two independent observations in each of four separately solved blocks. After the equal-weight leverage correction, the normalized sum of squared residuals has law

\[
\chi^2_4/4.
\]

Pooling all eight observations for the residual maker gives

\[
\chi^2_7/7.
\]

Both have expectation one. Their variances are 0.5 and 0.286. Including the intercept in the pooled calculation does not recover the three missing fitted directions.

`test_joint_reference.py:57–62` builds one global residual maker, and its factor mutation therefore misses this case. The conditional test within a single stratum is a different case and looks sound.

**Confidence:** High for the working-law discrepancy. The effect on actual TMLE rejection rates remains unmeasured.

**Smallest fix:** Retain the separately solved blocks for reference simulation, then map their corrected scores to the reported coefficients before selecting the tested combinations. Otherwise explicitly qualify the reference for these routes and measure its accuracy.

### 7. Outcome cardinality does not determine the appropriate separation inequalities

`src/cleverly/inference/_projection_leverage.py:1400–1405`  
`src/cleverly/longitudinal/msm.py:492–520, 1024–1030, 1294–1295, 1412–1451`

**Input and failure:**

- A logit working model with observed values 0.2 and 0.8 only. The code treats the two values as opposite boundary outcomes. Both lie strictly inside the model's support. Even a perfectly ordered arrangement has finite fitted logits.
- A log-link working model with zero outcomes at two distinct positive doses and varying positive outcomes at dose zero. Include at least two distinct positive outcomes. The code skips separation because there are more than two observed values. Neither zero cell need have leverage one. The slope can run to minus infinity while the intercept remains finite.
- In SDR and IPSI the projected responses are transforms. The check reads follower outcomes instead. A separated follower-outcome pattern alone does not establish separation of those projected responses.

Finite offsets do not change the ordinary binary logistic recession inequalities. Changing the response or the link does.

The actual projection solver can independently refuse some nonfinite fits. That limits exposure but does not establish that the new screen is correct.

**Confidence:** High for the examples and the mismatch. Medium for which complete fits get past other guards.

**Smallest fix:** Define the recession conditions for each supported link using the response that enters its projection. Treat the raw follower check separately as an empirical support diagnostic.

### 8. Numerical rank and LP tolerances can turn a finite fit into a separated one

`src/cleverly/inference/_projection_leverage.py:1393–1411, 1456–1469, 1492–1508, 1556`

**Input.** A logit intercept and slope, with both outcomes observed at \(x=0\) and \(x=10^{-7}\), and only successes at \(x=1\).

The two mixed cells alone force both components of a separating direction to zero. The logistic estimate is finite.

After column scaling, the smaller eigenvalue of the mixed-cell Gram matrix is of order \(10^{-15}\). `_null_space` discards it using a relative threshold of \(10^{-12}\). The outer cell also has leverage within \(10^{-8}\) of one. The screen consequently manufactures a free slope direction.

Conversely, a genuinely separating movement can be erased by the `1e-8` row cutoff or the effective \(10^{-7}\) movement threshold. The test at `test_working_model_constant_cells.py:237` stops at a gap of \(10^{-6}\).

The solver handling is also incomplete. `_farthest` checks only whether `solved.x` exists, without checking success, feasibility or finite residuals. An unsuccessful answer with a candidate vector can therefore be used as a certificate. An answer without a vector conservatively withholds, which is safer but does not establish separation.

**Confidence:** High.

**Smallest fix:** Compute rank from the design directly, avoiding the squared conditioning of its Gram matrix. Verify solver success and primal feasibility, and distinguish numerical uncertainty from proved separation. Add near-duplicate mixed-cell tests on both sides of the thresholds.

### 9. Repeated contrasts can lose the sparse-arm status added after the median

`src/cleverly/estimators/_arm_leverage.py:1158–1166`  
`src/cleverly/inference/results.py:1365–1381`  
`src/cleverly/estimators/tmle.py:1429–1460, 5150–5155`  
`src/cleverly/longitudinal/estimator.py:2231–2244, 2694–2703, 8258–8265`

**Input.** A repeated fit with two withheld coefficients whose dense combination cancels the thin direction. The fit also qualifies for the sparse-arm or sparse-history label.

The post-median arm check updates the reported coefficients' `design_status` to `sparse_arm_plugin`. Stored draws retain their earlier `design_status`. The copy propagation changes support only.

When reconstructing a contrast, `as_reported` immediately returns a stored draw if its visible status already equals the report's. Both can equal `few_deciding_units_plugin` while their underlying design statuses differ. The dense combination then recovers `influence_curve` from the draws instead of the subsequent sparse-arm label.

The tests cover the two ingredients separately. `test_projection_deciding_units.py:344–389` checks disagreement among draws, while `:393–402` checks the arm label on a single fit.

**Confidence:** High.

**Smallest fix:** Propagate the report's additional design-level restrictions into the draws used for derived inference, including when the visible statuses already match. Add a repeated version of the turned-coding sparse-arm test.

## Minor

### 10. A valid contrast involving a zero-variance coefficient can be refused purely because of its units

`src/cleverly/inference/_joint_reference.py:188–203`

**Input.** Working covariance `diag(1,1,0)` and tested rows `(1,0,10000000)` and `(0,1,0)`.

The actual tested covariance is the identity. The zero-variance coefficient contributes nothing.

The whitening routine replaces its zero scale by one for safe division, then reuses that replacement in `apart`. The first tested row has `spread=1` but a comparison threshold of approximately 10. It raises the singular-working-variance error.

The same statistical test with a smaller multiplier on the dead coordinate succeeds.

**Confidence:** High.

**Smallest fix:** Keep the actual diagonal standard deviations for the cancellation test and a separate safe denominator for whitening. Extend `test_joint_reference.py:334–349` with a nonzero loading on the dead coordinate.

## Checks with no finding

- **Original finding 1, ordinary saturated projection:** No finding for the original binary-modifier, all-treated example. The new scan catches it, including the tested stratum and controlled-direct-effect routes. Findings 1 and 2 above describe remaining generalizations.
- **Original finding 2, pooled joint law:** No finding for the full-space root followed by selection on a single solved Gaussian design. The factor-level size test and deliberate tested-only mutation are meaningful evidence.
- **Single tested coefficient:** No finding for ordinary non-replicate inference. `effect_curves.py:358–359` returns the coefficient's own p-value directly.
- **Ordinary rank deficiency:** No finding for dropping unused zero-variance directions or refusing genuinely repeated tested terms, subject to finding 10.
- **Unequal weights:** No finding against the plan's expressly approximate reference on the tested designs. Its equality to the actual weighted residual law is not established. The reported simulations do not establish universal conservatism.
- **Ordinary binary separation:** No finding in the signs, varying-cell equality constraints, joint separation of several cells, opposing outcomes, or intercept treatment in well-conditioned cases where the LP reaches all movable cells.
- **Positive-weight filtering and survival outcomes:** No finding in the positive-weight scan, censoring/follower masks, competing-event handling or cause-specific block placement.
- **Original finding 5:** No finding. The premature sparse-row restamp was removed. `test_longitudinal_projection_pieces.py:444–500` exercises the actual repeated unsolved-score construction.
- **Ordinary effect curves and plots:** No finding in the per-point withholding, `NaN` interval limits, band refusal and withheld-point plotting paths inspected. The final `interval="wald"` fix is necessary under the current `combine_support` contract.
- **Serialization:** No finding in the retained deciding records or design-status fields. The existing round-trip test covers a mixed fit.
- **Documentation:** The technical-reference limits at `inference.md:762–771` correctly disclose the saturated-basis restriction and the remaining near-empty-arm risk. The result-facing status explanation at `_inference_status.py:1572–1576` omits the saturation and share qualifications. It should be corrected with finding 1.

## What I could not check

- Runtime behavior, solver-version-specific results, actual coverage or rejection probabilities, and the declared study's eventual verdict.
- End-to-end execution of the constructed counterexamples, including the extent to which separate convergence checks intercept them.
- Exhaustive rendering and serialization of every composition. In particular, the existing save/load test does not exercise an empty-cell withholding record combined with repeated splits and bootstrap attachment.

The central remaining issue is that **an unidentified contribution cannot be made safe by giving it a small coefficient**. That distinction needs to reach the scalar rule, the joint test, the derived outputs and the documentation before the change is ready.