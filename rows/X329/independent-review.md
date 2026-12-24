_Independent review, 2026-12-24. Row X329, cleverly-tmle commits `86918701afbd...e280f2719e58`. The text below is unedited._

**Verdict — Request changes.** The new count can promote a fold-evaluated estimate to `supported` while overlooking concentration in the weights that actually determine its variance.

**1 blocker · 3 major · 1 minor**

## Findings

### 1. Blocker — The count omits fold-specific weight normalization

`src/cleverly/estimators/_arm_leverage.py:651–668`  
`src/cleverly/estimators/tmle.py:5479–5486`

**Failing input.** A cross-fitted learned rule with `cv_evaluation=True`, five folds, baseline strata, constant propensity 0.5 and unit observation weights. In one stratum the validation folds contain 4, 20, 20, 20 and 20 rows, respectively. Half follow the rule in each fold. Of the 42 followers, four take treatment and 38 take control.

Both treatment arms can appear in every validation fold, satisfying the stratum guard. This configuration can match T41.binary.

**Reasoning.** The old count is 4. The new count is 42, which passes the floor of 20.

However, the reported stratum estimate averages fold-specific means equally. As documented in `_strata.py:800–821` and implemented in `tmle.py:11310–11367`, its residual weights include the inverse of each fold's stratum mass. The two followers in the small fold therefore have five times the weight of each other follower.

The effective count of those weights is

\[
\frac{(2\cdot5^2+40)^2}{2\cdot5^4+40}
=\frac{8100}{1290}=6.28.
\]

The same omission occurs with unequal observation-weight masses in unstratified fold-evaluated fits. The library already calculates the required normalization in `tmle.py:10372–10406`.

The new test at `tests/unit/test_arm_leverage_compositions.py:599–611` reproduces the omission by calculating its expected answer from `data.weights`.

**Confidence — High.**

**Smallest fix.** Count the effective validation weights of the reported estimator on each draw, including fold-by-stratum normalization where applicable. Retain the original weights for stacked reports. Add the unequal-mass example above as a regression test.

### 2. Major — Repeated intermediate fits reuse the first draw's density

`src/cleverly/estimators/tmle.py:5452–5458,5472–5486`

**Failing input.** Two cross-fitting draws of an intermediate-level rule value with 100 followers, equal observation weights and equal treatment propensities. In the first draw, every follower has fitted intermediate probability 0.5. In the second, one has probability 0.05 and the other 99 have probability 0.5.

**Reasoning.** The second draw's correct count is

\[
\frac{(99+10^2)^2}{99+10^4}=3.92.
\]

The first draw's count is 100. The code constructs `extra` from `first.intermediate_density(...)` before entering the draw loop, so both counts are 100.

Separate intermediate nuisance fits are explicitly constructed in `tmle.py:4020–4040`. Repeated intermediate fits are admitted, as illustrated by `tests/unit/test_learned_rule_intermediate.py:318–325`.

This defect predates the change but survives in the rewritten path. T47 and T48 already exclude repeated fits, so I found no resulting promotion to `supported` under those rows. The sparse status and its explanation are nevertheless wrong.

The repeat test added at `test_arm_leverage_compositions.py:584–615` has no intermediate mechanism and never forces a later finite count below the floor.

**Confidence — High.**

**Smallest fix.** Calculate the intermediate density inside the draw loop from the current nuisance. Add a two-draw test with different densities, in both draw orders, asserting the final status.

### 3. Major — Clustered promotions lack evidence for concentration among follower clusters

`src/cleverly/estimators/_arm_leverage.py:665–668`  
`src/cleverly/estimators/tmle.py:5479–5486`

**Failing state.** An otherwise eligible clustered learned-rule fit with 200 equal-sized clusters of ten rows. Ten treated followers in one cluster have inverse-propensity weight 20. Another 990 control followers, five per cluster in 198 other clusters, have weight 2.

**Reasoning.** The old arm minimum is 10. The new row count is

\[
\frac{(10\cdot400+990\cdot4)^2}
{10\cdot160000+990\cdot16}=39.21.
\]

It passes. Yet a single cluster holds \(4000/7960=50.25\%\) of the squared follower weights. Applying the library's existing cluster-grouped `arm_variance_share` calculation gives approximately 3.94 effective clusters.

The cluster reference and overall design checks can still see 200 equally sized clusters. They do not establish that the follower contributions are dispersed across those clusters.

T37.clustered and T42.clustered_equal_sizes cover clustered learned-rule reports. The plan's fresh-sample and heteroscedastic pilots do not establish this particular extension, and the added tests contain no clustered witness.

This is an evidence gap. The calculation demonstrates concentration, without establishing a particular coverage rate.

**Confidence — High** on the count and missing evidence, **medium** on the practical frequency.

**Smallest fix.** Retain the previous sparse classification for clustered promotions until a clustered follower-concentration check or corresponding calibration evidence justifies releasing them. Add a witness with equal cluster sizes and concentrated follower weights.

### 4. Major — A declared stochastic regime can enter the deterministic branch

`src/cleverly/estimators/tmle.py:689–698`  
`tests/unit/test_arm_leverage_compositions.py:728–744`

**Failing input.** A `Stochastic` comparator beside a learned rule whose supplied probabilities are one-hot on the observed covariates, but fractional elsewhere. For example, it assigns control below a threshold, treatment above another threshold, and randomizes between them, with no sampled covariates in the randomization region.

**Reasoning.** `_own_regime` decides determinism exclusively from the realized density array. All entries are zero or one, so the comparator gets its own pooled count.

The support registry deliberately distinguishes this case. `_support.py:2389–2410` classifies `Stochastic` and user-written densities outside the deterministic whitelist, even when their realized columns happen to be one-hot. Such comparators can match T58.

Consequently, a comparator with one treated follower and many control followers can lose its previous sparse status. This contradicts the plan's explicit requirement that stochastic regimes remain unchanged (`plan.md:42`).

The test uses probabilities of 0.5 throughout, so it cannot detect this boundary.

**Confidence — High.**

**Smallest fix.** Check the intervention declaration as well as the realized density when selecting known deterministic comparator columns. Add a stochastic comparator that happens to be one-hot on the sample.

### 5. Minor — The evidence page omits the planned one-sided coverage warning

`docs/technical-reference/method-evidence/learned-rule-ovb-limits.md:378–393`  
`plan.md:29,54`

**Failing state.** A reader uses the default one-sided omitted-variable limits on a learned rule that treats very few rows.

**Reasoning.** The new section reports the 0.85 conditional coverage of the value interval and describes overstatement. The plan also calls for the sibling study's directional evidence. On the 461 selected draws that reported a limit, lower-limit coverage was 0.79 and upper-limit coverage was 0.996.

Those numbers matter to someone interpreting the default lower confidence limit. Neither changed evidence page supplies them.

**Confidence — High** on the omission. The underlying numbers come from the supplied plan.

**Smallest fix.** Add the sibling study's two conditional coverage rates, denominator and post-run diagnostic qualification.

## Checked and found sound

- **Estimand and interval arithmetic — no finding.** The diff changes classification and explanatory text. I found no changed targeting equation, influence curve, variance formula, critical value or degrees-of-freedom calculation.
- **One-block algebra — no finding.** On the same rows and weights, pooling cannot decrease the smallest nonempty arm count. The plan's inequality is correct.
- **Ordinary complete-data masks — no finding.** Own-regime selection, observed treatment indexing, intermediate-level restriction, propensity division and stratum restriction are consistent for a single draw, subject to finding 1.
- **Boundary behavior — no finding.** An empty deterministic regime is converted to zero, a count exactly 20 passes, and an unavailable draw count propagates `nan`. The in-sample branch retains its arm-based floor of 160.
- **Contrasts and derived estimates — no finding.** Built-in contrast names bypass `_own_regime`. Custom point contrasts and derived rule ratios retain independent evidence restrictions.
- **Stored copies — no finding.** `_carry_support` lowers supported repeat and CV report copies when the reported estimate is experimental. The alternative CV report has its own experimental restriction.
- **Summaries and plots — no finding.** The inspected presentation paths consume the estimate's support record. The new follower-specific summary wording is appropriate when the count is valid.
- **S4/S5 regression tests — no finding.** The selected property draws include a useful counterfactual mutation restoring the former count.

## Could not check

- I did not run tests, studies or refits, or inspect prohibited row files.
- I could not independently verify the reported full S4/S5 acceptance counts, conditional coverage calculations, fresh-sample pilots or default-level refit shares.
- I could not establish empirical coverage for the clustered or unequal-fold counterexamples. Their effective counts were checked by hand.