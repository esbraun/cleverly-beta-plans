_Independent challenge of the plan, 2026-12-25 (UTC). Row X133, plan rev 9 at a1a74945. The text below is unedited._

# Verdict — AMEND before implementation

The projected statistic is worth pursuing. Rev 9 does not yet establish the advertised level over its supported inputs, and its interpretation as a falsification of the fitted TMLE’s interval argument is too strong. Two proposed validation routes are impossible at the specified library revision. I would keep the row open and require another derivation and feasibility pass before writing library code.

## A–D

**A. Level.** The union-bound algebra is correct. Write \(\mu_v=E(T_v\mid\mathcal T_v)\), \(z=\Phi^{-1}(1-\alpha/(2K))\). On the event \(\left|\sum w_v\mu_v\right|\leq\delta SE\), rejection implies \(|T_v-\mu_v|>zs_v\) for at least one fold. Consequently the probability of rejection **and a true null** is bounded by the probability of failed centring plus the sum of the fold-tail probabilities. No fold independence is needed. The missing work is establishing those tails for the selected dictionaries, studentized statistics and admitted nuisance fits. The jackknife is deliberately inconsistent in some regimes where the plan invokes a standard normal limit. There is no general finite-sample level guarantee. I also found a substantial distinction between unconditional false rejection and false rejection among calls that return a reading.

**B. Initial fits.** The one-step remainder and its Cauchy–Schwarz bound are correct. Targeting can remove the entire initial bias, introduce bias through pooling, and change the outcome regression through mandatory probability shrinkage. The latter breaks the proposed derivation even with perfect initial outcome predictions. A finite-sample rejection concerns a specified initial-fit product at a specified tolerance. It cannot establish failure of an asymptotic rate or of every justification for the reported interval. The current rejection sentence crosses that line.

**C. Support.** The final veto cannot increase the unconditional rejection probability. Training-only dictionary selection has a different problem because the same training sample estimates the Gram matrix and selects its features. Further, conditioning on passing all support checks selects evaluation samples through the other folds. I found a bounded binary example with approximately 51% false rejections among readable samples under a conservative SE threshold, despite a tiny unconditional rate. I also found an exact zero denominator in step 5 on a substantial apparent rejection. The safeguards can remove almost all power on ordinary skewed outcomes.

**D. Study.** The mutation controls and distinction between fold and combined decisions are useful. L4 cannot run as specified. The SE calibration underlying the boundary laws differs materially from the default library calculation, especially for L8. Some fold gates have poor probability of passing at their own nominal rate. The support and veto thresholds were chosen using the same law families subsequently offered as validation. Independent seeds address Monte Carlo reuse, but do not provide an independent challenge to the selected rules.

## Findings by severity

| Severity | Count |
|---|---:|
| Blocker | 4 |
| Major | 8 |
| Minor | 3 |
| **Total** | **15** |

References to `plan.md`, `scope.md` and the pilots below are relative to `rows/X133`. Library references are relative to `src/cleverly` unless otherwise indicated.

---

## Blockers

### B1. The fold limit used in the proof is false as stated

**§§2.3–2.4 · `plan.md:127–149,153–164` · Confidence high**

For a symmetric order-three U-statistic, let \(\zeta_j\) denote the variance of its canonical order-\(j\) projection. Its variance is

\[
\frac{9\zeta_1}{n_v}
+\frac{18\zeta_2}{n_v(n_v-1)}
+\frac{6\zeta_3}{n_v(n_v-1)(n_v-2)}.
\]

The delete-one jackknife asymptotically weights these contributions by 1, 2 and 3. Thus even a Gaussian limit for the statistic standardized by its true SD does not imply the displayed standard normal limit using the proposed jackknife.

There is also a direct counterexample to the fixed-\(k\) argument. Take a balanced binary covariate \(W=\pm1\), \(e=1/2\), noisy binary outcome, intercept-only dictionary and both nuisance errors proportional to \(n^{-1/4}W\). Choose their constants to attain the CS boundary. Both projected errors vanish. The linear projection of the statistic vanishes too, despite conditional outcome variance bounded away from zero.

The same issue occurs when individual folds are degenerate while other folds carry the aggregate product. A boundary for the sum does not impose a boundary on every fold.

**Smallest fix.** Prove the required upper-tail inequality directly, separating projection slack, linear-dominant folds and degenerate folds. Establish the joint behavior of the statistic and jackknife in the regimes actually needed. Remove the blanket fold CLT until that is done.

### B2. The actual targeting operation breaks the initial-fit bound

**§2.2 · `plan.md:92–112,462–467` · `estimators/tmle.py:2110`, `fluctuation/iterative.py:722–746,1399–1419`, `utils/bounds.py:89–99` · Confidence high**

The default logistic solver shrinks initial probabilities to \([0.0005,0.9995]\) before calculating its first score. The stored initial outcome regression can contain values outside this interval.

Consider two covariate levels with probabilities \(2/3,1/3\), true treatment probability \(1/2\), true and perfectly fitted outcome means \(0.0001,0.9999\), and fitted inverse probabilities \(2,4\).

The initial outcome error is zero. After shrinkage the outcome errors are \(+0.0004,-0.0004\). The population targeting score is already zero because

\[
(2/3)(1/2)2(0.0004)
+(1/3)(1/2)4(-0.0004)=0.
\]

The targeted arm mean nevertheless has bias \(0.00013333\), which persists as \(n\) grows. The proposed \(B\Gamma\) is identically zero.

The argument also needs a lower curvature bound for the fluctuation equation. An upper bound of \(1/4\) on logistic slope does not supply one. The automatic propensity floor decreases with sample size.

**Smallest fix.** Define and test the actual pre-score, shrunk outcome fit for logistic targeting. Derive the result with explicit curvature, overlap, convergence and truncation assumptions for each supported targeting construction. Otherwise restrict the interpretation to the stored initial regressions.

### B3. Rejection overstates what the test falsifies

**§§1, 2.2, 3 · `plan.md:102–109,473–477`; `scope.md:55–61` · Confidence high**

Even accepting the proposed bound,

\[
\sum_v w_v CS_v\leq 2B\Gamma
\]

for an ATE. Exceeding \(0.75SE\) only implies \(B\Gamma>0.375SE\). It does not imply \(B\Gamma>0.75SE\).

More fundamentally, a rate is a statement about a sequence. A learner can have arbitrarily large error at 5,000 observations and be exactly correct from 10,000 onward. A single rejection cannot falsify its little-\(o\) rate.

For a simple example in the other direction, take constant \(e=0.5,\hat p=4,b=0.5,\hat b=0.65\). Then \(CS=0.15\). Population arm-specific targeting changes the prediction to 0.5 and removes the entire bias. The example works with either pooled or fold targeting.

Rev 9 correctly recognizes that the original targeting claim in the scope fails. Its replacement changes the scientific claim without resolving the scope's exit gate.

**Smallest fix.** Obtain agreement that the deliverable tests a finite-sample initial-fit CS tolerance. Print “Rejected the initial nuisance-error product tolerance of 0.75 SE” and explicitly distinguish the targeted estimator, asymptotic rate and coverage. If the original gate remains binding, park the row.

### B4. Two validation routes are unreachable

**§§1, 2a.2, 4–5 · `plan.md:36,321,488,537,549`; `estimators/composite.py:545–578`, `estimators/tmle.py:4569–4579,6746–6754` · Confidence high**

- Ordinary cross-fitted TMLE with missing treatment is explicitly refused. The exception is AdaptiveIPTW, which X133 itself refuses. W4 cannot exercise its claimed public route.
- L4 specifies missing outcomes and \(K=2\). Section 5 requires every two-fold cell to use fold targeting with fold evaluation. The missing-outcome contract explicitly raises on fold targeting.

The latter invalidates L4 and its corresponding combined cell C4 before any statistic is computed.

**Smallest fix.** Remove missing treatment from the current public coverage. Retain the indicator reduction as a mathematical unit witness. Move L4/C4 to supported pooled five-fold targeting and resize the gate.

---

## Major findings

### M1. The study uses the wrong population SE for the default fitted interval

**§§2a, 5 · `plan.md:513–541`; `pilot.py:225–229`; `pilot_dictionary.py:624–644,709–711`; `estimators/tmle.py:2108,9415–9430`; `estimators/_propensity_calibration.py:231–269` · Confidence high**

The pilots use an initial, uncalibrated influence curve. The library defaults to `calibrate_propensity=True`, uses targeted outcomes and applies an arm leverage correction.

L8 makes the discrepancy large enough to calculate directly. With constant fitted inverse probability 4, true treatment probability 0.5 and noise SD 0.5, calibration tends to inverse probability 2. Ignoring the small boundary perturbation, the variance contributions give

\[
V_{\rm pilot}=1+0.5(4^2)(0.5^2)=3,\qquad
V_{\rm calibrated}=1+0.5(2^2)(0.5^2)=1.5.
\]

The SE ratio is approximately **0.707**, far outside the proposed 2% check. Targeting the constant offset will not restore the missing factor.

**Smallest fix.** Solve the boundary using the population limit of the actual reported curve and specify all estimator settings. Alternatively explicitly disable calibration in the derivation cells, then independently validate default calibrated fits. Do not measure null size using draws whose reported-SE null is false.

### M2. Support selects false rejections among readable fits

**§§2.4–2.5 · `plan.md:176–188,209–230,356–357` · Confidence high**

I simulated \(K=2\), \(n=350\), intercept dictionary, independent fair binary treatment and outcome, constant \(\hat b=0.9,\hat p=2\), \(\delta=0.1,\alpha=0.05\). The true CS product is zero.

For a fold with \(m\) rows, \(u\) treated, \(y\) treated events and training inverse Gram \(M\), I used the exact distinct-triple statistic

\[
T=\frac{M(0.9u-y)}{m(m-1)}
\left[2(2u-m-1)-
\frac{M(u-1)(2u-m-2)}{m-2}\right].
\]

I recomputed its delete-one jackknife by the three row types.

Of 120,000 draws, 147 passed training support, 15 rejected and all 15 passed the final check. That is **10.2% among readable draws**, versus **0.0125% unconditionally**.

I then enumerated binomial probabilities, retaining treated counts 100–125 in each fold and using a conservative fixed SE of 0.06 in the threshold.

| Total \(n\) | Support probability | Rejection conditional on support |
|---:|---:|---:|
| 340 | 0.000167 | 51.28% |
| 350 | 0.001202 | 11.74% |
| 360 | 0.006126 | 2.85% |

The retained range omits negligible upper-tail mass here. The support rule selects upward treatment fluctuations in both evaluation folds. The outcome is bounded, ordinary and fully observed.

This does not disprove the unconditional asymptotic claim. It directly contradicts an interpretation of the returned reading as conditionally calibrated after support.

**Smallest fix.** State the unconditional error target explicitly. Report availability and conditional rejection alongside unconditional rates. Add a near-support-boundary null cell and reconsider issuing a numerical level on highly selected samples.

### M3. The final check divides by zero on a readable rejection

**§2.5 step 5 · `plan.md:225–230`; `pilot_dictionary.py:100–114` · Confidence high**

Use two 2,500-row folds, each with 1,250 treated and 625 treated events, an intercept dictionary and \(\hat b=0.65\). Let the two fitted inverse propensities be 2 and 4.

My exact calculation gives

| Fold | \(T\) | Jackknife SD |
|---|---:|---:|
| 1 | 0 | 0.003004 |
| 2 | 0.150060 | 0.015368 |

The combined statistic is 0.07503. After subtracting the critical-value penalty it still exceeds 0.054, comfortably above the ordinary \(0.75SE\) threshold.

In fold 1, \(\sum c_i=0\) exactly. The first estimated direction is identically zero. The unseen-event expression computes \(0/0\). The pilot propagates `NaN` into the effective counts and can block a rejection without an intelligible explanation. The second direction can vanish independently.

**Smallest fix.** Define zero-direction semantics explicitly, including individual zero arm directions and jointly zero directions. Check finiteness before calculating counts. Add this balanced witness to W13.

### M4. Gram concentration does not follow from the stated dictionary checks

**§§2.3–2.5 · `plan.md:141–159,206–234`; `pilot_dictionary.py:37–45,134–198` · Confidence high**

The matrix identity is correct for a fixed realized basis. The concentration argument treats that basis as fixed when applying a training-sample matrix bound. The default basis selects correlations, columns, knots and demotions using precisely that sample.

No uniform concentration argument or independent construction sample is supplied. At fixed dimension a suitable proof looks plausible. The plan also admits more covariates than training rows and arbitrary known user bases.

Moreover, `k log k <= m` for user dictionaries permits sequences of order \(n/\log n\). This does not imply \(k\log k=o(n)\).

Overlap and a density bounded below do not establish the claimed uniform eigenvalue bounds for arbitrary correlated covariates, dummy coding and data-dependent splines.

**Smallest fix.** State a restricted asymptotic design class and prove uniform Gram control for it, or decouple basis selection and Gram estimation. Give user bases an actual asymptotic budget and conditioning contract.

### M5. Five-fold feasibility is real but substantially narrower than claimed

**§2a.1 · `plan.md:243–247,288–307`; `pilot.py:207–239`; `pilot_dictionary.py:827–835` · Confidence high**

I ran 1,000 independent replicates per cell using seed 2091, binary \(W=\pm1\), independent fair binary treatment and outcome, \(\hat p=2+0.5W,\hat b=0.5+aW\), \(a=4D/\sqrt{2n}\). The dictionary exactly spans the error, and the true CS product and absolute projected bias both equal \(D/\sqrt{2n}\).

I used the population reference SE \(1/\sqrt{2n}\), exact empirical training Gram matrices, distinct-index statistics and delete-one jackknives. These are statistic simulations, not library TMLE runs.

| \(n\) | Folds | True product in SEs | Union power | Quadrature proxy | Truth oracle |
|---:|---:|---:|---:|---:|---:|
| 5,000 | 2 | 1.5 | 0.333 | 0.800 | 1 |
| 5,000 | 5 | 1.5 | 0.000 | 0.824 | 1 |
| 5,000 | 5 | 2.5 | 0.618 | 1.000 | 1 |
| 5,000 | 5 | 3.5 | 1.000 | 1.000 | 1 |
| 5,000 | 10 | 2.5 | 0.000 | 1.000 | 1 |
| 5,000 | 10 | 3.5 | 0.186 | 1.000 | 1 |
| 50,000 | 5 | 1.5 | 0.002 | 0.856 | 1 |
| 50,000 | 5 | 2.5 | 0.850 | 1.000 | 1 |

At the 0.75 boundary, rejection was 0.001 for two folds and zero for five and ten at 5,000.

Solving the population logistic targeting equation gave actual biases of approximately 1.41, 2.35 and 3.28 reference SEs at \(D=1.5,2.5,3.5\), respectively. These missed violations matter.

The 50,000-row result illustrates that increasing sample size need not make a 1.5-SE violation detectable. The relative sizes of the nuisance errors matter.

The pilot's “independent” version is a quadrature approximation, not an oracle knowing the truth. Also, the five-fold default-dictionary table cannot be reproduced by the supplied `POWER` list in `pilot_dictionary.py`.

**Smallest fix.** Add reproducible five-fold cells, a true CS oracle, and alternatives with different error ratios. Qualify the detectable-bias numbers by law and learner. Make the product decision on five-fold utility before implementation.

### M6. The proposed validation gates can reject a correctly calibrated method

**§5 · `plan.md:545–578` · Confidence high**

I recomputed the one-sided 99% Clopper–Pearson cutoffs and their binomial pass probabilities.

| Gate | Draws | Maximum rejections | Pass probability at nominal fold rate |
|---|---:|---:|---:|
| L1/L3/L4 | 8,000 | 122 | 0.9862 |
| L2 | 8,000 | 17 | **0.2967** |
| L2 | 16,000 | 42 | **0.6620** |
| L9 | 8,000 | 42 | **0.6621** |
| L9 | 16,000 | 94 | 0.9449 |

The plan's L2 calculation at 0.0012 is correct. Its actual nominal target is 0.0025. A valid method approaching nominal can fail that cell about 70% of the time.

Conversely, an ordinary-law test that suppresses nearly all rejections can pass the level cells. M1 tests some sensitivity to the critical penalty, but does not establish the right variance or all support behavior.

A red fold-tail cell cannot by itself establish that the combined level claim is false.

**Smallest fix.** Size against nominal and an explicit unacceptable alternative. Separate scientific failure of the combined rule from failure of a conservative fold-tail design expectation. Use a joint lower confidence bound on projected study pass probability.

### M7. Study controls reuse the tuning laws and omit important failure modes

**§§2a.3, 5 · `plan.md:410–440,550–578`; `pilot_dictionary.py:76–77,653–674,838–864` · Confidence high**

The veto limit is expressly selected by the reported search. L7/L8 then use the same left-out-level and curved-cost mechanisms. P2 uses the same attractive ordinary designs. This is development evidence with fresh draws.

There are additional mismatches.

- P2 gates the conditional share blocked among threshold exceedances. The pilot prints blocked draws divided by *all* draws. Its quoted 3% is not directly the gate input.
- L5/L6 can pass through excessive refusal. Neither has a minimum availability gate.
- M2 removes only unseen events. The displayed 0.13 developmental comparison removes the entire veto. They are distinct mutations.
- The dependent-fold pilot calculates its trigger using the other fold’s statistic, including that statistic’s training Gram and selected dictionary. Those depend on the learner’s own evaluation rows. It also uses empirical CS in the decision. This does not demonstrate the behavior of a legitimate training-only learner under the shipped rule.
- The proposed pilot sample of 2,000 for a 0.0025 tail expects only five events.

**Smallest fix.** Freeze the thresholds, add genuinely new law families and explicitly implement each mutation with its intended denominator. Require minimum readability in informative cells. Construct the dependent learner from its own training rows only.

### M8. Result routing, inference status and repeated-fit SEs need an explicit contract

**§§1, 2.5, 2a.2, 3–4 · `plan.md:201–203,313–329,456–471,490–492,594` · Confidence high**

I found these concrete route mismatches.

| Route | Library behavior and consequence |
|---|---|
| Two to four folds | `learners/crossfit.py:348–364` accepts ordinary cross-fitting from two folds. The future X310 behavior cannot be assumed at this checkout. |
| Repeated draws | `estimators/tmle.py:5224–5236,6253–6258` retains uncorrected draw SEs and corrects the combined result separately. W6 need not equal a separately fitted single-draw reported SE. |
| Withheld inference | `inference/influence.py:2979–2985,3018–3037` explicitly raises on `.std_error` when inference is unavailable. Zero SE is not the only failure. |
| Unconverged targeting | `estimators/tmle.py:10677–10704` permits returned fits with failed fold solves. Reading initial predictions is possible, but the interval statement needs qualification. |
| Retarget and truncation curve | `estimators/tmle.py:8998–9012` returns estimates and fluctuations. `assessment.py:1959–1981` returns a frame wrapper. Neither is the proposed retargeted `TMLEResult` carrying new bounds. |
| Categorical vectors | `data/causal_data.py:1500–1517` identifies all-categorical vectors as arm-coded discrete treatment. A blanket vector refusal excludes supported categorical fits. |
| Multiple aliases | `assessment.py:3059–3081,4152–4184` gates ambiguous defaults by the string `"ate"`. A new `estimand=None` needs explicit selection behavior, especially mixed supported and unsupported aliases. |
| Validation battery | `assessment.py:6685,6734–6738` distinguishes validation-owned operations from the diagnostics battery. `validate_result` does not accept the proposed argument mapping. |

A fit returning a result set also needs `.single()` or explicit level selection (`estimators/base.py:2542–2560`). Categorical alias resolution must honor arm labels that contain the contrast separator (`estimators/_estimand_kinds.py:179–208`).

**Smallest fix.** Define eligibility per alias and actual inference status. Test the first draw against its stored uncorrected SE, label it accordingly, and remove claims about the median interval. Replace W7 with two genuine fits or an explicit lower-level retarget witness. Dispatch on `has_arms`. Keep present and future fold policies separate.

---

## Minor findings

### m1. The eigenvalue threshold is rounded in the wrong direction

**§§2.4, 4 · `plan.md:155–158,495` · Confidence high**

The exact cutoff is \(\sqrt2-1=0.41421356\). At eigenvalue ratio 0.412, the standardized multiplier is

\[
1-(1/0.412-1)^2=-1.03686.
\]

Its absolute value exceeds one despite the ratio exceeding 0.41. W14 therefore asserts an incorrect implication.

**Smallest fix.** Use the exact cutoff in the derivation and witnesses.

### m2. Near-singular user dictionaries need a numerical refusal

**§§2.5, 4 · `plan.md:217–234,493`; `pilot_dictionary.py:37–45,166–188` · Confidence high**

For a two-column basis \((1,1+10^{-8}W)\) with balanced \(W=\pm1\), both columns have excellent individual support. The population Gram determinant is of order \(10^{-16}\). My ordinary floating-point second-moment calculation returned zero.

The pilot guards condition number above \(10^{10}\). The user-basis contract does not specify that guard or a singular-matrix refusal before computing leverage.

Repeated quantile knots also need a deterministic fallback before constructing a spline matrix, including covariates with five distinct values and a large majority at one value.

**Smallest fix.** Specify rank and conditioning checks for both basis paths, handle failed spline construction and Cholesky explicitly, and add these witnesses.

### m3. Unbounded study laws conflict with declared population bounds

**§5 · `plan.md:513–518,534–535`; `utils/bounds.py:344–350` · Confidence high**

A normal or lognormal outcome does not have finite population bounds. For L8 the approximate probability of crossing the upper bound per row is \(3.13\times10^{-10}\). Across 8,000 draws of 5,000 rows the probability of at least one exceedance is approximately **1.24%**.

A seed sweep can establish that a particular run stays inside its bounds. It cannot establish that the proposed law does.

**Smallest fix.** Use explicitly bounded and recentered noise, recompute its moments, and preserve the original unbounded law as descriptive stress evidence.

---

## Additional numerical checks

I independently checked the support cost with seed 812, 1,200 draws per noise law and 1,250 observations per arm. I centered the lognormal observations and computed the proposed intercept outcome count.

| Log SD | Median effective outcome count | Probability count reaches 100 |
|---:|---:|---:|
| 1 | 106.9 | 0.548 |
| 1.5 | 31.6 | 0.023 |
| 2.5 | 10.1 | 0.000 |

With two independent training complements at log SD 1, the corresponding approximate refusal probability is \(1-0.548^2=0.700\). This independently reproduces the plan's ordinary skewed-noise warning.

For the row-count threshold alone, 20,000 draws gave the following probabilities of both two-fold training complements reaching 100 treated observations.

| \(n\) | Treatment probability | Both pass |
|---:|---:|---:|
| 400 | 0.50 | 0.275 |
| 500 | 0.50 | 0.999 |
| 5,000 | 0.04 | 0.269 |
| 5,000 | 0.05 | 0.985 |

These checks support the claim that availability itself is a substantial part of the method's operating characteristics.

## What I checked and found sound

- **Statistic sign and normalization — no finding.** Independently expanding the kernel gives \(2M-M\Sigma M\). Subtraction cancels the first-order Gram error. The ordered triple normalization is \(1/[n_v(n_v-1)(n_v-2)]\). The pilot's distinct-index corrections and delete-one normalization agree with that derivation.
- **Projection inequality and contrast sign — no finding.** The two conditional means are \(e(\hat b-b)\) and \(e(\hat p-p)\). The signed projected product estimates the negative one-step remainder. Summing signed kernels before calculating variance preserves arm covariance.
- **Critical value and dependence — no finding.** The proposed critical values at \(\alpha=0.05\) are approximately 2.2414, 2.5758 and 2.8070 for 2, 5 and 10 folds. The deterministic union implication is valid for nonnegative random scales.
- **Final veto monotonicity — no finding.** Holding the preceding computation fixed, a veto can only decrease unconditional rejection.
- **Ordinary fold weights, missing-outcome reduction and saved arrays — no finding.** The library's equal-fold evaluation, stored nuisance arrays, recorded truncation bounds and missingness multiplication support these parts of the design. Missing outcome values are normalized before arithmetic in `data/validate.py:514–517`.
- **Declared complete propensity — no finding.** The library refuses bounds that would move the declared probabilities. The zero-product explanation is valid on this unweighted route.
- **Clusters, sampling weights, baseline strata, sequential products and other estimator families — no finding on excluding them.** Their sampling or targeting constructions require separate treatment. The screened-treatment route does not by itself invalidate training-only conditioning. Supplied split plans need no new blanket refusal when they satisfy the library's existing provenance checks.
- **Empty evaluation arm — no finding on the kernel.** Its contributions remain defined. A single-arm fold with no such observations can have zero jackknife variance, so W9 must distinguish a defined kernel from a reportable test.
- **Row-ending result.** The scientific and utility stop conditions in `plan.md:445–450` are recognizable. The scope's original targeting gate has already failed in its original form. Resolve that changed objective and the fold-tail proof before code. I found no evidence that the projected statistic is intrinsically useless, so I recommend amendment over abandoning the idea.

## What I could not check

I could not independently verify the contents of either cited paper. In particular, I could not confirm the alleged main-text sign and factorial errata, the appendix's conventions, the precise hypotheses and studentization in the 2023 paper's Theorems 3.1–3.2, its Condition W, the applicability of its early-stopping argument, Remark 5.1, or its impossibility statement. I also could not confirm the 2020 paper's known-Gram restriction, coverage interpretation or conclusions for estimated Gram matrices. The algebra above is independent of those textual claims.

I did not run the supplied pilots, import the library, run tests or execute a registered study. The numerical results are independent standard-library calculations. I did not establish a fixed-law asymptotic counterexample to the combined rule. The conditional-support example establishes a different and important reporting failure.

## Commands run

All commands were read-only. Repeated searches and numbered excerpts are grouped below by purpose.

| Command | Purpose |
|---|---|
| `Get-Content CLAUDE.md` | Read repository working agreements. |
| `git rev-parse HEAD` | Verify the library revision. |
| `git -C ../plans rev-parse HEAD` | Initial plans revision check, refused by Git's ownership check. |
| `git -c safe.directory=… -C ../plans rev-parse HEAD` | Verify the plans revision using a command-local setting. |
| `Get-Content … \| Measure-Object -Line` | Count the four permitted plan and pilot files. |
| `Get-Content … \| ForEach-Object …` | Read numbered excerpts covering all four permitted files and selected library source ranges. |
| `rg --files src` | Locate estimator, nuisance, fold, diagnostic and basis implementations. |
| `rg -n … src/cleverly/estimators` | Trace estimator subclasses, targeting, repeat assembly, refits, missingness, bounds, calibration and leverage. |
| `rg -n … src/cleverly/learners` | Check split validation, fold restrictions and seed handling. |
| `rg -n … src/cleverly/data` | Check outcome cleaning, treatment recording, known mechanisms and categorical vector coding. |
| `rg -n … src/cleverly/fluctuation` | Check the score, shrinkage, linear targeting and one-step paths. |
| `rg -n … src/cleverly/inference` | Check standard-error access, withheld inference and repeated estimates. |
| `rg -n … src/cleverly/assessment.py …` | Check capability resolution, aliases, validation, exposure-ranking composition and truncation curves. |
| `rg -n … src/cleverly/bases.py …` | Check basis eligibility, evaluation and numerical validation. |
| `rg -n … tests` | Locate and inspect existing cross-fitted capability fixtures and the discrete-law sample size. |
| `python -B -c …` | Simulate two-level projected alternatives and compare the union rule, quadrature proxy and truth oracle. |
| `python -B -c …` | Calculate binomial validation gates, lognormal support, rare-treatment availability, Gram cutoff and bound-exceedance probabilities. |
| `python -B -c …` | Solve population logistic targeting equations and check near-collinear moment calculations. |
| `python -B -c …` | Calculate the balanced zero-direction witness and its exact delete-one variance. |
| `python -B -c …` | Simulate 120,000 draws per sample size for selection by support. |
| `python -B -c …` | Enumerate the binomial support-selection example with a conservative fixed SE. |

A few initial source-path searches returned missing-path errors and were corrected using the repository's actual paths. No sandbox execution refusal prevented the numerical work. I opened no other file in `rows/X133`, made no changes and sent nothing externally.