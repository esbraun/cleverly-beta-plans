# X130 Part C sources (longitudinal)

Read first-hand on 2026-12-02 by the local reading thread, for the Part C plan revision
(`plan.md`, "Part C, longitudinal"), except where a section says a source was not read.
Statements without a tag are those of the source named. **[derivation]**
marks the reading thread's own reasoning, which the Part C plan review should check.

## What was read

| source | version read | page numbers cited | not read |
| --- | --- | --- | --- |
| van der Laan and Gruber (2012), Int J Biostat 8(1), Art. 9, DOI 10.1515/1557-4679.1370 | publisher PDF (md5 `d19ab309...`) | printed (PDF page minus 2) | - |
| Bang and Robins (2005), Biometrics 61, 962-973 (the text ends on p. 972) | publisher PDF via the Internet Archive (md5 `0a063b8b...`) | printed | - |
| Luedtke, Sofrygin, van der Laan and Carone, sequential double robustness | arXiv 1705.02459v2, 17 May 2018, PDF and LaTeX (md5 `5ae7ddf7...`) | arXiv PDF | no journal version found (OpenAlex lists the preprint only) |
| Kennedy (2019), JASA 114(526), 645-656, incremental interventions | arXiv 1704.00211v3, 18 Jun 2018, PDF and LaTeX (md5 `336071ee...`); JASA supplement from figshare 10.6084/m9.figshare.5807370.v2 (md5 `d82921be...`) | arXiv printed pages (appendix pages restart at 1); supplement pages | the typeset JASA main text (not open access) |
| Petersen, Porter, Gruber, Wang and van der Laan (2012), SMMR 21(1), 31-54 | author manuscript, PMC4107929 | none in that copy; cited by section and equation | typeset version |
| Jackson (2016), Epidemiology 27(6), 859-869 | accepted manuscript, PMC5308856 | none in that copy; cited by section, table, figure | eAppendix; typeset version |
| Díaz, Williams, Hoffman and Schenck (2023), JASA 118(542), 846-857 | **typeset published article**, a copy hosted publicly on epiresearch.org (md5 `bfed034b...`); arXiv 2006.01366v4 (md5 `9b6ec2bc...`); JASA supplement (md5 `c4ae0e29...`) | printed JASA pages | - |
| Besag and Clifford (1991), Biometrika 78(2), 301-304, DOI 10.1093/biomet/78.2.301 | **article not obtained**; publisher abstract only. Rule read in Besag's own lecture notes, Spring 2004 (md5 `b0f43a2b...`), and in Fischer and Ramdas, arXiv 2401.07365v5 (md5 `8220ed72...`) | notes and arXiv printed pages | pp. 301-304 and their equation numbers |

The publisher's page for Díaz et al. answered with a bot check (HTTP 403), which was not
bypassed. The epiresearch.org copy carries the journal's cover page, volume, pages and DOI. Its
text extraction loses some sub- and superscripts, so symbols below follow arXiv v4 where the two
agree on the words.

## 1. van der Laan and Gruber (2012): static-regime LTMLE

- Data `O = (L(0), A(0), ..., L(K), A(K), Y = L(K+1))`; G-computation formula, eq. (1), p. 9.
  Sequential randomization and positivity, p. 10. Iterated conditional means, Section 2.2,
  p. 11.
- **Theorem 1** (efficient influence curve), pp. 12-13: `D* = sum_{k=0}^{K+1} D*_k`, with
  `D*_{K+1} = I(Abar(K) = abar(K)) / g_{0:K} (Y - Qbar_{K+1})`,
  `D*_k = I(Abar(k-1) = abar(k-1)) / g_{0:k-1} (Qbar_{k+1} - Qbar_k)`, and
  `D*_0 = Qbar_1 - Psi`. Proof: Appendix A, pp. 29-30.
- **Theorem 2** (double robustness), p. 13: for `g` with `g(abar, lbar) > 0`,
  `P_0 D*(Qbar, g, Psi(Qbar_0)) = 0` if `Qbar = Qbar_0` or `g = g_0`.
- Fluctuation submodel, Section 3.4, pp. 16-17, eqs. (2) and (3):
  `logit Qbar_k(g, eps_k) = logit Qbar_k + eps_k / g_{0:k-1}`, with `g_{0:-1} = 1`. Initial fit,
  Section 3.5, p. 17. Algorithm, Section 3.6, p. 18 (backward `k = K+1, ..., 1`; plug-in mean of
  `Qbar*_1(L(0))`); the weighted-loss variant, pp. 18-19.
- Section 4, p. 19: with `g_n = g_0` the estimator is asymptotically linear with influence curve
  `D*(Q_inf, g_0, psi_0)`; a consistent maximum-likelihood `g` gives a conservative variance; if
  only one nuisance may be consistent the paper recommends the bootstrap. It says formal theorems
  "can be established by imitating" Zheng and van der Laan.
- **The paper states no explicit second-order remainder formula and no rate condition.** Do not
  cite it for the remainder. Cite Luedtke et al. Lemma 1 (Section 3 below) or Díaz et al.
  Lemma 1 (Section 7).

## 2. Bang and Robins (2005): sequential regression

- Section 3, monotone missing data, p. 966: `H_{K+1} = Y`,
  `H_{m-1} = E(H_m | C >= m, Lbar_{m-1})`, `mu = E(H_1)` (unnumbered). MAR with censoring hazard
  `lambda(m | Lbar_m) < 1 - sigma`.
- p. 967: double robustness is a **union model** over parametric working models: all censoring
  hazard models correct, or all sequential outcome regressions correct. The paper attributes the
  proof to Robins (2000). The same page gives the monotone-missing algorithm (steps 1-5): each
  backward regression is a canonical-link GLM with the covariate `pibar_{m-1}^{-1}(alphahat)`,
  fitted among `C >= m` and predicted for `C >= m - 1`; `mu_dr` solves `0 = sum_i H_1i(mu)`.
  A remark notes the sequential outcome models may be mutually incompatible, and that the
  estimator stays DR if the larger model (with the clever covariate) is correct.
- Section 4 (marginal structural models) starts p. 968: eq. (1) sequential ignorability, eq. (2)
  positivity, eq. (3) the inverse-probability restriction. The counterfactual-regression
  recursion and the algorithm (steps 1-5) are on p. 969.
- p. 970 (remark in the data example): for the weighting estimator, or the DR estimator under a
  wrong outcome model, to be CAN, the estimated propensity score must converge at `n^{1/4}` or
  better, so the number of parameters can grow no faster than `sqrt(n)`.
- Appendix, p. 972, **Proposition A.1**: `sum_i U_AIPW,i(mu) = sum_i That_1i(mu)`, so the
  sequential regression estimator solves an AIPW equation. The clever covariate is what makes the
  needed sample averages equal.
- What the paper does **not** give: sequential double robustness, a second-order remainder, or a
  product-rate condition for data-adaptive nuisances.
- Printing note: p. 966 prints the product in `pibar_m` with upper limit `m` while describing the
  probability of no censoring "at any time less than or equal to m - 1" and using
  `E(Delta Y / pibar_{K+1})`; the upper limit consistent with both is `m - 1` **[derivation]**.
  The algorithm on p. 967 prints upper limit `m` and uses `pibar_{m-1}`, which is consistent.

## 3. Luedtke, Sofrygin, van der Laan and Carone: sequential double robustness

Notation: `pi_t(hbar_t) = P(A_t = 1 | hbar_t)`, `A_0 = 1`, `pi_0 = 1`; `Q_{K+1} = ell_{K+1}`,
`Q_t = E[Q_{t+1} | hbar_t, A_t = 1]`, `Q_0 = E Q_1`.

- **Definitions 1-3**, pp. 6-7: doubly robust; sequentially doubly robust for `Q_0`; for `Q_t`.
  `OR.t` and `TM.t` denote a consistent outcome regression and treatment mechanism at `t`.
- Section 3: the DR unbiased transformation
  `Gamma_t = sum_{s=t+1}^{K} (prod_{r=t+1}^{s} A_r / pi_r)(Q_{s+1} - Q_s) + Q_{t+1}`
  (pp. 8-9); applied iteratively it is SDR. Sequential regression, pp. 10-11: the Bang-Robins
  logit variant (Algorithm 3, clever covariate `1 / prod pihat`) and van der Laan-Gruber LTMLE
  are **both DR for `Q_0`, neither SDR** (p. 11). They are consistent if for some `t`, `OR.s`
  holds for all `s >= t` and `TM.s` for all `s < t`.
- Section 4, pp. 11-12, **eq. (1)**, for `s >= t` and `s > t` respectively:

  ```
  D_s^t(hbar_t)   = - E[ {A_t/pi_t  prod_{r=t+1}^{s}   A_r/pihat_r} {Qhat_{s+1} - Qhat_s} | hbar_t ]
  Rem_s^t(hbar_t) =   E[ {A_t/pi_t  prod_{r=t+1}^{s-1} A_r/pihat_r} (1 - pi_s/pihat_s) {Qhat_s - Q_s} | hbar_t ]
  D^t             =   sum_{s=t}^{K} D_s^t
  ```

- **Lemma 1**, eq. (2), p. 12: `Qhat_t - Q_t = D^t + sum_s Rem_s^t`. The sum is printed from
  `s = t`, but `Rem_s^t` is defined only for `s > t` and eq. (3) sums from `t + 1`.
  Eq. (3): `||Qhat_t - Q_t|| <= ||D^t|| + sum_{s=t+1}^{K} O(||pihat_s - pi_s|| ||Qhat_s - Q_s||)`.
  Eq. (4): the same with `||D^s||` in place of `||Qhat_s - Q_s||`.
- `SP.t` (positivity of the estimates), p. 11: printed `P{pihat_s > delta} = 0`; it must mean
  `= 1` (the typo is in the LaTeX source too).
- `FO.t`: `||D^t|| -> 0`. **Theorem 2**, p. 12: under `SP.t` and `FO.t`, if for each `s > t`
  either `TM.s` or `FO.s`, then `||Qhat_t - Q_t|| = o_P(1)`. Remarks 1-3, pp. 12-13.
- Section 5 (the iTMLE; Theorem 3, an excess-risk bound). Section 6, conditions `CS.t`, bounded
  loss, Donsker: **Theorem 4** and **Theorem 5**, p. 17 (Theorem 5:
  `||Qhat*_s - Qhat^t_s|| = o_P(n^{-1/4})`); **Remark 8**, pp. 18-19, asymptotic linearity:
  `Qhat*_0 - Q_0 = (P_n - P) IF + sum_{t=1}^{K} Rem_t^0 + o_P(n^{-1/2})`.
- **[derivation]** The static-regime remainder at the top level is
  `sum_{s=1}^{K} E[ prod_{r=1}^{s-1} (A_r/pihat_r) (1 - pi_s/pihat_s)(Qhat_s - Q_s) ]`: one
  product per node of that node's treatment error and the **total** error of that node's outcome
  regression, weighted by the earlier estimated weights. `D^t` is what targeting makes small.

## 4. Kennedy (2019): incremental propensity score interventions

Locators are arXiv v3 printed pages. The JASA supplement has the same numbering (Theorem 3,
Assumptions 1-4 of that theorem, Lemmas 1-6), with Lemma 5 on its p. 7, Lemma 6 on p. 9, and the
remainder bounds on pp. 10-11.

- Intervention, eq. (1), p. 3: `q_t = delta pi_t / (delta pi_t + 1 - pi_t)`, `0 < delta < inf`.
- **Theorem 1** (identification, no positivity condition on `pi_t`), p. 6. Assumptions 1
  (consistency) and 2 (exchangeability), p. 5.
- **Theorem 2** (efficient influence function), p. 7; Remark 2 (sequential regression form of
  `m_t`), p. 8; **Corollary 2** (`T = 1`), p. 9. With
  `W_t = (delta A_t + 1 - A_t) / (delta pi_t + 1 - pi_t)`,
  `R_t = {delta pi_t m_t(H_t,1) + (1 - pi_t) m_t(H_t,0)} / (delta pi_t + 1 - pi_t)` and
  `V_t = {A_t (1 - pi_t) - (1 - A_t) delta pi_t} / {delta / (1 - delta)}`, the uncentred function
  is `phi = (prod_{t<=T} W_t) Y + sum_t (prod_{s<=t} W_s) V_t R_t`.
  **Algorithm 1** (cross-fitted estimator), p. 12.
- p. 9: double robustness is not possible, second-order bias still is.
- **Theorem 3** (weak convergence, uniform in `delta`), p. 13. Assumptions: (1) `delta` in a
  bounded set away from 0; (2) `m_t` and `mhat_t` bounded; (3) consistency of the variance
  estimator and of `phi`; (4)
  `( sup_delta ||mhat_{t,delta} - m_{t,delta}|| + ||pihat_t - pi_t|| ) ||pihat_s - pi_s|| = o_P(n^{-1/2})`
  **for `s <= t <= T`**. The text after it: the products `||pihat_s - pi_s|| ||pihat_t - pi_t||`
  must be small, so the propensity scores must be consistent; with known propensities the
  condition holds automatically. Taking `s = t`, each `pihat_t` needs a rate faster than
  `n^{-1/4}`.
- **Theorem 4** (uniform band), p. 14.

The remainder (appendix pp. 7-10; bars denote the estimated or limit values):

- **Lemma 5** (appendix p. 7), remainder when the intervention is held fixed:

  ```
  sum_{t=1}^{T} sum_{s=1}^{t} int (m*_t - mbar_t) {(dpi_s - dpibar_s)/dpibar_s}
        (prod_{r=1}^{s-1} dpi_r/dpibar_r) (prod_{r=1}^{t} dQ_r dP_r),
  m*_t = int mbar_{t+1} dQ_{t+1} dP_{t+1}
  ```

  and, for the incremental intervention (appendix p. 9), it is bounded by
  `sum_t sum_{s<=t} (||mbar_{t+1} - m_{t+1}|| + ||pibar_{t+1} - pi_{t+1}|| + ||m_t - mbar_t||) ||pi_s - pibar_s||`.
- **Lemma 6** (appendix p. 8), remainder from estimating the intervention itself. **The squared
  propensity term** (appendix p. 10):

  ```
  dQbar_t - dQ_t + int phibar_t dpi_t
      = delta (delta - 1) (2 a_t - 1) (pibar_t - pi_t)^2
        / { (delta pibar_t + 1 - pibar_t)^2 (delta pi_t + 1 - pi_t) }
  ```

  The Lemma 6 remainder is bounded (appendix p. 10) by
  `sum_t ||pi_t - pibar_t|| ( ||mbar_t - m_t|| + sum_{s<=t} ||pi_s - pibar_s|| + ||pi_t - pibar_t|| )`.

**[derivation]** points for Part C. The reading thread checked the displayed identity and that
Theorem 2 at `T = 1` equals Corollary 2.

- At `delta = 1`, `V_t = 0` and `W_t = 1`, so `phi = Y` for any `pihat` and `mhat`: the total
  remainder is exactly zero. No learner check on an IPSI fit can show anything at `delta = 1`.
- The weights need no positivity: each `W_t` is at most `max(delta, 1/delta)`.
- The estimand depends on `pi`. A learned law must compute the IPSI truth, and every `m_t`, from
  **that law's** treatment models.
- With the outcome regressions exact, the propensity-only terms remain. A drift or ladder reading
  on the treatment nuisance therefore has something to measure on IPSI even then; on a static
  regime the product with a zero outcome error vanishes.

## 5. Petersen et al. (2012): positivity

- Section 2.3.1: strong positivity, eq. (7), `inf_a g_0(a | W) > 0` a.e.; the weaker,
  parameter-specific form, eq. (8), `sup_a h(a, V) / g_0(a | W) < inf` a.e.
- Section 3.2: under sparsity the variance of the weighting estimator can fall while its bias
  rises. 3.2.1: truncation adds bias that does not vanish. 3.2.2: stabilized weights.
- Section 3.3: DR estimators are consistent if `g_n` is consistent for a positive `g_0`, or `Q_n`
  is consistent while `g_n` converges to a positive `g*`. Under a positivity violation they rely
  entirely on `Q`. Bounding `g_n` to `[gamma, 1 - gamma]` can help.
- Section 4: inspect the fitted treatment probabilities; well-behaved weights are not enough.
  **4.1, parametric bootstrap**, eq. (10):
  `Bias_PB = E_{Phat0} Psi-hat(P#_n) - Psi(Phat0)`, Steps 1-3, with the learners refitted in each
  draw ("ETA.Bias"). The paper calls it deliberately optimistic. 4.1.1: not for bias correction;
  warning signs are an ETA.Bias of the size of the standard error or larger, or a
  bias-corrected interval that changes the interpretation.
- Section 5 (simulation, `g_0 = Phi(0.5 + 0.25 W1 + 0.75 W2)`, 250 samples of `n = 1000`):
  unbounded, ETA.Bias recovered 78% of the true bias for weighting and 69% for TMLE.
- Sections 6.1-6.5: responses (restrict covariates, restrict the sample, change the target,
  realistic rules with threshold `alpha`, projection). 6.3: trimming over time conditions on
  post-treatment covariates.
- **Section 7** (longitudinal): positivity is required of a product over times, whole treatment
  histories can have small probability, the parametric bootstrap needs Monte Carlo evaluation of
  the longitudinal parameter, and further work is needed. The paper is mainly about point
  treatment.
- `survey.md` L6 recorded only the abstract; this read replaces that.

## 6. Jackson (2016): covariate balance over time

- "Diagnostic Framework", Table 1. **Diagnostic 1** (time-varying confounding), `0 <= k <= t`:
  `E[C(t-k) | A(t) = a', Abar(t-1)] - E[C(t-k) | A(t) = a'', Abar(t-1)]`.
- **Diagnostic 2a** (exposure-covariate feedback), `1 <= k <= t`:
  `E[W_{a'(t-k)} I(A(t-k) = a') C(t) | Abar(t-k-1)]` minus the `a''` analogue, with
  `W_{a(t-k)} = P[A(t-k) = a | Abar(t-k-1)] / P[A(t-k) = a | Abar(t-k-1), Cbar(t-k)]`.
  **2b**: the same within strata of the propensity score `e_{a'(t-k)}`.
- **Diagnostic 3** (residual confounding after weighting), `0 <= k <= t`:
  `E[W_{a'(t)} I(A(t) = a') C(t-k) | Abar(t-1)]` minus the `a''` analogue. The paper suggests
  ("perhaps") the cumulative weight
  `W_a(t) = prod_{k=0}^{t} P[A(t-k) = a | Abar(t-k-1)] / P[A(t-k) = a | Abar(t-k-1), Cbar(t-k)]`.
  It says that checking only that weights average one can understate residual confounding, and
  that truncation, misspecification and positivity problems leave imbalance (Figure 5).
- Censoring: weight
  `W_s(t) = prod P[S(t-k) = 0 | Sbar(t-k-1) = 0] / P[S(t-k) = 0 | Sbar(t-k-1) = 0, Abar(t-k-1), Cbar(t-k-1)]`.
  Diagnostic 2 uses `W_a x W_s`. Table 1's Diagnostics 1 and 3 condition on `Sbar(t) = 0`, and
  Diagnostic 3 uses the exposure weight only. Exogeneity of censoring is examined separately, as
  a joint intervention (eAppendix, not read).
- Table 1, footnote a: the standardized difference divides by the **unweighted** pooled standard
  deviation, conditional on exposure history (1, 2a, 3) or propensity strata (2b).
- Table 2: summary metrics standardize over person-time with `N = sum W I` over both arms. The
  estimation section computes weighted means within joint levels, with a regression alternative.
- Discussion: the diagnostics do not measure bias, show marginal and not joint balance, and miss
  unmeasured confounding; state the regimes and censor artificially.
- **No numeric imbalance threshold, variance or test was found in the text read.** Cite it for
  what to tabulate, not for a pass rule.
- **[derivation]** As printed, 2a and 3 are not divided by each arm's total weight; the
  "weighted means" of the estimation section imply that normalization, and an implementation
  should state it. In the extracted Table 1, 2a's second term lacks `I(A = a'')`, which may be a
  printing or extraction slip.

## 7. Díaz et al. (2023), published JASA text

**Confirmed: Theorem 3's bounded-ratio condition and the numbering match arXiv v4.** The
published article has Assumptions 1-4, Theorems 1-4, Lemmas 1-4, Proposition 1 and
eqs. (2)-(8) as in v4.

- Assumptions 1 (positivity), 2 and 3 (sequential randomization), Theorem 1 (identification),
  p. 849. Censoring as a component `A_{2,t}` of `A_t`, with monotone loss to follow-up and
  time-to-event data, pp. 849-850.
- **Example 3**, p. 849: Kennedy's incremental intervention written as a randomized policy.
  Assumption 4 and the density ratio `r_t = g^d_t / g_t`, p. 850.
- p. 850: the efficiency theory covers only functions `d` that do not depend on `P`, and multiply
  robust estimation "is not generally possible for random regimes d that depend on P" (naming
  Kennedy's Example 3).
- **Theorem 2** (efficient influence function) and **Lemma 1**, eqs. (5)-(6), p. 851:
  `Rem_t = sum_{s=t+1}^{tau} E{ C_{t,s} (r'_s - r_s)(m'_s - m_s) | A_t = a_t, H_t = h_t }`, with
  `C_{t,s} = prod_{r=t+1}^{s-1} r'_r` and primes for the argument value of the nuisances.
  The lemma is described as analogous to Luedtke et al. Lemma 1.
- TMLE, Section 5.2, pp. 852-853: weights `prod_{k<=s} rhat_k`, an intercept-only weighted
  tilting model fitted on all data points.
- **Theorem 3** (TMLE), **p. 853**: "Assume the conditions of Theorem 2 hold. Assume that
  `sum_{t=1}^{tau} ||rhat_t - r_t|| ||mtilde_t - m_t|| = o_P(n^{-1/2})` and that
  `P{r_t(A_t, H_t) < c} = P{rhat_t(A_t, H_t) < c} = 1` for some `c < inf`." Then
  `sqrt(n)(theta_tmle - theta)` converges to `N(0, sigma^2)`, the efficiency bound.
- Lemma 2 (`tau + 1` multiple robustness), p. 853. Lemma 3, eq. (8), Lemma 4 and **Theorem 4**
  (the sequential regression estimator), p. 854: the rate condition is
  `sum_t ||rhat_t - r_t|| ||mcheck_t - mcheck^dagger_t|| = o_P(n^{-1/2})`, where
  `mcheck^dagger_t` is the conditional expectation of the estimated pseudo-outcome (eq. 7), so
  the outcome factor is that regression's own error. Theorem 4 repeats the bounded-ratio
  condition; the extracted text of both versions reads without the second `=` sign.
- p. 854: the rates required for the TMLE and the sequential estimator are the same; neither
  gives multiply robust intervals; the sequential estimator's pseudo-outcomes can leave the
  outcome bounds.

**[derivation]**

- For a static regime `r_t` is the treatment indicator over `g_t`, so the bounded-ratio condition
  is positivity of the true and the estimated mechanism. With `rhat_s = A_s / pihat_s`, taking
  expectations in eq. (5) gives the product `(1 - pi_s / pihat_s)(Qhat_s - Q_s)` of Luedtke
  eq. (1) with the sign that Lemma 1 there requires; the two decompositions agree.
- `IPSI` is outside Theorems 2-4 here, because its policy depends on `P`. Cite Kennedy for it.

## 8. Besag and Clifford (1991): sequential Monte Carlo p-values

**The Biometrika article was not read.** It is closed access (OpenAlex and Semantic Scholar list
no open copy; the publisher page offers sign-in or purchase). So there are **no article page or
equation numbers below**. Do not cite the article by page or equation until someone has read it.

- Publisher abstract: the paper "looks at a number of ways of calculating exact Monte Carlo
  p-values by sequential sampling", says they have properties similar to fixed-sample ones, covers
  standard and generalized Monte Carlo procedures, and proposes a sequential method for values
  generated by a Markov chain conditioned to pass through the observed data.

**Besag's restatement** (J. Besag, "Markov Chain Monte Carlo Methods for Statistical Inference",
lecture notes, University of Washington, Spring 2004, Section 2.2.1, pp. 12-13; hosted by the
Institute for Mathematical Sciences, National University of Singapore):

- Setting (Section 2.2, p. 12): one observation `x(1)`, a known reference distribution `pi`,
  large `u` counts against it, and `x(2), ..., x(m)` is a random sample from `pi`.
- Fixed-size exact test, p. 13: ignoring ties, the rank of `u(1)` among the `m` values is uniform,
  so if `u(1)` is the `k`th largest, `k/m` is an exact p-value.
- **Stopping rule**, p. 13: fix a maximum number of simulations `m - 1` and a number `h`
  ("typically 10 or 20"). Draw sequentially, and stop if ever `h` of the simulated `u(t)` exceed
  `u(1)`.
- **Reported p-value**, p. 13: on early stopping, `h/l`, with `l <= m - 1` the number of
  simulations; otherwise `k/m`, as in the fixed-size test.
- **Validity**, p. 13: ignoring ties, with `L` the number of simulations needed for `h`
  exceedances, the p-value at `L = l` is `Pr(L >= l)`, and `L >= l` means the first value in a
  sample of size `l` is among the `h` largest, so `Pr(L >= l) = h/l`.
- p. 13: with the model correct, `m = 1000` and `h = 20`, the expected sample size is 98.

**Fischer and Ramdas** ("Sequential Monte-Carlo testing by betting", arXiv 2401.07365v5), a later
paper, state the same rule:

- Null, p. 2: the observed and simulated statistics `Y_0, Y_1, ...` are exchangeable. A "loss" is
  `Y_t >= Y_0` (p. 4); `L_t` counts losses. Remark 1, p. 3: ties either broken at random, or all
  counted as losses, which stays valid but conservative (said there of the fixed-size permutation
  p-value and of their binomial mixture).
- **Eq. (8)**, p. 8, with `gamma(h, T)` the first time of `h` losses, or `T` if that comes first:
  `Q = h / gamma(h, T)` if `L_gamma = h`, and `(L_gamma + 1) / (T + 1)` otherwise. This is
  Besag's rule with `T = m - 1`.
- p. 8: `Q` is valid **only at the time `gamma(h, T)`**, not at other stopping times. For `h = 1`
  it is exact: `P(Q <= c) = c` for every `c` in its support. They report that Besag and Clifford
  mentioned `T = infinity` but mainly treated finite `T`.

**[derivation]** (reading thread; for the plan review to check)

- Under exchangeability without ties the p-value is exact on its support for every `h`:
  for `v = h/l`, `h <= l <= T`, the event `Q <= v` is "fewer than `h` losses in the first `l - 1`
  draws", that is `Y_0` is among the `h` largest of `l` exchangeable values, with probability
  `h/l`; for `v = k/(T+1)`, `k <= h`, it is "at most `k - 1` losses in `T` draws", with
  probability `k/(T+1)`. Hence `P(Q <= alpha) <= alpha` for every `alpha`, with equality at
  attainable values. Counting ties as losses only enlarges `Q`, so the inequality survives.
- Expected draws under the null: `sum_{l=0}^{T-1} min(1, h/(l+1))`, which is 97.7 at `h = 20`,
  `T = 999`, matching the quoted 98.
- The guarantee needs the observed statistic to be exchangeable with the simulated ones. Draws
  from a law **estimated from the same data** (a parametric bootstrap or a learned plasmode) do
  not give that by construction, so neither "exact" nor "level" transfers to them without a
  separate argument.
- Stopping on any other rule, or drawing on after `gamma(h, T)` and recomputing, is outside the
  statement.

## What the Part C plan can rely on

All **[derivation]**.

| fit | cite for the remainder | per-node quantities in it |
| --- | --- | --- |
| `LTMLE` static or dynamic regime | Luedtke Lemma 1; Díaz Lemma 1 and Theorem 3 | treatment (and censoring) error at node `s` times the total error of the node-`s` outcome regression, which carries the later nodes' errors |
| `SDR` | Luedtke Lemma 1 and Theorem 2; Díaz Lemma 3 and Theorem 4 | treatment error times the node's own regression error against the estimated pseudo-outcome |
| `IPSI` | Kennedy Lemmas 5 and 6, Theorem 3 assumption 4 | outcome-by-treatment products across nodes `s <= t`, treatment-by-treatment products, and the squared treatment term with factor `delta (delta - 1)` |

- An `SDR` per-node outcome diagnostic and an `LTMLE` one measure different errors; one label for
  both would mislead.
- Neither van der Laan and Gruber nor Bang and Robins supports a rate claim for data-adaptive
  node models.
- Petersen gives the design and the warning signs of a parametric-bootstrap positivity check, and
  says the longitudinal case needs further work. Jackson gives balance tables over time without a
  threshold.

## Not obtained

- The typeset JASA main text of Kennedy (2019). The arXiv v3 text and the JASA supplement agree
  on numbering; wording and page numbers of the typeset article are unverified.
- Any journal version of Luedtke et al.
- Typeset pages for Petersen et al. and Jackson, and Jackson's eAppendix.
- The Besag and Clifford (1991) article itself (Biometrika, closed). A library copy of its
  four pages would supply the article page and equation numbers Section 8 lacks.
