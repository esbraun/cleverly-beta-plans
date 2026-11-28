# X11 (n2) source read: CCNSS benchmarking and the JCI fold term (plan-n2 open question 6)

First-hand read on Eric's machine, 2026-11-28, for `rows/X11/plan-n2.md` section 9, open
question 6. Files are in `cleverly-references\X11\`. **[derivation]** marks this session's own
reasoning, never a source's claim.

## 0. What was obtained, and what was not

| source | what was read | status |
| --- | --- | --- |
| Chernozhukov, Cinelli, Newey, Sharma and Syrgkanis, *Long Story Short*, REStat, doi:10.1162/REST.a.1705 ("CCNSS") | **arXiv:2112.13398v6** (the latest arXiv version), main text Sections 3.1, 3.2, 3.5, 4, 5.2.3, and the online appendix bound into it, Appendix E (pp. 25-31 of the appendix, PDF pages 64-70) | **Published main text not obtained.** direct.mit.edu answered with a Cloudflare challenge ("Just a moment...", HTTP 403) both headless and in a visible Edge window; I did not try to bypass it. Unpaywall lists only the arXiv and SSRN submitted versions as open. **No published section or page number can be given;** the locators below are v6. In v6, Section 5 is the 401(k) application, and benchmarking sits in Section 3.5 (main text), Section 5.2.3 (application) and Appendix E (formal). The published version may number these differently. |
| van der Laan and Luedtke (2015), *J. Causal Inference* 3(1):61-95, doi:10.1515/jci-2013-0022 ("JCI") | **PMC4517487**, the author manuscript of the published article (47 pages, `nihms-695270.pdf`): Section 7.1-7.2 (pp. 19-22), Appendix A proof of Theorem 6 (p. 32), Appendix B "CV-TMLE of the mean outcome under data adaptive V-optimal rule" (pp. 35-38). Formulas checked on rendered pages. | Read. Page numbers are the manuscript's, not the journal's 61-95. |

**Locator fix for the plan.** The plan cites "JCI Theorem 6, Appendix B" for the fold-term step.
In the manuscript the **proof of Theorem 6 is in Appendix A** (p. 32). Appendix B (pp. 33-38)
defines the estimators, including the CV-TMLE that satisfies Theorem 6's equation (13) with
fold-specific $g_{nj}$.

## 1. CCNSS: does the benchmark assume $m$ does not read the dropped covariate?

**Answer: not stated in the benchmarking text, but implied by the paper's own short-model
assumption once $X_j$ plays the role of $U$.** No sentence in Section 3.5, Section 5.2.3 or
Appendix E says that $m$ must not read $X_j$. Appendix E defines the $j$-dropped objects as
"the short regression function and the short RR excluding covariate $X_j$" (E.1, p. 25) and says
the components "are the same as those already covered by Lemma 3, with the minor change of
dropping covariate $X_j$ where appropriate" (E.5, p. 29).

The condition comes from Assumption 2 (Section 3.1, v6 p. 14), which defines every short
parameter the paper treats:

> "Assumption 2 (Proxy "Short" Parameter). The proxy parameter $\theta_s$ is defined by replacing
> the long regression $g$ with the short regression $g_s$ in the definition of the target
> parameter: $\theta_s := Em(W, g_s)$ [...] We require $m(W, g_s)$ to be a measurable function of
> $W_s$ alone, i.e., the score depends only on $W_s$ when evaluated at the short regression
> $g_s$."

and the benchmark keeps the same $m$ across the drop: "the change in estimate,
$\Delta\theta_{s,j} := Em(W, g_s) - Em(W, g_{s,-j})$" (E.1, p. 25), with the debiased form
$\Delta\theta_{s,j} = Em(W,g_s) + E(Y-g_s)\alpha_s - Em(W,g_{s,-j}) - E(Y-g_{s,-j})\alpha_{s,-j}$
(Remark 8, p. 28).

**[derivation]** The benchmark reads the pair $(W_s, W_{s,-j})$ as a long and short model, with
$X_j$ in the place of $U$ ("postulating that the gains in explanatory power due to latent
variables is similar to the gains in explanatory power of observed variables", Appendix E
opening, p. 25). For that pair to be an instance of Theorem 2, Assumption 2 must hold with
$W_{s,-j}$ as the short vector: $m(W, g_{s,-j})$ must be a function of $(D, X_{-j})$ alone. A
learned-rule value whose rule reads $X_j$ has $m(O,\bar Q) = \sum_a g^\star(a \mid W)\bar Q(a, W)$
with $g^\star$ reading $X_j$, so the analog of Assumption 2 fails and $\alpha_{s,-j}$ is not the
short representer of Lemma 1 for the same target. Plan-n2's new refusal 2 is therefore consistent
with the paper; it rests on Assumption 2 and Theorem 2, which is the plan's stated basis. The
paper's own examples never meet the case: in the 401(k) application $m$ is the ATE or the
partially linear coefficient (Section 5.1), which read no covariate.

## 2. CCNSS: how the gains and $\rho$ are defined

All v6 locators.

| object | definition | locator |
| --- | --- | --- |
| RR gain of $X_j$ | $1 - R^2_{\alpha_s \sim \alpha_{s,-j}} = (E\alpha_s^2 - E\alpha_{s,-j}^2)/E\alpha_s^2$ | E.1, p. 25 |
| change in estimate | $\Delta\theta_{s,j} := Em(W,g_s) - Em(W,g_{s,-j})$ | E.1, p. 25 |
| correlation | $\rho_j := {\rm Cor}(g_s - g_{s,-j},\ \alpha_s - \alpha_{s,-j})$ | E.1, p. 25 |
| relative strength, RR side | $k_{D,j} := (R^2_{\alpha_s\sim\alpha_{s,-j}} - R^2_{\alpha\sim\alpha_{s,-j}})/(1 - R^2_{\alpha_s\sim\alpha_{s,-j}})$, so $1 - R^2_{\alpha\sim\alpha_s} = k_{D,j}(1-R^2_{\alpha_s\sim\alpha_{s,-j}})/R^2_{\alpha_s\sim\alpha_{s,-j}}$ | eq. (21), (22), pp. 25-26 |
| relative strength, outcome side | $k_{Y,j} := (\eta^2_{Y\sim UX_j\mid DX_{-j}} - \eta^2_{Y\sim X_j\mid DX_{-j}})/\eta^2_{Y\sim X_j\mid DX_{-j}}$, so $\eta^2_{Y\sim U\mid DX} = k_{Y,j}\,\eta^2_{Y\sim X_j\mid DX_{-j}}/(1-\eta^2_{Y\sim X_j\mid DX_{-j}})$ | eq. (24)-(26), p. 26 |
| gain metrics | $\eta^2_{Y\sim U\mid DX} =: k_{Y,j}G_{Y,j}$ and $1 - R^2_{\alpha\sim\alpha_s} =: k_{D,j}G_{D,j}$; "We call the estimable components $G_{Y,j}$ and $G_{D,j}$ above the "gain" metrics [...] under the stated hypotheses of $k_{Y,j}$ and $k_{D,j}$, serve as proxies for the sensitivity parameters" | eq. (29), (30), pp. 27-28 |
| debiased gains (Remark 8) | $G_{Y,j} = \sigma^2_{s,-j}/\sigma^2_s - 1$, $G_{D,j} = \nu^2_s/\nu^2_{s,-j} - 1$, with $\nu^2_s := 2Em(W,\alpha_s) - E\alpha_s^2$ and $\nu^2_{s,-j} := 2Em(W,\alpha_{s,-j}) - E\alpha^2_{s,-j}$ | Remark 8, p. 28 |
| debiased $\rho_j$ (Remark 8) | $\rho_j = \Delta\theta_{s,j}\big/\left(\sqrt{\sigma^2_{s,-j}-\sigma^2_s}\sqrt{\nu^2_s-\nu^2_{s,-j}}\right)$ | Remark 8, p. 28 |
| bias factor at the benchmark | $\widehat{BF} = \hat\rho_j\sqrt{k_{Y,j}\hat G_{Y,j}\cdot k_{D,j}\hat G_{D,j}/(1-k_{D,j}\hat G_{D,j})}$, bounds $\hat\theta_s \pm \widehat{BF}\,\hat S$ | E.6, pp. 28-29 |
| influence functions | (31) for $G_{Y,j}$, $G_{D,j}$, $\rho_j$; (32) for $BF$; "For simplicity, we do not propagate uncertainty of these metrics into the bounds in the main text." | E.5-E.6, pp. 29-30 |

On $\rho$: Appendix E.4 (p. 27) proposes "using as a reference the observed Pearson's correlation
of the outcome and RR errors induced by $X_j$, as given by $\rho_j$". Section 5.2.3 (v6 pp. 32-33)
nonetheless sets $\lvert\rho\rvert = 1$ for the main contours ("Note here the correlation
$\lvert\rho\rvert$ is set to its upper bound of 1"; "computed under the very conservative assumption
[...] resulting in $\lvert\rho\rvert = 1$") and uses the observed $\rho_j$ only to motivate a second
panel at $\lvert\rho\rvert = 1/2$. **[derivation]** So plan-n2 open question 5 (report $\rho = 1$ for
the uniform benchmark, with a note) matches the paper's own default; the paper gives no
uniform-over-regimes $\rho$, and none is needed for the bound.

The plan's shipped gain formulas (`gain_Y` from $\sigma^2$, `gain_D` from $\nu^2$, $\rho$ from
$\Delta\psi$) are the Remark 8 forms. **[derivation]** The plan's uniform $\text{gain}_D = \lambda^\star - 1$
with $\lambda^\star = \sup_\pi\nu^2_{L,\pi}/\nu^2_{s,\pi}$ is the Remark 8 $G_{D,j}$ taken at the
worst regime; the paper does not treat a supremum over target functionals, so that step is the
plan's own, resting on the paper's per-functional definition.

## 3. JCI: does the fold-term step carry to a second fold mean with fold-specific $\hat g_v$?

**Answer: yes. The paper's step already has fold-specific $g_{nj}$ inside the fold function, and
for $\varphi_v$ the step is simpler than in the paper, because $\varphi_v$ has no targeting
parameter fitted on the validation rows.**

Theorem 6 (p. 21). Its condition, read on the rendered page:

> "Let $g_{nj}$ and $d_{nj}$ represent estimates of $g_0$ and $d_0$ based on training sample $j$.
> [...] Further suppose that the supremum norm of $\max_j D^*(d_{nj}, Q^{d_{nj}*}_{nj}, g_{nj})$ is
> bounded by some $M < \infty$ with probability tending to 1, and that
> $\max_{j\in\{1,\ldots,J\}} P_0\{D^*(d_{nj}, Q^{d_{nj}*}_{nj}, g_{nj}) - D^*(d_1, Q^{d_1}, g)\}^2 \to 0$
> in probability for some $d_1 \in \mathscr D$ and possibly misspecified $Q^{d_1}$ and $g$."

The paper does not label this "C3"; C3 is the library's name for it. The text after the theorem
adds: "The above theorem also does not require that $g_0$ is known, or even that the limit of
our intervention mechanisms $g$ is equal to $g_0$."

Proof of Theorem 6 (Appendix A, p. 32), the fold-term step:

> "We also have that: $\frac1J\sum_{j=1}^J (P^1_{n,j} - P_0)\left(D^*(d_{nj}, Q^{d_{nj}*}_{nj}, g_{nj}) - D^*(d_1, Q^{d_1}, g)\right) = o_{P_0}(n^{-1/2})$.
> The above follows from the first by applying the law of total expectation conditional on the
> training sample, and then noting that each $\hat Q^*(P^0_{n,B_n}, \varepsilon_n)$ only relies on
> $P^0_{n,B_n}$ through the finite dimensional parameter $\varepsilon_n$. Because GLM-based
> parametric classes easily satisfy an entropy integral condition [58], the consistency assumption
> on $D^*(d_{nj}, Q^{d_{nj}*}_{nj}, g_{nj})$ shows that the above is second order. We refer the
> reader to Zheng and van der Laan [55] for a detailed proof of the above result for general
> cross-validation schemes, including J-fold cross-validation."

Appendix B (p. 37) confirms the estimator's fold function uses the training-sample $g_{nj}$:
the clever covariate is $H_1(g_{nj})(O) = I(A(0) = d_{nj,A(0)}(V(0)))/g_{nj,A(0)}(O)$, the CV-TMLE
"solves the cross-validated efficient influence curve equation
$\frac1J\sum_j P^1_{n,j}D^*(d_{nj}, Q^{d_{nj}*}_{nj}, g_{nj}) = 0$", and "each $Q^{d_{nj}*}_{nj}$ only
relies on $P^1_{n,j}$ through the univariate parameters $\varepsilon_{1n}$ and $\varepsilon_{2n}$.
This will allow us to use the entropy integral arguments presented in Zheng and van der Laan [55]".

**[derivation] How it carries to $\hat\nu_v^2$.**

1. The paper's fold function $D^*(d_{nj}, Q^*_{nj}, g_{nj})$ depends on the validation rows only
   through $\varepsilon_n$; that is the only reason the proof needs an entropy argument. Plan-n2's
   $\varphi_v = 2m(O,\alpha_v) - \alpha_v^2$ is built from $d_v$ and $\hat g_v$ alone, both fixed given
   $T_v$, with no validation-fitted parameter. Conditional on $T_v$, $(P^1_{n,v} - P_0)(\varphi_v - \varphi_1)$
   is a centred mean of $n_v$ i.i.d. terms with conditional variance
   $P_0(\varphi_v - \varphi_1)^2/n_v$, so conditional Chebyshev gives $o_P(n^{-1/2})$ from the $L^2$
   condition alone. The first half of the paper's argument ("law of total expectation conditional
   on the training sample") is all that is used; the entropy half is not needed.
2. Fold-specific $\hat g_v$ is not an extension: the paper's condition and estimator already put
   $g_{nj}$ inside the fold function, and allow its limit $g \ne g_0$.
3. "Second moment" does not matter for this step. The step concerns a fold mean of a function that
   is fixed given the training rows; that $\varphi_v$ estimates $\lVert\alpha_v\rVert^2$ rather than a
   value enters only the remainder (CCNSS Lemma 3), which the plan treats separately (2.4).
4. Two edits to make C3ν match the source. (a) State it as a maximum over folds,
   $\max_v \lVert\varphi(d_{nv},\hat g_v) - \varphi(d_1, g)\rVert_2 \to 0$, as Theorem 6 does (with
   $V$ fixed this equals the per-fold statement, but the source's form is the max). The limit
   may be a misspecified $g$, as in the paper; the plan's $g_0$ is the special case. (b) Theorem 6
   also assumes a sup-norm bound $M$ on the fold functions w.p. tending to 1. The conditional
   Chebyshev route of point 1 does not need it, but the delta method on
   $\hat{\bar\nu} = \sum_v\omega_v\hat\nu_v$ needs each $\nu_v^2$ bounded away from 0, and the
   Lindeberg step needs $\varphi_1$ square-integrable; under the contract's positivity bound
   $\varphi$ is bounded, so both hold. Saying so in 2.3 closes the gap.

Plan-n2's recommendation for open question 6(a), "proceed; the step is the one the shipped
CV-TMLE uses", is supported.

## 4. Files

`cleverly-references\X11\`: `vdl_luedtke2015_pmc.pdf` (PMC4517487, `nihms-695270.pdf`),
`ccnss_arxiv_2112.13398v6.pdf`. The published CCNSS main text is not on disk.
