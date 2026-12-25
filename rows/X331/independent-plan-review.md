_Independent challenge of the plan, 2026-12-25 (UTC). Row X331, plan rev 4 at 4793afe8d. The text below is unedited._

**Verdict — amend.** Keep the one-sided extension, make every fit receiving it experimental, and correct the inference and propagation specifications before implementation. I would not approve rev 4 as written.

**A. Regret estimate.** The jackknife scaling is right for balanced folds and an asymptotically linear learner. Its extension to adaptive learners is unsupported. Even under the ideal Gaussian model, estimating the spread adds appreciable noise and bias. At a true effect of one fold standard deviation, my calculation gives expected allowances of .086, .098 and .101 standard deviations for 2, 5 and 10 folds respectively, against expected regret .159. With 10 folds and fold correlation .99, the allowance falls to .011. With correlation .5 it rises to .257. The extra length is wasted at zero effect, frequently wasted when the optimal rule is almost perfectly learned, and inadequate for effects around one standard deviation, correlated learner bias and shrinkage. It is a useful heuristic with a containment argument, not a generally calibrated regret estimator.

**B. Selection.** Yes, the conditions select misses. The pilot itself establishes this, and the problem can be substantially worse. I constructed a five-fold, known-mechanism, positive-effect example in which the proposed label implies an unusually large estimated treatment effect. The Gaussian limiting calculation gives conditional coverage of the value at most .316 with treatment probability .1, and asymptotically zero for the contrast against treating nobody. The example uses a consistent but adaptive treatment-selection learner. The .82 and .78 figures are observations on particular pilots, not honest lower limits for the proposed label.

**C. Decision.** I would make every fit receiving the extension experimental. The extension has substantial value on the motivating law, and I prefer it to either fallback A or B. The reason to withdraw the label is that the proposed diagnostic can preferentially certify the realizations that give falsely reassuring inference. Reducing the total number of labelled misses achieves something useful, but does not establish the reliability of a labelled result. Stop rule (c) cannot adjudicate that choice. It accepts the known .858 failure by design, considers only two laws, and requires no minimum labelled sample or uncertainty assessment.

**Findings — 3 blockers, 7 major, 1 minor.**

## Findings

### 1. Blocker — The proposed support label can select almost exclusively incorrect intervals

**Plan §§2, 2a.3–4, 3.6.** `plan.md:80–83,131–140,164`; `src/cleverly/_support.py:447–465`; `src/cleverly/estimators/tmle.py:5555–5565`.

Consider independent randomized observations, no informative covariates, five equal folds, known probability \(g\) of treatment, and a small positive constant treatment effect. Use equal arm outcome variances to first order. Binary outcomes with means near .5 suffice.

A treatment-selection learner fits the two arm means on its training data. It retains the positive estimated blip only if its training-sample treatment statistic exceeds 2. Otherwise it returns a zero blip. This is consistent at every fixed positive effect. The true rule treats everybody, there are no ties in the population, and its regret vanishes sufficiently fast at a fixed positive effect. The learner can be implemented as a pretest followed by a restricted or unrestricted regression.

Here is what the proposed diagnostic does.

- If all five blips are zero, \(U=1\).
- If some are zero and at most four positive, the largest possible \(\bar b/s\) occurs with four equal positive blips and one zero. It is \(.8/\sqrt{.8}=.89443\). Thus \(U\ge 2\Phi(-.89443)=.37109\).
- Consequently, every labelled fit must have retained treatment in **all five** training fits. The allowance condition can only further restrict this event.

Let \(Z\) be the full-sample treatment statistic. Equal-fold training statistics average to \(\sqrt{4/5}Z\) under the Gaussian approximation. Every labelled fit therefore has \(Z>2.23607\).

Take a positive effect of .01 full-sample treatment standard errors. Conditional on selection, the standardized error of the treatment contrast exceeds 2.226, so the lower endpoint already misses. Extending its upper endpoint cannot help.

For the value, the correlation of the standardized treated-arm mean error with the treatment statistic is \(\sqrt{1-g}\). A conservative upper bound on conditional coverage is consequently

\[
\Phi\left(\frac{1.96-\sqrt{1-g}(2.23607-.01)}{\sqrt g}\right).
\]

| Treatment probability | Upper bound on labelled value coverage |
|---:|---:|
| .5 | .7074 |
| .2 | .4723 |
| .1 | .3156 |

This calculation uses the Gaussian local-effect experiment, with the independent component of the treatment mean independent of the training contrast statistics. It is a limiting counterexample, not a simulated package result. Each sufficiently small fixed positive effect is nonexceptional. The one-treatment qualification in the current library explicitly does not change a label.

Even without this construction, `evidence/labelled.csv:53–55` gives .8581 labelled versus .9218 unlabelled value coverage, and .8397 versus .8805 for one contrast.

**Confidence: high** in the selection mechanism and Gaussian calculation. **Smallest fix:** withdraw the supported label for the extended intervals. Retain U and the allowance as descriptive diagnostics, with the pilot numbers identified by law.

### 2. Blocker — The claimed p-value equivalence fails for MOVER

**Plan §§3.4, 4.** `plan.md:149,177`; `src/cleverly/inference/influence.py:2546–2568,2698–2744`; `src/cleverly/inference/delta.py:630–647`.

The proposed maximization over shifted nulls works for nested intervals. Correlated MOVER intervals need not be nested.

I evaluated the library's MOVER formula with arm means .7 and .7, standard errors .10 and .07, correlation .995, normal reference and zero residual margin. Both component means are interior and the covariance matrix is positive definite.

| Confidence level | Upper endpoint of difference |
|---:|---:|
| 68% | .017490 |
| 80% | .017957 |
| 90% | .016750 |
| 95% | .015912 |

For example, add an upper allowance of .005 and test a null of .022. The extended 95% interval excludes it, while the extended 80% interval includes it. The existing inversion searches for the last grid level containing the null. Its p-value is therefore at least approximately .20, despite exclusion at .05.

This issue already exists in the underlying interval family. Rev 4's proposed shifted-null inversion inherits it, and its test promises an equivalence that cannot hold.

**Confidence: high. Smallest fix:** specify a nested envelope for the intervals used for inversion, or explicitly qualify the inversion contract and test it only where nesting holds. Include this numerical witness. Changing only the shifted-null calculation cannot establish the stated property.

### 3. Blocker — The prescribed repeat contrast is on the wrong execution path

**Plan §§2a.2, 3.5, 4.** `plan.md:98,158–163,178`; `src/cleverly/estimators/base.py:861–871,1213–1219,1247–1297,1424–1469`; `src/cleverly/interventions/learned.py:1649–1670`.

The plan says `contrast()` takes the median of repeated learned-rule fits and must carry the largest allowance. The library deliberately sets `_median_draws` to **1** for a learned-rule fit, however many repeats it has. Both `contrast()` and `ratio()` operate on the reported means.

For split allowances .002, .004 and .030, the mean is .012 and the proposed maximum is .030. A linear contrast of the reported mean must use .012 in this example. The planned mutation test would reject the correct implementation. A nonlinear contrast has the further distinction that the function of the mean need not equal the median of the functions.

Also, `mean_over_splits` checks equality of split support records before aggregation at `learned.py:1713–1728`. Prematurely assigning different data-dependent support records can raise its defect error.

**Confidence: high. Smallest fix:** propagate the mean record through `mean_over_splits`, apply the reported contrast's gradient to that aggregate, and assign the combined label after combining. Replace the proposed maximum test with an unequal-repeat test of the actual public methods.

### 4. Major — The jackknife rationale assumes a learner stability model that the plan does not impose

**Plan §§2, 2a.2, 4.** `plan.md:75–83,99,106,130,171–173`; `evidence/jackknife_check.py:5–23`; `evidence/regret_pilot.py:150–184`.

For balanced folds write the first-order fold error as

\[
e_v=\frac{1}{V-1}\sum_{j\ne v}X_j,
\]

where the \(X_j\) are independent fold contributions of variance \(\tau^2\). Then a training fit has variance \(\sigma^2=\tau^2/(V-1)\), and distinct training fits have correlation \((V-2)/(V-1)\). Thus

\[
E\sum_v(e_v-\bar e)^2
=(V-1)\sigma^2(1-\rho)=\sigma^2.
\]

That proves the cancellation in the plan under these assumptions.

More generally, for exchangeable Gaussian errors of variance \(\sigma^2\) and correlation \(\rho\),

\[
\frac{s^2}{\sigma^2}\sim(1-\rho)\chi^2_{V-1},\qquad
\operatorname{Var}(\bar e)/\sigma^2=\frac{1+(V-1)\rho}{V}.
\]

The two quantities are independent. Even with the correct parametric correlation the coefficient of variation of \(s^2\) is \(\sqrt{2/(V-1)}\), giving 141%, 71% and 47% at 2, 5 and 10 folds. At ten folds, correlations .99 and .5 give expected squared spreads .09 and 4.5 times the actual training variance.

I integrated \(|b+\bar e|\Phi(-|b+\bar e|/s)\) and its square over independent normal and chi distributions by standard-library midpoint quadrature. All quantities below are in units of the true fold standard deviation.

| Folds | Correlation | \(b/\sigma\) | True expected regret | Mean allowance | SD of allowance |
|---:|---:|---:|---:|---:|---:|
| 2 | 0 | 0 | 0 | .0830 | .0793 |
| 2 | 0 | 1 | .1587 | .0857 | .0970 |
| 2 | 0 | 3 | .0040 | .0333 | .0787 |
| 5 | .75 | 1 | .1587 | .0982 | .0734 |
| 10 | .8889 | 0 | 0 | .1124 | .0585 |
| 10 | .8889 | 1 | .1587 | .1010 | .0644 |
| 10 | .8889 | 3 | .0040 | .0234 | .0432 |
| 10 | .99 | 1 | .1587 | .0109 | .0178 |
| 10 | .5 | 1 | .1587 | .2568 | .1113 |
| 10 | .5 | 3 | .0040 | .2220 | .1377 |

The plan's fixed-spread plug-in calculation omits a source of noise. Averaging over many rows cannot be presumed to wash it out. A constant-blip learner gives essentially the same estimated blip on every row.

For a small-sample illustration, take \(n=100\), balanced randomization, binary arm means near .5 and two folds. The training effect SE is approximately \(1/\sqrt{50}=.1414\). At an effect of that size the expected regret is .0224, the estimated allowance .0121 and its SD .0137.

The problem is visible in the pilots too. `evidence/regret.csv:15–17` gives true versus estimated regret of 1.178 versus .764 SE at two folds, .843 versus .683 at five, and .650 versus .525 at \(n=500\).

Two further limiting cases matter.

- Under no effect the entire positive allowance is wasted as regret protection. `regret.csv:7` gives .7594 SE with zero regret.
- A perfectly sign-correct learner can have very dispersed positive fold blips. With five predictions .01, .01, .01, .01, .21, the true regret is zero, \(\bar b=.05\), \(s=.1789\), the allowance is .0195 and U approximately .780. Conversely, perfectly correlated wrong predictions can give zero allowance and U.

Unequal validation masses, cluster sizes and adaptive tuning also break the simple balanced derivation. A nonconverged learner returning identical predictions across folds need not produce the larger spread asserted at line 106.

**Confidence: high. Smallest fix:** describe the calibration assumptions explicitly, distinguish fixed-spread and estimated-spread calculations, and add deterministic correlation, constant-sign and shared-bias witnesses. Keep the containment argument independent of calibration.

### 5. Major — C3f, C7 and C8 do not imply the claimed behavior of U and the allowance

**Plan §2.** `plan.md:78–87`; `docs/technical-reference/point-treatment-tmle.md:2763–2777`.

C3f concerns convergence of the decision rule. C8 concerns its regret. Neither condition alone bounds dispersion of numerical blip estimates.

For example, let the true blip be positive everywhere, and let the five estimated fold blips always be the five positive numbers in finding 4. Every decision is optimal, so C3f and C8 hold trivially, C7 holds, and U does not tend to zero. The added length need not vanish either.

At an exceptional law, a learner that always drops treatment gives \(s=\bar b=0\) and exactly zero allowance. This directly contradicts the unconditional statement that \(\sqrt n\widehat R\) does not vanish there.

There is also an important distinction between the signed blip estimate converging on independent new covariates and convergence on the training covariates used to construct most entries of the proposed slab. An interpolating learner can behave differently on those two sets.

**Confidence: high. Smallest fix:** state separate sufficient conditions on the joint fold predictions and their empirical evaluation, including the needed margin/rate and stability assumptions. Restrict the asymptotic-equivalence statement accordingly. Remove the unconditional exceptional-law claim.

### 6. Major — The standard-error comparison and boundary behavior are underspecified

**Plan §§1, 3.4–6, 4.** `plan.md:41,148–149,163,176–180`; `src/cleverly/inference/influence.py:2747–2755,2807–2844,3032–3058`; `src/cleverly/inference/results.py:1003–1029,1247–1276,1920–1945`; `src/cleverly/inference/delta.py:426–429,693–701`.

There are three concrete problems.

- **Units.** `std_error` is on the inference scale. The allowance is on the reported scale. For a ratio of 4 with log-SE .10 and a reported allowance .10, the raw quotient is 1.0, while the delta-method reported-scale quotient is .25. These give opposite labels. A transformed contrast has the same problem.
- **Zero and withheld SE.** A learned rule agreeing with a comparator on every row can give a zero contrast curve. Zero allowance divided by zero is undefined. A positive allowance with zero SE has a nontrivial extended interval but `wald_statistic` returns NaNs. Reading `.std_error` on a withheld estimate can raise an exception. Constant and out-of-range statuses explicitly suppress even diagnostic inference in `_inference_status.py:2361–2368`.
- **Clipping and containment.** A clustered identity-scale estimate .95 with SE .10 and upper allowance .01 has an old normal interval approximately [.754, 1.146]. Clipping the new interval to [0,1] produces [.754, 1]. The new interval does not contain the old one, although it preserves coverage for a target known to lie in [0,1]. The same distinction applies to bands.

**Confidence: high. Smallest fix:** compare allowances with SEs converted to reported units, define zero and nonfinite cases explicitly, preserve withheld statuses before handling nulls, and state containment after intersecting with the parameter space. Add exact tests of all three cases.

### 7. Major — Direct retargets and stored reports can escape the label check

**Plan §§2a.2, 3.5–6.** `plan.md:103–104,152–164`; `src/cleverly/estimators/tmle.py:1500–1532,5299–5312,5567–5625,9146–9179,9724–9735`.

The plan puts the new label in `_composition_labelled`. A public `TMLE.retarget()` calls `_retarget_detailed`, optionally rebuilds replicate estimates, records the result and returns. It does not call `_composition_labelled`. Some sensitivity sweeps separately call `_retarget_leverage`, which is why checking those alone would miss the public route.

A four-fold known-mechanism optimal fit is an immediate witness. Its reported fit must be experimental under the new rule. A direct retarget using the same cached nuisances can reconstruct the allowance without applying the new four-fold label.

There is a second distinction. `_carry_support` lowers support on stored draws and pooled/fold-evaluated reports using the combined estimate. A pooled copy with a different SE can cross .8 even if the reported copy does not. Merely copying the aggregate condition does not implement a test against each estimate's own SE.

**Confidence: high. Smallest fix:** separate calculation of the diagnostic from application of its support conditions. Run the latter on every publicly returned estimate at the appropriate aggregation stage, retaining the existing downward propagation of restrictions. Test direct retarget, sensitivity retarget, pooled and fold-evaluated copies separately.

### 8. Major — The route inventory omits the natural-course contrast and several distinct propagation cases

**Plan §§2a.2, 3, 4, 6.** `plan.md:95–108,144–163,175–182,243–251`.

| Route | Library evidence | Missing requirement |
|---|---|---|
| Natural-course comparator, alone and beside static regimes | `src/cleverly/targets/builtin.py:858–901`, `src/cleverly/estimators/tmle.py:8740–8766` | The sign follows `natural_course_flip`. With only the natural course, regime reference code zero still gives rule minus natural course by default. A generic code-zero sign check would reverse the allowance. |
| Public `ratio()` and odds ratio | `src/cleverly/estimators/base.py:1420–1479`, `src/cleverly/inference/results.py:1875–1945` | The builder's existing slopes are log-scale slopes. Reported-scale allowance gradients need the additional factor of the ratio itself. Test both numerator and denominator. |
| Intermediate-level nuisance selection and storage | `src/cleverly/estimators/_nuisance.py:1144–1145`, `src/cleverly/estimators/tmle.py:8554–8582` | `at_level` swaps the selected predictions and rules, and `_regimes` subsequently consumes and clears the plug-in slabs. The new moments must survive and switch with the level. |
| Full-row pseudo-outcome margin collection | `src/cleverly/interventions/_rule_learners.py:723–750` | The existing margin array contains only held-out predictions. The all-row evaluation currently retains only treatment decisions. Collect signed margins at the latter call, while the fold learner exists. |
| Clustered band with zero SE | `src/cleverly/inference/multiplier.py:1656–1709` | The range branch has an early `continue` for zero SE. Apply the extension after every branch or explicitly define the point-band exception. |

The plan names several parent routes, but its proposed construction-site audit would not catch these errors in sign, slicing, early returns or units.

**Confidence: high. Smallest fix:** add the listed witnesses to the route matrix and tests. In particular, test natural course alone with and without `reference=` and check that unrelated comparator estimates acquire no allowance.

### 9. Major — The pilot and study design overstate the evidence for the shipped interval and family pass probability

**Plan §§0, 2a.1, 5.** `plan.md:14,91,192–215`; `evidence/regret_pilot.py:138–184`; `evidence/check_against_package.py:10–28`; `evidence/ep_pilot.py:36–47`; `evidence/pass_probability.py:8–36`.

**Feasibility itself passes.** My arithmetic from `evidence/regret.csv:22` is as follows.

| P2 measure | Coverage | Gain over .8563 |
|---|---:|---:|
| Nominal target | .9500 | .0937 |
| Estimated allowance | .9510 | .0947 |
| True-regret allowance | .9632 | .1069 |

The true-regret version keeps the original lower endpoint and has enough headroom. For weak effects, `regret.csv:40` gives .8875, .9153 and .9235, so even the oracle extension does not reach nominal coverage. At `tiny_blip`, line 38, the oracle yields .9011 against .9101 from the heuristic. Wasted length can improve coverage for reasons unrelated to regret.

The evidence gap is that the pilots calculate coverage using symmetric 1.96-SE endpoints. The actual unclustered binary value takes range-logit limits (`influence.py:2448–2470`), and eligible differences can take MOVER. The ordinary fold-evaluated aggregate rebuilds differences without arm components (`tmle.py:12246–12271`), so one must establish the rule actually reached for each configuration. The package comparison checks three point estimates and SEs only. The EP pilot also uses symmetric limits despite fitting the package.

The reported family calculation multiplies marginal pass probabilities, including readings from the same draws. It also treats labelled denominator sizes as fixed. Neither independence nor those denominators have been established.

I recomputed the one-sided acceptance counts for the lower endpoint of a two-sided 99% Clopper–Pearson interval by direct binomial tail summation.

| Draws | Minimum hits for lower endpoint ≥ .92 | Pass probability at .925 | At .9375 |
|---:|---:|---:|---:|
| 8,000 | 7,423 | .1699 | .99977 |
| 4,000 | 3,724 | .0779 | .95664 |

This confirms the concern about the .925 contrast. It also shows why a red C cell can reflect the gate's power. The claimed family probability is not an exact joint calculation.

I independently counted the EP CSV. It has 978 draws and 862 passing the numerical diagnostic, with extended coverage .96524 and .96520 respectively under its symmetric calculation.

**Confidence: high. Smallest fix:** use actual package endpoints and actual support records in the fresh design pilot, including the D laws. Compute joint acceptance within shared-draw families or use a dependence-safe bound. Account for random labelled counts, missing estimates and failed fits.

### 10. Major — The stopping rule accepts the known failure and has contradictory outcomes

**Plan §§2a.4, 5.** `plan.md:134–140,198–208,216–232`.

The thresholds were selected after inspecting the pilots. The plan discloses this, and independent confirmatory draws are valuable. New draws do not make a criterion that accepts the observed failure capable of detecting it.

With the observed D5 value probability .8581 and labelled share .1841, 8,000 draws yield approximately 1,473 labelled observations. The conditional coverage SE is approximately .0091. The .82 stopping threshold is over four standard errors below the pilot rate. An accurate replication will overwhelmingly preserve the label.

The exceptional-law values used to justify the limits are particularly uncertain.

| Target | Labelled draws | Coverage | Approximate 95% sampling margin |
|---|---:|---:|---:|
| Value | 464 | .8233 | ±.0347 |
| Against nobody | 414 | .7802 | ±.0399 |

Those estimates do not establish population lower limits even for those pilot laws. Part (c) also lacks a specified outcome if the labelled denominator is zero or very small.

The rest of the stopping table has unresolved cases.

- Rule (b) requires most fits to be labelled and 3,000 labelled draws. `labelled.csv:35` shows P3 labels .239. At 8,000 draws that gives about 1,912 labelled observations. P3's separate decision can preserve support on a group too small for rule (b).
- The primary gate, with its independent seeds and .90 floor, has no explicit red-cell action.
- An upper-ceiling failure is a failed P1–P5 positive gate, while the final row of the table says overcoverage keeps the label. The precedence should be explicit.
- C3 failure is assigned to T46, although the composition registry places known-regime optimal contrasts in T57 (`src/cleverly/_support_rows.py:2036–2045`).
- L1 and L2 test label frequency only. An implementation suppressing every weak-effect label trivially satisfies them. L3 prevents universal suppression, but does not test whether the retained labels are reliable on either law.

**Confidence: high. Smallest fix:** make the extension decision and support decision separate. Withdraw support now, retain the P1/P2 efficacy and negative-control gates, specify one outcome for every gate including the primary, and run the decisive package pilots before investing in the full study. Any future support claim needs a prospectively justified conditional-coverage objective and a minimum denominator.

### 11. Minor — The pilot summary does not implement the full stated label

**Plan §§0, 3.6, 5.** `plan.md:25,39–43,164,202–205`; `evidence/summarize.py:32–43`.

The pilot's `inside` mask reads U and the allowance ratio. It does not read the five-fold condition, existing support status or the availability of inference. It also drops rows with missing U. Consequently `labelled.csv` describes a numerical screen on the subset with the needed pilot columns.

At P2, for example, the all-fit result has 2,144 observations, while the label analysis has 912 (`regret.csv:22`, `labelled.csv:32`). The difference is material when comparing selection and unconditional coverage.

**Confidence: high. Smallest fix:** call the pilot quantity a screen, include the fold condition, print the eligible denominator and missingness, and use package support records for the confirmatory analysis.

## What I checked and found sound

- **Feasibility — no finding.** The motivating P2 oracle gain exceeds the required gain, and the estimated extension reaches it in the pilot. The weak-effect oracle limitation is real.
- **Estimand and direction — no finding** for the ordinary two-arm optimal value and linear contrasts. The nonnegative regret identity and reversal when subtracting the optimal value are correct.
- **Variance and critical value — no finding** for retaining the existing influence curve, SE and reference distribution while adding a nonnegative allowance. This preserves existing asymptotic coverage on the admissible parameter space wherever the original inference is valid. It does not establish finite-sample calibration.
- **Flat-density calculation — no finding.** With constant local spread, integrating the Gaussian classification loss gives \(2f(0)s^2\int_0^\infty t\Phi(-t)\,dt=f(0)s^2/2\).
- **Ordinary nested-interval inversion — no finding.** The shifted-null range has the correct orientation, including for decreasing monotone transforms when the reported endpoints are ordered.
- **Weighting and strata — no finding** with the stipulated fold-local normalization, equal fold averaging and stratum-share marginal mixture. `src/cleverly/estimators/_strata.py:769–853,865–949` supports that construction and the empty-cell refusals.
- **Omitted-variable limits — no finding** with stripping the record before the standard-error transport and adding it once after the final clamp. The two returns at `src/cleverly/sensitivity/omitted_variable.py:4055–4059` both matter.
- **Band principle — no finding.** Extending each reported endpoint after the existing joint critical-value calculation preserves simultaneous coverage for admissible targets. Existing band exclusions remain relevant.
- **Scope — no finding** with keeping learned-rule estimands unchanged, leaving frozen replays without an allowance, or retaining the separate experimental treatment of unsupported learners and compositions.

## What I could not check

I reviewed the permitted plan, scope, pilot scripts and CSVs, and traced the relevant local library paths. I used standard-library arithmetic and quadrature only. I did not open other X331 material, modify files, run a test suite, run a study or import the library.

The raw per-replication files behind the two aggregate regret CSVs were unavailable in the permitted evidence directory. I therefore could not reconstruct their joint selection events, verify the independently reported composition pilots, or measure the actual package interval differences. The proposed implementation does not exist yet, so serialization, runtime behavior, resource use and end-to-end propagation remain to be verified. The analytical counterexample is sufficient to reject the general support claim without waiting for those checks.