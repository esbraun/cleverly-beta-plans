_Independent review, repeat on the fix, 2026-12-25 (UTC). Row X54, part S-l2, cleverly-tmle b3233f21...72155316. The text below is unedited._

# Verdict — Changes required before merge

**1 blocker · 2 major · 4 minor**

The fix closes the original categorical equivalence examples and corrects the operating figures. It also introduces a regression in a shared estimator path, and the new probability cap still permits substantial undercoverage.

## Blocker

### 1. Constant continuous-dose rules can now crash a previously valid fit

`src/cleverly/longitudinal/_estimand_kinds.py:394–397`

**Input.** Use `ParametricGFormula` on the continuous-dose panel in `tests/unit/test_parametric_gformula.py:1887`, with `rule_plan("constant", (0.2, 0, 0.3, 0, 0))`. Both callable rules return constant doses.

**Reasoning.** The shared reporting path calls `regimen_kind` even when the estimator has no longitudinal floor family. `_constant_plan` converts the two doses to integer codes, then the new code indexes `data.treatment_levels[k][code]`. Continuous nodes have empty level tuples (`longitudinal/data.py:2210–2212`). This raises `IndexError` before the estimate can be returned.

The prior classifier never performed that lookup. The equivalent fixed numeric plan also avoids it.

**Confidence:** High, from the complete call path.

**Smallest fix.** Restrict the new constant-code conversion to categorical designs with valid level codes. Add a regression test using the existing continuous-dose fixture and constant callable rules.

## Major

### 2. The probability cap admits a plan with coverage at most 46.9% at its measured floor

`src/cleverly/longitudinal/_estimand_kinds.py:401–405`  
`src/cleverly/_inference_status.py:541–542`

**Input.** Consider `k1_l2_none_end`, in sample, six independent clusters of 40 rows. Its stochastic floor is 6 and its follow-share cutoff is 0.49582475.

Construct the following binary-outcome law.

- Each cluster has 20 observations per treatment arm, randomly allocated, with declared treatment probability 0.5.
- Each cluster independently draws a baseline indicator \(R\sim\mathrm{Bernoulli}(0.1)\), a uniform \(U\in[-1,1]\), and a random sign \(S\).
- The observed success proportions in the two arms are \(0.25+0.05S\) and \(0.75-0.05S\), respectively. These are integer success counts out of 20. Use the corresponding correctly specified conditional outcome regression with \(S\) observed.
- The known intervention assigns treatment probability \(q=0.76\) when \(R=1\), and \(q=0.5+0.001U\) otherwise.

Every probability is below the cap. The empirical follow share is exactly 0.5 on every draw because each cluster is balanced.

**Reasoning.** The residual influence contributions sum to zero within each cluster. Its intervention mean is

\[
M=0.5+(q-0.5)(0.5-0.1S).
\]

The population mean is 0.513. With probability \(0.9^6=0.531441\), no cluster has \(R=1\). On that event every cluster mean lies between 0.4994 and 0.5006. Even the largest possible Student-\(t_4\) interval from these six means has upper endpoint below 0.502.

Consequently coverage is **at most 0.468559**, despite satisfying both eligibility conditions. The continuous jitter keeps the variance positive almost surely.

For comparison, on this same law the study's one-node density, \(q=\operatorname{expit}(0.4)\), produces symmetric two-point cluster means. Its ordinary six-cluster interval covers on every draw containing both signs, giving 96.875% coverage when zero-variance draws count as misses.

This is an analytical counterexample on a different law within the admitted panel design. It does not establish undercoverage on the study's original generating law or invalidate its recorded floors. It demonstrates that even mild assignment probabilities and an adequate follow share can transfer the measured status to a badly behaved plan.

**Confidence:** High for the calculation. Medium-high for the package-level consequence, since I could not execute the fit.

**Smallest fix.** Restrict the measured stochastic entry to the intervention family actually validated, with other densities reading 40 until separately justified. Keep the probability cap as an additional exclusion. The new documentation appropriately acknowledges uncertainty, but the status still grants the transfer.

### 3. A fully declared mechanism bypasses the minimum effective-size guard

`src/cleverly/longitudinal/_estimand_kinds.py:201–209`

**Input.** A weighted refit with effective size 2.2, explicit `g_bounds=(0.02, 1.0)`, all treatment probabilities declared under the target law, and no censoring. The same problem occurs with every retention factor declared.

**Reasoning.** The new guard follows the successful known-mechanism return. Consequently `measured_cumulative_bounds` returns `True` without checking the effective size. This contradicts its new docstring and M2's requirement that a panel too small for the default cannot read a measured floor.

A separate inference guard may withhold the interval. That limits the consequence, but the floor decision itself is incorrect.

The new test at `tests/unit/test_estimand_floors.py:853–856` supplies only `known_mechanisms=None`, so it passes despite this branch.

**Confidence:** High.

**Smallest fix.** Move the effective-size check above the declaration exemption. Parameterize the test over undeclared and fully declared mechanisms, including retention.

## Minor

### 4. The retention exemption can reject a fit that estimates no tilt

`src/cleverly/longitudinal/_estimand_kinds.py:202–206`

**Input.** Nonconstant weights, `mechanism_law="sample"`, deterministic declared treatment matching the known rule, a declared nondegenerate retention probability, and a censoring column on which every eligible person stays. Use a lower bound below the automatic one.

**Reasoning.** `tilts_node_declarations` examines every declared array. It finds the nondegenerate retention declaration and rejects the exemption. However, `_retention_factor` returns ones without fitting a learner when everyone stays (`longitudinal/sequential.py:2470–2472`). The panel also has `has_censoring=False`.

The decision is conservative, but identical realized mechanisms can receive different floors depending on an unused retention declaration.

**Confidence:** Medium-high.

**Smallest fix.** Apply the tilt check to the factors actually estimated, accounting for the all-retained shortcut. Add a retention-only tilt test with and without realized censoring.

### 5. The revised follow-share identity is still false as an empirical statement

`src/cleverly/inference/cluster.py:1902–1905`  
`docs/technical-reference/inference.md:1797–1799`

**Input.** Four equally weighted, uncensored observations under a constant treatment rule. Three follow it. The true assignment probability is 0.5 for every observation.

**Reasoning.** The implemented follow share is \(3/4\). The reciprocal of the mean inverse assignment probability among followers is \(1/2\). These differ even with a correctly specified mechanism.

A population identity under appropriate weighting and positivity assumptions does not give this finite-sample equality. The stochastic case also requires specifying how followers are weighted.

**Confidence:** High.

**Smallest fix.** Delete the reciprocal-mean sentence. Keep the existing empirical formula and the warning that follow share does not order weight variance or establish coverage transfer.

### 6. The documentation rounds the cap across an actual decision boundary

`docs/technical-reference/inference.md:1791–1801`  
`docs/technical-reference/method-evidence/few-cluster-longitudinal-designs.md:812–815`

**Input.** A binary stochastic plan assigning probability 0.769 or exactly 0.77 at every node, with sufficient follow share.

**Reasoning.** Both exceed the implemented threshold of 0.7685247844990175. The page describes 0.77 as admissible and specifically uses a constant 0.77 plan as its within-bound example. Both inputs actually read 40.

The wording also overlaps for a constant one-hot density, which satisfies both the static and rule descriptions. The code correctly gives static classification precedence.

**Confidence:** High.

**Smallest fix.** State the threshold as `expit(1.2)` with its approximate value and rounding tolerance. Use 0.768 as the example. Specify that the one-hot rule case applies when assignments vary, and that the cap applies to retained stochastic densities.

### 7. Two revised evidence-page statements omit necessary conditions

`docs/technical-reference/method-evidence/few-cluster-longitudinal-designs.md:5–8,209–216`

**Input.** Six nearly equal clusters of sizes 39, 40, 40, 40, 40 and 41. Separately, a first look where coverage clears its boundary but another gated component remains undecided.

**Reasoning.**

- The effective count in the size example is approximately 5.99875, which rounds to 6. Unequal clusters therefore do not necessarily require more clusters than the floor. The Student reference also has the existing exception when both rounded counts reach 40.
- The look-bias table conditions only on at most 64 misses at 1,000 draws. The actual cell decision also requires the other component bounds, loss conditions and tail checks. Conditioning on the entire cell passing can give different coverage bias.

**Confidence:** High.

**Smallest fix.** Say unequal sizes *can* require additional clusters, state the Student-reference condition, and label the look-bias table as conditional on the coverage component alone clearing the first-look boundary.

## Checked and found sound

| Check | Result |
|---|---|
| **B1 — categorical plans** | **No finding.** Static plans, tuples, constant known callables and collapsed point masses take the same categorical class. Varying one-hot densities take the rule class. The reached-row handling agrees with the ordinary prepared-panel masks. |
| **B1 — accidental constancy** | **No finding under the stated realized-assignment convention.** A genuinely varying rule can be constant in one sample and receive the static entry. That is consistent with classifying the fit that ran. It gives no population-level equivalence guarantee. |
| **Contrasts, curves and working models** | **No finding in the changed paths.** Both contrast sides receive their fits. Curve estimates use the shared classification. Working-model coefficients retain their separate term-count and link classification. The previously reported stale contrast components remain outside this fix. |
| **M5 — implementation of the cap** | **No finding for ordinary categorical stochastic plans.** The maximum includes all levels and reached rows at every retained node. A fixed node alongside a retained density rejects the stochastic entry. Incremental and other modified policies take their separate existing routes. The \(10^{-9}\) tolerance admits the measured density. |
| **B2** | **No finding.** Both the original reporting path and bound replay now pass the resolved pair. The frozen parent bound on refit is compared with the smaller panel's own automatic bound. |
| **M1 — ordinary estimated tilts** | **No finding.** The shared mechanism helper recognizes both treatment and retention tilts, including the existing constant-weight and degenerate-declaration exemptions. Finding 4 concerns the retention shortcut. |
| **M2 — undeclared mechanism** | **No finding.** The guard avoids resolving the unavailable automatic bound for an explicit-bound refit below effective size 3. |
| **m1** | **No finding.** The new `repeats=1` qualification resolves the repeated-fit wording issue. |

### M4 and B3 numerical verification

I independently recomputed the coverage probabilities with binomial increments, removing paths crossing each pass or fail boundary.

| True coverage | Fixed 8,000 | Five looks |
|---:|---:|---:|
| 0.895 | 0.00002766 | 0.00003023 |
| 0.900 | 0.00491967 | 0.00449181 |
| 0.905 | 0.13836368 | 0.13053257 |
| 0.910 | 0.67491498 | 0.66127694 |
| 0.915 | 0.97968038 | 0.97772352 |

**No numerical finding.** All five rows round as printed. At 0.9085 the loss is 1.486 percentage points. The two first-look conditional biases are +0.01423834 and +0.00036697.

For B3, direct numerical integration over the normal sample-SD distribution gives **0.00533131** for the final look alone. The page's approximately 0.0054 for five looks is consistent with the prior independent check. The qualification about normal errors and the estimated margin is appropriate.

### Regression tests

The new categorical equivalence tests discriminate between the old classifications using distinct patched floors. The cap tests deliberately remove the follow-share restriction, so their high-probability failures exercise the intended gate. The bound-refit and ordinary treatment-tilt examples also distinguish the old behavior. The binomial test would reject the old published tables.

The main missing witnesses are the continuous-dose regression, fully declared low-effective-size panels, retention-only tilts and the actual stochastic transfer counterexample. The numerical test does not independently verify the five-look bias error or the claim that corrected variance changes no verdict.

## Could not check

I reviewed the specified diff and permitted local sources, including `point-floors.csv`. I ran only short standard-library calculations. I did not execute library fits, serialization round trips, bootstrap replicates, tests or studies. Save/load and replay conclusions therefore rest on source inspection. I could not independently replay the committed look records or verify the unchanged-verdict claim from their underlying moments.