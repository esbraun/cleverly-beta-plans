_Independent review, 2026-12-25 (UTC). Row X54, part S-l2, cleverly-tmle commits `eccc61e2...3b61fe58`. The text below is unedited._

# Verdict — Changes required before registration

**3 blockers · 5 major · 3 minor**

The 448 committed floors reproduce from the permitted records. The principal problems are the scope of those floors, the treatment of cumulative bounds, and the statistical calibration claimed for the sequential study.

## Blockers

### B1. Equivalent interventions can receive substantially different floors

`src/cleverly/longitudinal/_estimand_kinds.py:320–351,397–414`  
`src/cleverly/longitudinal/regimen.py:1234–1247`  
`src/cleverly/_longitudinal_floors.py:43,49,53`

**Input.** An in-sample, uncensored, one-node binary fit with eight equally sized clusters and half the observations treated. Express always-treat as a known callable returning 1, or as a known stochastic intervention assigning probability one to treatment.

The ordinary static intervention has floor **12**. The callable and stochastic representations have floor **6**. Their follow share of 0.5 clears the respective bounds of 0.39928 and 0.49582.

The stochastic case is especially clear. The estimator explicitly collapses point masses into deterministic assignments, but the floor classifier subsequently reads the original `Stochastic` object. The estimates can therefore have identical assignments, targeting, influence curves and intervals while receiving different floors.

On the three-node, three-level uncensored end design, the corresponding static and stochastic mean floors are **40 and 10**. A sufficiently followed point mass can bypass a measured failure.

The separate support registry can still prevent an overall `supported` label. It does not correct the erroneous floor or parameter status.

**Confidence — High.**  
**Smallest fix —** Classify collapsed deterministic policies and constant assignments using their effective intervention. Apply the same normalization to both sides of contrasts. Add equivalence tests across these representations.

### B2. A refit can retain a cumulative bound below its new automatic bound while receiving measured floors

`src/cleverly/longitudinal/estimator.py:10528–10534,11107–11122,11219–11221,14853–14862`

**Input.** Fit an estimated-mechanism model with `"auto"` on 10,000 equally weighted observations. Refit the stored estimator through `result.estimator.refit()` on a smaller prepared panel of 1,000 observations.

The parent resolves its lower bound to

\[
5/(\sqrt{10000}\log(10000))=0.00542868.
\]

The refit deliberately retains that numerical bound. Its own automatic bound would be 0.01.

`FloorScope` nevertheless checks `self.g_bounds`, which is still the string `"auto"`. The helper immediately returns `True`. The fitted-bound replay has the same problem because it substitutes `"auto"` for the numerical pair.

Thus the refit uses precisely the smaller estimated-mechanism bound that the evidence page excludes, while retaining the measured floor. Saving the parent does not remove the frozen bound.

**Confidence — High.**  
**Smallest fix —** Compare the actual resolved `bounds` against the current panel's automatic bound in both paths. Preserve the truncation mode separately. Test a frozen refit across the automatic-bound threshold and its fitted-bound replay.

### B3. The sequential bias test does not control its stated component error

`tests/studies/few_cluster_sequential.py:86–133,219–228`  
`tests/unit/test_few_cluster_sequential.py:74–77`  
`plan.md:1853–1857`

**Input.** Independent normal replicate errors with population mean \(0.25\sigma\), exactly on the upper bias-equivalence boundary, and no lost draws.

The implementation passes that half of the bias gate when

\[
\bar E+zS/\sqrt n\leq0.25S.
\]

The calibration treats the standardized statistic as having unit-variance Gaussian increments. Here the margin itself contains the random sample SD. At the boundary its asymptotic variance is \(1+0.25^2/2=1.03125\).

At 8,000 draws and \(z=2.584\), integrating over the independent chi-square sample variance gives a final-look pass probability of **0.0053313**, already above the registered **0.005** before allowing interim passes. The remote early failure boundary does not remedy that discrepancy.

The calibration test integrates the assumed Gaussian process using the same model as the implementation. It never checks this actual bias statistic.

**Confidence — High.**  
**Smallest fix —** Account for estimation of the margin when standardizing the bias statistic, recalibrate the sequential boundaries, and test against an independent normal-law calculation. Reassess affected decisions before retaining the error claim.

## Major findings

### M1. Declared sample-law mechanisms can still be estimated

`src/cleverly/longitudinal/_estimand_kinds.py:195–200`  
`src/cleverly/data/known_mechanism.py:583–600`  
`src/cleverly/longitudinal/sequential.py:2463,2980`

**Input.** Nonconstant observation weights, nondegenerate declared treatment and retention probabilities, `mechanism_law="sample"` and `g_bounds=1e-8`.

The new exemption checks whether the arrays are present. Under this configuration the package estimates the tilt from the sample mechanism to the weighted target mechanism. The effective factors entering the estimator are therefore estimated.

The helper incorrectly exempts this fit from the 40-cluster fallback. The new test at `tests/unit/test_estimand_floors.py:683–693` uses placeholder arrays and never exercises the sample-law branch.

**Confidence — High.**  
**Smallest fix —** Require `not tilts_node_declarations(data)` as part of the fully known exemption. Test both treatment and retention tilts.

### M2. An explicit bound now invokes a deliberately unavailable automatic bound

`src/cleverly/longitudinal/_estimand_kinds.py:201–203`  
`src/cleverly/utils/bounds.py:169–178`

**Input.** A weighted panel with 100 observations, one weight of 200 and 99 weights of 1, and an explicit valid cumulative bound of 0.02.

Its Kish size is \(299^2/40099=2.23\). The numerical bound resolver accepts explicit bounds at this size. The new floor check then resolves `"auto"` unconditionally, raising the exception whose recommended remedy is to supply an explicit bound.

The scope is constructed even for unclustered fits, where no cluster floor is needed.

**Confidence — High.**  
**Smallest fix —** Avoid resolving `"auto"` below effective size three. Conservatively return an unmeasured scope there and avoid unnecessary floor checks on unclustered fits.

### M3. The committed-record test does not replay every deciding look

`tests/unit/test_few_cluster_longitudinal_committed_record.py:25–33`  
`tests/studies/few_cluster_longitudinal_record.py:960–979,994–1028`  
`plan.md:1946–1948,2049–2050`

**Failure state.** Change a later moment block in a draw key omitted by `[::200]`, leaving its recorded look and summary unchanged.

The committed-record test replays only six keys. The whole-record comparisons verify agreement between recorded decisions, summaries and timing. They do not derive each omitted key's first deciding look from its moments.

The combine step does replay the original inputs. That protects record creation, but does not establish the declared independent check of the committed record.

**Confidence — High.**  
**Smallest fix —** Run `record_differences` without the sampled `replayed` argument in a complete artifact check, partitioning it across jobs if necessary. Include a mutation outside the current sample.

### M4. The published sequential coverage probabilities and look-bias figures are wrong

`docs/technical-reference/method-evidence/few-cluster-longitudinal-designs.md:186–208`  
`tests/studies/few_cluster_sequential.py:202–207`

I independently enumerated binomial increments across the five looks using the implemented Clopper–Pearson thresholds. The maximum passing miss counts are **64, 149, 237, 418 and 730**. The interim failing miss counts are 356 and 572.

| True coverage | Published five-look pass | Actual five-look pass |
|---|---:|---:|
| 0.895 | 0.000034 | 0.0000302 |
| 0.900 | 0.005003 | 0.0044918 |
| 0.905 | 0.1456 | 0.13053 |
| 0.910 | 0.7067 | 0.66128 |
| 0.915 | 0.9871 | 0.97772 |

At 0.910, the fixed-R exact 0.005 test passes with probability **0.67491**. The sequential loss is approximately **1.36 percentage points**, exceeding the plan's 0.2-point criterion.

The first-look bias table is also inconsistent with the actual threshold. At true coverage 0.925, an early coverage pass requires observed coverage of at least 0.936. Its conditional mean error is **+0.01424**, whereas the page reports +0.010.

The exact coverage gate is conservative under the null. The error here concerns its published operating characteristics and acceptance criterion.

**Confidence — High.**  
**Smallest fix —** Generate the tables by discrete binomial recursion, test the actual critical counts, and recalibrate or explicitly revise the power criterion.

### M5. Follow share does not order mean inverse-probability weights

`docs/technical-reference/inference.md:1784–1794`  
`plan.md:290–306,345–346`

**Counterexample.** Consider two deterministic rules. Under the first, the probability of the assigned treatment is 0.99 on half the population and 0.01 on the other half. Under the second it is 0.4 everywhere.

The first rule has the higher follow share, 0.5 versus 0.4. But its average inverse assigned probability is approximately **50.5**, against **2.5** for the second rule. If the treatment indicator is included in the weight, both population mean weights equal one.

The follow-share restriction is a useful empirical eligibility condition. It supplies neither the ordering asserted in the documentation nor a justification for transferring coverage across arbitrary assignment densities above the cutoff.

This matters particularly for the stochastic kinds, measured using only one favorable density.

**Confidence — High.**  
**Smallest fix —** Remove the mathematical ordering claim. Describe the cutoff as an empirical restriction and narrow the evidence claim to the intervention distributions actually exercised.

## Minor findings

### m1. Repeated fits do not receive the advertised 40-cluster fallback

`src/cleverly/_inference_status.py:856–878,957–965`  
`src/cleverly/longitudinal/estimator.py:6274–6279`  
`docs/technical-reference/inference.md:1803–1809`

With `repeats=2` and estimated `g_bounds=0.001`, the family is `None`. The generic longitudinal floor of **20** wins before the unmeasured-kind check, and the stored estimate receives no estimand floor.

This is consistent with the existing repeated-fit family exclusion. The new documentation's unconditional bound statement is inaccurate. I found no corresponding repeated-fit t-tier support license.

**Confidence — High.**  
**Smallest fix —** Qualify the statement to single-split floor families, or explicitly apply the 40 fallback to repeated fits if that is intended.

### m2. Contrast components retain pre-floor copies of their levels

`src/cleverly/longitudinal/estimator.py:6238–6249,6266–6281`  
`src/cleverly/inference/influence.py:1070–1097`

A bounded clustered contrast receives its component levels before final cluster-reference restamping and floor attachment. Those operations replace the top-level estimates without updating the contrast's component objects.

Consequently, a stored component can lack the reported level's `estimand_floor`, `floor_reason` and effective count, and can retain an earlier reference df. The clustered contrast's own identity-scale interval is unaffected.

**Confidence — High.**  
**Smallest fix —** Reconnect components to final stamped levels and assert agreement after serialization.

### m3. The evidence page states the wrong count and reference for unequal clusters

`docs/technical-reference/method-evidence/few-cluster-longitudinal-designs.md:3–6`  
`src/cleverly/inference/cluster.py:1447–1449,1473–1479,1986–1994`

Ten unweighted clusters, five of size 10 and five of size 70, have effective count

\[
K=\frac{400^2}{5(10^2+70^2)}=6.4.
\]

The floor comparison uses rounded effective count 6, and the reference can use 4.4 degrees of freedom or fewer. The page describes ten positive-mass clusters and \(t_8\).

**Confidence — High.**  
**Smallest fix —** Distinguish the study's nominal cluster ladder from the fit's effective-count comparison and \(t_{\max(K_{df}-2,1)}\) reference.

## Checks with no finding

- **Floor reconstruction — no finding.** Independently grouped 111,488 decided cells, including 14,396 failing cells, and reconstructed all 448 floors using the ladder, transfer protection and family minima. Zero discrepancies against either `point-floors.csv` or the Python table.
- **Deferral — no finding.** All 31,466 undecided cells named a failing cell of the same key at an equal or greater count.
- **Recorded passing bounds — no finding.** No passing gated row violated its recorded loss allowance, coverage threshold or applicable ratio ceiling in the checks performed.
- **Primary versus property evidence — no finding.** The single performance row is the primary experiment. It cannot independently determine the 448 floors.
- **Panel-law truth construction — no finding.** The independent latent perturbations, survival products, competing-cause decomposition and intervention enumeration are consistent with the stated marginal estimands.
- **Ordinary numerical-bound comparison — no finding.** An estimated single-split fit with an explicit lower bound of 0.009 at ordinary study sizes falls back to 40. Equality at 0.01 is admitted. A genuinely fully known target-law mechanism has the stated exemption.
- **Contrast arithmetic and study composition — no finding.** The sign, matched cause and horizon, influence-curve subtraction, and reconstruction against the alternate static reference agree.
- **Curve exclusions — no finding.** Hazard recursion, isotonic projection and eliminated causes lose their measured design or kind.
- **Sequential decision lock — no finding in the implementation read.** The runner retains the first deciding look, and licensed versus unlicensed clause 1 is distinguished.

## Could not check

- The full per-look moment replay, pilot-derived magnitude and licensing tables, audit draws, independent machine refits, or provenance hashes. Those artifacts were outside the permitted data access.
- Runtime behavior of serialization, plots, summaries, bootstrap copies and all support-registry combinations. I traced the relevant source paths but did not execute the library.
- Whether correcting the statistical calibration changes particular committed floors. That requires the per-look moments.
- Numerical quadrature accuracy and empirical learner behavior beyond source inspection.

No files were changed, and no test suite or study was run.