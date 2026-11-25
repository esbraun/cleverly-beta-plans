# X126 source read, part 2: Susmann et al. (2025), pool-and-smooth effect curves; and how hard a TMLE of Díaz's visit-bias correction would be

First-hand read on Eric's machine, 2026-11-25, at Eric's request through the coordinator ("read the companion paper next";
"would the TMLE version of the visit bias correction be hard to derive?"). The PDF is in
`cleverly-references\arxiv-2509.26554\`. Part 1 is `sources.md` (Díaz 2026, arXiv:2610.09234). **[derivation]** marks this
session's own reasoning, never a paper's claim. "Not read" means exactly that, and nothing below rests on it.

## 0. What was read

| item | status |
| --- | --- |
| Susmann HP, Williams NT, Liu R, Young JG and Díaz I, "Computationally and statistically efficient estimation of time-smoothed counterfactual curves", **arXiv:2509.26554v1** (stat.ME, 30 Sep 2025) | Read the whole main text (pp. 1-18) and the Supplement S1 to S3 (the isotonic Lemma 1, the proof sketch of Theorem 1, the additional simulation tables). The proof of Lemma 1 and the proof of Lemma 2 and 3 of S1 were skimmed, not checked. v1 only. |
| The `lmtp` R package `curve` branch (`https://github.com/nt-williams/lmtp/tree/curve`) and the reproduction repository (`https://github.com/herbps10/effect_curve_paper`) | Named in the paper (Section 4); **not opened**. |
| van der Laan, Ulloa-Perez, Carone and Luedtke (2023), "Causal isotonic calibration"; McGrath et al. (2025); Shahu and Malinsky (2025); Díaz, Williams, Hoffman and Schenck (2023) | **Not read** here (the last was read for Fix-9; see `rows/Fix-9/sources.md`). |
| cleverly's current state | Read from `docs/technical-reference/longitudinal-tmle.md` and `docs/roadmap.md` on cleverly-tmle `main` (`49d57a71`, 2026-11-25). I did not read the package source. |

## 1. What Susmann et al. propose

**Problem.** Effects of a longitudinal modified treatment policy (LMTP, Díaz et al. 2023) on a **time-varying outcome** `Y_t`, reported
as a **curve** `t ↦ ψ(t + 1) = E[Y_{t+1}(Z̄^d_{t+1})]`, `t = 1, ..., τ` (Section 2.2). The effect curve is the contrast of two such curves.
Motivation: electronic-health-record "clinical cohorts" where an outcome such as blood pressure is measured sporadically, so
"there may be relatively few individuals with a measure ... at exactly 10 months", and an estimator that fits each outcome time separately
cannot "borrow" from months 9 and 11 (Section 1).

**Data structure (Section 2).** `X = (L_1, A_1, ..., L_τ, A_τ, L_{τ+1})`, `A_t = (Z_t, R_t, C_t)`: treatment `Z_t` (discrete or continuous),
**`C_t` loss to follow-up** (1 if still in the study at `t + 1`) and **`R_t` outcome measured at `t + 1`**, two kinds of missingness of
`Y_{t+1}` handled differently ("missing data due to loss-to-follow-up ... and missing data due to sporadic outcome data
collection"). For an event outcome, a binary at-risk indicator `N_t` (outcome has not occurred before `t`) is added; `N_t = 1` for a numeric
outcome. The intervention is on `Z̄` and `C̄` and sets `R_{t−1} = 1` ("together with an intervention `R_{t−1} = 1`").

**Identification (displays (1) and (2)).** `m_{t+1,t}(z_t, h_t) = E[Y_{t+1} | C_t = N_t = R_t = 1, Z_t = z_t, H_t = h_t]` (the terminal regression
conditions on `R_t = 1`); for `s < t`, `m_{t+1,s}(z_s, h_s) = E[N_{s+1} · m_{t+1,s+1}(d(Z_{s+1}, H_{s+1}), H_{s+1}) | C_s = N_s = 1, Z_s = z_s, H_s = h_s]`
(**only `C_s = N_s = 1` is required at earlier nodes, not `R_s = 1`**); `ψ(t + 1) = E[m_{t+1,1}(d(Z_1, H_1), H_1)]`. Missingness is ignorable given history
(Assumptions 1 to 3 of Díaz et al. 2023 and Richardson and Robins 2013, not restated).

## 2. The three algorithms (Section 3)

1. **Algorithm 1, standard sequential regression.** One backward pass per outcome time, `τ(τ − 1)/2` regressions in total (a lower-triangular
   array `m_{t+1,s}`, `s ≤ t`).
2. **Algorithm 2, time-smoothed sequential regression ("pool-and-smooth").** Pool the regressions on the same **diagonal** of the array,
   that is the same lag `ℓ = t − s`, into **one regression with calendar time `t` as a predictor** (and `ℓ`-indexed diagonals filled from `ℓ = 0`
   upward). The data are put in **long form** ("every patient contributes at most `τ + 1` rows"), with lagged covariates and treatments; a
   **Markov restriction** `(A_{t+1}, H_{t+1}) ⫫ (A_{t−k−1}, H_{t−k−1}) | (A_{t−k}, H_{t−k}, ..., A_t, H_t)` is suggested "for scalable
   implementation" (`k = τ` means none). Only `τ` regressions are needed, "the trade-off is that the regressions ... will involve data sets (in
   'long' form) with more rows". Calendar time `t` is included as a predictor "such that time-dependent relationships between `Y_{t+1}` and the lagged variables
   can still be captured as an interaction". The statement that a learner "saturated in `t`" recovers separate fitting is in Díaz (2026), Section 3.2, not in
   Susmann et al., so it is the premise of the equality test proposed below, not a result of this paper.
3. **Algorithm 3, time-smoothed sequentially doubly robust (SDR) estimator.** Cross-fitted. Weights
   `w_{t,s}(A_s, H_s) = r_{Z,s}(Z_s, H_s) · I(C_s = 1)/g_{C,s}(Z_s, H_s) · {I(R_s = 1)/g_{R,s}(Z_s, H_s)}^{I(s = t)}` with the policy density ratio `r_Z` (the
   Díaz 2023 construction, Assumption C1 piecewise-smooth invertibility for a continuous exposure), `g_C = P(C_s = 1 | Z_s, H_s)` and
   `g_R = P(R_s = 1 | Z_s, H_s, C_{s−1} = 1)`. **The `R` weight enters only at the terminal node `s = t`** (exponent `I(s = t)`). The doubly robust
   transformation `ϕ_{t+1,s}(X; η) = Σ_{k=s}^{t} (Π_{l=s}^{k} w_{t,l}) {N_{k+1} m_{t+1,k+1}(z^d_{k+1}, h_{k+1}) − m_{t+1,k}(z_k, h_k)} + m_{t+1,s}(z^d_s, h_s)` has
   conditional mean `m_{t+1,s}` whenever for each `k` either the ratio or the regression is right. Each regression is
   cross-fitted and regresses `N_{s+1} · ϕ̂_{t+1,s+1}` on `(s, Z_s, H_s)` among `{s > 0, C_s = N_s = 1}`. Density-ratio estimation is generic
   ("EstimateDensityRatio"); the Díaz et al. (2023) classifier ratio is the paper's default.
   **Isotonic calibration (new).** SDR pseudo-outcome regressions can leave the outcome's range. After each regression, fit an isotonic
   (non-decreasing, range `[0, 1]`) function `ĝ` of the regression's own prediction, `ĝ = argmin_{g ∈ G} Σ_i [ϕ̂_{i,t+1,s} − g∘m̂_{t+1,s}(Z_i)]²`, and use
   `m̃ = ĝ∘m̂` (display after Section 3.3). Lemma 1 (S1): `‖m̃_j − m‖ ≤ ‖m̂_j − m‖ + O_P(n^{−1/3} + ‖R(·; η, η̂_j)‖)`; "the proof follows roughly the
   arguments of the proof of Theorem 4.8 in van der Laan et al. (2023)" (causal isotonic calibration).

## 3. Theory and inference

- **Theorem 1 (weak convergence of the SDR estimator).** Assume, for each `t, s`, `‖ŵ_{t,s} − w_{t,s}‖ · ‖m̂_{t+1,s} − m*_{t+1,s}‖ = o_P(n^{−1/2})` and
  `P(w_{t,s} < c) = P(ŵ_{t,s} < c) = 1` for some `c < ∞`. Then `√n(ψ̂_sdr − ψ) → N(0, Σ)` with `Σ_{ts} = Cov[ϕ_{t+1,1}(X; η_t), ϕ_{s+1,1}(X; η_s)]`, and
  `Σ` is the "local asymptotic minimax efficiency bound" for the vector `ψ = (ψ(2), ..., ψ(τ + 1))`. The proof (S2) is a sketch that follows Díaz et al.
  (2023) Theorem 3 with Lemma 1 for the isotonic step; the pooled regression is just another estimator `m̂` entering the product-rate condition, so
  **the theorem claims no rate improvement from pooling**, only that pooling does not break the theory ("Asymptotically, we expect the two methods
  to perform similarly").
- **Pointwise intervals:** `ψ̂_sdr(t) ± q_{1−α/2} σ̂(t)/√n`, with `σ̂²(t)` the empirical variance of `ϕ_{t+1,1}(X; η̂_t)`.
- **Uniform band:** a critical value `ĉ` with `P(max_t |ψ̂(t) − ψ(t)|/(σ̂(t)/√n) ≤ ĉ) = 1 − α`, from the **multiplier bootstrap** (Giné and Zinn 1984;
  Chernozhukov et al. 2013): the max over `t` of `n^{−1/2} Σ_i ξ_i {ϕ_{t+1,1}(X_i; η̂_t) − ψ̂(t)}/σ̂(t)` with i.i.d. mean-zero unit-variance multipliers
  (Rademacher or Gaussian), 1000 draws in the simulations; needs "uniform consistency of `σ̂(t)`"; the band is `ψ̂(t) ± n^{−1/2} ĉ σ̂(t)`. Advantage stated: no large
  covariance matrices are evaluated.

## 4. Evidence in the paper

| item | design | result |
| --- | --- | --- |
| Simulation 1 (Section 4.1; Table 1; S3.1 Table 3) | the Díaz et al. (2023) data-generating process extended with outcomes `Y_2, ..., Y_5` (`Bernoulli`) and sporadic missingness `R_t` of base level `α ∈ {0, 0.5, 0.8}`; `n ∈ {500, 1000, 2500, 5000}`; 500 datasets per cell; lightgbm ensembles (25, 50, 100 iterations) for every nuisance; **the benchmark is the single-outcome SDR run once per outcome time with every nuisance re-estimated each time** ("naively"); 1000 bootstrap draws for the band | median absolute error ×100 (curve versus benchmark): `α = 0`: 1.43 vs 1.45 at `n = 500`, 0.46 vs 0.46 at `n = 5000`; `α = 0.5`: 2.39 vs 2.61 and 0.72 vs 0.73; **`α = 0.8`: 4.84 vs 5.90 (`n = 500`), 3.18 vs 4.08 (1000), 1.93 vs 2.24 (2500), 1.23 vs 1.33 (5000)**. Relative runtime 0.44 to 0.49 (`α = 0`), 0.58 to 0.63, 0.58 to 0.63. Pointwise 95% coverage 90.50% to 95.00% (the curve method; lowest 90.50% at `α = 0.8`, `n = 500`), uniform coverage 93.30% to 97.50%. The text says that, for low and moderate missingness, the two methods are similar. |
| Simulation 2 (Section 4.2; Table 2; S3.2 Table 4) | two baseline normals, `Y_t` Bernoulli with confounding strength `γ ∈ {0, 1.5, 3}`; same `n` and 500 datasets; three methods: the isotonic-constrained pooled SDR, the **unconstrained** pooled SDR, the benchmark | MAE ×100 at `γ = 1.5`, `n = 2500`: unconstrained 14.89, **isotonic 6.44**, benchmark 11.10; at `γ = 3`, `n = 1000`: 9.53, **5.34**, 6.84. At `γ = 0` the three are close. **Coverage (S3.2, not discussed in the main text): the isotonic version under-covers at strong confounding:** pointwise 89.65% to 91.35% at `γ = 3` (89.65% at `n = 2500` and 5000) against 93.85% to 94.65% unconstrained and 93.35% to 94.55% for the benchmark; uniform coverage 92.95% to 94.35% against 96.60% to 98.20% and 96.20% to 97.10%. At `γ = 1.5`, `n = 500`: 90.90% against 93.60% and 93.00%. |
| Application (Section 5, Figure 3) | union membership and wages, `wagepan` (Vella and Verbeek 1998), `n = 545`, 8 years (1980 to 1987), 3 baseline and 27 time-varying covariates, binary exposure; eight MTPs that set union status in one index year, ensemble of GLMs and `ranger` | shows the curves; the paper reports no measure of the smoothing's benefit on these data. |

## 5. How it extends cleverly's shipped multi-horizon curves (X91, X92), and the TMLE-first call

### What is shipped (from `longitudinal-tmle.md` and the roadmap, `main` at `49d57a71`)

- **`outcome=Repeated([...])`** gives the curve of means `E[Y_h^d]` per plan `d` and horizon `h` by **a separate backward pass per horizon** (each horizon "is the
  end-of-study fit of the panel truncated after `h`", so "the cost is quadratic in the node count"), for `LTMLE`, `SDR` and `IPSI`, with static, dynamic,
  known stochastic and modified treatment policies, cross-fitting, clusters and weights, and a **joint multiplier band over the stacked `(d, h)` curves**.
  The section "SDR on a repeated outcome" ties each horizon to Díaz et al. (2023) Equation (4) with a Gateaux-derivative witness (E1) and a mutation control.
- **A missing `Y_t` on a row uncensored through `t` is refused: "Encode it as `C_t = 0`."** That makes a sporadically missing outcome look like
  dropout (every later node censored).
- A **Markov order** option and **pooled censoring** exist (sections "Markov order", "Pooled censoring"); the survival path has `isotonic=True`, which projects a
  **curve over horizons** onto a non-decreasing one (a different object from an isotonic calibration of a node regression).
- `rmst()`, `rmtl()`, `incidence_total()` and the survival-ratio views are refused for a repeated outcome (a mean of a repeated outcome is not a cumulative risk).

### What Susmann et al. would add (each is what the paper gives; the cleverly mapping is **[derivation]**)

1. **Pooling across horizons: `τ` learner fits instead of `τ(τ − 1)/2`** (lag diagonals, calendar time as a predictor, long-form data), with a **single** cross-fitted
   pass reusing the nuisances, plus smoothing in time that helps when outcomes are sparsely measured. In their simulation the gain is clear only at high
   missingness and small `n` (MAE 4.84 vs 5.90 at `α = 0.8`, `n = 500`; equal at `α = 0`), against a deliberately naive benchmark that re-fits every nuisance per outcome.
   Cleverly's per-horizon pass already reuses the cross-fitted structure within a horizon but not across horizons.
2. **Non-monotone outcome missingness `R_t` separated from dropout `C_t`:** the `R` weight enters only the terminal node, so a unit that skipped an intermediate
   outcome measurement stays in the earlier regressions. This is exactly the case cleverly now refuses. It changes the estimand's identification
   assumption (the intervention also sets `R = 1`, and `R` must be ignorable given the history).
3. **An isotonic calibration of each SDR regression** that keeps pseudo-outcome regressions inside the outcome range, with a stated `n^{−1/3}` error term and a
   finite-sample variance reduction in strong confounding, **at the price of pointwise under-coverage (about 90%) in their strongest-confounding cells.**
4. **Joint bands** by the multiplier bootstrap (already shipped) with a `max_t` standardized process.

### What a row would need

- **A declaration of the sporadic-measurement indicator** `R_t` (distinct from the censoring indicator `C_t` and from the at-risk indicator `N_t`), its refusal rules (an
  `R_t` that depends on the unobserved `Y_{t+1}` is MNAR and needs the Díaz 2026 machinery), and the estimand wording ("the intervention also sets `R = 1`").
- **A pooled regression layer:** a long-form panel with calendar time as a feature and a Markov order `k`; the lag-diagonal order of fitting; a declared learner
  library that sees time (a library of GLMs cannot use it without interactions).
- **Exact-law tests:** (i) a **saturated-in-`t` pooled fit equals the shipped per-horizon fit exactly** (the paper's own special case); (ii) a discrete law with sporadic
  missingness on which the pooled SDR curve equals the g-formula curve, with a complex-step or Gateaux-derivative check of each `ϕ_{t+1,1}` (the shipped E1 witness
  extended); (iii) mutation controls that fail when the terminal-only `R` weight is applied at every node, or dropped, or when `R` is encoded as censoring (the
  refused route), plus a nonzero witness for each term that vanishes at the truth (the `R` weight at the terminal node is exactly such a term).
- **A registered study** with the paper's missingness grid (`α ∈ {0, 0.5, 0.8}`), an `n` ladder, the shipped per-horizon curve as the comparator, coverage of the
  pointwise intervals and the joint band, and a **runtime** row; plus, if the isotonic step is shipped, the strong-confounding cells where the paper's coverage falls to about 90%.
- **An inference status:** the interval of a pooled fit is the Díaz et al. (2023) SDR interval under Theorem 1's product-rate and bounded-weight conditions; the
  smoothing carries no claimed rate. Under the roadmap's rule it would read `experimental` until the study registers.

### The TMLE-first call

**Susmann et al. propose an SDR estimator, not a TMLE.** The only place a TMLE is named is Díaz (2026), which describes the first term of his estimator as
"the cross-fitted longitudinal TMLE or sequentially doubly robust estimator ... of Susmann et al. (2025)"; Susmann et al. contain no TMLE algorithm. Under the TMLE-first rule
the paper's pool-and-smooth estimator maps onto cleverly's **`SDR`** engine, which is shipped for repeated outcomes. **[derivation]** A pooled **LTMLE** is not derived anywhere I have
read, but a natural design is: *smooth the initial regressions, target horizon by horizon.* The pooled learner fits the node regressions (one fit per lag `ℓ` with `t` as
a feature, this is where the precision and the saving in learner fits come from); each horizon `t + 1` then keeps its own copy of the targeting step, a cheap parametric
fluctuation at each node with the horizon's own clever covariate, so that each horizon's efficient-influence-curve equation `P_n D_{t+1,s} = 0` is solved. A
fluctuation shared across horizons would solve only a sum of the horizon equations, so the fluctuation parameter must be allowed to differ by horizon (a clever
covariate interacted with the horizon indicator). The expensive object (the learner fit) is pooled and the number of targeting fits stays `O(τ²)` but their cost is
small. **This is a design sketch, not a theorem:** that targeting the horizons one at a time on a pooled initial fit keeps the second-order remainder of the
per-horizon LTMLE, and the Markov-order interaction, would need checking.

## 6. Eric's follow-up: how hard is a TMLE version of Díaz's visit-bias (bridge) correction?

Notation as in `sources.md` (Díaz 2026, observed-history setting, Section 3): terminal pseudo-outcome `η_t(O) = R_{t+1} Y_{t+1} β_t(H_t, C_{t+1})`; the sequential-regression
gradient `D^seq` (the Díaz et al. 2023 LMTP gradient with `η_t` as the outcome and `β_t` held fixed); the **bridge gradient**
`D^br(O) = −λ_t(A_t, H_t){R_{t+1} β_t(H_t, C_{t+1}) − 1}`; the adjoint solution `λ_t` of `T*_t λ_t = φ_t`, with `φ_t(H_t, C_{t+1}) = Ω_{t−1} E{Y_{t+1} ω_t(A_t, H_t) | R_{t+1} = 1, H_t, C_{t+1}}`.
The paper's estimator is `ψ̂ = ψ̂^seq + P_n D^br`, "treating the fitted bridge function as fixed within each training fold" (display (7)).

### Short answer

- **For the observed-history setting (Section 3), a TMLE-style version is straightforward in outline and needs no new identification theory: one extra targeting equation per
  bridge, solved before the usual LTMLE passes.** It is an **estimating-equation (calibration) TMLE**, not a strict substitution estimator in a model.
- **For the full-history setting (Section 4) it is harder:** `τ` bridges that feed the recursion at every step, loadings that depend on the updated regressions, and
  mixed products of bridge errors; a backward calibrate-then-regress scheme looks workable but is not derived.
- **A strict TMLE (an updated law inside the model, solving the efficient influence curve) is open research** and is exactly what the paper leaves for future work.
- **The hard part is common to the one-step and the TMLE versions:** estimating the adjoint `λ_t` (an ill-posed inverse problem) and meeting the range condition.

### [derivation] The targeting step for the observed-history setting

1. **Why `D^br` can be zeroed by moving the bridge.** The parameter depends on `β_t` only through the terminal regression `m_{t+1,t}(a, h) = E[η_t | A = a, H = h]`. The
   derivative of `ψ` in the direction `δ(H, C)` of the bridge is `E{Ω_t-weighted R Y δ} = ⟨δ, φ_t⟩_C = ⟨T_t δ, λ_t⟩_A = E[λ_t(A, H) E{R_{t+1} δ | A, H}]`, using the adjoint equation (4) of Díaz (2026).
   Plugging in `β̂_t` therefore carries a first-order bias `E[λ_t (R β̂_t − 1)]`, which `D^br` removes. A targeting step can remove the *empirical* version of the same term
   instead of adding it: calibrate `β̂_t` to `β_{t,ε}` so that `P_n[λ̂_t(A, H){R β_{t,ε}(H, C) − 1}] = 0`.
2. **A concrete calibration.** `β_{t,ε} = β̂_t · exp(ε g(H, C))`, which keeps a positive bridge, with a direction `g` chosen so the equation has a well-conditioned root (for example
   `g ≡ 1`, a one-parameter rescaling of the bridge, or `g` a basis in `(H, C)` when `λ̂_t` is rich enough to need more than one parameter). The equation is monotone in `ε`
   for positive `λ̂_t` and `g`, but `λ̂_t` need not be positive, so existence and uniqueness of a root must be checked or enforced (a constrained or penalized solve).
   A constraint `β ≥ 1` (the true bridge is an inverse probability) is natural.
3. **Order of the steps.** (a) estimate `ω̂`, `β̂`, `λ̂` out of fold; (b) calibrate `β̂ → β_{t,ε}` on the pooled validation rows (as the shipped CV-TMLE pooled fluctuation does);
   (c) form `η = R Y β_{t,ε}` and run the usual LTMLE regression and fluctuations on `D^seq`; the adjoint `λ̂_t` depends on `φ_t`, which involves `ω` and `E{Yω | R = 1, H, C}` but **not** the
   targeted sequential regressions, so the later LTMLE steps do not disturb `P_n D^br = 0`. After (b) and (c), `P_n D^seq = 0` and `P_n D^br = 0`, so `P_n D ≈ 0` for the gradient `D = D^seq + D^br` of Theorem 3.
4. **Validity.** A TMLE needs the estimating equation of *a* gradient, not of the efficient one, and a second-order remainder. Proposition 1 of Díaz (2026) gives the remainder
   `Σ_s ‖ω̂_s − ω_s‖‖m̂_s − m_s‖ + ‖λ̂_t − λ_t‖‖β̂_t − β_t‖`; for the calibrated bridge replace `‖β̂_t − β_t‖` by `‖β̂_t − β_t‖ + |ε|‖g‖`, which stays a product-rate term if `ε` is of the order of the
   bridge error (which it is, being the first-order bias divided by a constant). The estimator is then asymptotically linear with the gradient `D` as its influence curve, and the
   variance estimator is the empirical variance of `D̂` as in the paper. Cross-fitting is as in the one-step (Section 5.4 of Díaz 2026, the order of operations).
5. **What the substitution property means here.** The sequential part remains a TMLE substitution estimator. The calibrated `β_{t,ε}` is a nuisance, not a component of a likelihood, and it is
   no longer a solution of the bridge equation `T_t β = 1` in every direction (only in the direction `λ̂_t`); so the final estimate is **not** `Ψ(P*)` for a law `P*` in the shadow-variable model.
   This is the usual status of a "targeted estimating equation" TMLE (a TMLE with a non-likelihood nuisance); cleverly would need to label it so. The terminal pseudo-outcome `R Y β` is also
   **not bounded by 1** (the bridge is an unbounded inverse probability), so the shipped logistic fluctuation of a `[0, 1]` outcome does not apply to it directly; the options are a linear
   fluctuation, a rescaling by a declared cap on `β`, or isotonic calibration as in Susmann et al. (which is itself a TMLE-adjacent device).

### [derivation] What is missing, and why it is not an obstacle to this version

| issue | status |
| --- | --- |
| **Gradient versus efficient influence function** | Not needed for validity. A TMLE based on a gradient is asymptotically linear with that gradient; only efficiency is lost. The paper explicitly does not claim efficiency. |
| **The range condition (Assumption 7)** | Needed by any version: it is what makes `λ_t` exist and the target identified regardless of which bridge solution is used. It is *not* tested or helped by targeting. With a binary shadow variable it likely fails (Example 5 of Díaz 2026). |
| **Estimating `λ_t` (and `β_t`)** | The hardest practical piece and common to the one-step and the TMLE: conditional-moment and minimax learners with the maximum-moment stacking loss (Section 5.3 of Díaz 2026). A TMLE step cannot repair a poor adjoint: with a wrong `λ̂` the calibration removes the wrong first-order term. |
| **A loss or likelihood for the bridge** | There is none; the calibration solves an estimating equation, so the "least favourable submodel" is chosen by the user (the family `exp(ε g)`), not derived from a likelihood. |
| **Non-uniqueness of `β_t`** | The identification result is invariant to the bridge solution; the calibration uses whichever solution `β̂_t` the learner returned. The paper's Assumption 16 (a differentiable minimum-norm selection along submodels) is a regularity condition for the gradient calculation, not something a fluctuation must respect. |
| **Cross-fitting** | Follows the shipped CV-TMLE pooled fluctuation (one `ε` over all validation rows). Not written. |

### [derivation] The full-history setting (Section 4 of Díaz 2026) is harder

- There is **one bridge `β_s` per time `s ≤ t`**, and the gradient correction is `D^br = −Σ_s J_s^{(k)} λ_{t+1,s}(A_s, F_s^{(k)}){R_{s+1} β_s − 1}`, with **loadings `φ_{t+1,s} = E[ς_{t+1,s+1} | K_{s+1}^{(k)} = 1, F_s^{(k)}, C_{s+1}]` that depend on the sequential regressions `m_{t+1,s+1}`**, hence on later (and, after targeting, updated) regressions and on later bridges.
- Each `β_s` also enters the **pseudo-outcome of the recursion** (display (11): `R_s m{d_s(...)} + {β_{s−1} − 1} m{t_s(...)}`), so calibrating `β_s` changes the regression at the previous step.
- For a **curve** over outcome times, a single `β_s` (it does not depend on the outcome time) meets several calibration equations, one per outcome time `t + 1 ≥ s + 1`, because the adjoint `λ_{t+1,s}` is target-specific; `β_s` then needs a multi-parameter fluctuation.
- The remainder has **mixed products of bridge errors across times** (Proposition 2 of Díaz 2026: `Σ_{r<s} ‖β̂_r − β_r‖ ‖β̂_s − β_s‖`), so a joint rate condition on all bridges enters.
- A **backward calibrate-then-regress** order looks workable: at step `s = t, t − 1, ..., 1`, compute `λ̂_{t+1,s}` from the already-targeted `m_{t+1,s+1}`, calibrate `β_s`, build the step's pseudo-outcome, regress and target `m_{t+1,s}`. It is plausible and not proved; the circular dependence of the loadings on the regressions would have to be shown not to break the second-order remainder.

### Rough difficulty call

| version | difficulty | basis |
| --- | --- | --- |
| Calibration TMLE, observed-history setting (one bridge, terminal node) | **low to moderate**: a derivation of a few pages (the equation, the order of steps, the rate argument above) plus the same adjoint and bridge learners the one-step needs | follows directly from Díaz 2026 Theorem 3 and Proposition 1; the open points are existence of the root, positivity and the bound on `β`, and the cross-fitted form |
| Calibration TMLE, full-history setting | **moderate to high** | `τ` bridges, loadings depending on the targeted regressions, a curve with several equations per bridge, mixed-product remainder; the backward scheme must be derived and the remainder re-argued |
| Strict TMLE (law in the model, efficient) | **high; research-level** | needs the tangent space of the model restricted by the shadow-variable assumptions and the range condition and the efficient influence function, which the paper explicitly leaves open |
| What blocks all three | the **adjoint and bridge estimation** and the **range condition**, which are properties of the problem, not of the TMLE step | Example 5 of Díaz 2026: a binary shadow variable makes the range condition rarely hold |

## 7. Not read

The `lmtp` `curve` branch and the reproduction repository; the proofs of Lemmas 2 and 3 of the Susmann supplement beyond a skim; van der Laan et al. (2023); Shahu and Malinsky (2025); McGrath et al. (2025); the Díaz 2026 proofs (as in `sources.md`).
