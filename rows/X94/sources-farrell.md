# X94 source read: Farrell, Liang and Misra, published Econometrica text

Local research session on Eric's machine, 2026-11-28. **[derivation]** marks this session's own
reasoning.

**Published.** Farrell, Liang and Misra, "Deep Neural Networks for Estimation and Inference",
Econometrica 89(1):181-213 (2021), doi:10.3982/ECTA16901. Compared with arXiv:1809.09953**v3**.

**How the published text was read.** Wiley refused the full text without a subscription and the
Econometric Society page asks for a member log-in. The copy read is a publicly reachable PDF of
the journal article on a University of Southampton reading-group page
(`www.personal.soton.ac.uk/cz1y20/Reading_Group/mlts-2023/week1/Econometrica-2021.pdf`). Its
margin shows it was downloaded from Wiley Online Library under that university's access. It is
not a publisher or author posting, and it is kept only in `cleverly-references\X94\`. Pages
189, 190, 194 and 195 were checked as page images. Locators below are journal pages.

## Locators

| arXiv v3 | published | page |
| --- | --- | --- |
| estimator, (2.4) | (2.4), Section 2.1 | 188 |
| Assumption 1 | Assumption 1, Section 2.2 | 188 |
| Assumption 2 | Assumption 2, Section 2.2 | 189 |
| Theorem 1 (multilayer perceptron) | Theorem 1, Section 2.2 | 189 |
| Assumption 4 (unconfoundedness and overlap), Section 3 | Assumption 4, **Section 3** | 194 |
| estimators (4.1) and (4.3), Section 4 | **(3.1) and (3.2)**, Section 3 | 194 |
| Theorem 3, Section 4 | Theorem 3, **Section 3** | 194 |
| Assumption 5 and Corollary 3, Section 4.1 | **Corollary 3** only, Section 3 | 195 |
| Section 4.2, "Sample Splitting" | **does not exist** | |
| Lemma 10 (verifies condition (c)) | Lemma 10, Appendix | 210 |

Published Section 4 (from p. 196) is the empirical application, not inference.

## Statements

**Assumption 1** (p. 188): i.i.d. copies of Z = (Y, X') in 𝒴 × [−1, 1]^d, X continuously
distributed, ‖f*‖∞ ≤ M and 𝒴 ⊂ [−M, M]. Same as v3.

**Assumption 2** (p. 189): f* lies in W^{β,∞}([−1, 1]^d), β a positive integer, defined as the
functions with max over |α| ≤ β of ess sup |D^α f| ≤ 1. The formula is v3's. The published text
calls it a **Hölder** ball where v3 says **Sobolev** ball.

**Theorem 1** (p. 189): under Assumptions 1 and 2, the MLP-ReLU estimator of (2.4), for a loss
obeying (2.1), with width H ≍ n^{d/(2(β+d))} log² n and depth L ≍ log n, satisfies with
probability at least 1 − exp(−n^{d/(β+d)} log⁸ n), for n large enough,

- (a) ‖f̂ − f*‖²_{L2(X)} ≤ C {n^{−β/(β+d)} log⁸ n + log log n / n},
- (b) E_n[(f̂ − f*)²] ≤ the same bound.

Same as v3. The text after it (p. 190) says the user's β in H need not be the true smoothness and
that the authors "tacitly assume the true smoothness is not less than the β appearing in H".

**Theorem 3** (p. 194): i.i.d. data obeying Assumption 4 and the conditions of Theorem 1 with
**β_p ∧ β_μ > d**; E[(s(X)ψ_t(Z))² | X] bounded away from zero and E[(s(X)ψ_t(Z))^{4+δ} | X]
bounded. Then, for t in {0, 1},

- (a) E_n[(p̂ − p)²] = o_P(1) and E_n[(μ̂_t − μ_t)²] = o_P(1),
- (b) E_n[(μ̂_t − μ_t)²]^{1/2} E_n[(p̂ − p)²]^{1/2} = o_P(n^{−1/2}),
- (c) E_n[(μ̂_t − μ_t)(1 − 1{t_i = t}/P[T = t | X = x_i])] = o_P(n^{−1/2}),

and, if p̂ is bounded inside (0, 1), √n E_n[s ψ̂_t − s ψ_t] = o_P(1) and the ratio of the second
moments of s ψ̂_t and s ψ_t is 1 + o_P(1). **[derivation]** The printed ratio display equals
o_P(1), as v3's does; the intended limit of a ratio of second moments is 1.

Conditions (a) to (c) and β_p ∧ β_μ > d are unchanged. Page 195: β_p ∧ β_μ > d, or > d/2 with
Corollary 1's rate, "is not minimal".

## Changes of substance from v3

1. **Scope of the inference theorem is narrower.** v3 has a section of further parameters
   (subpopulation effects such as the effect on the treated, optimal policies, other estimands) and
   Theorem 3 also concludes for the subpopulation scores ψ_{t,t′}. The published text treats only
   the average effect τ and the policy value π(s), and Theorem 3 has no ψ_{t,t′} conclusion. A
   citation for an effect on the treated must be to v3, not to the published article.
2. **No sample-splitting section.** The published article mentions splitting twice: the
   introduction (pp. 182-183), that inference after deep learning "may not require sample
   splitting or cross-fitting", and p. 195, that condition (c) "can be weakened using sample
   splitting" but the authors verify it by localization (Lemma 10), and that cross-fitting "may
   yield weaker smoothness conditions" at a cost that "may be too high here". v3's Section 4.2,
   on splitting when the parameter itself is learned from the data, has no counterpart.
3. Assumption 5 is folded into Corollary 3 (p. 195): T independent of Y(0), Y(1) and X, Bernoulli
   with p* inside (0, 1); then β_μ > d suffices.

## Exact minimiser versus a trained network

- **No sentence in the published text says in words that the theorems exclude SGD or early-stopped
  fits.** A search finds no mention of early stopping.
- **The theorems are nonetheless for the exact empirical risk minimiser.** (2.4) defines the
  estimator as an element of the arg min over the class with ‖f_θ‖∞ ≤ 2M (p. 188), Theorem 1 is
  for "the deep MLP-ReLU network estimator defined by (2.4)", and the proof's first step uses
  that optimality: "Recalling the optimality of the estimator in (2.4) ... −E_n ℓ(f̂, z) +
  E_n ℓ(f_n, z) ≥ 0" (Appendix A.1, p. 199). Theorem 3 inherits this through "the conditions of
  Theorem 1".
- **[derivation]** So an SGD fit that does not attain an empirical loss at least as low as the
  best class approximation f_n is not covered. The paper gives no optimisation-error term.
- Remark 1 (p. 188) says regularisation is common in applications, that in theory its role "is
  unclear and may be unnecessary, as stochastic gradient descent presents good, if not better,
  solutions empirically", and leaves dropout and penalties out of scope. That is an empirical
  remark, not a theorem about SGD. The architectures in the application use dropout (Table I).
