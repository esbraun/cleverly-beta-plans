# CDR-005 sources: the parameter of a marginal structural working model (local read, 2026-11-10)

For Codex finding CDR-005 (linked MSM projection). Both papers were read first-hand in their
**published** versions (De Gruyter open access), saved under `cleverly-references\cdr-005\`:
`rosenblum2010_ijb.pdf` and `petersen2014_jci.pdf`. Page numbers are the articles' own.
Mathematics in Petersen et al. is transcribed from the PDF text layer, which drops some symbols; the
displays below were reconstructed from it and checked against the surrounding prose. **[derivation]**
marks this session's own reasoning.

| # | source | version read |
| --- | --- | --- |
| R | Rosenblum M, van der Laan MJ (2010). "Targeted maximum likelihood estimation of the parameter of a marginal structural model." Int J Biostat 6(2), Art 19. doi:10.2202/1557-4679.1238 | published |
| P | Petersen M, Schwab J, Gruber S, Blaser N, Schomaker M, van der Laan M (2014). "Targeted maximum likelihood estimation for dynamic and static longitudinal marginal structural working models." J Causal Inference 2(2):147-185. doi:10.1515/jci-2013-0007 | published |

## Answers in brief

| question | Rosenblum and van der Laan (2010) | Petersen et al. (2014) |
| --- | --- | --- |
| definition of beta (misspecified working model) | **weighted expected log-likelihood (binomial) maximizer**, eq (14), not least squares | **weighted quasi-binomial loss minimizer**, eq (5) (and the unnumbered display in Sec 2.3), "the projection of the true causal dose–response curve onto this working model"; least squares only for a **linear** working model with squared-error loss |
| estimating equation it solves | (15) with counterfactual Y_a; (16) with Q(a, V, W) = P(Y = 1 ∣ A = a, V, W): Σ_a h(a, V)(Q − m)(1, a1, a2, a3, V) = 0 | Σ_t Σ_d h(d, t, V) [dm/dβ / (m(1 − m))] (E(Y_d(t) ∣ L(0)) − m) = 0, i.e. Σ h1 (Q̄ − m) = 0 with h1 = h · (dm/dβ)/(m(1 − m)) |
| clever covariate | C1(A, V, W) = h(A, V)(1, A1, A2, A3, V)/ĝ(A ∣ V, W): **h φ / g, without dm/dη** | h1(d, t, V)/g_{0:k−1}, with h1 = h · (dm/dβ)/(m(1 − m)), which **equals h φ for the logistic working model** (the dm/dη factor cancels); one fluctuation coefficient of the dimension of β per (t, k) |
| single update? | **yes**: "A single iteration of the above step suffices" | per node one pooled fit per (t, k) going backwards (the sequential regression); Appendix C gives an alternative with a single ε that "needs to be iterated until convergence" |
| EIF | (17), "up to a normalizing matrix", with M := −E_p dD(p)/dψ | Corollary 1 (Appendix B), with normalizer c(Q) := E Σ_{t,d} h1 (dm/dβ)' and the statement −(d/dβ) U(β, Q) = c(Q) |
| normalizing matrix contents | **[derivation]** −E dD/dψ = E Σ_a h(a, V) m(1 − m) φφ': only m(1 − m) φφ' weighted by h, no outcome residual term, because the logit link is canonical and D is linear in Q | **[derivation]** c(Q) = E Σ h · (dm/dβ)(dm/dβ)'/(m(1 − m)) = E Σ h m(1 − m) φφ' for the logistic model: same form, no residual term |
| uniqueness / convexity | yes: "There will either be a unique solution or no solution to (14), since the corresponding Hessian matrix is negative definite at all ψ"; the Appendix proves the substitution step (24) has at most one solution, eqs (31)-(32) | **no statement found** of uniqueness, convexity or existence |

## R. Rosenblum and van der Laan (2010)

**Setting (Sec 4.1, pp 9-11).** Point treatment, data (V, W, A, Y), A with four levels, binary Y.
Response curve r(a, v) := E_p[Y_a ∣ V = v], identified as
r(a, v) = E_p[p(Y = 1 ∣ A = a, V, W) ∣ V = v].

**Working model, eq (13), p 10:** "m(a, v, ψ) = logit⁻¹(ψ0 + ψ1a1 + ψ2a2 + ψ3a3 + ψ4v)".

**Definition of ψ, eq (14), p 10 (verbatim):** "We define our parameter of interest ψ to be:
$\arg\max_{\psi'} E_p \sum_{a\in A} h(a, V) \log m(a, V, \psi')^{Y_a}(1 - m(a, V, \psi'))^{1-Y_a}$,
for a given, bounded, measurable, weight function h(a, V) > 0. The definition (14) can be considered a
maximization of a (weighted) expected log likelihood, under the logistic working model m(a, V, ψ),
with weights h(a, V)."

So ψ maximizes Σ_a h(a, V){Y_a log m + (1 − Y_a) log(1 − m)}, equivalently minimizes the weighted
quasi-binomial loss Σ_a h(a, V){−Q_a log m − (1 − Q_a) log(1 − m)} after taking the conditional
expectation of Y_a (eq (16)). It is **not** a weighted least-squares projection.

**Uniqueness, p 10 (verbatim):** "There will either be a unique solution or no solution to (14), since
the corresponding Hessian matrix is negative definite at all ψ. In what follows, we assume that there
is a solution to (14).³ Under this assumption, the unique solution ψ* to (14) is also the unique
solution to the estimating equation" (15) $E_p \sum_{a} h(a, V)(Y_a - m(a, V, \psi'))(1, a_1, a_2, a_3, V) = 0$,
"as well as the unique solution to the estimating equation" (16)
$E_p \sum_{a} h(a, V)(p(Y = 1\mid A = a, V, W) - m(a, V, \psi'))(1, a_1, a_2, a_3, V) = 0$. Footnote 3:
"For large enough sample size, violation of this assumption will be detectable with probability
tending to 1." On misspecification, p 11: "Rather than assume that the working model m(a, v, ψ) is a
correctly specified model for r(a, v), we have instead defined ψ nonparametrically by (14) ... when it
is not correctly specified, which in general will be the case, our parameter is still well defined."

**EIF, eq (17), p 11 (verbatim, in the nonparametric model):** "which is, up to a normalizing matrix:
$D(p)(Y, A, V, W) := \frac{h(A, V)(Y - p(Y = 1\mid A, V, W))}{p(A\mid V, W)}(1, A_1, A_2, A_3, V) + \sum_{a\in A} h(a, V)(p(Y = 1\mid A = a, V, W) - m(a, V, \psi))(1, a_1, a_2, a_3, V)$
... Define the normalizing matrix $M := -E_p \frac{d}{d\psi} D(p)(Y, A, V, W)$. Then the efficient
influence function for ψ in the nonparametric model is $M^{-1}D(p)(Y, A, V, W)$." And: "For the
working model defined in (13), we have $\frac{d}{d\psi}m(a, v, \psi) = m(a, v, \psi)(1 - m(a, v, \psi))(1, a_1, a_2, a_3, v)$,
so that we could replace (1, a1, a2, a3, v) in (17) by $\frac{d}{d\psi}m(a, v, \psi)/[m(a, v, \psi)(1 - m(a, v, \psi))]$."
**[derivation]** Only the second term of D depends on ψ, so
$M = E_p\sum_a h(a, V)\, m(1-m)(a, V, \psi)\,(1, a_1, a_2, a_3, V)(1, a_1, a_2, a_3, V)'$: the
m(1 − m) φφ' form only, with no (Q − m) term. The paper does not write M out.

**Clever covariates and update (Step 2, pp 12-13, eqs (21)-(23)):** "$C_1(A, V, W) := \frac{h(A, V)}{\hat p_{0A}(A\mid V, W)}(1, A_1, A_2, A_3, V)$
and $C_2(V, W) := \sum_{a} h(a, V)(\hat p_{0Y}(Y = 1\mid A = a, V, W) - m(a, V, \hat\psi_0))(1, a_1, a_2, a_3, V)$."
The outcome fluctuation (21) is $\text{logit}^{-1}(\hat\beta'\cdot + \epsilon_1 C_1(A, V, W))$ with the
initial fit as offset; p(A ∣ V, W) is not fluctuated (22); the (V, W) fluctuation (23) has
$\hat\epsilon_2 = 0$ because the initial substitution estimator solves (20). So the clever covariate
is **h φ / g with no dm/dη factor** (φ = (1, A1, A2, A3, V)), and ε1 has the dimension of ψ.
"**A single iteration of the above step suffices**, since just as was argued in Section 3, the clever
covariate C1(A, V, W) defined above is not changed during the update in that step, and the clever
covariate C2(V, W) will still satisfy $\sum_i C_2(V_i, W_i) = 0$." (p 13)

**Substitution step, eq (24), p 13:** solve
$\sum_{a}\sum_{i} h(a, V_i)(\hat p_{1Y}(Y = 1\mid A = a, V_i, W_i) - m(a, V_i, \psi'))(1, a_1, a_2, a_3, V_i) = 0$,
by iteratively reweighted least squares: "these outcomes are regressed on the working model
m(a, Vi, ψ) using weighted least squares with weights $h(a, V_i)/[m(a, V_i, \psi)(1 - m(a, V_i, \psi))]$.
In ... R, this can be done using ... glm ..., with family binomial and logistic link, using h(a, Vi)
as weights." **[derivation]** IRLS is only the solver of the quasi-binomial score (24); the target is
still the log-likelihood definition (14), not a fixed-weight least-squares projection.

**Appendix, eqs (31)-(32), p 19:** the expression
$E_{\hat p_1}\sum_a h(a, V)\log m^{\hat p_1(Y=1\mid A=a,V,W)}(1 - m)^{1 - \hat p_1(\cdot)}$ "has at most one
point where its derivative is the vector 0, since its Hessian matrix is negative definite at all ψ";
its derivative is (32), so "equation (24) can have at most one solution".

Sec 4.2 repeats the construction for a history-adjusted MSM with working model (25) and definition
(26), weighted by V(t).

## P. Petersen et al. (2014)

**Definition (Sec 2.3, pp 153-154).** "We specify a working model Θ ≡ {m_β : β} for this true
time-dependent causal dose–response curve. Our causal quantity of interest is then defined as a
projection of the true causal dose–response curve onto this working model ... For example, if
Y(t) ∈ [0, 1], we may use a logistic working model $\text{Logit}\, m_\beta(d, t, V) = \sum_{j=1}^J \beta_j f_j(d, t, V)$
... and define our causal quantity of interest as
$\Psi^F(P_{O,U,0}) = \arg\min_\beta -E_0 \sum_{t\in\tau}\sum_{d\in D} h(d, t, V)\{Y_d(t)\log m_\beta(d, t, V) + (1 - Y_d(t))\log(1 - m_\beta(d, t, V))\}$,
where h(d, t, v) is a user-specified weight function." It "solves the equation
$0 = E_0\sum_{t}\sum_{d} h(d, t, V)\frac{\frac{d}{d\beta_0}m_{\beta_0}(d, t, V)}{m_{\beta_0}(1 - m_{\beta_0})}(E_0(Y_d(t)\mid V) - m_{\beta_0}(d, t, V))$",
and with $E_0(Y_d(t) \mid L(0))$ in place of $E_0(Y_d(t) \mid V)$ it "corresponds with" the same
argmin with $E_0(Y_d(t)\mid L(0))$ as the outcome. "In this case we have that
$\frac{d}{d\beta_0}m_{\beta_0}(d, t, V)/(m_{\beta_0}(1 - m_{\beta_0})) = (f_j(d, t, V) : j = 1, \ldots, J)$."
The running example is eq (1) (h ≡ 1).

Sec 2.3.1, p 154: "Unless one is willing to assume that the MSM m_β is correctly specified, choice of
the weight function changes the target quantity being estimated."

**The statistical target parameter, eq (5), Sec 3.1, p 157:**
$\Psi(Q) = \arg\min_\beta -E \sum_t\sum_{d\in D} h(d, t, V)\{\bar Q^{d,t}_{L(1)}\log m_\beta(d, t, V) + (1 - \bar Q^{d,t}_{L(1)})\log(1 - m_\beta(d, t, V))\}$,
with $\bar Q^{d,t}_{L(1)} = E_P(Y_d(t)\mid L(0))$; it solves
$0 = E\sum_t\sum_d h_1(d, t, V)(E(Y_d(t)\mid L(0)) - m_\beta(d, t, V))$ with
$h_1(d, t, V) \equiv h(d, t, V)\frac{\frac{d}{d\beta}m_\beta(d, t, V)}{m_\beta(1 - m_\beta)}$. "The TMLE for
the linear working model using the squared error loss function is obtained by simply redefining
$h_1(d, t, V) \equiv h(d, t, V)\frac{d}{d\beta}m_\beta(d, t, V)$." So **least squares is the linear-model
special case**, not the logistic definition.

**Submodel and clever covariate (Sec 3.5, pp 159-160):**
$\text{Logit}\,\bar Q^{d,t}_{L(k)}(\epsilon, g) = \text{Logit}\,\bar Q^{d,t}_{L(k)} + \epsilon\,\frac{h_1(d, t, V)}{g_{0:k-1}}$,
k = t, …, 1. "This parameter ε is of same dimension as β and h1." The score sum equals
$c(Q)[D^*(P) - D^*_{L(0)}(Q)]$ (generalized score condition, eq (6)). **[derivation]** With the
logistic working model h1 = h · (f_j) = h φ, so the clever covariate is h φ / g_{0:k−1}, with no
dm/dη factor; for a non-canonical link h1 keeps (dm/dβ)/(m(1 − m)) and depends on β.

**Update (Sec 3.6, pp 160-161).** Backwards over k for each t: the initial regression is updated by a
logistic fit of the submodel pooled over d ∈ D with weights h(d, t, V_i), then regressed one node back.
"An alternative pooled TMLE that only fits a single ε to compute the update is described in
Appendix C"; that variant "needs to be iterated until convergence". **[derivation]** The main
algorithm fits one ε per (t, k) once, because the clever covariate depends on g and h only.

**EIF, Corollary 1 (Appendix B, pp 179-180):** "Consider the target parameter Ψ(Q) defined by eq. (5).
This target parameter is pathwise differentiable at P with efficient influence curve given by
$D^*(P) = c(Q)^{-1}\sum_{t,d} h_1(d, t, V)(\bar Q^{d,t}_{L(1)} - m_\beta(d, t, V)) + c(Q)^{-1}\sum_t\sum_{k=1}^t\sum_d h_1(d, t, V)\frac{I(\bar A(k) = \bar d_k(\bar L(k)))}{g_{0:k}}(\bar Q^{d,t}_{L(k+1)} - \bar Q^{d,t}_{L(k)})$",
with "$c(Q) \equiv E_{Q_{L(0)}}\sum_{t,d} h_1(d, t, V)\frac{d}{d\beta}m_\beta(d, t, V)$" and "Note that
$-\frac{d}{d\beta}U(\beta, Q) = c(Q)$." **[derivation]** For the logistic model
$c(Q) = E\sum_{t,d} h\,m_\beta(1 - m_\beta)\,\varphi\varphi'$, the same m(1 − m) φφ' form as R.

**Uniqueness or convexity:** no statement found in P; the paper takes β(Q) as the solution of the
score equation and uses the implicit function theorem (Appendix B).

## What this means for CDR-005 (for the fix thread, not decided here)

- Both sources define the logit-MSM parameter under misspecification as the **minimizer of the
  h-weighted binomial (quasi-)log-likelihood loss** Σ h{−Q log m − (1 − Q) log(1 − m)}, i.e. the root
  of Σ h φ (Q − m) = 0. A weighted least-squares projection Σ h (Q − m)² is a different estimand for a
  logit model; P uses least squares only for a linear working model.
- The clever covariate is h φ / g (no dm/dη) for the canonical logit link; R updates once.
- The normalizing matrix is E Σ h m(1 − m) φφ' (the negative derivative of the score), with no
  outcome-residual term.
- R gives uniqueness (strictly concave objective; at most one root); existence is assumed.
