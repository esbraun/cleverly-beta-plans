_Independent challenge of the plan, 2026-12-25 (UTC). Row X332, plan rev 4 at e36fa74f. The text below is unedited._

**Verdict — Rev 4 needs revision before implementation.** The covariance identity is useful, and the pilots show a real improvement on the principal laws. They do not establish the proposed variance repair in general. I found counterexamples involving an ordinary parametric rule learner, weighted fits, MOVER and zero-SE contrasts, together with problems in the proposed evidence gates.

**A. Variance.** The appropriate target is the sampling variance of the estimation error against the realized fold rules’ own population value. The centred leave-two-folds-out identity is correct under its independence assumptions. Keeping \(Q_v\) is asymptotically defensible under additional convergence conditions. Leaving the difference uncentred changes the answer at first order under local alternatives. The positive part introduces upward bias even when the raw covariance estimate is unbiased. Neither operation supplies a consistent variance estimate at a general exceptional law. I give a three-fold calculation below.

**B. Evidence.** The principal coverage improvements in the CSV are genuine as measurements of the pilot implementation. The binomial pass calculations substantially check out. However, the CSV's variance and SE-ratio columns measure different quantities from those described in the plan and required by the study. The coverage floor and calibration band have repository precedents. The choice of cells, replication budgets and consequences of failure follows inspection of the pilots. Fresh draws protect the eventual measurement, but cannot independently validate those choices. Several cells can currently pass without demonstrating the claimed repair.

**C. Readers.** The three-variance MOVER calculation is the right starting point. Its claimed containment is false even with one learned value. The zero-SE rule confuses cancellation of curves with equality of treatment decisions and does not explicitly cover the native contrast constructor. The omitted SE readers include `validation/score.py:631,797,935`, `estimators/_point_summary.py:947,951`, `validation/drtmle.py:990,992`, and the multiplier critical-value reader at `inference/multiplier.py:1414-1434`. Some have limited reach, detailed below. The two refutation bootstraps also need explicit treatment.

**Counts — 7 blockers, 7 majors, 2 minors.**

## Blockers

### 1. A smooth parametric learner fails the proposed coverage floor

**Plan §§2, 2a, 2b, 5. Confidence high. Natural input.**

Consider three equal, independent folds, randomized binary treatment, a constant treatment effect, and a correctly specified regression estimating a treatment intercept. Learn the better of the two arms by the sign of its estimated effect. Compare the learned rule with treating nobody.

This requires no model selection, regularization, unstable nuisance learner or misspecification.

In units of the fold treatment-effect SE, write the fold estimates as \(Z_i+\delta\), with independent standard normal \(Z_i\). This is the ordinary limiting experiment for the bounded-outcome regression above. The fold rule is

\[
d_i=1\{Z_j+Z_k+2\delta>0\}.
\]

The error, multiplied by three, is \(S=\sum_i d_iZ_i\). Write \(K=\sum_i d_i\). The existing variance in these units is \(K\).

The true omitted covariance in these units is

\[
A=6E[\phi(Z+2\delta)^2]
=\frac{6}{2\pi\sqrt3}\exp(-4\delta^2/3).
\]

I integrated the normal density directly, using sorted fold errors and deterministic quadrature. These are limiting coverage probabilities with critical value 1.959964.

| Effect in fold-SE units | Existing | Existing + true covariance | True total variance | Proposed correction |
|---:|---:|---:|---:|---:|
| 0 | .9378 | .9721 | .9429 | .9417 |
| .5 | .9220 | .9558 | .9629 | .9230 |
| 1 | .9186 | .9311 | .9630 | **.9188** |

For reproducibility, sort the errors \(a<b<c\). With \(K=1\), only \(a\) contributes to the error. With \(K=2\), \(a+b\) contributes. In both cases the proposed pair products vanish. With \(K=3\), the only nonzero correction is \(2(b+\delta)(c+\delta)\) when \(a<-\delta\). Integrate with density \(6\phi(a)\phi(b)\phi(c)\). My grid spacing was \(1/240\) for the table. Refining the null calculation to \(1/500\) gave .94173 for the proposal and .94288 for the true total variance.

The proposal spends its extra variance on different samples from those where it is needed. At \(\delta=1\), even the proposed .92 floor is missed in the limit.

**Smallest fix.** Add this constant-blip, treatment-intercept-only learner as a gated challenge, including three folds and local alternatives. Withdraw the factual assertion in §2b that model selection is the remaining failure mode. The owner's label decision can then use the corrected facts.

### 2. The shipped covariance is first-order biased under local alternatives

**Plan §2, particularly “The estimate” and “At an exceptional law.” Confidence high. Natural input.**

Let \(a_v\) denote the fold weights, and define

\[
\theta_D=\sum_v a_v P Q_0(d_v,W),\qquad
F_v=(P_v-P)D_v(d_v).
\]

With independent validation blocks, fixed fold weights, known untruncated mechanism and training-only fits,

\[
\operatorname{Var}(\hat\theta-\theta_D)
=\sum_v a_v^2 E F_v^2+
\sum_{u\ne v}a_ua_v E F_uF_v
\]

for the one-step representation. The actual targeted estimator additionally needs the stated remainder control.

If \(G_v^u=(P_v-P)D_{uv}(d_{uv})\), conditioning on the data outside each omitted fold gives

\[
E F_uF_v=E[(F_u-G_u^v)(F_v-G_v^u)].
\]

**No finding on this identity.**

For the proposed implementation, define

\[
\begin{aligned}
L_{vu}&=F_v-G_v^u,\\
R_{vu}&=(P_v-P)\{D_{uv}(d_{uv})-D_v(d_{uv})\},\\
m_{vu}&=P\{Q_0(d_v,W)-Q_0(d_{uv},W)\}.
\end{aligned}
\]

Then the shipped \(T_{vu}=L_{vu}+R_{vu}+m_{vu}\). Its expectation as a product contains every cross-product of these three terms. The identity determines only the \(LL\) term.

For the example in finding 1, the exact and shipped raw products per ordered pair are

\[
E L_{vu}L_{uv}=E\phi(Z+2\delta)^2,
\]

\[
E T_{vu}T_{uv}=
E\left[\phi(Z+2\delta)+
\delta\{\Phi(Z+2\delta)-1(Z+\delta>0)\}\right]^2.
\]

I integrated these expressions over \([-8,8]\) with spacing .001.

| \(\delta\) | True pair covariance | Mean raw shipped product | Ratio |
|---:|---:|---:|---:|
| 0 | .091888 | .091888 | 1.00 |
| .2 | .087116 | .097517 | 1.12 |
| .5 | .065841 | .122351 | 1.86 |
| 1 | .024221 | .162913 | 6.73 |

The discrepancy survives multiplication by \(n\). It is present even with the nuisance-regression difference removed.

The regimes therefore need distinct conclusions.

- **Settled rule:** consistency on the \(n\)-variance scale follows with convergence of the fold and pair curves, suitable integrability, negligible remainder and \(m_{vu}=o_P(n^{-1/2})\). C3 alone is insufficient, as the plan partly acknowledges.
- **Exceptional law:** the raw mean can be correct for a global null with convergent nuisances. With fixed \(V\), the products have a nondegenerate limiting distribution. The estimator is generally inconsistent. A partially exceptional law also needs control away from its tie set.
- **Local effects:** neither consistency nor even a correct first-order mean follows. The table gives an explicit failure.

**Smallest fix.** State these three results separately. Describe the uncentred term as an empirically evaluated allowance outside the proven regime. Remove the assertion in §5 that the identity precludes calibration failure or estimator bias.

### 3. The study's SE-ratio gate is unsupported by its pilot

**`evidence/summarize.py:10-17`; `tests/studies/evidence/performance.py:226`; `tests/studies/evidence/properties.py:1091,1230-1235`; plan §5. Confidence high. Common input.**

The pilot calculates

\[
\sqrt{\frac{\operatorname{mean}(\widehat V)}
{\operatorname{mean}(e^2)}}
\]

after excluding draws with curve variance below \(10^{-14}\).

The repository calibration statistic uses

\[
\frac{\operatorname{mean}(\sqrt{\widehat V})}
{\operatorname{sd}(e)}
\]

for a varying truth. These differ even with exactly zero bias. The discrepancy can be large when the correction is variable, which is precisely the proposed application.

For example, take equally frequent estimated variances .25 and 1.75 and errors with mean zero and variance one. The pilot ratio is 1.000. The study ratio is .9114, below .93.

More directly, in finding 1 at the null, \(P(K=0)=1/4\). Even if the mean estimated variance were exactly correct, Cauchy–Schwarz bounds the mean-SE ratio by \(\sqrt{.75}=.8660\) when those zero SEs are retained.

The provided CSV cannot recover the actual calibration statistic. In `s_B3/all`, 2.43% of draws are already excluded, and in `e3/none` the share is 55.83%.

**Smallest fix.** Recompute the package's actual varying-truth calibration statistic on every pilot draw, including zero SEs. Size the calibration and coverage legs jointly. Keep RMS calibration as a separate diagnostic if useful.

### 4. The weighted stacked formula targets the wrong fold average

**Plan §§1, 2, 3.3; `interventions/learned.py:1231-1241,2061-2066`. Confidence high. Natural input.**

The stacked target uses \(W_v/W\), the validation fold's share of observation-weight mass. The plan repeatedly specifies \(n_v/n\).

For equal-sized folds with masses \(8,1,1\), let \(T_{12}=T_{21}=.1\) and the other entries be zero.

- Plan correction \(=2(.1)^2/9=.0022222\).
- Correct mass-weighted correction \(=2(.8)(.1)(.1)^2=.0016\).

With the same product on folds 2 and 3, the correct correction is .0002. The plan's answer is then 11.11 times as large.

A test of unequal row counts and a separate test of weights will miss this interaction.

**Smallest fix.** Use `LearnedRuleSplit.fold_weights`, or the same mass calculation at construction time. Apply the weights on both indices of every scalar and joint covariance product. Add a weighted stacked test with unequal masses.

### 5. MOVER containment fails for one learned value too

**Plan §§2, 3.6, 4; `inference/influence.py:2546-2567,2645-2675`; `inference/delta.py:526-567`. Confidence high. Less common but legitimate input.**

Take binary mean estimates \(p_1=.01,\ p_0=.50\), SEs .01 and .12, and curve correlation .8. Add .000021 to the learned mean's variance and the difference variance. Its new SE is .011. The implied correlation falls to \(.8/.1\times .01/.011\) with the appropriate original scale, i.e. \( .8(.01/.011)=.727273\).

Using the pilot's range-logit and MOVER formula, the upper distance from the difference changes as follows.

| | Upper distance | Upper endpoint |
|---|---:|---:|
| Existing | .176224 | −.313776 |
| Corrected | .174130 | −.315870 |

A null of −.315 lies inside the original interval and outside the corrected one.

The source is the nonlinear logit half-width. The covariance cancels algebraically in the implied-covariance formula, but the ratio of the recovered half-width to the SE changes.

This also invalidates the argument that the new interval inherits coverage by containment. Even genuine containment would establish a lower bound on coverage, not equality to .95.

**Smallest fix.** If containment is required, take the envelope with the original interval, including throughout the inversion grid and refinement. Otherwise withdraw the containment claim and add this regression example. Retain the full three-variance calculation.

### 6. SE zero does not identify a copied rule or a zero population contrast

**Plan §§0.8, 1, 2, 3.6, 4; `targets/builtin.py:859-900`; `inference/influence.py:2908-2955`. Confidence high. Natural for near-constant rules.**

There are three different conditions here.

1. The estimated contrast curve vanishes.
2. The two rules agree on the observed rows.
3. The two rules agree almost surely in the target population.

Neither implication is generally valid.

For example, let a learned rule differ from treating nobody only on a subgroup of probability .001, with outcome effect .5 there. At \(n=2000\), the probability of observing no subgroup member is \(.999^{2000}=.1352\). The population contrast is .0005. On the no-subgroup event a curve-based point interval misses it. The pilot's claimed .0001 maximum is not a bound.

Conversely, two policies can differ on rows with identical potential outcomes and zero relevant residuals. Their contrast curve is zero although their assigned treatments differ. Tiny positive observation weights also defeat the proposed “one row gives far more than the tolerance” argument.

The implementation plan names `smooth_contrast` and the ratio builder. Native `ate_learned_rule` is constructed separately through `ctx.finish` in `_learned_column_contrasts`. It need not pass either named site.

Finally, MOVER for two identical means is generally not a point interval. With \(p=.2,\ s=.03,\rho=1\), the arm limits are .147569 and .265262. The difference interval has half-width .012832. Its inverted p-value for zero is 1. The direct zero-SE Wald contrast has different behavior.

**Smallest fix.** Determine empirical equality from the realized arm codes, with the exact relevant rows, weights, strata, levels and splits. Use a separate numerical cancellation guard. Implement it at native and derived construction sites. State that the rules agreed on the evaluated rows and that unseen disagreements cannot be assessed. Test the native, MOVER and ratio outputs separately.

### 7. Several study gates accept the wrong result, and the fallback is contradictory

**Plan §§2a.4, 2b, 4, 5. Confidence high. Ordinary validation scenario.**

The following mutations can escape the proposed decision rule.

| Cell or route | Failure that can pass |
|---|---|
| B5, L1, L2, E1, M1–M7, R1 | An arbitrarily inflated SE gives coverage approaching one and clears a lower-only gate. |
| M1–M6 contrasts | Broken contrasts are reported where available, without an unambiguous binding rule for the affected estimates. |
| M6 | A stacked implementation using equal weights on equal-sized, unweighted folds never exercises the weighted error in finding 4. |
| R1 | An average of within-split corrections can overstate variance substantially and still pass. |
| P2 | Good coverage on a 99% interval inside the coverage band can coexist with a poorly calibrated or excessively long SE. |
| N1, N2 | Both controls concern B1. They cannot establish that the correction reaches the other compositions. |
| `contrast()` | A broken interval can fail its gate and retain the shipped behavior with its existing label. The label does not distinguish a diagnosed broken route from an unvalidated one. |

For M1–M7, L2 and E1, several laws, learners and composition details are not yet fixed. A “lower end at or above .92” gate cannot by itself diagnose whether the intended term worked.

There is also a direct contradiction. Section 2a.4 says that on a binding failure the term does not ship, and refers to the second option of §2b. That option explicitly says the repair ships anyway.

The repository already has .92 coverage and .93–1.07 calibration conventions. I found no evidence that those particular numbers were invented from these pilots. The extra .927 diagnostic threshold, the classification of cells as binding or descriptive, and the permission to change to a conservative reading after the design pilot lack independent operating criteria.

**Smallest fix.** Freeze a matrix of the estimand, reference, interval, calibration or length limit, failure accounting, negative control and action for every cell. Require a paired correction-disabled or deliberately broken route where the study is supposed to detect the correction. Define one binding fallback and an exhaustive result for each gate.

## Majors

### 8. “Added,” “needed” and the oracle have different meanings in the evidence

**`evidence/summarize.py:10-17`; `evidence/shipped_pilot.py`; `evidence/two_fold_pilot.py`; plan §§0, 2, 2a, 9. Confidence high. Every pilot.**

The CSV reports mean **raw** \(C\) as `added`, while `covers` and `se_ratio` use \(C_+\). The difference is recoverable approximately from the rounded table:

\[
\frac{E C_+}{E V}
=(1+\text{need})\,\text{se_ratio}^2-1.
\]

| Value pilot | `need` | Reported `added` | Actual clipped addition |
|---|---:|---:|---:|
| `s_B1` | .5333 | .5246 | .5391 |
| `s_P1` | −.0235 | .0191 | .0364 |
| `s_P2` | .0329 | .1453 | .1680 |
| `s_F2` | .1863 | .2875 | .2967 |

For P1, the mean addition is nearly twice the number cited as added. For P2, the new mean variance increases by about 16.8%, and mean interval length rises by 7.8%. The assertion that settled-law changes are 1–2% is not generally supported.

Moreover,

\[
E C_+=E C+E[(-C)_+].
\]

Clipping therefore biases an unbiased covariance estimate upward whenever it has a negative tail. It may improve symmetric-interval coverage through widening. It cannot fix the allocation of width across samples or imply nominal coverage.

`need` is an MSE deficit, including bias squared and errors of the baseline variance. `covers_true_sd` plugs in a common empirical RMSE on nonzero-SE draws. It does not add the true covariance to each draw's own curve variance. Finding 1 shows these oracles can disagree substantially.

The `two_fold_pilot.py` implementation also recomputes \(Q_{uv}\) and subtracts comparator-specific changes. Its `e3`, `e5` and `e8` rows are not universally the kept-\(Q_v\) implementation described as shipped. The separate `shipped_pilot.py` does implement that version.

**Smallest fix.** Report raw and clipped additions separately, bias, error variance, zero-SE frequency, unconditional coverage, conditional coverage and both oracles. Identify the exact implementation behind each table row.

### 9. Averaging split corrections estimates a different quantity

**Plan §§2, 3.5, 5; `interventions/learned.py:1649-1743`; `estimators/tmle.py:6428-6453`. Confidence high. Natural for repeated cross-fitting.**

For split errors \(E_r\),

\[
\operatorname{Var}(\bar E)=
R^{-2}\sum_{r,s}\operatorname{Cov}(E_r,E_s).
\]

The stored mean curve accounts for linear cross-split dependence. The proposed average of within-split corrections has no corresponding cross-split derivation.

An elementary counterexample uses complementary rules on the same partition in two seeded randomized fits. For a binary treatment, use \(d^{(2)}_v=1-d^{(1)}_v\). Their average score equals half the sum of the two fixed-arm scores. The rule-selection covariance cancels completely. Each split's pair-product matrix is unchanged by reversing both differences, so their average retains the entire correction.

The pilot already shows .5838 added against .5192 needed and .5106 against .4112, on the cheap version only. R1's coverage floor does not constrain this excess.

**Smallest fix.** Treat the repeated correction as a distinct heuristic pending a cross-split derivation. Include calibration and a complementary-rule cancellation witness. Do not describe the split mean as corrected by the identity.

### 10. A failed pair in only one split can crash aggregation or give inconsistent support

**Plan §§2a.2, 3.11–12; `interventions/learned.py:1714-1735`. Confidence high. Natural with few events, several repeats or sparse strata.**

Take two repeats with three folds. In one partition the rare arm appears in every fold. In another, it occurs in just two folds. Each ordinary outer training set still contains the arm. One pair complement in the second partition does not.

The plan specifies an experimental fallback for the failed pair. The existing split combiner raises `RuntimeError` on different support or inference records. The proposed `FoldTransfer` stack also expects a rectangular array of available terms. An absent record in one split needs an explicit rule.

A similar issue arises if only one level or stratum is unavailable.

This is also a factual qualification to §2b. The proposed label does read sample information through pair feasibility. That can select different subsets of samples, even though the label does not use \(U\).

**Smallest fix.** Preflight the complete requested family and splits before any pair learner. Define an atomic fallback and common support stamp for every dependent estimate, including pooled and stored reports. Measure both overall and conditional coverage by fallback status.

### 11. Frozen replay and covariance compatibility need additional provenance

**Plan §§1, 2a.2, 3.3, 3.11; `interventions/learned.py:692-749,893-924,1104-1130`; `estimators/_nuisance.py:1124-1147`. Confidence high. Natural for saved studies and sensitivity work.**

The proposed `FoldTransfer` contains \(T\), weights and the curve variance. These fields cannot establish that two records use the same row-to-fold assignment. Two different partitions of 2,000 rows into ten equal folds have identical dimensions and weights.

The plan promises refusal for incompatible folds without specifying a stored identifier capable of making that check.

A second conflict concerns `freeze_learned_rule(fold_rules=True)`. `_frozen_fold_rules` already refuses a different assignment or ambiguous matches. The proposed fallback for another seed cannot simply supersede that refusal for a repeated fit. A single realized arm vector cannot represent its several original rules.

A third issue concerns changed nuisances. A frozen replay on the same rows with another fitted mechanism or outcome regression is meaningful, but the pair rules are historical. Its \(T\) must use the replay's evaluation nuisances and correctly matched historical pair decisions. A matching array shape alone is insufficient.

**Smallest fix.** Store immutable split identifiers covering row order, assignment, pair indexing and level. Retain the existing full-fold replay refusal where required. Explicitly test incompatible same-sized partitions, repeated freezes, level switches and retargeted evaluation nuisances after serialization.

### 12. The critical-value and degrees-of-freedom arguments stop at the old curve

**Plan §§2, 3.7, 4; `inference/cluster.py:2069-2092`; `inference/influence.py:2340-2399`; `inference/multiplier.py:1048,1414-1434`. Confidence high. Natural with clusters or multiple learned values.**

With 30 equally weighted clusters and ten validation folds, the existing fold-evaluated reference has 20 degrees of freedom. Its justification concerns the within-fold centred cluster sums. An additional positive part of a dependent quadratic statistic has no demonstrated \(t_{20}\) reference.

Likewise, the ordinary curve-based small-sample degrees of freedom and skewness omit the pair contribution.

Šidák's guarantee for two-sided jointly Gaussian statistics is valid. The proposal explicitly addresses a regime in which the studentized errors need not be Gaussian. The Gaussian bound says nothing about that regime. For example, for two independent statistics with marginal coverage .937, joint coverage at the same critical value would be .878; selecting a Gaussian critical value cannot be justified from the covariance identity alone.

The study's 200-cluster cell does not exercise the important few-cluster reference. It also has no simultaneous-coverage cell.

**Smallest fix.** Retain the existing critical values as explicit approximations where necessary. Add a few-cluster, unequal-mass witness and a joint-coverage cell for strata or levels. Limit the formal Šidák claim to a justified joint Gaussian limit.

### 13. The correction's assumptions do not cover every advertised nuisance route

**Plan §§1, 2, 3.1, 3.3; `docs/technical-reference/point-treatment-tmle.md:1970-1980`; `estimators/tmle.py:2897-2900,9057-9082`. Confidence high. Common input.**

The exact calculation needs more than knowing the treatment probabilities as input.

- If the known probability is .01 and the evaluation denominator is truncated to .025, the residual term is scaled in expectation by .4. Its missing .6 multiplies the outcome-regression error. The conditional-mean equality fails in general.
- With an intermediate held at a level, the denominator also contains the probability of observing that level. Knowing treatment assignment does not make the whole mechanism known.
- With normalized weights and unequal cluster masses, fold means are ratios. The exact conditional zero-mean argument needs a population-mass normalization or an explicit ratio remainder.
- With estimated mechanisms, C4 for the original estimator does not automatically control nuisance substitutions in every pair difference. Pair-rule evaluations require their own positivity and remainder argument.
- Convergence of \(Q_v,Q_{uv}\) in probability without the relevant weighted \(L^2\) and moment control does not establish the expectation bound claimed for the kept-\(Q_v\) cross-products.

The correction for a zero-effect subgroup needs equivalent control on its complement. The global-null pilots alone do not establish this.

**Smallest fix.** Write the full evaluation score for each route, specify which fitted nuisance values enter \(T\), and name the corresponding extra assumptions. Add a partially exceptional law, a truncated-known-mechanism challenge and a level-specific mechanism challenge. Keep missing outcomes refused.

### 14. Pair-fit preflight, cost and randomness are incompletely specified

**Plan §§1, 2a.2, 3.1, 3.10, 5; `estimators/_nuisance.py:4481-4527`; `interventions/_rule_learners.py:87-106,388-428,605-662`; `interventions/learned.py:2887-2976`. Confidence high. Natural with custom learners.**

The basic count is correct, but the cost depends on the learner.

| Folds | Existing outer fits | Extra pairs | Total factor |
|---:|---:|---:|---:|
| 3 | 3 | 3 | 2 |
| 5 | 5 | 10 | 3 |
| 10 | 10 | 45 | 5.5 |
| 20 | 20 | 190 | 10.5 |

At ten folds, a five-inner-fold rule adds at least 225 inner training tasks before final-stage learners, nested size selection, arm-specific regressions and repeats. Five splits give 225 pair rules and at least 1,125 such inner tasks. EP size selection has an additional internal nuisance-refit path.

The current EP sieve check considers outer training sizes. Pair training at three folds can have only one third of the rows, and `size_at(m)`, basis rank and inner grouped partitions can change there. Checking arm and outcome-class presence alone cannot prevent every promised fallback failure.

The plan specifies pair seeds for `fit_fold_rule`. The companion outcome route accepts an already resolved learner. It needs an explicit seed policy preserving caller-supplied seeds, avoiding mutation and producing the same pair rule across worker counts. Different random seeds can also make \(T\) nonzero for reasons unrelated to cross-fold learning. Independent learner randomness preserves the centred identity but can inflate its clipped estimate.

Finally, `benchmark` relearns the **optimal** rule on short data (`sensitivity/omitted_variable.py:4832-4864`). It does not universally use a frozen learned rule. That point-only branch needs the cost opt-out too.

**Smallest fix.** Extend the existing planning and preflight machinery to actual pair sizes and all nested EP stages. Test seeded serial versus parallel results, explicit learner seeds, count by arm and level, and failure after an otherwise valid outer fit. Price the design pilot separately from the registered study.

## Minors

### 15. Several curve-SE readers remain outside the proposed audit

**Plan §§3.7, 3.9, 6. Confidence high on locations, medium on practical impact.**

The remaining readers and their appropriate treatment are as follows.

| Reader | Required decision |
|---|---|
| `validation/score.py:631` | The finite-value filter must inspect the same curve SE as the maximum at 629. |
| `validation/score.py:797` | The stored ordinary estimand-check SE must agree with its threshold at 789. |
| `validation/score.py:918-935` | `_estimand_diagnostic` reports an SE alongside the curve-scaled residual. |
| `estimators/_point_summary.py:947,951` | `_score_notes` independently recomputes residual/SE and its positive-SE guard. Otherwise the summary and diagnostic can disagree under declared stopping. |
| `validation/drtmle.py:984-994` | `_reference_se` is the independent default tolerance scale for direct `correction_check` calls. Ordinary learned fits have no reduced corrections, so the direct impact is limited. |
| `inference/multiplier.py:1048,1414-1434,1816` | `_critical_std_error` standardizes the curve process. Bypass this calculation on the Šidák route or explicitly retain the curve SE there. Full widths still need the full SE. |

The plan also omits explicit routing of `bootstrap_stability` (`validation/refute.py:4399-4441`) and `bootstrap_measurement_error` (`:4486-4554`). Both freeze the realized rule and collect refit SEs through `:4026-4038`. Their fixed-rule refit SEs should remain curve-only. The ordinary full-refit estimator bootstrap is a separate, already refused operation.

For comparison, `validation/nuisance.py:1452` and `inference/results.py:1657,1711` should retain the reported SE for repeat-spread diagnostics. The learner-assessment subsample ladder delegates to `refute` at `validation/_learner_assessment.py:3412-3458`. I found no separate learned-rule ladder denominator there.

**Smallest fix.** Use one curve-SE accessor throughout score diagnostics and record construction. Add assertions on displayed fields, summaries, direct correction checks and both refutation bootstrap records.

### 16. The pass-probability text needs its assumptions and uncertainty attached

**Plan §5. Confidence high. Routine design calculation.**

I independently summed binomial tails. For a two-sided 99% Clopper–Pearson interval whose lower endpoint must reach .92, the minimum success counts are as follows.

| Draws | Required covers | Pass at .927 | Pass at .935 |
|---:|---:|---:|---:|
| 4,000 | 3,724 | .1733 | .8548 |
| 8,000 | 7,423 | .3922 | .99494 |
| 12,000 | 11,117 | .6056 | .99992 |
| 20,000 | 18,499 | .8701 | >.99999 |

At 20,000 draws, fixed coverage .9322 passes with .999972. Integrating a normal pilot uncertainty of .0010 gives .999775. For .9319 with uncertainty .0026, I obtain .98584, close to the stated .987.

**No finding on the substantive binomial arithmetic.** The precision and scope are the issue. At the .927 design threshold, even 20,000 draws have a 13% miss chance for one reading. With 1,500 pilot fits at .935, the pilot standard error is approximately .00637. Additional registered draws cannot eliminate uncertainty that the underlying coverage is below the floor.

**Smallest fix.** Specify the predictive model, the count of individual readings included in the .10 budget, and what happens if a pilot cannot support that budget. Include the upper coverage limits, calibration, controls and truth-harness failures in the design calculation.

## What I checked and found sound

- **Estimand and centred identity — no finding.** The fold-rule population target is the appropriate varying truth. Training-sample learning variability should not be added again as variation of that target.
- **Pair reuse — no finding.** One common fitted pair rule for both validation directions is necessary, and the count \(V(V-1)/2\) is correct for the outer pair tasks.
- **Keeping the evaluation regression — no finding under the additional conditions above.** It gives zero rule-transfer term for fixed regimes and avoids introducing a separate comparator correction.
- **Main pilot coverage — no finding on transcription.** For B1, the CSV gives .8854 to .9368 for the value, .8454 to .9332 against none, and .8487 to .9364 against all. B2 and B3 also reproduce the advertised principal improvements. The boosting comparison supports rejecting the cheap extrapolation for that learner.
- **Two folds, in-sample fits, missing outcomes and ordinary full-refit bootstrap — no finding on feasibility.** The first two lack the required pair training construction. The latter two are already refused at `interventions/learned.py:2732-2735,3040-3045`.
- **Arm leverage — no finding.** The learned-rule composition goes through the label-only branch at `estimators/tmle.py:5342-5378`.
- **Joint positive-semidefinite projection — no finding on the stated algebraic inequality.** For symmetric \(C\), \(x^\top C_+x\geq\max(0,x^\top Cx)\). The plan appropriately acknowledges that the resulting diagonal can depend on the selection. This does not establish statistical calibration.
- **Retargets, stratum mixtures and stored copies — no additional finding on the intended propagation.** Carrying pair decisions with the appropriate regime set, rebuilding evaluation-score differences, applying stratum shares and preserving the records through serialization are sensible requirements.
- **Owner's label choice — no finding on the choice itself.** The facts supporting it require the qualifications above.

## What I could not check

I verified the library checkout at `102bf605ec25573e887bd28e4ba9e8636f43b79a`. I read the permitted plan, scope and pilot evidence only, together with relevant library, documentation and study infrastructure.

The permitted evidence does not contain the individual pilot draws, the imported X331 `regret_pilot` implementation, or the calculations attributed solely to earlier reviews. Consequently I could not independently recover the claimed zero-SE maximum error, median correction, negative-tail frequencies, package equivalence, review-only coverage numbers, or the proposed study's actual calibration probabilities.

I ran no library fit, study or test suite and changed no files. The numerical counterexamples and pass calculations used standard-library arithmetic and deterministic integration.