# X126 source read: Díaz (2026), longitudinal causal inference under informative missingness (self-censoring model)

First-hand read on Eric's machine, 2026-11-25, at Eric's request through the coordinator ("does this
research present opportunities for cleverly's longitudinal modeling?"). The PDF is in
`cleverly-references\arxiv-2610.09234\`. **[derivation]** marks this session's own reasoning, never the paper's
claim. "Not read" means exactly that, and nothing below rests on it.

## 0. What was read

| item | status |
| --- | --- |
| Iván Díaz, "Longitudinal causal inference under informative missingness using the self-censoring model", **arXiv:2610.09234v1** (stat.ME, 6 Oct 2026), 3,117 lines of extracted text | Read the abstract, Sections 1 to 6 (pp. 1-26) in full, the Appendix A.2 finite-dimensional examples (Examples 1 to 5) and Assumption 16 of A.6. **The proofs (Appendix A.3 to A.7 and B.1 to B.8) were not read line by line.** v1 only; no published version exists to my knowledge. The paper has **no simulation study, no data application and no software link** in v1 (searched for "simulation", "application", "R package", "github": none; the Conclusion lists "more extensive evaluations of the finite-sample performance" as future work). |
| Susmann, Williams, Liu, Young and Díaz (2025), "Computationally and statistically efficient estimation of time-smoothed counterfactual curves", arXiv:2509.26554 | **Read afterwards: see `sources-2.md`.** The paper builds its curve estimator on it ("pool-and-smooth"), so the mechanics of pooling are described here only as this paper summarises them. |
| The nuisance-learning literature it cites (Muandet et al. 2020, Lewis and Syrgkanis 2018, Kallus et al. 2021, Bennett et al. 2023, Hines and Miles 2025, Miao et al. 2024, Chen et al. 2023, Li et al. 2023) | Not read. |

Roadmap and tracker context was read from `docs/roadmap.md` on cleverly-tmle `main` at `49d57a71` (2026-11-25) and
`TRACKER.md`. I did not read the package source, so statements about what cleverly ships are taken from the
roadmap.

## 1. What the paper contributes

**The problem.** Longitudinal observational data (electronic health records, claims) where covariates and outcomes
are observed only at visits `R_t = 1`, the visit process depends on the unobserved values themselves (missing not at
random), and treatments can only be changed at visits (prescriptions). The estimand is a **longitudinal modified
treatment policy** (Díaz et al. 2023) acting on treatments only, with the visit process left "at its natural value".
This is contrasted with the literature that intervenes on the visit process under a no-direct-effect assumption
(Neugebauer et al. 2017, 2020; Caniglia et al. 2019), which the paper rejects as the target (Section 1).

**Model (Section 2).** At each time `t` the variables `C_t` (covariates and outcomes) exist but are observed only if
`R_t = 1` (`L_t = C_t` if `R_t = 1`, a constant otherwise); baseline `C_1` always observed; `A_t` treatments;
structural equations `C_t = f(Ā_{t−1}, R̄_{t−1}, C̄_{t−1}, U)`, `R_t = f(Ā_{t−1}, R̄_{t−1}, C̄_t, U)`,
`A_t = f(Ā_{t−1}, R̄_t, C̄_t, U)`. The outcome is `Y_{t+1} = h(C_{t+1})` at a fixed time, or a curve over `t`.

**Two settings.**

1. **Observed-history adjustment (Section 3).** Assumption 1: at a visit the treatment depends on the recorded
   history `H_t` and noise; at a no-visit time it follows a **known deterministic continuation rule**
   `φ_t(H_t)` (for example whether a prescription is still active). Assumption 2: sequential randomization given
   `H_s`. Assumption 3: supported intervention. Assumption 6: piecewise-smooth invertibility of the policy
   (Haneuse and Rotnitzky 2013).
2. **Full-history adjustment (Section 4).** Confounder control needs the full latent history `F_s`, including values
   unmeasured at missed visits (for example patient preferences). Assumptions 8 to 14: sequential randomization
   given `F_s`, an **exclusion restriction on the visit indicator** (Assumption 9: the structural functions do not
   depend on past `R̄`), known treatment at no-visit times (Assumption 10), positivity of the full-data policy,
   a shadow-variable exclusion `A_s ⫫ R_{s+1} | J_s = 1, F_s, C_{s+1}` (Assumption 12), positivity of the visit
   probability (13), and **finite-memory Markov restrictions** of lag `k` (Assumption 14) to keep `J_s = Π R_j = 1`
   (all values observed) from becoming rare. The policy must be **stochastic at no-visit times**: a randomizer
   `ε_s ~ Q_s` with known law in the continuation rule `t_s(φ_s(H_s), ε_s)`, because a deterministic continuation of a
   continuous treatment gives a point-evaluation functional that is not pathwise differentiable (Section 4,
   remarks around Example 3, and Section 4.3).

**Identification (Theorems 1, 2, 4; Corollary 1).** The key device is the **shadow variable** (`A_t`, the treatment
vector, affects the visit `R_{t+1}` only through the latent `C_{t+1}`, Assumption 4) and an **inverse-probability
bridge function** `β⁰_t(H_t, C_{t+1}) = 1 / P(R_{t+1} = 1 | H_t, C_{t+1})`, which solves a single conditional moment
equation, `E[R_{t+1} β(H_t, C_{t+1}) | A_t, H_t] = 1` (display (1), Theorem 1). The unidentified full-data regression
equals `E[R_{t+1} Y_{t+1} β⁰_t | A_t = a, H_t = h]` (displays (2), (3)). The paper does **not** require the bridge to be
unique. It requires a **target-specific dual range condition** (Assumption 7, Assumption 15): the representer
`φ_t(H_t, C_{t+1}) := Ω_{t−1} E{Y_{t+1} ω_t(A_t, H_t) | R_{t+1} = 1, H_t, C_{t+1}}` (`ω_s` is the policy density ratio and `Ω_s = Π_{j≤s} ω_j`; Assumption 7, checked on the page) lies in the
range of the adjoint of the bridge operator `T_t`. Then `ψ_{t+1}(d̄_t) = E{R_{t+1} Ω_t Y_{t+1} β_t(H_t, C_{t+1})} = E{λ_t(A_t, H_t)}`
(Theorem 2, display (5)) is identified whichever bridge solution is used, and **Corollary 1 (display (6)) gives the
sequential-regression form**: build the complete-case pseudo-outcome `R_{t+1} Y_{t+1} b(H_t, C_{t+1})`, run the usual
backward MTP recursion. Under full-history adjustment the recursion gets a visit branch and a no-visit branch
(pseudo-outcome display (11)), and one bridge per time point.

**Estimation theory.**

- **Gradient, not efficient influence function.** Theorem 3 (observed-history) and Theorem 5 (full-history): the
  parameter is pathwise differentiable with gradient `D = D^seq + D^br`, where `D^seq` is the usual Díaz et al.
  (2023) sequential-regression term `Σ_s Ω_s {ϕ_{s+1} − m_s}` plus `q_1 − ψ`, and **`D^br(O) = −λ_t(A_t, H_t){R_{t+1} β_t(H_t, C_{t+1}) − 1}`** (display after Theorem 2, p. 11) is the contribution of estimating the bridge. `λ_t` solves the **adjoint equation** `T*_t λ_t = φ_t`. The paper does not project onto the tangent space: "Estimation based on these gradients does not necessarily attain the semiparametric efficiency bound ... a task we leave for future work" (Conclusion).
- **Second-order remainder (Propositions 1 and 2).** Observed-history: `|R_{t,2}| ≤ Σ_s ‖ω̂_s − ω_s‖ ‖m̂_s − m_s‖ + ‖λ̂_t − λ_t‖ ‖β̂_t − β_t‖` (L2(P) norms; uniformly bounded density ratios, bridges, representers and regressions assumed). Full-history: four terms: visit-time and no-visit policy density ratio errors times regression errors, the bridge-adjoint product at each time, and **mixed products of bridge errors across times** (`Σ_{r<s} ‖β̂_r − β_r‖ ‖β̂_s − β_s‖`) "specific to the full-history recursion". Root-n inference needs `R_{t,2} = o_P(n^{−1/2})` and cross-fitting.
- **Estimator (displays (7) and (21)).** `ψ̂_{t+1} = ψ̂^{seq}_{t+1} + n^{−1} Σ_i D^{br}_{t,j(i)}(O_i)`. The first term is "the cross-fitted **longitudinal TMLE or sequentially doubly robust (SDR) estimator**" of Susmann et al. (2025) built on pooled-and-smoothed regressions, "treating the fitted bridge function as fixed within each training fold" (but Susmann et al. give only an SDR estimator: `sources-2.md`). The second term is an **additive one-step correction** for the bridge. So the final estimator is a **TMLE/SDR estimator for the sequential part plus a one-step add-on**, not a single substitution estimator; the paper itself lists targeted and one-step and double-ML estimators together as admissible (Section 3, before Theorem 3).
- **Inference.** Pointwise standard errors from the empirical variance of the cross-fitted gradients; **simultaneous confidence bands across outcome times** from the joint **multiplier bootstrap** of the gradients (as in Susmann et al. 2025); the covariance across outcome times is `Σ_{tr} = cov{D_t(O), D_r(O)}` (Section 3.2).
- **Pool-and-smooth (Section 3.2, 4.4).** The regressions `m_{t+1,s}` for all outcome times `t+1` and recursion steps `s` form a lower-triangular array; regressions at the **same lag `ℓ = t − s`** (the same number of backward recursion steps from the terminal regression) are pooled into one regression with **calendar time `t` as a predictor** (`m_ℓ(a, h, t)`), fitted diagonal by diagonal from `ℓ = 0` up. A learner saturated in `t` recovers separate fitting; smoother learners "borrow information across outcome times", useful "if the outcome is sparsely measured at any given time `t`".

**Nuisance estimation (Section 5).**

- **Sequential regressions:** standard learners, cross-fitted, one sample split propagated through the whole backward recursion; for full history, fitted among `J_s^{(k)} = 1`; intervention-randomizer expectations by closed form or Monte Carlo (Section 5.1, 5.4).
- **Policy density ratios (Section 5.2):** classification (Qin 1998; Díaz et al. 2023: numerator rows with the intervened treatment, denominator rows with the observed treatment, odds `e/(1−e)`), or **Riesz or Bregman density-ratio losses** (Chernozhukov et al. 2018; Hines and Miles 2025). The full-history method needs two ratios: the visit-time policy `ω^d_s` and the no-visit continuation `ω^t_s`, both by classification restricted to `J_s^{(k)} = 1`, with draws of `ε_s` for the numerator sample.
- **Bridge and adjoint functions (Section 5.3):** ill-posed conditional moment problems `E{M_s β(V_s) − 1 | B_s} = 0` and `E{M_s[λ(B_s) − φ(V_s)] | V_s} = 0` (`B = (A, H)`, `V = (H, C_{t+1})`, `M = R_{t+1}`), solved by sieve minimum distance (Newey-Powell; Ai-Chen; Chen-Pouzo), the RKHS maximum-moment criterion (Muandet et al. 2020), adversarial and minimax GMM (Lewis-Syrgkanis; Dikkala et al.; Bennett et al.; Kallus et al. 2021; Bennett et al. 2023, which treat shadow-variable MNAR models explicitly), proximal-bridge methods (Kompa et al. 2022). The paper does not choose one; it **stacks a library by cross-validation using the maximum-moment loss**: `argmin_{ω ∈ simplex} ωᵀGω` with `G_{mm′} = n_s^{−2} Σ_{i,j} r_{im} r_{jm′} k_B(B_i, B_j)` (display (22)), `r_{im} = M_i β^{(m)}(V_i) − 1`; convex combinations of exact solutions are exact solutions, and positivity is preserved for positive candidates. Adjoint stacking uses only validation rows with `M = 1`. Nested cross-validation inside each outer training fold keeps the outer fit independent of the validation fold (Section 5.3.2).

**Stated limits.**

- **The dual range condition can be restrictive.** Appendix A.2, Example 5: with a **binary shadow variable** the adjoint's range is span{1, e(c)} with `e(c) = P(A = 1 | R = 1, C = c, H)`, and for a static intervention the condition requires `h(c) e(c) ∈ span{1, e(c)}`, which will rarely hold for a general outcome function `h`. Example 3 shows the target is **not identified** when the condition fails; Example 4 shows a case with no bridge solution. The paper's suggestion is to enlarge the shadow vector `A_t` with dose or concomitant treatments, at the cost of a harder exclusion restriction (Section 3, after Assumption 7).
- **No sensitivity analysis** for violations of the shadow-variable exclusion (Conclusion, "important directions").
- **No efficiency claim.** No finite-sample evidence.
- **Assumptions untestable from the observed data** (the bridge and shadow-variable restrictions): plausibility is argued from subject-matter, in the paper's words "defensible in administrative health data when `C_{t+1}` contains a sufficiently rich representation of the patient's health status".

## 2. Which cleverly rows it touches (from the roadmap at `49d57a71`)

| roadmap item | what the roadmap says now | what this paper gives it |
| --- | --- | --- |
| Longitudinal MTP and `LTMLE` / `SDR` machinery, `HazardMTP` | shipped; LMTP is the Díaz et al. (2023) framework; classifier and density ratio routes; policy-weighted variance (Fix-18 and the `X40` studies) | the **same classifier ratio** (Section 5.2 repeats Díaz 2023 §5.4); the estimator's sequential part is stated as "a longitudinal TMLE or SDR". Nothing new for the MAR case. |
| [F16](#f16-longitudinal-sensitivity-bound-estimation) (d), "a missingness tilt of the censoring nodes on a longitudinal fit": refused, kind *identification*, "No source read here gives one for `LTMLE`" | refusal with missing argument: a tilt law at each censoring node | **Not the same thing.** The paper identifies the target under MNAR by a shadow-variable exclusion, it does not give a tilt (sensitivity) parameterization. It is a candidate source for an *identification* route under a new assumption, not for F16 (d). |
| [X63](#x63-missing-data-intermediates-and-designs) and [X53](#x53-missing-outcome-cv-tmle-variants), the missing-data refusals | missing outcomes, treatment missingness, and intermediates under MAR (the response mechanism "may depend on the treatment" so `A` is not identified under a continuous treatment) | The paper is the first source read here that identifies longitudinal policy effects when the **missingness depends on the unobserved value**, for MTPs. It is a different assumption family; none of X63/X53 parts becomes available by it. |
| [X99](#x99-history-dependent-treatment-effects-by-targeted-estimation) History-dependent treatment effects | "source audit: no targeted estimator of these effects has been read here" | **Nothing.** The paper's double index `(t+1, s)` is outcome time versus recursion step for curve pooling, not an effect that depends on history. |
| [X91](#x91-survival-targets-across-the-estimators), [X6](#x6-continuous-time-survival-and-competing-risks) survival and hazard engines | hazard, discrete and continuous-time engines; censoring by a hazard | **Not a fit.** The paper is discrete-time with a visit indicator; outcomes at visits only. Death or event outcomes recorded regardless of visits are not treated. Competing risks and censoring hazards are not discussed. |
| [R1](#r1-nested-riesz-engine-and-initial-catalog) Nested Riesz engine | direct Riesz learning replaces analytic representers; plug-in plus `α(Y − f)` form | Section 5.2 names the same density-ratio learner family (Riesz and Bregman losses, Chernozhukov et al. 2018; Hines and Miles 2025) as an alternative to the classifier. The **adjoint function** `λ_t` is a Riesz-type object defined by a conditional moment equation (`T*λ = φ`), but it is not an analytic representer of the R1 kind. |
| [X92](#x92-plots-and-visualizations), curve outputs of `LTMLE` | plots of a longitudinal fit | Simultaneous bands across outcome times by multiplier bootstrap of the gradients (Susmann et al.), and the pooled-and-smoothed curve. |
| MTP declarations and policy classes (`interventions/`, X64, X75) | policies read the natural treatment and the history | the policies of Examples 1 (grace period), 2 (dose escalation when `R_t(d̄) = 1` and systolic blood pressure > 140) and 3 (random continuation of a dose) **read the counterfactual visit indicator `R_t(d̄_{t−1})`**, which cleverly's policy declarations may not expose. Not verified against the code. |

## 3. Assessment: opportunities that fit, and what does not

### Fits (ordered by how little new theory they need)

1. **Pooled sequential regressions across outcome times for multi-horizon `LTMLE`/`SDR` curves (pool-and-smooth).**
   The mechanism is in Susmann et al. (2025), which this paper only summarises: lag-`ℓ` diagonal pooling with calendar time as a
   predictor, and a **joint multiplier-bootstrap band** over horizons. **Correction after reading Susmann et al. (see
   `sources-2.md`): their estimator is a cross-fitted SDR estimator with an isotonic calibration step, not a TMLE.** Díaz (2026) writes
   "cross-fitted longitudinal TMLE or sequentially doubly robust estimator" for the first term of his estimator, but Susmann et al.
   give no TMLE variant. A TMLE-first pooled version would need its own derivation (`sources-2.md`, section 5). The roadmap has no item
   for it (no match for Susmann, pool-and-smooth, or time-smoothed in `docs/roadmap.md` or `TRACKER.md`). **[derivation]** It would touch
   the `LTMLE` and `SDR` multi-horizon curve and the survival curve bands (X91, X92).
2. **Policies defined on the visit process with a known continuation rule (grace period, escalation at visits, random
   continuation), as declarations, under the MAR special case.** **[derivation]** If the visit mechanism is MAR
   (`R_{t+1} ⫫ C_{t+1} | H_t, A_t`), the bridge is `1 / P(R_{t+1} = 1 | H_t, A_t)`, an ordinary inverse-probability-of-observation
   weight, and the paper's recursion (Corollary 1) reduces to a sequential regression with a censoring-weighted terminal
   pseudo-outcome plus the Díaz et al. (2023) policy ratios: the existing `LTMLE`/`SDR` machinery with a policy that reads the
   counterfactual visit indicator. That policy class, and the two density ratios of Section 4 (visit-time and
   no-visit continuation, the latter needing a **randomizer with a known law** so the functional is pathwise
   differentiable), are the paper's contribution that is usable without the shadow-variable machinery. Whether the shipped
   declarations can express `R_t(d̄)` was not checked.
3. **Riesz or Bregman density-ratio learners as an alternative to the classifier ratio** (Section 5.2): already the subject of
   R1; the paper adds no result.

### Possible but large

4. **The shadow-variable identification for MNAR visit processes** (observed-history and full-history settings). It would be a new
   identification family for `LTMLE`/`SDR` fits with a declared visit process, a declared shadow-variable vector (the treatment components),
   an ill-posed bridge solver stacked by the maximum-moment criterion, and an adjoint solver. Obstacles stated in the paper
   itself: a restrictive dual range condition (fails readily with a binary shadow variable: Example 5), a harder exclusion restriction,
   no efficiency theory, no simulations or software, no sensitivity analysis. Under the TMLE-first rule the **bridge term is a
   one-step add-on** (display (7)) and not a targeting step, so the estimator would be "TMLE for the sequential part plus a
   one-step correction", and a substitution (TMLE) estimator for the whole gradient is **not derived**. **[derivation]** One
   way a TMLE might absorb `D^br` is an extra fluctuation of the terminal pseudo-outcome regression with the adjoint `λ_t` as its clever covariate;
   this is not in the paper, and it is not shown that it solves the score equation of the bridge restriction. Recommended
   status: a source-audit item that waits for a finite-sample evaluation by the author or others, not a build.
5. **Finite-memory (lag-`k`) restrictions** (Assumption 14) to keep complete-history cells supported: a **design option** relevant to
   the heavy-weights and positivity work (the `X40` studies, `mtp-pricing-calibration`). The paper does not study its bias
   or variance.

### Does not fit

- **Hazard, continuous-time and competing-risk engines (X91, X6):** the paper has no survival, hazard or event-time content.
- **History-dependent effects (X99), controlled direct effects, mediation, separable effects:** not treated.
- **Sensitivity analysis and bounds (F16, F13):** not provided; the paper lists them as future work.
- **A TMLE-first fit for the MNAR part:** none yet (the correction is one-step).
- **Static or discrete-binary treatments with a binary shadow variable:** the identification condition is likely to fail there (Example 5).
- **Evidence:** there are no simulations in the paper, so none of its estimators can be cited as validated.

## 4. Short answer for the thread

The paper is mostly **new identification and estimation theory for a visit-contingent, missing-not-at-random longitudinal MTP**, and
for the shipped MAR-based `LTMLE`/`SDR` machinery its directly usable pieces are (1) pool-and-smooth multi-horizon curves with
simultaneous bands (Susmann et al. 2025, read in `sources-2.md`: an SDR estimator, not a TMLE), and (2) policy declarations that read the counterfactual visit
with a known continuation rule. The shadow-variable MNAR route is a larger bet: untested, with a restrictive range condition and
a non-TMLE correction term.

## 5. Not read

The proofs (Appendix A.3 to A.7, B.1 to B.8) beyond what is quoted; every cited nuisance-learning paper; the
package source; any author software (none is announced).
