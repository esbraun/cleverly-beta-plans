# R1 sources

Rev 2, 2026-11-29

First-hand reads made in the cloud on 2026-11-29 for roadmap R1 (nested Riesz engine and initial
catalog). Each entry gives what was read, the locators the plan cites, and the findings the plan
depends on. Section 5 lists the discrepancies between the sources, and between the sources and
the roadmap text, that the plan must record and test.

## 1. Balkus, Testa and Hejazi, "A Riesz representer perspective on targeted learning"

arXiv:2604.21721. Two versions exist: v1 (23 Apr 2026, 20 pages) and **v2 (18 Nov 2026, dated
20 Nov 2026 on the PDF)**. The roadmap pins v1. v2 is the current version and corrects v1 in
places the engine depends on, so the plan cites v2 and records the v1 differences (section 5).
No journal version exists yet (arXiv abstract page, 2026-11-29). Both PDFs were read in full
(sections 1 to 8; v1 has no appendix).

Locators (v2 unless stated):

- **Theorem 1** (Riesz EIF), section 3.1, and **Corollary 1** (conditional-mean nuisance):
  EIF $h(O;Q) - \psi + \alpha(A,L)\{Y - Q(A,L)\}$.
- **Lemma 1** (conditional Riesz EIF), section 3.1. Not pathwise differentiable unless $V$ is
  discrete; used only as a step of Theorem 2.
- **Theorem 2** (sequential Riesz EIF), section 3.2. Stages are indexed **outermost first**:
  $\alpha_1$ represents $Q_1$ in $\Psi$, and $\alpha_{t+1}$ represents $Q_{t+1}$ in the conditional
  functional that defines $Q_t$. The weight on residual $t$ is the **prefix** product
  $\omega_t = \prod_{k=1}^{t}\alpha_k$, so the innermost residual $Y - Q_T$ carries the full product.
  It requires each stage map $f \mapsto E[h_{t+1}(\cdot; f)\mid \bar A_t,\bar L_t]$ to be a bounded
  linear functional (stated as a hypothesis in v2 only).
- **Remark 1** (v2 only): the $\omega_t$ form, with $\omega_t$ the representer of $Q_t$ in the
  composed outer functional. It exists under weaker conditions than Theorem 2 (it does not need
  each stage map to be bounded) and coincides with the product when the stage $\alpha_k$ exist.
  Estimating $\omega_t$ directly "may be more numerically stable". Mediation satisfies only this
  form (section 5.3, v2).
- **Section 3.3**: smooth functions $b(\psi_1,\dots,\psi_k)$ of bounded linear functionals by the
  delta method; **Theorem 3**: coarsened-at-random (two-phase) EIF with
  $\alpha(\Delta, V) = \Delta/\pi_\Delta(V)$.
- **Section 4, Algorithm 1** (Riesz TMLE, v2 lines 1-8): fit $Q_T,\dots,Q_1$ and
  $\alpha_1,\dots,\alpha_T$; form $\omega_t$; for $t = T,\dots,1$ fit a one-dimensional GLM with
  outcome the targeted pseudo-outcome $h_{t+1}(\cdot;Q^\star_{t+1})$, offset $\mathrm{link}\,Q_t$,
  covariate $\omega_t$, **no intercept**; update $\mathrm{link}\,Q^\star_t = \mathrm{link}\,Q_t +
  \varepsilon_{n,t}\,\omega_t$; estimate $\psi^\star_n = n^{-1}\sum h_1(\cdot;Q^\star_1)$.
  Double robust in the all-$Q$ or all-$\alpha$ sense (text after Algorithm 1).
- **Algorithm 2** (sequentially doubly robust, Luedtke et al. 2017 Algorithm 4 analogue) and
  **Algorithm 3** (two-phase sampling). Neither is in the R1 initial catalog.
- **Remark 2** (v2 only): the expansion $\psi^\star_n - \psi_0 = P_n\varphi(P_0) +
  (P_n-P_0)[\varphi(\hat P^\star_n)-\varphi(P_0)] + R$, with the Theorem 2 remainder
  $R = \sum_t E_{P_0}[(\omega_{n,t}-\omega_t)(\tilde Q_{n,t} - Q^\star_{n,t})]$, where
  $\tilde Q_{n,t}$ is the true regression of the **estimated, targeted** pseudo-outcome. Conditions:
  bounded representers; empirical-process term $o_P(n^{-1/2})$ by Donsker conditions **or
  cross-fitting**; $\|\omega_{n,t}-\omega_t\|\,\|\tilde Q_{n,t}-Q^\star_{n,t}\| = o_P(n^{-1/2})$ for
  each $t$. This is the product-remainder identity the R1 exact-law checks evaluate, and it is
  a product of two nuisance errors at each stage, not linear in one of them
  (guide/science.md, the linear-remainder check).
- **Section 5.1** (v2): treatment-specific mean; outcome missing at random with
  $\alpha = \frac{1(A=a)}{P(A=a\mid L)}\frac{1(C=1)}{P(C=1\mid A=a,L)}$ (equation 7), i.e. a
  single-stage representer on $(C,A,L)$ evaluating $\eta(a,1,L)$. The conditional-quantile mean
  (equation 8) is outside R1.
- **Section 5.2** (v2): longitudinal static regimen, $\alpha_t = 1(A_t=a_t)/g_t(a_t\mid\bar A_{t-1},
  \bar L_t)$ and $\omega_t = \prod_{k\le t}\alpha_k$ (equation 9); longitudinal modified treatment
  policy, $\alpha_t = g^d_t(A_t\mid\cdot)/g_t(A_t\mid\cdot)$ (equation 10). In the MTP recursion the
  pseudo-outcome evaluates $Q_{t+1}$ at the policy value of $A_{t+1}$ only, with earlier
  treatments natural.
- **Section 5.3** (v2): the natural-direct-effect $M$-functional does **not** satisfy Theorem 2
  (the inner map is not $L^2(P)$-bounded); it fits Remark 1 and Algorithm 1 with direct
  $\omega_1, \omega_2$, not Algorithm 2. R1 refuses mediation; this locator matters to X5.
- **Section 6** (v2): one ATE simulation (binary $Y$, five covariates, $n = 100$ to $6{,}400$, 2,000
  replicates, logistic fluctuation, super learner), RieszCML against `tmle3`; three nuisance
  configurations (both correct, outcome wrong, propensity wrong). Coverage near 95%, about 93%
  with the propensity misspecified. The representers there are the analytic $1/g$, not a direct
  Riesz fit.
- **Section 7.2** (v2): a three-stage nested functional (innermost censoring, an MTP stage,
  outermost two-phase sampling) fitted by Algorithm 1 with cross-fit super learning, "all
  predictions made out of fold".
- **Section 8**: the framework excludes nonlinear functionals of a nuisance; the incremental
  propensity intervention (Kennedy 2018) is named as a challenge. This matches R1's refusal of
  `IncrementalMean` and `IncrementalEffect`.

Nothing in the paper proves a theorem for a TMLE whose representer is learned directly (Riesz
regression); the paper points to Chernozhukov et al. (2022) for that (section 8; Remark 2 text
after it). The direct-Riesz claims of R1 therefore rest on section 2 below plus Remark 2.

## 2. Chernozhukov, Newey and Singh (2022), "Automatic debiased machine learning of causal and structural effects"

*Econometrica* 90(3), 967-1027, doi:10.3982/ECTA18515. The Wiley page returns 403 from the cloud.
Read: arXiv:1809.05224**v5** (21 Oct 2022, the post-publication revision), sections 2 to 4
and Appendix A. **The published-version locators still need a first-hand check** (section 6).
Locators below are arXiv v5.

- **Equation (2.1)**: the Riesz representer $\alpha_0$ with $E[m(W,\gamma)] = E[\alpha_0(X)\gamma(X)]$;
  it exists iff the functional is mean-square continuous, iff the variance bound is finite.
  Table 1 gives $\alpha_0$ for the ATE and policy effects.
- **Equations (2.2)-(2.6)**: under a regression learner with limit $\bar\gamma$ in a closed linear
  class $\Gamma$, the representer the moment uses is the projection
  $\bar\alpha = \arg\min_{\alpha\in\Gamma} E[(\alpha_0-\alpha)^2]$ (2.3). The orthogonal moment
  (2.4) $m(w,\gamma)-\theta+\alpha(x)\{y-\gamma(x)\}$ has the **product-bias identity** (2.5)
  $E[\psi(W,\theta,\gamma,\alpha)-\psi(W,\theta,\bar\gamma,\bar\alpha)] =
  -E[(\alpha-\bar\alpha)(\gamma-\bar\gamma)]$ and the double-robustness identity (2.6): the moment
  identifies $\theta_0$ when $\bar\gamma = E[Y\mid X]$ **or** $\alpha_0\in\Gamma$. These are the
  two "union-model halves" of the R1 studies.
- **Equation (3.1)**: cross-fit Auto-DML estimator and variance $\hat V = n^{-1}\sum\hat\psi^2_{i\ell}$.
- **Equation (3.2)**: **Auto-TML**, a cross-fit identity fluctuation
  $\tilde\gamma_\ell = \hat\gamma_\ell + \frac{\sum_{I_\ell}\hat\alpha_\ell(Y-\hat\gamma_\ell)}
  {\sum_{I_\ell}\hat\alpha_\ell^2}\hat\alpha_\ell$, fitted fold by fold on the held-out fold.
- **Equations (3.3), (3.6), (3.7)**: the **minimum-distance Lasso** representer. (3.3) writes the
  fold-$\ell$ learner as $\hat\alpha_\ell(x) = (n-n_\ell)^{-1}\sum_{i\notin I_\ell} m(W_i,1) +
  b(x)'\hat\rho_\ell$, with each $b_j$ standardized to mean 0 and sd 1: the first term is the
  unpenalized constant beside the centered dictionary. After (3.3) the paper drops the
  standardization and writes (3.4) $\hat\alpha = b'\hat\rho$, which (3.7) estimates by
  $\hat\rho = \arg\min_\rho\{-2\hat M'\rho+\rho'\hat G\rho+2r\|\rho\|_1\}$
  with $\hat M = n^{-1}\sum m(W_i,b)$ and $\hat G = n^{-1}\sum b(X_i)b(X_i)'$, fitted on the training
  folds. (Rev 1 of this note omitted the first term of (3.3); `sources-econometrica.md` section 2
  records it.) This is "an explicit empirical Riesz moment problem" in the roadmap's sense: its
  unpenalized first-order condition is $\hat M = \hat G\rho$, the empirical Riesz identity on the
  dictionary. It never inverts a propensity estimate (text after (3.7)).
- **Assumption 1**: each dictionary element must lie in the class of the regression learner's
  limits, and the dictionary must span it. For a nonparametric outcome learner the dictionary
  must approximate any function of $X$ as $p$ grows.
- **Equation (3.8)**: the ATE dictionary $b(x) = (d\,q(z)', (1-d)q(z)')'$, and (3.9) its balancing
  form.
- **Theorems 1 and 2**: mean-square rates for $\hat\alpha$ under approximate sparsity
  (Assumption 2) and a sparse eigenvalue condition (Assumption 3), or under absolute summability
  (Assumption 7) without Assumption 3.
- **Theorem 3**: $\sqrt n(\hat\theta-\bar\theta)\to N(0,V)$ under Assumptions 1-5 and 8-11
  (Assumption 9: $\bar\alpha$ bounded; Assumption 11: rate product $o(n^{-1/2})$); $\hat V\to V$
  needs Assumption 7 in addition. The text notes a trimmed $\hat\alpha$ gives a consistent
  variance without Assumption 7 but omits the proof.
- **Corollary 4**: Auto-TML has the same limit, with the added conditions
  $E[m(W,\gamma)^2]\le C\|\gamma\|^2$ and $\bar\alpha \ne 0$.
- **Appendix A.1-A.2**: the tuning procedure (low-dimensional initialisation, normalisation
  $\hat D$, $r_L = c_1(n-n_\ell)^{-1/2}\Phi^{-1}(1-c_2/2p)$, $(c_1,c_2,c_3) = (1,0.1,0.1)$,
  $\hat D+0.2I$, at most 10 iterations, warm starts), cross-validation of
  $c_1\in\{5/4,1,3/4,1/2\}$ by the held-out Riesz loss $\sum[-2m(W_i,b)'\hat\rho+\{b(X_i)'\hat\rho\}^2]$,
  and the coordinate-descent soft-threshold update. The held-out Riesz loss is the R1 "direct
  objective" and "held-out moment" diagnostic.

What this source does not cover: a **logistic** fluctuation with a learned $\hat\alpha$ (Corollary 4
is the identity fluctuation), nested (sequential) direct representers, and longitudinal
functionals. For those R1 relies on Balkus et al. Remark 2 plus standard TMLE theory, which
needs only the score equation solved and the rate-product remainder.

## 3. RieszCML (secondary implementation evidence)

`https://github.com/nshlab/RieszCML` at **892c9b0** (2026-10-26, "adding SVE to catalog"). Read:
`R/riesz_tmle.R` (all), `R/ComposedRieszCurve.R` (all), `R/RieszCurve.R` (header and
`targeting_steps` handling), `R/catalog.R` (list of factories). Findings:

- **No direct Riesz learning.** Representers are user formulas of fitted nuisances
  (`alpha = ~ I(A==1)/g`); the package implements the analytic route only.
- **No cross-fitting inside the package.** `rc$fit(data)` calls user nuisance functions on the
  full data.
- **Storage is innermost first** (`ComposedRieszCurve$fit`: "fit all stages, innermost-first");
  `omega[[j]] = prod_{k=j}^{J} alpha_k` (suffix product in storage order), matching the roadmap.
- **Plug-in clever covariate** (`.riesz_tmle_composed`): $\omega^\star_j = \alpha^\star_j\prod_{k>j}
  \alpha_k$, with the comment that the all-starred product breaks double robustness for density
  ratios and that indicator tests cannot tell the two apart. This is the roadmap's
  `omega_plugin` and its "all-starred product" mutation.
- **Missing `alpha_star` falls back to observed `alpha` with a warning.** The roadmap refuses.
- **Standard error from the untargeted influence curve** (`ic_for_inference = eif_init`, and the
  composed `.compute_untargeted_ic_composed`). The targeted curve is computed only for a warning
  check (`score_tol`). The roadmap requires the targeted curve.
- **Default `fluctuation_method = "weighted"`**: regressor $\mathrm{sign}(H)$, observation weight
  $|H|$. It solves the same score at the observed rows, but the plug-in update
  $\varepsilon\,\mathrm{sign}(\omega^\star)$ is a different submodel from Algorithm 1's
  $\varepsilon\,\omega^\star$. `"covariate"` is Algorithm 1.
- **No intercept** in the fluctuation GLM; logistic needs `bounds`, clipping at `clip = 1e-6`;
  a zero clever covariate warns and sets $\varepsilon = 0$; a non-finite $\varepsilon$ warns and
  sets 0. The roadmap raises `CleverlyError` for a degenerate direction.
- One set of `bounds` is applied to every stage of a composed fit.

## 4. Sources not read and not relied on

Chernozhukov, Newey, Quintas-Martinez and Syrgkanis (2022, ICML), RieszNet and ForestRiesz;
Chernozhukov, Newey and Singh (2022c), *Econometrics Journal* 25; Williams, Hines and Rudolph
(2026), "Riesz representers for the rest of us"; Luedtke et al. (2017). The R1 plan uses none of
their results. A neural or forest direct learner would need RieszNet read first-hand.

## 5. Discrepancies to record and test

| id | between | what differs | R1 decision |
| --- | --- | --- | --- |
| D1 | v1 and v2, Theorem 2 | v1 calls $\alpha_t$ "the Riesz representer for $Q_{t+1}$" in the functional defining $Q_t$ while summing $\prod_{k\le t}\alpha_k$ over residual $t$ and never defining the outermost $\alpha_1$; v2 defines $\alpha_1$ for $Q_1$ in $\Psi$ and $\alpha_{t+1}$ for $Q_{t+1}$, and states the boundedness hypothesis | follow v2; cite v2 Theorem 2 and Remark 1; the roadmap pin moves to v2 in the implementation PR |
| D2 | v1 and v2, Algorithm 1 | v1 loops $t = T-1,\dots,1$ with a mislabelled pseudo-outcome and so never targets $Q_T$; v2 loops $t = T,\dots,1$, no intercept | follow v2: every stage is targeted, innermost first |
| D3 | v1 and v2, section 5.2 | v1 writes $\alpha_t = 1(\bar A_{t-1}=\bar a_{t-1})/g_t(\bar a_{t-1}\mid\cdot)$ (a cumulative, shifted index); v2 writes the stage factor $1(A_t=a_t)/g_t(a_t\mid\cdot)$ with $\omega_t$ the product | follow v2; the reversed-stage and reversed-product mutations test it |
| D4 | v1 and v2, section 5.3 | v1 says mediation satisfies Theorem 2; v2 says it does not and needs Remark 1 | mediation stays refused in R1; X5 cites v2 |
| D5 | paper and RieszCML | the paper's SE is from the EIF at the targeted fit (Remark 2); RieszCML reports the untargeted curve | targeted curve (roadmap); a test fails if the untargeted curve is used |
| D6 | paper and RieszCML | Algorithm 1 covariate $\omega_t$; RieszCML default sign-weighted submodel | Algorithm 1 covariate form; the parity fixture runs RieszCML with `fluctuation_method = "covariate"` |
| D7 | roadmap and RieszCML | missing `alpha_star`: RieszCML warns and uses `alpha`; roadmap refuses | refuse |
| D8 | roadmap and RieszCML | degenerate fluctuation: RieszCML warns, $\varepsilon = 0$; roadmap raises | raise `CleverlyError` |
| D9 | CNS (3.2) and Balkus Algorithm 1 | CNS Auto-TML fits $\varepsilon$ per held-out fold (fold-specific); Algorithm 1 fits one pooled $\varepsilon$ per stage | pooled $\varepsilon$ on cross-fitted predictions (Algorithm 1, the shipped cleverly convention); a training-fold fluctuation would need new theory (guide/science.md) |
| D10 | CNS Theorem 3 and the roadmap | CNS proves $\hat V\to V$ only under Assumption 7 (or a trimmed $\hat\alpha$, proof omitted) | the direct-Riesz interval claim states this condition; its support label comes from the registered coverage study |
| D11 | roadmap pin and arXiv | roadmap cites v1 "Theorems 1-2, Algorithm 1, and Sections 4 and 5" | cite v2 at the locators above |

## 6. Still to read first-hand

- Answered in part by `sources-econometrica.md` (plans #996): the authors' 2021 manuscript and the
  journal's replication code were read; the typeset article was not obtained, so the published
  numbering stays unchecked and arXiv v5 locators stay in use.
- The published *Econometrica* version of Chernozhukov, Newey and Singh (2022) at the locators in
  section 2 (equations (2.1)-(2.6), (3.1)-(3.3), (3.7), Assumptions 1, 7, 9, 11, Theorem 3,
  Corollary 4, Appendix A numbering). The cloud gets 403 from Wiley; this goes to the local
  research thread through the coordinator. The plan cites arXiv v5 locators until it reports.
