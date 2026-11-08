# X93 source read: smooth dose-response (research session on Eric's machine, 2026-11-08)

First-hand read for the X93 brief relayed by the coordinator on 2026-11-08. Files are in
`cleverly-references\X93\`. **[derivation]** marks this session's own reasoning. Quotes are
verbatim; mathematics in the Bibaut and van der Laan quotes is copied from the arXiv LaTeX source
(`X93\bibaut_src\preprint_bis.tex`, the source of v2), because the PDF text layer drops primes and
subscripts. Page numbers are those of the PDF that was read.

| # | source | version read | published version | TMLE? |
| --- | --- | --- | --- | --- |
| 1 | Bibaut and van der Laan, "Data-adaptive smoothing for optimal-rate estimation of possibly non-regular parameters" | arXiv:1706.07408**v2** (12 Jul 2017; PDF dated January 8, 2018) PDF plus its LaTeX source | none found | one-step main estimator; CV-TMLE variant (Sec 4) |
| 2 | Díaz and van der Laan, "Targeted data adaptive estimation of the causal dose-response curve" | **published** J Causal Inference 1(2):171-192 (2013), doi:10.1515/jci-2012-0005 (De Gruyter open access, through the browser) | same | CV-TMLE **of the risk** of candidate curve estimators |
| 3 | van der Laan, Bibaut and Luedtke, "CV-TMLE for nonpathwise differentiable target parameters", Ch 25 of *Targeted Learning in Data Science* (2018), doi:10.1007/978-3-319-65304-4_25 | **not read**: the Springer page offers it only by purchase or institutional login; this session has neither (`X93\ch25_landing_page.html` holds the public abstract) | same | - |
| 4 | Neugebauer and van der Laan, "Locally efficient estimation of nonparametric causal effects on mean outcomes in longitudinal studies", UC Berkeley Biostatistics WP 134 (2003) | **working paper** (bepress) | the brief's JSPI 137(2):419-434 (2007), doi:10.1016/j.jspi.2005.12.008, is closed and was not read; the WP is its earlier form (same authors and parameter; the JSPI title is "Nonparametric causal effects based on marginal structural models") | no (IPTW, G-computation, DR estimating equations) |

**Chapter 25.** The chapter's public abstract (read): "TMLE has been developed for the construction
of efficient substitution estimators of pathwise differentiable target parameters. Many parameters
are nonpathwise differentiable such as a density or regression curves at a single point in a
nonparametric model. ... such estimators do not adapt to the true unknown smoothness of the data
density and, as a consequence, can be easily outperformed by an adaptive estimator". Nothing past
the abstract was read. Getting it needs Eric's library or institutional access.

## Answers in brief

| question | answer |
| --- | --- |
| Bibaut assumptions | A1-A12 are quoted in full in section 1.2. A1 is the polynomial-in-δ behaviour of σ_∞, σ'_∞, b'_0 and of the variance of the squared gradient; A2, A4, A6 tie the fitted σ to its limit; A3, A5, A7, A8 bound the remainder and its δ-derivative; A9-A12 are the extra CV-TMLE conditions. |
| "conjectured" | One sentence (p 20): "we conjecture that assumptions **A9** and **A12** hold in the case where the approximating family is obtained by kernel smoothing." No other sentence in the paper uses "conjecture". |
| Theorem 3 | Asymptotic normality of the CV-TMLE, Ĉ_{σ,n}^{-1} √n δ̂_n^{γ̂_n}(Ψ̂^{CV-TMLE} − Ψ(P_0)) → N(0,1), under "the conditions for lemma 1, i.e. **A1** through **A4**" and A9-A12. **[derivation]** Lemma 1 itself assumes A1 through A5, so the theorem's hypothesis list is inconsistent with the lemma it cites. |
| Sec 4 algorithm | One random split B_n; a universal least favourable submodel {P_{δ,ε}} through the training-sample initial fit; **one ε pooled over the splits** (ε_n = argmax E_{B_n} P^1_{n,B_n} log p_{n,B_n,δ,ε}); the estimator plugs in at the **selected** bandwidth δ̂_n. The paper never says how δ̂_n is computed for the CV-TMLE (its notation drops the ε of δ̂_{ε,n}). |
| known vs estimated g | Example 3 and Section 5.3 assume g_0 known throughout; the remainder R_δ is then **zero** ("Ψ_{a_0,δ} is linear in P"). The paper does not treat an estimated g; its Discussion defers that to "a forthcoming article". |
| simulation | Kennedy et al. (2016) law, a_0 = 0.15, n = 10^3.5 to 10^5.5, 315 datasets per MSE point; a second law with a cusp at a_0. **The kernel is not stated anywhere in the paper.** Coverage is in two figures only: about 1.00 for every estimator and n, except 0.96-0.98 at n = 10^5.5 without the cusp. |
| Díaz estimand | Not a projection of the curve onto a working model. The target is the CDRC itself, ψ_0(a, Z) = E{Q(a, W) ∣ Z}, which is not pathwise differentiable; h(a, Z) is the weight in the **risk** (squared loss integrated over doses, ∫ h dμ = 1). The paper estimates the risk of each candidate curve estimator by CV-TMLE and selects the candidate with the smallest estimated risk. |
| Díaz inference | Asymptotic linearity and a variance estimate **for the risk** (Thm 1), and an oracle inequality for the selector (Thm 2, Cor 1). No confidence interval for the curve or for the selected candidate is claimed. Simulation: the true outcome and treatment models were used. |
| Neugebauer | β_{m,λ} = argmin_β E Σ_a (Y_a − m(a, V ∣ β))² λ(a, V), the projection of the causal curve onto the working model m in the norm weighted by λ; estimating function h_λ = λ ∂m/∂β; IPTW weight λ_n/g_n; a DR estimating function. Written with Σ over regimes (discrete); the simulation uses binary exposures. |

## 1. Bibaut and van der Laan, arXiv:1706.07408v2

### 1.1 Setting and Example 3

- Example 3 (p 3): "**Example 3: dose-response curve at a fixed dose value, under known treatment
  mechanism.** We use the same notation for the observed data as in example 1, with the difference
  that $A_i$ is now continuous and takes values in $[0,1]$. We use the same notations as in example
  2 when applicable. We assume that $g_0$ is known here too." Target: "$\Psi_{a_0}(P_0) \equiv
  E_{P_0}E_{P_0} [Y | A = a_0, W]$, where $a_0 \in [0, 1]$."
- Smoothed family (Sec 1.3, p 5): "$\Psi_{a_0, \delta}(P) \equiv \int_{a} K_{\delta, a_0}(a)
  \bar{Q}(a, W) da$, where $K_{\delta, a_0}(a) \equiv \delta^{-1} K((a - a_0)/\delta )$", with
  canonical gradient $\frac{K_{a_0,\delta}(A)}{g_0(A|W)}(Y - \bar{Q}(A,W)) + \int_a
  K_{a_0,\delta}(a)\bar{Q}(a,W)da - \Psi_{a_0,\delta}(P)$ (the PDF typesets $\bar Q(a, W)$ in the
  first term; **[derivation]** it should be $\bar Q(A, W)$). "One can readily show that
  $Var_P(D^*_\delta(P)) \sim C\delta^{-1}$".
- Sample splitting (Sec 2.1, p 11): three subsamples $S_{1,n}, S_{2,n}, S_{3,n}$ with
  $l_{1,n} = p_1 n$, $l_{2,n} = p_2 n$. $S_1, S_2$ are used to select the smoothing level;
  the final estimate is the cross-validated one-step $\widehat\Psi_n(\hat\delta_{\epsilon,n}) \equiv
  \Psi(\widehat P_{2,n}) + P_{3,n} D^*_{\hat\delta_{\epsilon,n}}(\widehat P_{2,n})$, with
  $\hat\delta_{\epsilon,n} \equiv \widehat C_n (l_{3,n} - l_{2,n})^{-\hat r_n - \epsilon}$ (Sec 2.2,
  pp 13-14). "We use a slightly faster-than-optimal smoothing rate $\hat r_n + \epsilon$ in order to
  make bias vanish relatively to standard error."

### 1.2 Assumptions A1-A12 (verbatim from the LaTeX source)

**A1** (Sec 2.1, p 12). "There exist $C_{b',0}$, $C_{\sigma,\infty}$, $C_{\sigma',\infty}$, $C_H$,
$\beta_0 \geq 0$, $\gamma_{0, \infty} \geq 0$, $\nu_{0, \infty} \geq 0$, $\eta_{0, \infty} > 0$ such
that $\sigma_\infty(\delta) \sim C_{\sigma,\infty} \delta^{-\gamma_{0, \infty}}$,
$\sigma_\infty'(\delta) \sim C_{\sigma',\infty} \delta^{\nu_{0, \infty}}$, $b_0'(\delta) \sim
C_{b',0} \delta^{\beta_0}$, and $P_0 \left(H_{0,\delta, \infty} - P_0 H_{0,\delta, \infty}
\right)^2 \sim C_H \delta^{-\eta_{0, \infty}}$. Furthermore, there exist $k_0 > 0$ and $k_1 > 0$
such that $b''_0(\delta) = O_P \left(\delta^{-k_0}\right)$ and $\sigma''_\infty(\delta) = O_P
\left(\delta^{-k_1}\right)$."

**A2** (Sec 3.1, p 14). "There exist $r^+ > 0$, $k_2 > 0$, $k_2' > 0$, $\kappa_2 > 0$ and
$\kappa_2' > 0$ such that for any positive sequence $\tilde{\delta}_n$ that converges to zero slower
than [sic: the bound is missing] $\sigma_{1,n}(\tilde{\delta}_n) - \sigma_\infty(\tilde{\delta}_n) =
O_P(\tilde{\delta}_n^{-k_2} (l_{2,n} - l_{1,n})^{-\kappa_2})$, $\sigma'_{1,n}(\tilde{\delta}_n) -
\sigma'_\infty(\tilde{\delta}_n) = O_P(\tilde{\delta}_n^{-k'_2} (l_{2,n} -
l_{1,n})^{-\kappa'_2})$, and $\sigma_{1,n}''(\tilde{\delta}_n) \sim
\sigma_\infty''(\tilde{\delta}_n)$."

**A3** (p 14). "There exists $r^+ > 0$ such that for any sequence $\tilde{\delta}_n$ that converges
to zero slower than $n^{-r^+}$, $R_{\tilde{\delta}_n}(\widehat{P}_{1,n}, P_0) =
o_P(\sigma_\infty(\tilde{\delta}_n))$."

**A4** (p 15). "There exists $r^+ > 0$ such that for any sequence $\tilde{\delta}_n$ that converges
to zero slower than $n^{-r^+}$, $P_0(H_{0,\tilde{\delta}_n} (\widehat{P}_{1,n} ) - P_0
H_{0,\tilde{\delta}_n} (\widehat{P}_{1,n} ) )^2 \sim_P P_0 (H_{0, \infty, \tilde{\delta}_n} - P_0
H_{0, \infty, \tilde{\delta}_n} )^2$."

**A5** (p 15). "There exist $k_3 > 0$, $\kappa_3 > 0$ and $r^+ > 0$ such that for any sequence
$\tilde{\delta}_n$ that converges to zero slower than $n^{-r^+}$, $\frac{\partial R_{\delta}(\hat{P}_{1,n},
P_0 )}{\partial \delta} \big|_{\delta = \tilde{\delta}_n} = O_P (\tilde{\delta}_n^{-k_3} (l_{2,n} -
l_{1,n} )^{-\kappa_3})$." Followed by: "Note that assumption **A3** does not necessarily require
consistency of $\widehat{P}_{1,n}$. This can be understood by considering for instance second order
terms that have the double robustness structure".

**A6** (Sec 3.2, p 16). "For $r$ in a neighborhood of the optimal rate $r_{0, \infty}$,
$\sigma_{2,n}((l_{3,n} - l_{2,n})^{-r}) \sim_P \sigma_\infty((l_{3,n} - l_{2,n})^{-r})$."

**A7** (p 16). "For $r$ in a neighborhood of the optimal rate $r_{0, \infty}$, $R_{(l_{3,n} -
l_{2,n})^{-r}}(\hat{P}_{2,n}, P_0) = o_P((l_{3,n} - l_{2,n})^{-1/2}\sigma_\infty((l_{3,n} -
l_{2,n})^{-r}) + b_0((l_{3,n} - l_{2,n})^{-r}))$."

**A8** (Sec 3.3, p 18). "For $r$ in a neighborhood of the optimal rate $r_{0, \infty}$,
$\frac{d R_{\delta}(\widehat{P}_{2,n}, P_0 )}{d\delta}\big|_{\delta = (l_{3,n} - l_{2,n})^{-r}} =
o_P \left(\frac{1}{\sqrt{l_{3,n} - l_{2,n}}} \sigma_\infty'((l_{3,n} - l_{2,n})^{-r}) +
b_0'((l_{3,n} - l_{2,n})^{-r}) \right)$."

**A9** (Sec 4, p 19). "There exists $r_1 > 0$ such that $\lVert D^*_\delta(\widehat{P}^*_{n, B_n,
\delta} ) - D^*_\delta(P_\infty) \rVert_{L_2(P_0)} = O_P (n^{-r_1} \delta^{-\gamma_{0, \infty}}
)$."

**A10** (p 20). "$R_{\hat{\delta}_n}(\widehat{P}^*_{n, B_n, \delta}, P_0) =
o_P(n^{-1/2}\sigma_\infty(\hat{\delta}_n)+ b_0 (\hat{\delta}_n))$."

**A11** (p 20). "There exists $L_\infty : \mathcal{O} \rightarrow \mathbb{R}$ such that $\lVert
\delta^{\gamma_{0, \infty}} D^*_\delta(P_\infty) - L_\infty \rVert_{L_2(P_0)} = o_P(1)$."

**A12** (p 20). "Consider the class of functions $\mathcal{F}_n \equiv \{
D^*_\delta(\widehat{P}^1_{n, B_n, \delta, \epsilon}) - D^*_\delta(P_\infty) : \delta, \epsilon \}$
and let $F_n$ be its envelope. Assume that $\sup_{\Lambda} N(h|F_n|, \mathcal{F}_n, L_2(\Lambda))
= O(h^{-p})$, for some integer $p > 0$, where the sup is over all finitely discrete probability
distributions."

**The conjecture sentence** (Sec 4, "Discussion of the assumptions", p 20), the only use of
"conjecture" in the paper: "Given the one-dimensional nature of the family $\mathcal{F}_n$ in
assumption **A11**, the covering number requirement should be very mild. Besides, we conjecture that
assumptions **A9** and **A12** hold in the case where the approximating family is obtained by kernel
smoothing." **[derivation]** $\mathcal{F}_n$ is defined in A12, not A11, and is indexed by two
scalars (δ, ε), not one.

### 1.3 Theorems

- **Lemma 1** (p 15): "Assume **A1** through **A5**. Then" $\hat\beta_n - \beta_0$, $\hat\gamma_n
  - \gamma_{0,\infty}$, $\hat\nu_n - \nu_{0,\infty}$ are $o_P(1/\log n)$ and the constants are
  consistent. Corollary 1: $\hat r_n - r_{0,\infty} = o_P(1/\log n)$, $\widehat C_n \to C_0$.
- **Theorem 1** (p 16): "Assume **A1** through **A7**. Then $\widehat{C}_{\sigma, n}^{-1}
  \hat{\delta}_{\epsilon, n}^{\widehat{\gamma}_n} \left(l_{3,n} - l_{2,n}\right)^\frac{1}{2}
  \left(\widehat{\Psi}_n(\hat{\delta}_{\epsilon, n}) - \Psi(P_0) \right) \xrightarrow{d}
  \mathcal{N}(0,1)$." The interval that follows (p 16) is said to hold "if the assumptions **A1**
  through **A4** hold", although the theorem uses A1 through A7.
- **Theorem 2** (p 18): "Assume **A1** through **A8**. Then there exists an $\epsilon_0 > 0$ such
  that for any $0 < \epsilon \leq \epsilon_0$, $\frac{MSE_n(\widehat{\delta}_{\epsilon,
  n})}{MSE_n(\delta^*_{0,n})} (l_{3,n} - l_{2,n})^{-2 \gamma \epsilon} \xrightarrow{P} K(p_2)$,
  where $K(p_2)$ is a constant, which is decreasing in $p_2$." The alternative interval $CI'$ (p 18)
  centres at $\widehat\Psi_n(\hat\delta_{0,n})$ with the width of $\hat\delta_{\epsilon,n}$: "One can
  readily observe that coverage of such confidence intervals converges to one as sample size
  converges to infinity."
- **Theorem 3** (Sec 4, p 20): "Assume that the conditions for lemma 1, i.e. **A1** through **A4**
  hold. Assume **A9** through **A12**. Then $\widehat{C}_{\sigma, n}^{-1}
  \sqrt{n}\hat{\delta}_n^{\hat{\gamma}_n} \left( \widehat{\Psi}_n^{CV-TMLE} - \Psi(P_0) \right)
  \xrightarrow{d} \mathcal{N}(0,1)$."

**[derivation]** Three inconsistencies a plan should not inherit: Theorem 3 cites "lemma 1, i.e.
A1 through A4" while Lemma 1 needs A1-A5; the proof of Theorem 3 (App 8.3, p 43) bounds the remainder
"Using the same arguments as in the proof of theorem 1", which used A7, not A10; and Theorem 3 is
normalized by √n while the one-step results use the third subsample size $(l_{3,n} - l_{2,n})$.

### 1.4 Section 4: the CV-TMLE algorithm (verbatim)

"Let $B_n$ denote a random vector indicating a split of the indices $\{1,..., n\}$ into a training
sample $\mathcal{T}_n$ and a validation sample $\mathcal{V}_n$ ... Let $\widehat{P}^0_{n, B_n}$ be
an initial estimate of $P_0$ based on the training sample. For any given $P \in \mathcal{M}$ and
$\delta$, we consider the one-dimensional universal least favorable submodel $\{P_{\delta, \epsilon}
: \epsilon \}$ through $P$. ... Consider the submodel $\{ \widehat{P}_{n,B_n,\delta, \epsilon} \}$
that passes through $\widehat{P}^0_{n, B_n}$ at the origin. Let $\epsilon_n$ be the MLE:
$\epsilon_n \equiv \text{argmax} E_{B_n} P^1_{n, B_n} \log p_{n, B_n, \delta, \epsilon}$. Let
$\widehat{P}^*_{n, B_n, \delta} \equiv \widehat{P}_{n, B_n, \delta, \epsilon_n}$. We then have that
$E_{B_n} P^1_{n, B_n} D_\delta^*(\widehat{P}^*_{n, B_n, \delta}) = 0$. We define our new
cross-validated TMLE estimator of $\Psi(P_0)$ as $\widehat{\Psi}^{CV-TMLE}_n \equiv E_{B_n}
\Psi_{\widehat{\delta}_n}(\widehat{P}^*_{n, B_n, \hat{\delta}_n})$." (pp 19-20)

| design point | what the text says |
| --- | --- |
| submodel | the one-dimensional **universal** least favourable submodel for Ψ_δ, through each training-sample fit |
| which bandwidth is fluctuated | the submodel is indexed by δ; the estimate uses $\widehat P^*_{n,B_n,\hat\delta_n}$, so the fluctuation is at the **selected** $\hat\delta_n$ |
| pooled over folds | **yes**: one ε_n maximizes the likelihood averaged over splits ($E_{B_n} P^1_{n,B_n}$), and the score equation holds on average over splits |
| how $\hat\delta_n$ is chosen | not defined in Sec 4. The proof (App 8.3, p 43) uses "by lemma 1, we have that $\hat{\delta}_n/\delta_{0, \infty, n} \xrightarrow{p} 1$", so $\hat\delta_n$ is the rate-and-constant selector of Sec 2.2. **[derivation]** Whether the ε of $\hat\delta_{\epsilon,n}$ (undersmoothing) is intended is not said; the bias step "is exactly the same as in the proof of theorem 1", which needs the undersmoothed rate. |
| proof device | Lemma 2 of Zheng and van der Laan (2010), equicontinuity of a class indexed by ε (App 8.3) |

### 1.5 Section 5.3 and Corollary 4: the dose-response example

- The remainder (p 24): "Note that $\Psi_{a_0, \delta}$ is linear in $P$ and thus the remainder
  term $R_\delta$ in the first order expansion (1) is zero." The initial fit: "We will use the
  empirical distribution $Q_{W, n}$ of $W_1,...,W_n$ as initial estimator of $Q_W$. We will use a
  nonparametric estimator of $\bar{Q}$ whose required properties will be made clear below." Then:
  "As $R_\delta = 0$, **A3** and **A4** are trivially verified." **[derivation]** A4 is not a
  remainder condition; the corollary below lists A3, A5, A7, A8, which is the consistent reading.
- Lemma 4 (p 25): "Assume that $\|g_0^{-1}\|_{L_\infty(P_0)} < \infty$. Then, we have that
  $|\sigma_{1, n}(\delta) - \sigma_\infty(\delta)| \leq O_P\left(\delta^{-\frac{1}{2}}
  \|\hat{\bar{Q}}_n - \bar{Q}_\infty \|_{L_\infty(P_0)} \right)$." "Note that the assumption that
  $\|g_0^{-1}\|_{L_\infty(P_0)} < \infty$ is the so-called *positivity* assumption".
- Corollary 4 (p 25): "Consider the setting and notations of example 2, recalled above. Then,
  assumptions **A3**, **A5**, **A7** and **A8** are verified. Assume $\| g_0^{-1}
  \|_{L_\infty(P_0)} < \infty$, $\|\hat{\bar{Q}}_n - \bar{Q}_\infty\|_{L_\infty(P_0)} =
  O_P(n^{-r_Q})$, for some $r_Q > 0$, and that $\left\lVert \frac{(\hat{\bar{Q}}_n -
  \bar{Q}_\infty)^2}{\bar{Q}_0 (1 - \bar{Q}_0 ) + (\bar{Q}_\infty - \bar{Q}_0 )^2}
  \right\rVert_{L_\infty(P_0)} = o_P(1)$. Then assumptions **A2** and **A6** are verified. If one
  further assumes **A1**, we then have" the Theorem 1 limit, MSE rate optimality, and coverage of
  $CI'$ tending to one for "$\Psi(P_0) = E_{P_0}E_{P_0}[Y | A = 1, W]$". **[derivation]** "example 2"
  and "A = 1" are copied from Corollary 3; the section is about example 3 and $a_0$.
- **Estimated g.** None. The whole of Sec 5.3 holds g_0 known (that is why R_δ = 0). The Discussion
  (p 32): "We concede, however, that example 2 (estimation of $EY_1$ knowing the treatment mechanism)
  is likely of little utility in practice. ... This is why we dedicate a forthcoming article to the
  situation where the treatment mechanism is unknown and thus estimate." **[derivation]** With an
  estimated ĝ the smoothed gradient gives the usual double-robust remainder $R_\delta = \int\int
  K_{\delta,a_0}(a) (\bar Q - \bar Q_0)(a,w) (g_0 - \hat g)/\hat g\,(a \mid w)\, da\, dP_0(w)$,
  whose size carries the kernel's $\delta$ scaling; A3, A5, A7, A8 then become rate conditions on the
  product, and none of them is verified in the paper.

### 1.6 Section 6: simulation

- Law (p 26), "taken from" Kennedy et al. (2016): $L \sim N(0, I_4)$; $\lambda(L) = expit(-0.8 +
  0.1 L_1 + 0.1 L_2 - 0.1 L_3 + 0.2 L_4)$; "$A = Beta(\lambda(L), 1 - \lambda(L))$"; $\mu(L, A)
  \sim expit(1 + 0.2 L_1 + 0.2 L_2 + 0.3 L_3 - 0.1 L_4 + 20 A (0.1 - 0.1 L_1 + 0.1 L_3 - 0.13^2 (20
  A)^2)$; $Y \sim$ Bernoulli($\mu$). Target "$a_0 = 0.15$". A second law adds "$5 \times
  \text{cusp}(A)$" with "$\text{cusp}(a) = I(a \leq 0.15) a + I(a > 0.15) (0.15 - 2 (a - 0.15))$"
  and drops the 0.1 intercept inside the 20A term (p 27).
- Competitors: deterministic bandwidths "$C n^{-1/5}$, $C n^{-1/7}$, $C n^{-1/9}$" (text, p 26);
  the figure caption lists "$C \in \{0.05, 0.1, C_{0, \infty} \}$ and $r \in \{1/5, 1/7, r_{0,
  \infty} \}$" with "5-fold cross-validated one-step estimators". Also "a $V$-fold cross-validated
  one-step" and the Sec 4 CV-TMLE.
- Replications: "Each point in the plot is obtained by averaging the squared error w.r.t.
  $\Psi(P_0)$ over 315 i.i.d. datasets" (Fig 2 caption, p 28); n from $10^{3.5}$ to $10^{5.5}$. The
  caption adds that the empirically optimal level is "$\approx 0.132 n^{-0.183}$" although
  "Analytic derivation show that the optimal smoothing rate is $n^{-\frac{1}{5}}$".
- **Kernel**: not stated. The only kernel named is Kennedy et al.'s Gaussian kernel, in a sentence
  about their method (p 29). The theory needs "$K$ ... orthogonal to polynomials of degree smaller
  than or equal to $J-1$" for the $n^{-1/(2J+1)}$ rate (p 26).
- **Coverage** (figures `CR-noCusp.png`, `CR-withCusp.png` in the source; read from the images):
  five estimators (single-split one-step; CV one-step and CV-TMLE, each at two selectors labelled
  $\hat h_n^{TMLE}$ and $\hat h_n^{1\text{-step}}$, which the text does not define). Without the cusp,
  every bar is about 1.00 except about 0.96-0.98 at $n = 10^{5.5}$; with the cusp, all about 1.00
  except the two CV-TMLE bars at $n = 10^{3.5}$ (about 0.98). The figures do not say whether CI or
  CI' was used, nor the number of replications behind the coverage. **[derivation]** Coverage near
  1.00 is what CI' (Theorem 2, "coverage ... converges to one") predicts; these figures show
  conservative intervals, not calibrated 95% intervals.

## 2. Díaz and van der Laan (2013), J Causal Inference 1(2):171-192

### 2.1 Estimand and the weight h

- Model (Sec 2, p 173): NPSEM $W = f_W(U_W)$, $A = f_A(W, U_A)$, $Y = f_Y(A, W, U_Y)$, $U_A
  \perp U_Y \mid W$; $Q_1 = E(Y \mid A, W)$, $Q_2 = E(Y^2 \mid A, W)$.
- Estimand (eq (2), p 173): "$\Psi^f(F_0)(a; Z) = E_{F_0}(Y_a \mid Z) = \arg\min_\psi R^f(\psi;
  F_0)$, where $R^f(\psi; F_0) = F_0 L^f(\psi)$, $L^f(\psi)(X) = \int_a \{Y_a - \psi(a;
  Z)\}^2 h(a; Z) d\mu(a)$, ... and h is a non-negative function such that $\int h d\mu = 1$."
  Identified as "$\Psi(P)(a; Z) = E_P\{Q(a; W) \mid Z\}$" (eq (3)). "If A is continuous, Ψ(P) is not
  a pathwise differentiable parameter in the nonparametric model, and $n^{-1/2}$-consistent
  estimation is not possible".
- **[derivation]** h(a, Z) with measure μ over doses is the weight of the integrated squared-error
  **risk**, not of a projection onto a working model: the minimizer over all functions is the
  curve itself, whatever h is. The paper's working models appear only as candidate estimators
  (MSMs of degree 1-4 in Sec 5). The projection estimand with a weight belongs to Neugebauer and
  van der Laan (section 3 below).
- Risk identification (eqs (4)-(6), p 174): $R(\psi; P) = E_P L_Q(O; \psi)$, $L_Q(O; \psi) =
  \int_a \{Q_2(a; W) - 2Q_1(a; W)\psi(a; Z) + \psi(a; Z)^2\} h(a; Z) d\mu(a)$, under "the
  positivity assumption $\sup_{a \in \mathcal A} \frac{h(a; Z)}{g_0(a; W)} < \infty$, $Q_{W,0}$-a.e."
  (eq (6)).

### 2.2 Efficient influence function

Eq (9), p 175: "The efficient influence function of the risk R(ψ; Q) is given by the expression
$D(Q; g; \psi)(O) = L_{Q,g}(O; \psi) - R(\psi; Q)$", with the double-robust loss (eq (8), p 174)
$L_{Q,g}(O; \psi) = \frac{h(A; Z)}{g(A; W)}\left[\{Y^2 - Q_2(A; W)\} - 2\psi(A; Z)\{Y - Q_1(A;
W)\}\right] + \int_a \{Q_2(a; W) - 2\psi(a; Z) Q_1(a; W) + \psi^2(a; Z)\} h(a; Z) d\mu(a)$. For
selection only, the pseudo-risk drops $Q_2$ (Sec 4, eq (14), p 181): $D(Q; g; \psi)(O) = -2
\frac{h(A; Z)\psi(A; Z)}{g(A; W)}\{Y - Q_1(A; W)\} + \int_a \psi(a; Z)\{\psi(a; Z) - 2Q_1(a;
W)\} h(a; Z) d\mu(a) - R(\psi)(Q_1; Q_W)$.

### 2.3 TMLE and CV-TMLE algorithm

- Sec 2.1.2 (p 176): Y binary or bounded and rescaled; logistic losses for $Q_1$ and $Q_2$;
  fluctuations "$\text{logit } Q_j(\varepsilon_j) = \text{logit } Q_j + \varepsilon_j H_j(\psi;
  g)$, where $H_1(\psi; g)(A; W) = -2\psi(A; Z) \frac{h(a; Z)}{\hat g(A; W)}$, $H_2(\psi; g)(A; W) =
  \frac{h(a; Z)}{\hat g(A; W)}$" (the text writes h(a; Z); **[derivation]** the score identity shown
  next needs h(A; Z)). $Q_W$ is the empirical distribution; g is **not** fluctuated.
- CV-TMLE (Sec 2.4, eqs (11)-(13), pp 178-179): for each split, fluctuate the training-sample fits
  $\text{logit } Q_{j,k}(P_{T_S})(\varepsilon_{j,k}) = \text{logit } Q_j(P_{T_S}) + \varepsilon_{j,k}
  H_j\{\widehat\Psi_k(P_{T_S}), \hat g(P_{T_S})\}$, with "$\hat\varepsilon_{j,k} = \arg\min
  E_S P_V L_j\{\hat Q_{j,k}(P_T)(\varepsilon)\}$" (one ε per candidate k and per j, **pooled over
  splits**), and plug in with the validation-sample $Q_W$.
- **Density estimator**: none is specified. "We encourage the use of super learning for estimation
  of both $Q_0$ and $g_0$" (Sec 3.1, p 180). The simulation used the truth: "All the simulations
  were performed assuming the true parametric model for the outcome and treatment mechanism was
  known" (Sec 5, p 183).

### 2.4 Theorems, remainder with an estimated g, and inference

- **Theorem 1** (asymptotic linearity of the CV-TMLE of the risk, pp 179-180), conditions
  verbatim in substance: (1) "There exist constants $\delta_1 > 0$ and $\delta_2 > 0$ such that
  $P(\hat g(P)(A|W) > \delta_1) = 1$ and $g_0(a|w) > \delta_2$ ∀ a, w"; (2) $\|\hat g(P_T) -
  g_0\|_{0,S}^2 = o_P(1/\sqrt n)$ (the extracted text shows a detached superscript 2, read here as
  the square; the discussion says "It is required that the rate of
  convergence is $n^{-1/4}$ or faster"); (3) the products $\|\hat g - g_0\| \|\hat Q^*_j(P_T) -
  \hat Q^*_j(P_0)\|$ and $\|\hat g - g_0\| \|\widehat\Psi_k(P_T) - \widehat\Psi_k(P_0)\|$ are
  $o_P(1/\sqrt n)$; (4) "For some mean zero function $IC_g(P_0)$ ... $P_0 \frac{g_0 - \hat
  g(P)}{g_0} h[\{Q_{2,0} - \hat Q^*_2(P_0)\} - 2\psi_0\{Q_{1,0} - \hat Q^*_1(P_0)\}] = (P -
  P_0)IC_g(P_0) + o_P(1/\sqrt n)$". Conclusion: $\hat R(\widehat\Psi_k) - \hat
  R_0(\widehat\Psi_k) = (P - P_0)[D\{\hat Q_k(P_0), Q_{W,0}, g_0, \psi_0\} + IC_g(P_0)] + o_P(1/\sqrt
  n)$.
- On condition 4 with an estimated g (Sec 3.1, p 180): "If the treatment mechanism is completely
  unknown, it is necessary to use very aggressive data-adaptive techniques to find estimators that
  satisfy assumption 2. The use of such estimators will usually lead to estimates of $g_0$ that do
  not provide the asymptotic linearity needed in 4. ... This condition seems to suggest that the
  initial estimator ĝ must also be fluctuated to target a smooth functional of $g_0$. This is a
  direction of future research beyond the scope of this article."
- Variance (Sec 2.1.2, p 177): "If ĝ is consistent but $\hat Q^*$ is not, the TMLE is consistent
  but inefficient, and its variance can be conservatively estimated by" the empirical second
  moment of $D_{DR}$.
- **Theorem 2** (oracle inequality, pp 181-182) for the selector $\hat k = \arg\min_k \hat
  R(\widehat\Psi_k)$, with ε restricted to a grid of size $n^c$, bounded $h/\hat g$, $h/g_0$,
  $\psi_0$, $Q_0$, $\hat Q$; remainder terms in $E\|\hat g(P_T) - g_0\|$ and products with $\|\hat
  Q^*_k - Q_0\|$. **Corollary 1**: the selector's risk ratio to the oracle's tends to 1.
- **Inference after selection**: the Discussion (p 185) claims "a theorem establishing asymptotic
  linearity of the risk estimator, which together with its variance estimator can be used to
  construct hypothesis tests and confidence intervals" (for the risk) and "asymptotic equivalence of
  the CV-TMLE selector and the oracle selector". **No confidence interval for ψ_0(a) or for the
  selected candidate's curve is claimed.** **[derivation]** Selection by estimated risk is a
  super-learner step; the paper gives no valid post-selection inference for the curve.
- Simulation (Sec 5, pp 182-185): 500 samples of n = 100, 500, 1,000; Beta-distributed A; four
  IPTW-fitted logistic MSM candidates of degree p = 1-4; tables of $E[\hat R - \hat R_0]$ (CV-TMLE
  0.004-0.009; CV-A-IPTW −1.14 at n = 100), out-of-bounds rates (CV-A-IPTW about 5% at n = 100,
  CV-TMLE none), and selection frequencies (CV-TMLE, CV-A-IPTW and oracle all pick p = 2 most often
  at n ≥ 500).

## 3. Neugebauer and van der Laan (WP 134, 2003): MSM parameter with a weight

- Causal curve (Sec 1.3, p 2): "$m^*(\bar a, V) = E_{F_X}(Y_{\bar a} \mid V)$".
- Parameter (Sec 2.1, eq (1), p 3): "$\beta(F_X \mid m, \lambda) \equiv \arg\min_{\beta \in
  \mathbb R^k} E_{F_X} \sum_{\bar a \in \mathcal A} (Y_{\bar a} - m(\bar a, V \mid \beta))^2
  \lambda(\bar a, V)$". The paper calls m the "causal model (CM)" and λ the "causal kernel smoother
  (CKS)". Interpretation (eq (2)-(3), p 4): $\beta_{m,\lambda} = \arg\min_\beta \| m^* - m(\cdot,
  \cdot \mid \beta)\|_{F_\lambda}$ with $dF_\lambda(\bar a, V) = I(\bar a \in \mathcal
  A)\lambda(\bar a, V) dF_V(V)$: "It is the parameter minimizing the distance between the causal
  curve $m^*$ and m where the notion of distance is defined by the choice of function λ." "From
  equality (2), it is obvious that the choice for λ does not influence the definition of
  $\beta_{m,\lambda}$ when the CM is correctly specified".
- Choices of λ (Sec 2.3, p 6): "$\lambda^{uni}(\bar a, V) = 1$" for a global summary; the inverse
  conditional residual variance; "$\lambda^{loc}_g(\bar a, V) = g(\bar a \mid V)$ ... when one wants
  the CM to approximate the causal curve best in the regions where $\bar a$ is more represented";
  and their ratio. Other parameters (p 6): "$E_{F_X}[\sum_{\bar a} \frac{d}{d\bar a} m^*(\bar a,
  V)\lambda(\bar a, V)]$" or "$E_{F_X}[\sum_{\bar a} m^*(\bar a, V)\lambda(\bar a, V)]$, where λ can
  be defined as $\frac1h K(\frac{v - v_0}{h})$".
- Estimating function (Sec 3.1, eqs (4)-(6), p 7): "$h_\lambda(\bar a, V) \equiv \lambda(\bar a, V)
  \frac{\partial}{\partial\beta} m(\bar a, V \mid \beta)$", "$D_{h_\lambda}(X \mid \beta) \equiv
  \sum_{\bar a \in \mathcal A} h_\lambda(\bar a, V)\varepsilon_{\bar a}(\beta)$", and "this
  estimating function is the only full data estimating function defining a consistent, regular and
  asymptotically linear estimator of $\beta_{m,\lambda}$ since $F_X$ is left nonparametric".
- IPTW (Sec 3.2, p 8): "$D_{h_\lambda}(O \mid g, \beta) = \frac{h_\lambda(\bar A, V)}{g(\bar A
  \mid X)}\varepsilon(\beta)$", with the ETA assumption "$\max_{\bar a} \frac{h_\lambda(\bar a,
  V)}{g(\bar a \mid X)} < \infty$". Implementation (p 9): weighted least squares with weights
  "$w(\bar A, V) = \frac{\lambda_n(\bar A, V)}{g_n(\bar A \mid X)}$".
- DR estimating function (Sec 3.4.1, p 12): $D_{h_\lambda}(O \mid g, Q_{F_X}, \beta) = \frac{h_\lambda
  \varepsilon(\beta)}{g} - \sum_{j=0}^k \{E[\frac{h_\lambda \varepsilon(\beta)}{g} \mid \bar A(j),
  \bar L(j)] - E[\frac{h_\lambda \varepsilon(\beta)}{g} \mid \bar A(j-1), \bar L(j)]\}$; unbiased "if
  $g_1 = g$ or $Q_1 = Q_{F_X}$" under ETA (Sec 3.4.2).
- **Influence function.** The WP gives the estimating functions, not an explicit influence
  function. **[derivation]** For a point treatment with a continuous dose (sum over $\bar a$ replaced
  by $\int d\mu(a)$), the efficient influence function of $\beta_{m,\lambda}$ in the nonparametric
  model is $M^{-1}\{\frac{h_\lambda(A, V)}{g(A \mid W)}(Y - \bar Q(A, W)) + \int h_\lambda(a, V)(\bar
  Q(a, W) - m(a, V \mid \beta)) d\mu(a)\}$, with $M = -E\int \frac{\partial}{\partial\beta^\top}\{h_\lambda(a,
  V)(\bar Q(a,W) - m(a, V \mid \beta))\}d\mu(a)$; this is the DR estimating function's point-treatment
  form normalized by its derivative. Not checked against the JSPI paper, which was not read.
- Scope: the notation sums over a set of regimes $\mathcal A$ and the simulation (Sec 4) uses binary
  exposures over two time points; the WP does not treat a continuous dose explicitly.

## 4. What this means for X93 (for the plan, not decided here)

- **Pointwise curve at a dose (Bibaut).** The only proved results are for **known g**, where the
  remainder vanishes. With an estimated density the remainder conditions (A3, A5, A7, A8 and A10)
  are unverified anywhere in this paper, and the CV-TMLE (Theorem 3) rests on A9 and A12, which the
  authors only conjecture. Its simulation coverage is about 1.00, so it is evidence of conservative
  intervals. A plan that ships a pointwise CV-TMLE with an estimated g needs its own remainder
  argument; this paper does not supply it.
- **Projection estimand (Neugebauer).** β_{m,λ} is pathwise differentiable for a fixed working model
  m and weight λ, with an IPTW and DR estimating function, so it fits the shipped MSM machinery for
  a continuous dose with ∫ dμ(a) in place of the sum.
- **Data-adaptive curve (Díaz).** It gives a CV-TMLE of the risk and an oracle-optimal selector over
  candidates, with intervals for the risk only. If X93 selects a working model by this risk, the
  reported interval after selection has no support in this paper.
- **Chapter 25** may contain the estimated-g treatment the Bibaut paper defers; it was not reached.
