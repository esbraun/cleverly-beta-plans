# Fix-5 source read: Tran, Petersen, Schwab and van der Laan (2023), the TMLE of the IC variance

First-hand read on Eric's machine, 2026-11-12, for the coordinator's Fix-5 brief. Source: Tran L,
Petersen M, Schwab J, van der Laan MJ (2023), "Robust variance estimation and inference for causal
effect estimation", *J Causal Inference* 11: 20210067, doi:10.1515/jci-2021-0067, open access. The
**published version** was read (27 pages; locators are its page, section and display numbers).
Formula pages (6-9, 22-26) and figure pages (14-17) were read from page images. The file and extracts
are in `cleverly-references\Fix-3\` (`tran2023_jci.pdf`, `.txt`). **[derivation]** marks this
session's own reasoning. The earlier Fix-3 note (`rows/Fix-3/sources.md` §1) covers the paper at
summary level; this note answers the four Fix-5 questions with locators.

## Answers in brief

| question | answer |
| --- | --- |
| (1) the targeted estimator of `σ² = Var D` | A TMLE of `σ²_t,d = E_{P0^d}[Z^d(t)]` for each time `t`, summed over `t` (§3.1, §3.1.1). It needs `g_{0:m-}`, the iterated conditional means `Q̄_t` of the point estimator, and one new set of sequential regressions of the variance outcome `Z(t)`. The fluctuation is a weighted logistic submodel with an indicator covariate, not a clever-covariate submodel. |
| (2) theorems | **None for the TMLE of `σ²`.** The only theorem is Theorem 1 (Appendix B), for the consistency of the bootstrap of the TMLE with a fixed initial estimator (B0-B2). The variance estimator's consistency is argued in prose, with two different condition statements. |
| (3) longitudinal, MTP | **Longitudinal: yes**, for deterministic static or dynamic regimes `d`, with a sequential (iterated-expectation) form (§3.1, §3.1.1; Appendix A.1-A.3 for working MSMs). **Modified treatment policies, density ratios, stochastic interventions: not covered.** The Discussion names them as future work. |
| (4) near-positivity simulations | Point treatment, `n = 500`: robust variance `0.95-0.96` coverage at mild violation rising to at least `0.99` at severe; empirical EIF `0.945` falling to `0.872`. Mean variance estimate at the worst setting is about 1.4 times the Monte Carlo variance for the robust estimator and about 0.8-0.9 times for the empirical one (read off Figure 2). Its sampling variance is about 30 times smaller than the empirical EIF's (Figure 3). Only `n = 500` was run. |

## 1. The estimator (§3, §3.1, §3.1.1, pp. 6-9; Appendix A, pp. 22-26)

- **Setting (§2, p. 4).** `O = (L(0), A(0), ..., A(K), Y = L(K+1))`, target
  `ψ = E_{P0^d}[Y^d]` for a regimen `d`; EIF `D = Σ_{t=0}^{K+1} H_t(g)(Q̄^d_{t+} - Q̄^d_t)` with
  `H_t(g) = 1(Ā(t-) = d(L̄(t-))) / g_{0:t-}`, `H_0 = 1`, display (3).
- **What is targeted (§3.1, p. 6).** Because the `D_t` are orthogonal,
  `σ_0² = E[D²] = Σ_t E[H_t²(g_0)(Q̄_{0,t+} - Q̄_{0,t})²]` (display after "Under regimens"), and after
  integrating out the treatment indicator,
  `σ_0² = Σ_t E_{P0^d}[ (Q̄^d_{0,t+} - Q̄^d_{0,t})²(L̄^d(t)) / g_0(d(L̄(t-)), L̄(t-)) ] = Σ_t E_{P0^d}[S_t^d(Q̄_0, g_0)(L̄^d(t))]`,
  displays (5) and (6), with `g_0(d(l̄(-1)), l̄(-1)) = 1` so the `t = 0` term is `Var_{L(0)}(Q̄_{0,1}^d)`.
  The point of the representation (p. 7): a plug-in over all `l̄(t)` in the support of the
  post-intervention distribution "will integrate over all `l̄(t)` ... and thus contribute many large
  values ... when there are practical or theoretical positivity ... violations", where the empirical
  IC sees nothing from units that did not follow `d`. The IPW estimate of the same mean is rejected
  as "still subject to underestimation" for the same reason.
- **Outcome for the variance TMLE (p. 7).** `Z^d(t) = S_t^d(Q̄_0, g_0)(L̄(t))`, observed as
  `Z_n^d(t) = S_t^d(Q̄_n^*, g_n)(L̄(t))` for every subject: the squared one-step difference `(Q̄_{t+}^* - Q̄_t^*)²`
  at the targeted fit of the point estimator divided by the fitted cumulative treatment probability.
- **Its EIF (p. 7).** `D*_{σ²_t,d}(P)(O) = Σ_{m=0}^t H_m^{d,t}(g)(Q̄_{m+}^{d,σ²_t} - Q̄_m^{d,σ²_t})`, with
  `Q̄_{t+1}^{d,σ²_t} = Z^d(t)`, `Q̄_m^{d,σ²_t} = E_P[Z^d(t) | L̄^d(m) = L̄(m)]`, `H_m^{d,t}(g) = 1(Ā(m-) = d(l̄(m-))) / g_{0:m-}`;
  the EIF of `σ² = Σ_t σ_t²` is the sum.
- **The estimator (pp. 7-8, bullets of §3.1.1).** For each `t`:
  1. Get `g_{0:m-,n}` and the targeted `Q̄_n^*` from the TMLE of `E[Y^d]`.
  2. Set `Q̄_{t,n}^{d,σ²_t} = Z_i^d(t)`, find its range `(a, b)`, and target this initial fit with a
     logistic submodel respecting the range, **clever covariate `H_t^{d,t}` on the logistic scale**, initial fit as offset.
  3. For `m = t, t-1, ..., 1`: regress the targeted fit of node `m+` on `(Ā(m-) = d, L̄(m-))` by logistic
     regression respecting the range; target it with **covariate `1(Ā(m-) = d(l̄(m-)))` and observation weight
     `1/g_{0:m-,n}`** (logistic scale); keep the targeted fit.
  4. At `m = 1` the fit is a function of `L(0)` only; average it over the empirical `L_i(0)` to get
     `σ̂²_{t,n,TMLE} = Q̄_{0,n}^{d,σ²,*}`.
  The total is `Σ_t σ̂²_{t,n,TMLE}`. §3.1.1 notes "we have the ability to use different submodels (e.g., a linear submodel
  that incorporates propensity into the clever covariate rather than weights)" and defers the choice to §5.2.1.
- **Fluctuation actually used in the simulations (§5.2.1, p. 13).** For the point estimate and the robust variance,
  `H_t(g)` and `H_m^{d,t}(g)` "to be observational weights such that `logit Q̄(ε) = logit Q̄ + ε 1(Ā(t) = ā(t))`", loss the negative
  log-likelihood. The bootstrap's targeting step instead uses the clever covariate `H_t(g)`. Rationale
  (p. 13): linear submodels with `H_t(g)` as a covariate "can have higher variance due to observations with low probabilities of
  treatment acting as high leverage points". The paper states that any submodel and loss whose score spans
  `D(P_0)` gives asymptotically equivalent estimators and that finite-sample behaviour differs.
- **Nuisances needed.** (i) `g_n`, here a correct parametric model, truncated at 0.001 (§5.1.1); (ii) the
  outcome regressions `Q̄_t` for the point estimator, whose targeted version enters `Z_n(t)`; (iii) for each `t`, the
  sequential regressions of `Z(t)` on the history (the new nuisance). The paper says the approach "can become
  computationally expensive if there are many time points" (§6) and that Super Learning for these new regressions
  "could have been applied" but was not (§6).
- **Closed form, single time point (§3.1.2, p. 8-9).** For `E[Y^a]` with `O = (L(0), A, Y)`:
  `σ̂_n²,* = n^-1 Σ_i (Y_i - Q̄_n*(a, L_i(0)))² / g_n(a | L_i(0)) + n^-1 Σ_i (Q̄_n*(L_i(0), a) - ψ̂_n*)²`
  (display after (8)). The sum is over **all** `i`. **[derivation]** As printed, the first term evaluates the residual at the observed
  `Y_i` for units with `A_i != a`, whose `Y_i` is not a draw of `Y^a`. The regression recipe above instead estimates
  `E[S^a | A = a, L(0)]`, which for a binary outcome with correct `Q̄` is `Q̄(1 - Q̄)/g`. The paper says the initial fit "is exactly"
  `(Y - Q̄_n(a, L))² / g_n(a | L)` and makes no comment on the difference. A Fix-5 implementation should state which form it
  uses and test both.
- **Working MSM (Appendix A).** A.1: `σ²_{K+1} = Σ_{d1} h_1(d1, K+1) Z^{d1}(d1, K+1)` with
  `Z = Σ_{d2} h_1(d2, K+1) 1(d1 = d2) Q̄(1 - Q̄)/g_{0:K}` for a logistic working MSM, so that `σ²_{K+1}` is
  `θ_0 Σ_d h_1(d, K+1)` for the intercept `θ_0` of a new working MSM on `Z`; A.2: component `t` uses the
  conditional covariance `Σ_t(d1, d2) = E[(Q̄_{t+1}^{d1} - Q̄_t^{d1})(Q̄_{t+1}^{d2} - Q̄_t^{d2}) | Ā(t-), L̄(t-)]`, obtained by regressing the cross-product;
  A.3: define `Z̄^d(d) = Σ_t h_1(d,t) Z^d(d,t)` and run one iterated TMLE per rule with
  `Q̄^{Z(m)}_d = Σ_{t<m} h_1 Z + Q̄^{Z(m),d}_d`, targeted with `logit Q̄^m_d(ε) = logit Q̄^m_d + ε 1(Ā(m-) = d(L̄(m-)))/g_{0:m-}`.
  This is the **sequential form**: one TMLE per rule through the iterated conditional expectations of a summed outcome,
  using that the outcome is known for histories that already include the node.

## 2. Theorems and conditions

- **Theorem 1 (Appendix B, p. 26).** Let `P_n^0` be the initial estimator and `P_n^0(ε_n)` the parametric TMLE update with
  `P_n D(P_n^0(ε_n)) = 0`. Assume (B0) `D(P_n^0)` in a `P_0`-Donsker class with probability tending to 1; (B1) the second-order
  remainder `R_0(P_n^0(ε_n), P_0) = o_P(n^-1/2)`; (B2) `P_0(D(P_n^0(ε_n)) - D(P_0))² → 0` in probability. Then
  `n^1/2(Ψ(P_n^0(ε_n)) - Ψ(P_0)) = n^1/2 P_n D(P_0) + o_P(1) → N(0, σ_0² = P_0 D²(P_0))`, and the bootstrap of the update step
  with the initial estimator held fixed has `n^1/2(Ψ(P_n^{0}(ε_n^#)) - Ψ(P_n^0(ε_n))) = n^1/2 (P_n^# - P_n)D(P_0) + o_P(1)`, conditionally
  on `P_n` converging to the same normal law. The proof is two pages of empirical-process identities (pp. 26-27). It covers the
  **bootstrap of the point estimator**, not the robust variance.
- **No theorem for the TMLE of `σ²`.** §3 says "We provide a proof for the more general working MSM setting in Appendix A". Appendix A
  derives the representation and the sequential algorithm and states no consistency or asymptotic-normality theorem for `σ̂²`.
  Two prose statements of conditions disagree in emphasis:
  - Introduction (p. 2): the robust estimators "are consistent if both the treatment mechanism and treatment-specific means of specified
    outcomes are consistently estimated (as our derived expression requires both)".
  - §3.1.1 (p. 7): "the TMLE is a double robust estimator (for the point estimate) so that it will yield a consistent estimator of this
    variance if `g_n` is consistent for the true `g_0` or `Q̄_n` is consistent for `Q̄_0`".
  Discussion (§6, p. 20): the variance of the EIF "is not consistent for the variance of the effect estimator if either of the outcome or
  treatment models are not correctly specified"; "it is also required that `Q̄_0^{d,σ²_t}` be estimated both consistently and at a fast
  enough rate"; and "A potential limitation ... involves the conditions for asymptotic linearity to be met".
  **[derivation]** The TMLE of `σ_t^{2,d}` solves its own EIF equation, so generic TMLE theory (as in Theorem 1's template) would give asymptotic
  linearity under B0-B2 for `D*_{σ²}`. The paper does not carry this out, does not check that `Z_n` depends on the estimated `(Q̄_n^*, g_n)` as
  fixed inputs, and does not give a rate condition for the estimated `Z`.
- **What the estimator targets.** `σ_0²` is the variance of the **efficient** IC of the estimator that solves the EIF equation. §4
  (p. 9) says the method "can result in overestimation of the estimator variance" for substitution estimators such as TMLE, which is why the
  bootstrap was added; §3.2 (p. 9) lists the overshoot relative to the TMLE's true finite-sample variance as the method's disadvantage. A convex combination of the empirical and robust variances "had good performance" in unreported supplementary analyses
  and was left out as ad hoc (§6, p. 20).

## 3. Settings covered

- **Point treatment and longitudinal (K + 1 = 3 time points) with static regimens.** §3.1 is written for `d(l̄(K))`, so dynamic regimens are
  within the notation; the simulations use a static treatment and its contrast.
- **Marginal structural working models.** Appendix A.1-A.3 (no simulation; §6: "Further research into the practical performance of this
  approach is needed for this setting").
- **Not covered.** Modified treatment policies, shift interventions and other stochastic interventions with a density ratio in place of
  `1/g`: only the §6 sentence "These variance estimation approaches can also be used for more complex parameters, such as mean outcomes
  under dynamic regimes, stochastic interventions, or marginal structural working models". No derivation or simulation for a density ratio.
  **[derivation]** The representation in §3.1 uses `H_t = 1(Ā = d)/g` and the integral over the post-intervention law; an MTP with
  density-ratio weight `r_t` would need `E[H²(...)]` with `r_t²` over the intervened law, which the paper does not derive.
- **Cross-fitting, machine-learning nuisances, collaborative or cross-validated TMLE.** Not covered; §6 lists them as future work.

## 4. Simulation results (§5, pp. 11-19)

- **Designs.** Point treatment (§5.1.1): `W_1` bounded `N(0,1)`, `W_2` binary, `L_1(0), L_2(0)`, binary `Y`, `ψ_0 = E[Y^1 - Y^0]` additive,
  positivity parameter `β_p` from -2 (mild) to 0 (severe), `β_{ψ0}` from 0 to 1, truncation 0.001, **`n = 500`, 1000 simulations**,
  `B = 1000` bootstrap draws. Longitudinal (§5.1.2): three time points, survival-type outcome, misspecified `Q̄`, same grid. Nuisances: correct
  parametric `g`; correct `Q̄` (point) or misspecified (longitudinal).
- **Variance (Figure 2, p. 14; text p. 14-15).** At `β_p = -2`, `β_ψ0 = 0`: Monte Carlo variance `8.068e-4` in one sentence and `7.977e-4` in the
  next (both printed); mean estimates `7.957e-4` (empirical EIF with initial `Q̄`), `7.563e-4` (robust), `8.545e-4` (bootstrap). So the
  ratios to the Monte Carlo variance are about 1.00, 0.95 and 1.07. As `β_p` grows the empirical estimates fall below the truth and the robust and
  bootstrap estimates rise above it. **Read off Figure 2 at `β_p = 0` (approximate)**: Monte Carlo variance about 0.0044; robust about 0.0063
  (ratio about 1.4); bootstrap about 0.0058; empirical with initial `Q̄` about 0.0040; empirical with targeted `Q̄*` about 0.0034. Figure 7
  (longitudinal) at `β_p = 0`: Monte Carlo about 0.003-0.004; robust about 0.008 (ratio about 2); bootstrap about 0.0063; empirical about 0.0018.
- **Dispersion (Figure 3, p. 15; Figure 6, p. 17).** Monte Carlo variance of the variance estimators at `β_p = 0`, read off the figure: empirical
  EIF (initial `Q̄`) about `3.5e-5` to `4e-5`; empirical EIF (targeted) about `2e-5`; bootstrap about `1.7e-5`; **robust EIF about `1e-6`** ("maintains
  its low level of variability across all positivity settings"). **[derivation]** From the figure values the standard deviation of the empirical
  variance estimate (about `0.006`) exceeds its mean (about `0.004`), while the robust one (about `0.001`) is about a sixth of its mean. Figure 6(b):
  the empirical estimator's density is "noticeably skewed ... with most of the probability mass well under the Monte Carlo variances"; the bootstrap
  is "less skewed ... more closely centered around the observed Monte Carlo variance"; the robust "is also noticeably less skewed, though it tends to
  overestimate". These are the evidence for the Fix-5 hypothesis that a lower-dispersion SE can repair the coverage.
- **Coverage (Figure 4, p. 16; text pp. 15-16).** Empirical EIF: `0.945` at `β_p = -2` to `0.872` at `β_p = 0`. Robust EIF: `0.95-0.96` at
  low `β_p`; `0.98` at `β_p = -0.7`; "almost always greater than or equal to 0.99" for `β_p >= -0.1`. Bootstrap: "consistently between 0.95 and 0.97".
  Longitudinal null (§5.3.2, p. 18): empirical `0.91` at `β_p = -2` and `0.87` at `0`; robust up to `1.00`; bootstrap `0.97` and `0.95`.
- **Type I error and power.** Empirical EIF's Type I error uncontrolled, up to 0.14 (longitudinal, `β_p = 0`). Point treatment at
  `β_ψ0 = 1, β_p = -1`: power 0.71 (empirical), 0.51 (robust), 0.51 (bootstrap). Longitudinal power at `β_ψ0 = 1`: robust from 0.94 (`β_p = -2`) to 0.47 (`β_p = 0`),
  bootstrap from 0.99 to 0.93.
- **What was not run.** Any `n` other than 500; a bounded mean near 1 or a count-defined sparse arm; machine-learning or cross-fitted
  nuisances; a comparison against a Wilson-type interval; a density-ratio weight. The authors attribute the robust variance's
  upward bias to its sensitivity to positivity violations, which makes it too large relative to the TMLE's real finite-sample variance (§3.2, p. 9).

## 5. Reading for Fix-5

- The paper supports **a lower-dispersion variance estimator** (the robust EIF variance's Monte Carlo variance is about 30 times lower than
  the empirical's at the severe setting) and shows the shortfall in coverage tracks the empirical IC variance being biased low and right-skewed.
- It supports **a conservative result** and no better: robust-variance intervals over-cover (to 0.99-1.00) when violations are strong. The
  bootstrap of the targeting step, which has no refit of `g` or `Q̄`, held near 0.95 at `n = 500`.
- It gives **no theorem** for the TMLE of `σ²`, **no result at `n = 4000-5000`**, and **no density-ratio form**. A Fix-5 plan that adopts the
  estimator needs its own derivation for the weight, a statement of which `n = 500`-regime evidence it relies on, and a registered study with
  a cell where the empirical IC variance is low and skewed.

## Not read

Nothing beyond Appendix A and B proofs' steps was skipped in the published paper; the 2018 arXiv v1 (1810.03030) was downloaded and not used.
The ltmle R package (`variance.method`) was not read, so the paper's closed form versus its code cannot be compared.
