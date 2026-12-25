_Independent review, 2026-12-25 (UTC). Row X54, part S-l3, cleverly-tmle 48012281...ba354396. The text below is unedited._

# Verdict — Request changes

**3 blockers · 3 major · 1 minor**

The 180 recorded floors reproduce from the committed verdicts. The main problems are what the implementation permits those floors to cover, whether the study itself exercises that classification, and how the evidence page explains the results.

## Blockers

### B1. An unmeasured coefficient can lose its few-cluster warning

`src/cleverly/longitudinal/estimator.py:6928–6940`  
`src/cleverly/longitudinal/_estimand_kinds.py:203–230`  
`docs/technical-reference/method-evidence/few-cluster-longitudinal-msm.md:521–525`

**Input.** Cross-fitted `LTMLE`, two binary treatment nodes, no censoring, end outcome, ten equal clusters, identity link, uniform projection weights, and the two static plans never and always. Use the five columns

\[
1,\quad A,\quad W_1,\quad B,\quad A B,
\]

where \(A\) indicates the always plan and \(B\) is a rare baseline subgroup represented in only two clusters.

This is a natural effect-modification analysis. The model is full rank when the subgroup and its complement have sufficient variation.

**Failure.** Every coefficient reads the measured floor of **5**, including the interaction. The study fitted a different design over five plans, with a continuous effect modifier and no rare-subgroup interaction.

There is no check on the evaluated design matrix beyond its width. The assignment of the floor ignores which observations identify a coefficient, whether the design is saturated, and whether the coefficient is an arbitrary linear combination of the measured coefficients.

The issue also affects curves. A six-term model fitted to a selected subset of horizons can read the entry from a study that projected over every horizon. The subset changes the projection equations.

The page acknowledges that other terms were not run. That qualification does not supply evidence for dropping the warning on them. The new tests explicitly establish that the implementation accepts these other models.

**Confidence:** High. The classification follows directly from the code. I have not measured the counterexample's coverage.

**Smallest fix:** Restrict eligibility to the measured feature and regimen structure, including the horizon grid, allowing demonstrably equivalent representations. Give other models the unmeasured floor of 40. If term-count extrapolation is intentional, it needs its own justification and stress tests, particularly for subgroup interactions.

### B2. The study's known-mechanism fits cannot read the floor they help establish

`tests/studies/few_cluster_longitudinal_designs.py:69,240–257`  
`tests/studies/few_cluster_longitudinal_msm.py:220–228,250–257`  
`src/cleverly/longitudinal/_estimand_kinds.py:260–272`

**Input.** The study's own primary configuration, `ltmle_cross_fitted_known_identity`, `k2_l2_censored_end`, ten equal clusters, with the declared working model.

**Failure.** The study supplies the generating probabilities through `PanelKnownMechanism` **learners** and sets `g_bounds=(1e-8, 1.0)`. It does not supply `treatment_probabilities=` or `censoring_probabilities=`.

`measured_cumulative_bounds` recognizes known probabilities through `data.known_mechanisms`. A learner that returns the generating probabilities does not populate that declaration. Consequently the small lower bound fails the estimated-mechanism check against 0.01.

On an otherwise eligible draw, the study configuration therefore reads **40**, with `"outside the measured magnitudes"`, whereas the published entry is **5**.

There are **15,123 decided known-mechanism coefficient cells** in the permitted table. The primary consistency test at `tests/unit/test_few_cluster_longitudinal_committed_record.py:303–316` compares truth, estimate, SE and coverage. Both sides use the same learner route. It never checks floor eligibility.

This does not by itself invalidate the numerical coverage, since the few-cluster label ordinarily leaves the displayed interval unchanged. It invalidates the claimed exercise of the declared-mechanism classification and leaves an important implementation branch unverified.

**Confidence:** High.

**Smallest fix:** Exercise the actual declared-probability API on the study laws, establish equivalence of its estimates and intervals to the recorded learner route, and test the resulting floor on eligible draws. Recompute affected results if equivalence fails. Describe the recorded route accurately.

### B3. Equal saturated estimates need not have equal intervals

`src/cleverly/_inference_status.py:473–489`  
`src/cleverly/longitudinal/estimator.py:6128–6133,6241–6249,6971–6979`  
`docs/technical-reference/method-evidence/few-cluster-longitudinal-msm.md:108–113`  
`tests/unit/test_estimand_floors.py:1296–1320`

**Input.** A saturated identity MSM over five distinct static plans on a three-node binary end-outcome panel. Take 24 equal clusters of 40 rows. Arrange for one plan to have 20 followers in each of four clusters and none in the other 20. Keep both outcome values among its followers and adequate support for the other plans.

**Failure.** The separate plan mean reads its follow indicators through `arms_of`. The MSM coefficient calls `_cluster_reference` with `contributors` alone. The latter supplies sampled-cluster diagnostics, not the arms used to calculate effective degrees of freedom.

For the concentrated plan, the arm count from `inference/cluster.py:1329–1349` is approximately

\[
K_{\rm arm}=\frac{80^2}{4(20^2-20^2/39)}=4.105.
\]

The difference in cluster shares is more than sufficient to activate the arm check. The corresponding MSM coefficient reads the design count of 24. Its equal-mass reference has 22 degrees of freedom, while the separate plan's reference can have approximately 2.105.

Thus even if the point estimates and influence-curve SEs agree, the intervals and labels can differ substantially. The separate plan also has truncation checks that the MSM lacks.

The new equivalence test compares only `psi` and `std_error`, on a four-term model that itself falls outside the measured term count. It would pass with precisely this discrepancy.

This matters because equality of intervals is the stated rationale for transferring higher floors to identity models.

**Confidence:** High.

**Smallest fix:** For genuinely saturated representations, propagate the appropriate contributing arms and interval conditions to each coefficient. Test `reference_df`, effective counts, interval endpoints and statuses on an imbalanced five-term example. Until then, describe the raises as conservative choices and remove the claim of interval equality.

## Major findings

### M1. An unchanged measured projection can read 40 after a harmless change of weights

`src/cleverly/longitudinal/_estimand_kinds.py:206–208`  
`tests/studies/few_cluster_longitudinal_msm.py:95–127`

**Input.** The measured one-node binary end-outcome model, with the original never, always, rule and stochastic plans. Give the rule plan a constant projection weight of 2 and the other plans weight 1. Choose a draw satisfying the measured follow bounds.

**Failure.** The model has columns \(1,s,r,q,W_1s\). Reparameterize its predictors as

\[
\begin{aligned}
\eta_{\rm never}&=\beta_0,\\
\eta_{\rm always}&=\beta_0+\beta_s+\beta_{Ws}W_1,\\
\eta_{\rm rule}&=\beta_0+\beta_r,\\
\eta_{\rm stochastic}&=\beta_0+\beta_q.
\end{aligned}
\]

These are separate parameter blocks. Multiplying the entire rule block by a positive constant leaves its score root unchanged. The same factor cancels between the score contribution and Jacobian in the influence function. The one-node fluctuation likewise separates by these blocks.

This holds for all three links. Nevertheless, the implementation returns 40 for the weighted version, versus 12 on the in-sample uncensored design and 5, 5, 6 on its cross-fitted counterpart.

This is more natural than an artificial numerical reparameterization. Analysts commonly specify relative importance weights for intervention plans. The same issue arises for genuinely saturated plan-indicator models.

The opposite loophole is also worth closing if broader model eligibility remains. Repeating a plan under distinct labels with the same design row can implement unequal aggregate projection weights while every individual weight is 1.

**Confidence:** High for the population projection and influence-function equivalence. Numerical solver equality was not run.

**Smallest fix:** Recognize positive blockwise rescalings where the design separates exactly, and account for duplicate plan contributions. Add a paired fit test using the measured one-node model.

### M2. The refusal-only attribution uses the wrong sequential criterion

`tests/unit/test_few_cluster_longitudinal_committed_record.py:319–347`  
`tests/studies/few_cluster_sequential.py:414–435`  
`docs/technical-reference/method-evidence/few-cluster-longitudinal-msm.md:127–152`

**Input.** The committed property cell

`ltmle_cross_fitted_known_identity-k2_l2_censored_end-msm_regimen[1]__unequal40__j4__t_reference`

| Quantity | Committed value |
|---|---:|
| Deciding draws | 3,000 |
| Lost fits | 32 |
| Point allowance | 30 |
| Withheld intervals | 275 |
| All-draw coverage | 0.86133 |
| Shown-interval coverage, 99% interval | 0.94871–0.96867 |

**Failure.** The new test classifies this as a refusal-driven red because \(32>30\). The registered interim failure boundary requires **50** losses at 3,000 draws and **76** at 5,000. I independently obtained those cutoffs from the binomial tails.

This cell cannot have stopped for a demonstrated availability failure. Its coverage does cross the interim failure boundary. The withheld draws have a much larger effect than the lost fits.

For the end-outcome identity key the page singles out, **8 of 14** red coefficient cells at four clusters have 32 losses. The other six have 54. The test calls all 14 refusal failures.

The numerical floor remains 5, also the family minimum. The claim that this floor rests on refusals alone is unsupported by its test. The count of 90 curve keys survives the stricter availability check at their deciding counts.

**Confidence:** High.

**Smallest fix:** Classify interim failures using the registered lower lost-share bound, use the point allowance only at the final look, and separately report coverage failures and withholding. Correct the end-outcome paragraph and test the actual stopping reasons.

### M3. The committed-record test does not replay every gated cell as specified

`tests/unit/test_few_cluster_longitudinal_committed_record.py:31–40`  
`tests/studies/few_cluster_longitudinal_record.py:960–979,994–1027,1031–1069`

**Input.** Change a moment block for a draw key outside `property_keys(spec, table)[::200]`, leaving its stored look statistics, verdicts and summary unchanged.

**Failure.** The committed-record test replays every 200th draw key. Only those selected keys get `key_differences`, reconstruction of the summary from the moments, and numerical audit-block reconstruction.

The full-record checks compare stored summaries with stored look decisions, verify membership, recompute summary-based verdicts and reconstruct floors. Those are useful, but an incorrect moment or an incorrect first deciding look can escape them when the stored records agree with one another.

Plan §5.8 explicitly calls for replay of every look of every gated cell. The test's own module docstring acknowledges the sampling.

**Confidence:** High.

**Smallest fix:** Add an exhaustive committed-record replay to the heavy validation path, including the first deciding look and audit reconstruction. The sampled fast check can remain.

## Minor

### m1. The validation grid overstates the degrees-of-freedom rule

`docs/technical-reference/method-evidence/validation-grid.md:79`  
`src/cleverly/inference/cluster.py:1943–1958`

**Input.** Any unequal-size study draw with unequal effective cluster masses.

**Failure.** The new grid row describes the property study as using \(t\) with \(J-2\) degrees of freedom. The package uses \(\max(K_{df}-2,1)\), with \(K_{df}\) potentially smaller than \(J\). Some intervals are withheld altogether.

The dedicated evidence page gives the correct qualification at lines 11–14.

**Confidence:** High.

**Smallest fix:** Use the dedicated page's effective-count formula in the grid and reserve \(J-2\) for equal masses.

## Checks with no finding

| Check | Independent result |
|---|---|
| Recorded floors | **180/180 match** the smallest ladder count above the highest gated failure, subject to family minima of 6 and 5 and fallback 40. |
| Shipped floors | All seven additional raises reproduce from the package's plan-floor tables. Exactly 60 entries ship at 40. The rationale for the raises is subject to B3. |
| Missing or undecided cells | **58,833/58,833** have a genuine same-key red at an equal or higher count. None also appears among the decided cells. |
| Decided cells | 32,385 paired cells, 27,129 passing and 5,256 failing. Every decided cell has both arms. All 184 open arm readings belong to a pair with a failing other arm. |
| Gate thresholds | No passing pair violates its published coverage, bias, always-required SE-ratio or licensed paired-ratio bound. The 79 terminal combinations reproduce. I found no evidence that the property results selected their own thresholds. |
| Coverage at measured floors | Across 2,810 decided positive cells exactly at a floor below 40, the smallest published all-draw coverage is **0.90938**. The smallest deciding coverage bound at or above a recorded floor is **0.90015558**. These are unconditional study-cell readings. |
| Primary truth | Independent standard-library numerical integration gives **0.23682488014782793**, versus the committed **0.23682488014782815**. |
| Primary result | Bias 0.000423, coverage 0.9400, SE ratio 0.964632. The performance table supports the published pass. The empty equivalence record agrees with the absence of a comparator. |
| Projection theory | The mass-weighted normal equations, inverse-link derivatives, separate competing-risk causes and continuous-shift integration are consistent with the declared projection. |
| Variance and reference | The coefficient influence curve uses the projection Jacobian and the cluster-sum variance. I found no basis for automatically subtracting the number of MSM terms from the cluster count. The \(J-2\) reference is a calibrated convention for equal masses, not an exact regression residual-df theorem. |
| Other classification paths | No additional defect found in the link lookup, explicit term-count rejection, follow-share and probability-cap checks, shift route, hazard/isotonic exclusion, derived contrasts, repeated-split family exclusion, or the ordinary refit and truncation-replay paths. Saved estimates retain their recorded floor fields. |

One important boundary on the coverage result is that the study gates all draws, including draws that the runtime magnitude checks would classify as unmeasured. The page acknowledges this selection issue. The permitted summaries do not establish conditional coverage among draws that actually receive a measured floor.

## What I could not check

I did not run the library, a test suite or a study. The counterexamples are based on source inspection and algebra. I could not inspect the excluded pilot records, per-look moments, audit draws, or loss-reason records. Consequently I could not independently verify every sequential decision, reproduce the pilot-derived magnitude bounds, establish the exact causes of every refusal, or verify the reported hindsight bias-variance replay.

The permitted CSVs do establish the numerical floor reconstruction. They do not resolve the classification and evidence gaps above.