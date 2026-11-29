# X7 source read: two-phase and case-control sampling

Local research session on Eric's machine, 2026-11-28. **[derivation]** marks this session's own
reasoning. Files are in `cleverly-references\X7\`.

## Versions read

| # | source | version read | published |
| --- | --- | --- | --- |
| 1 | Hejazi, van der Laan, Janes, Gilbert and Benkeser, stochastic interventions under two-phase sampling | **PMC author manuscript** PMC8016405 and its supplement `NIHMS1683482-supplement-SUP.pdf` (dated 15 Sep 2020) | Biometrics 77(4):1241-1253 (2021), doi:10.1111/biom.13375 |
| 2 | Rose and van der Laan, TMLE for two-stage designs | **published PDF** (via PMC3083136) | Int J Biostat 7(1) Art. 17 (2011), doi:10.2202/1557-4679.1217 |
| 3 | van der Laan, case-control designs with known prevalence | **published PDF** (De Gruyter free-access link) | Int J Biostat 4(1) Art. 17 (2008), doi:10.2202/1557-4679.1114 |
| 4 | Rose and van der Laan, simple optimal weighting | **published PDF** (via PMC2835459) | Int J Biostat 4(1) Art. 19 (2008), doi:10.2202/1557-4679.1115 |

Page numbers for 2 to 4 are the article's printed pages. Source 1 has section and equation
numbers only.

## 1. Hejazi et al. (2021)

### Data, sampling and V

- Full data X = (W, A, Y). Observed O = (W, C, CA, Y), C = 1 when A is measured (Section 2.1).
- g_{0,C}(y, w) = P(C = 1 | Y = y, W = w) (Section 2.1). **The paper's V is (Y, W)**; it has no
  general V and no π(V) notation.
- Outcome-dependent sampling is allowed: g_{0,C} depends on Y. In HVTN 505 all cases are sampled
  (g_{0,C}(1, w) = 1) and non-cases are a stratified sample without replacement, five per case in
  eight strata (Sections 2.1 and 5). The theory "assume[s] access to an i.i.d. sample"; nothing
  adjusts for sampling without replacement.

### EIF

- Full data, eq. (2): D^F = H(a, w){y − Q̄(a, w)} + Q̄(a + δ(w), w) − ψ, with
  H = 1(a < u(w)) q_A(a − δ(w) | w)/q_A(a | w) + 1(a + δ(w) ≥ u(w)).
- Observed data, **eq. (3)**:
  D = [c/g_{0,C}(y, w)] D^F(o) − (c/g_{0,C}(y, w) − 1) G_0(y, w),
  G_0(y, w) = E[D^F(O) | C = 1, Y = y, W = w] (Section 2.3, crediting Rose and van der Laan 2011).
  The supplement (S4) writes the same as (C/g) D^F − G_0 (C − g)/g.

### Nuisances (Section 3.1)

1. g_C from the full sample, by classification of C on (Y, W).
2. (A, W) law: the stabilised inverse-probability-weighted empirical distribution over C = 1 rows.
3. Q̄ and q_A: weighted fits with weights C_i/g_{n,C} (q_A by `haldensify`, supplement S1).
4. **G_n: regression of the pseudo-outcome D^F_{n,i} on (Y, W) among C = 1, without inverse
   probability weights**, "since G0 is defined as a conditional expectation with respect to the
   observed data distribution". D^F_{n,i} uses the initial Q̄_n, H_n and the plug-in ψ_n.

### TMLE (Section 3.2.2; supplement S2, Algorithm 1)

1. Fluctuate the sampling mechanism: logit g_{n,C,ξ} = logit g_{n,C} + ξ (G_n/g_{n,C}), by
   maximum likelihood on C. Gives g*_{n,C}.
2. Fluctuate the outcome: logit Q̄_{ε} = logit Q̄_n + ε H_n, fitted by logistic regression with
   weights C_i/g*_{n,C}(Y_i, W_i). Gives Q̄*.
3. Plug in: ψ* = ∫ Q̄*(a + δ(w), w) dQ_{n,AW}.

- Omitting step 1 gives the reweighted (IPCW) TMLE of source 2.
- **Iteration.** The main text says "a single iteration", "generally requiring only a single
  iteration". The supplement says step 1 solves Σ (G_n/g*)(C − g*) = 0 "in a single step when a
  universal least favorable submodel (van der Laan and Gruber, 2016) is used, though an iterative
  procedure based on locally least favorable parametric submodels may be used". G_n is not refitted
  after step 2 in either description.
- **[derivation]** Condition C1 needs P_n D(G_n, g*, D^F(Q̄*, q_n)) = 0. One logistic step with
  covariate G_n/g_{n,C} solves the score with g_{n,C} in the denominator, not g*, so an
  implementation should iterate step 1 until P_n (G_n/g*)(C − g*) = 0. For step 2's weighted score
  and the plug-in to cancel in C1, the (A, W) weights should also use g*, while Section 3.1 defines
  Q_{n,AW} with g_{n,C}. Neither point is discussed.

### Theorem 1 and conditions

**Theorem 1** (Section 3.2.3): under C1-C6, √n(ψ* − ψ_0) = n^{−1/2} Σ D(G_0, g_{0,C},
D^F(Q̄_0, q_0))(O_i) + o_p(1). So ψ* is efficient. The one-step estimator has the same result.
The conditions are in supplement S4:

| | condition |
| --- | --- |
| C1 | P_n D(G_n, g_{n,C}, D^F(Q̄_n, q_{n,A})) = 0 |
| C2 | g_{0,C} > ζ > 0, and g_{n,C} > ζ with probability tending to 1 |
| C3 | ‖G_n − G_0‖ = o_P(n^{−1/4}) **and** ‖g_{n,C} − g_{0,C}‖ = o_P(n^{−1/4}) |
| C4 | the full-data second-order remainder R2^F(Q̄_n, q_n, Q̄_0, q_0) = o_P(n^{−1/2}) |
| C5 | ‖D(estimates) − D(truth)‖ = o_P(1) |
| C6 | D(estimates) in a class of càdlàg functions of bounded sectional variation norm (or any Donsker class); cross-fitting may replace it (Section 3.2.3) |

The observed-data remainder is R2 = R2^F + E_0[(g_{n,C} − g_{0,C})/g_{n,C} (G_n − G_0)] (S4).
C3 asks n^{−1/4} of each factor separately, though the proof uses their product.

**Multiple robustness, Lemma 1** (Section 3.2.4): ψ* → ψ_0 if (G = G_0 or g_C = g_{0,C}) and
(Q̄ = Q̄_0 or q_A = q_{0,A}), as the paper's two cases state.

**Known versus estimated sampling probability.** The reweighted estimator is asymptotically linear
when g_C is known or estimated by maximum likelihood in a correct parametric model; the augmented
estimator allows nonparametric estimation of g_C (Sections 2.3 and 3.2.2). In their simulation the
reweighted estimator with an estimated parametric g_C over-covers, because its influence function
omits the first-order term from estimating g_C; with a highly adaptive lasso g_C it is not
asymptotically linear (Section 4).

### Variance (Section 3.3)

Wald interval ψ ± z σ_n/√n with σ_n² the empirical variance of the estimated EIF (eq. (3) at the
estimates). "Validity of confidence intervals and hypothesis tests requires consistent estimation
of all nuisance parameters", although consistency does not.

## 2. Rose and van der Laan (2011), IPCW-TMLE

- **Data** (Section 3, p. 3): O = (V, Δ, ΔX) with **V part of X** (general; the examples use
  V = Y, nested case-control). Π_0(V) = P(Δ = 1 | V); MAR: P(Δ | X) = P(Δ | V). Π_0 may be known,
  modelled, or nonparametric.
- **IPCW-TMLE** (Section 3.2, pp. 4-5): run the full-data TMLE with observation weights Δ_i/Π_n(V_i),
  in the initial fits and in every fluctuation, iterated until ε ≈ 0.
- **Influence curve** (p. 5): (Δ/Π_0(V)) D^F(P^1_X) when Π_0 is known; when Π_0 is estimated by
  maximum likelihood, that minus its projection on the tangent space of the Π model. Variance: "the
  empirical variance of the estimated influence curve".
- **Efficient influence curve** (Section 3.2.1, p. 6):
  D* = (Δ/Π_0(V)) D^F − (Δ/Π_0(V) − 1) E_0(D^F | Δ = 1, V).
- **Result** (p. 5): with a nonparametric full-data model, **discrete V** and Π_n the nonparametric
  estimator, the plain IPCW-TMLE solves the efficient influence curve equation and is efficient.
- **Augmented version** (p. 6): alternatively, from a logistic regression fit of Π, update it with
  covariate E_n(D^F(P^0) | Δ = 1, V)/Π_n(V) and offset logit Π_n, **"iterate this updating process
  of the missingness mechanism until convergence"**; double robustness and efficiency "can still be
  derived". The regression is of D^F on V among Δ = 1.
- Risk difference example (pp. 7-9): weights Δ_i/Π_n(Y_i) for Q̄ and g_0; the (W) law is the
  weighted empirical distribution; ψ = (1/n) Σ (Δ_i/Π_n(Y_i)){Q̄¹(1, W_i) − Q̄¹(0, W_i)}.
- Appendix (p. 17): with a parametric restriction on the treatment mechanism the full-data model is
  not nonparametric and the IPCW-TMLE is not locally efficient.

## 3. van der Laan (2008), case-control weighting

- **Setting** (Section 1.1, pp. 1-5): target law of O* = (W, A, Y). Design I: draw a case
  (W1, A1) given Y = 1 and J controls given Y = 0. Design II (matched): the case carries a matching
  variable M1 and controls are drawn given M = M1, Y = 0. Cases may be coupled to controls
  artificially. Sampling is with replacement from a large population (p. 4).
- **What must be known** (pp. 4-5): q0 = P(Y = 1). Matched designs also need q0(1 | m) = P(Y = 1 |
  M = m) for each m, or q0 and r0(m) = P(Y = 0, M = m). q0 is not identified from case-control data.
- **Weighted function** (Definition 1, p. 10):
  D_{q0}(O) = q0 D*(M1, W1, A1, 1) + q̄0(M1) (1/J) Σ_j D*(M1, W2^j, A2^j, 0),
  with q̄0(M) = q0 q0(0 | M)/q0(1 | M), and q̄0 = 1 − q0 in design I. For independent samples of
  cases and controls without coupling: cases q0, each control (1 − q0)/J̄, J̄ = controls per case.
- **Theorem 1** (p. 10): P_0 D_{q0} = P*_0 D*, so unbiased estimating functions map to unbiased
  ones.
- **Weighted TMLE** (Section 2.5, pp. 15-16): fit and fluctuate with case-control weighted
  log likelihood; the estimator solves P_n D_{q0}(P*_n) = 0. **Its influence curve is
  D_{q0}(ψ_0, η*_0)** under the usual conditions with a consistent nuisance.
- **Efficiency** (Theorem 5, p. 26, design I; Theorem 6, p. 29, matched): if D* is the canonical
  gradient for the target model, D_{q0} (or D_{q0, q̄0}) is the canonical gradient for the
  case-control data, under independent variation of the conditional laws given Y (and M).
- **Variance** **[derivation]** from the influence curve: the unit is the coupled set (one case and
  its J controls), and the variance is the empirical variance of D_{q0} over sets divided by the
  number of sets.
- **Uncertain q0** (Appendix, pp. 39-40): with q̂ from an independent sample with standard error σ,
  the variance is Σ + σ² a0 a0', a0 = −[dP_0 D_{q0}(ψ)/dψ]^{−1} P_0(D1 − D0), with D1 and D0 the
  case and mean-control terms.

## 4. Rose and van der Laan (2008), applying the weights

- **Weights** (Section 3.1 step 1, p. 6): q0 to each case, (1 − q0)/J to each of its J controls.
  Use them in the fit of Q*, the fit of g*, the weighted logistic fluctuation and the average over
  W (steps 2-6).
- **Influence curve** (Section 3.2.6, p. 9), risk difference:
  D_{q0}(O) = q0 D̂*(A1, W1, 1) + (1 − q0)(1/J) Σ_j D̂*(A2^j, W2^j, 0) − ψ̂, where D̂* is the
  prospective influence curve. σ̂² = (1/n) Σ D_{q0}², interval ψ̂ ± 1.96 σ̂/√n.
- The paper treats unmatched designs and refers matched designs to source 3. It states double
  robustness and local efficiency of the weighted TMLE (p. 6). In Section 5.3 the standard error
  of the IPTW comparator is bootstrapped, resampling cases and controls separately.

## Not covered by these sources

- Sampling without replacement or other dependence among second-phase indicators.
- Source 1's G_n step when sampling depends on variables outside (Y, W).
- An estimated q0 from the same data.
