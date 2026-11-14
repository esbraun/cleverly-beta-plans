# X35 source read: the ATT efficiency bound with known and unknown propensity score

First-hand read on Eric's machine, 2026-11-14, for the coordinator's X35 brief. Files are in
`cleverly-references\X35\`. **[derivation]** marks this session's own reasoning, never a source's claim.
"Not read" means exactly that, and nothing below rests on it. Formulas were checked against the
rendered page image.

## 0. What was obtained, and what was not

| source | what was read | status |
| --- | --- | --- |
| **Hahn (1998)**, *Econometrica* 66(2):315-331 (RePEc, Mathematical Reviews and Chen-Hong-Tarozzi's reference list print 315-332), doi:10.2307/2998560 | **Not obtained.** Closed access: Unpaywall and Semantic Scholar both say closed; the Econometric Society page offers only a JSTOR or member login; web search found no author or repository copy. | **Not read. Items (1) to (4) of the brief cannot be answered first-hand.** Hahn's theorem numbers and page numbers are unknown. Sections 1 and 2 give the bound **as restated by three open papers that agree with each other**, plus an algebraic check. |
| Imbens (2004), "Nonparametric estimation of average treatment effects under exogeneity: a review", *Rev Econ Stat* 86(1):4-29 | **NBER Technical Working Paper 294** (the pre-publication version), Sections 2.5 and 3 | Read. Page numbers below are the working paper's `[n]` labels, not the journal's. |
| Frölich, "What is the value of knowing the propensity score for estimating average treatment effects?", **IZA Discussion Paper 548** (Aug 2002) | Full text (22 pages) | Read. It is probably the working-paper version of Frölich (2004), *Econometric Reviews* 23(2):167-174, "A note on the role of the propensity score for estimating average treatment effects", which was **not** obtained; the two titles differ and I did not verify that they are the same paper. |
| Chen, Hong and Tarozzi (2008), *Ann Statist* 36(2):808-843, doi:10.1214/009053607000000947 | **Published version** (Project Euclid) and arXiv:0705.0069v2 | Read Section 2 (Theorems 1 to 3) and the Appendix A proof of Theorem 2. |
| Hirano, Imbens and Ridder (2003), *Econometrica* 71(4):1161-1189 | **NBER Technical Working Paper 251** (March 2000) only | Read. **That version has no discussion of the ATT or of a known propensity score** (the word "treated" appears only in the abstract). The published version was not obtained. |
| Rothe (2016), "The value of knowing the propensity score for estimating average treatment effects", IZA DP 9989 | Full text | Read, secondary use only: it is about the ATE, and restates Hahn's ATE results. |

Pagination note: the brief gives 315-331 for Hahn; three sources I read give 315-332. I could not check the journal.

## 1. What Hahn (1998) reports, as restated by Imbens, Frölich and Chen-Hong-Tarozzi

**Notation.** `e(X) = p(X) = P(D = 1 | X)` is the propensity score; `P = E[e(X)]`; `μ_d(X) = E[Y(d) | X]`; `σ²_d(X) = Var(Y(d) | X)`; `τ(X) = μ_1(X) − μ_0(X)`; `τ_T = E[τ(X) | D = 1] = E[e(X)τ(X)]/P` is the ATT. Unconfoundedness and overlap hold.

### (1) and (2): the ATT bounds, known and unknown propensity score

Three independent restatements give the same pair of bounds.

**Imbens (2004) NBER TWP 294, Section 2.5, pp. [10]-[11]** (checked on the page image): "Hahn (1998) also reports the efficiency bound for `τ_T^P`, both with and without knowledge of the propensity score."

- **Known `e(X)`:** `E[ e(X)Var(Y(1)|X)/E[e(X)]² + e(X)²Var(Y(0)|X)/(E[e(X)]²(1 − e(X))) + (τ(X) − τ_T^P)² e(X)²/E[e(X)]² ]`.
- **Unknown `e(X)`:** the same expression with the third term `(τ(X) − τ_T^P)² e(X)/E[e(X)]²`, "which is higher by `E[(τ(X) − τ_T^P)² · e(X)(1 − e(X))/E[e(X)]²]`".
- For the ATE (p. [10]): the bound is `E[σ²_1(X)/e(X) + σ²_0(X)/(1 − e(X)) + (τ(X) − τ^P)²]` and "Knowing the propensity score does not affect this efficiency bound."

**Frölich, IZA DP 548, p. 7, displays (8) to (10)** (checked on the page image), with `n_0 + n_1` the sample size and `P = lim n_1/(n_0 + n_1)`:

- ATT, **unknown** score, (9): `1/(n_0+n_1) · 1/P² · E[ σ²_1(X)p(X) + σ²_0(X)p(X)²/(1 − p(X)) + p(X)(m_1(X) − m_0(X) − α_T)² ]`.
- ATT, **known** score, (10): the same with the last term `p²(X)(m_1(X) − m_0(X) − α_T)²`.
- ATE, (8): the same for known and unknown score.

**Chen-Hong-Tarozzi (2008), Section 2, pp. 811-812, Theorems 1 and 2** (checked on the page image) give the same structure for a GMM parameter `β` defined by `E[m(Z; β) | D = 1] = 0` (their moment condition (1), the "verify-out-of-sample" case) with `Y ⊥ D | X` (Assumption 2):

- **Theorem 1, `p(X)` unknown:** `Ω¹ = E[ p(X)²/(p²(1 − p(X))) · V(m(Z;β)|X) + p(X)/p² · ℰ(X;β)ℰ(X;β)′ ]`.
- **Theorem 2, `p(X)` known:** `Ω̃¹ = E[ p(X)²/(p²(1 − p(X))) · V(m(Z;β)|X) + p(X)²/p² · ℰ(X;β)ℰ(X;β)′ ]`, with `ℰ(X;β) = E[m(Z;β) | X]` and `p = Pr(D = 1)`.
- "knowledge of `p(X)` reduces the semiparametric efficient variance bound for `β` under the 'verify-out-of-sample' case, but it does not under the 'verify-in-sample' case" (moment condition (2), the ATE-type case). Remark 1: when `p(X)` is a constant the two bounds in Theorem 2 coincide.
- Theorem 3 (p. 813): `p(X)` known to lie in a correct parametric family `p(X; γ)`: the bound lies strictly between the two (it is larger than `Ω̃¹` and smaller than `Ω¹`).
- The paper says its results "complement and extend the finding in the program evaluation literature that knowing the propensity score decreases the efficient variance bound for the estimation of the average effect of treatment on the treated, while the propensity score is ancillary for the average treatment effect parameter [Hahn (1998)]" (p. 813).

**The answer to the brief's items (1) and (2), at second hand:** the known-score ATT bound is **lower** than the unknown-score bound. The difference is exactly `E[(τ(X) − τ_T)² e(X)(1 − e(X))]/E[e(X)]²` (Imbens, stated; also the difference of Frölich's (9) and (10) and of Chen-Hong-Tarozzi's Theorems 1 and 2). **[derivation]** I checked that these three agree: the third terms differ by `(τ − τ_T)²(e − e²)/P²`, which is the stated difference. The ATE bound is the same under both. All three attribute the ATT result to Hahn (1998).

**Hahn's theorem numbers are not available.** Frölich (p. 8) cites "Theorem 3 in Hahn (1998)" for one fact only, that under random assignment (`τ(X) = τ_T`, `p(X)` constant) the known-score ATT bound equals the ATE bound while the unknown-score ATT bound is larger. Whether the ATE bound, the known-score ATT bound and the unknown-score ATT bound are Hahn's Theorems 1, 2 and 3 in that order is **not shown by any source I read**. The brief's assumption that Theorems 1 and 2 hold the known and unknown ATT bounds is therefore unconfirmed, and the one reference to a theorem number (Theorem 3) points at least partly elsewhere.

### The efficient influence function: not stated in any open source read; derived

None of Imbens (pp. [10]-[11]), Frölich or Chen-Hong-Tarozzi writes the ATT efficient influence function with known `e(X)` (Chen-Hong-Tarozzi give the unknown-score influence function in their GMM setting, p. 813: `(1/p){D ℰ(X;β) + (1 − D) p(X)/(1 − p(X)) [m(Z;β) − ℰ(X;β)]}` for Theorem 1, and, for Theorem 3, a projection-corrected version). Imbens gives the ATE score (2.1), p. [11]: `ψ(y,w,x,τ^P) = wy/e(x) − (1−w)y/(1−e(x)) − τ^P − (μ_1(x)/e(x) + μ_0(x)/(1−e(x)))(w − e(x))`, whose bound is stated to be the same with or without a known score.

**[derivation] ATT influence functions consistent with the stated bounds.** Let `φ_known = (1/P)[ D(Y − μ_1(X)) − (1 − D) e(X)/(1 − e(X)) (Y − μ_0(X)) + e(X)(τ(X) − τ_T) ]`. Its three summands are uncorrelated, with variances `E[e σ²_1]/P²`, `E[e² σ²_0/(1 − e)]/P²` and `E[e²(τ − τ_T)²]/P²`, which sum to the known-score bound above. Let `φ_unknown = (1/P)[ D(Y − μ_1(X)) − (1 − D) e(X)/(1 − e(X)) (Y − μ_0(X)) + D(τ(X) − τ_T) ]`. The third summand now has variance `E[e(τ − τ_T)²]/P²`, the unknown-score bound. **The exact extra term that is present when the score is unknown and absent when it is known is `(1/P)(D − e(X))(τ(X) − τ_T)`**, with variance `E[e(1 − e)(τ − τ_T)²]/P²`, equal to the stated gap. This is the term a tangent-space component for the propensity score would add (the score `D − e(X)` times a function of `X`), which is removed from the model when `e(X)` is known. This is my construction from the three printed bounds: it reproduces them exactly but **was not read in Hahn**, and uniqueness (that `φ_known` is the efficient influence function in the known-score model) rests on the match of its variance with the published bound plus the standard fact that the efficient influence function is the unique gradient in the tangent space, which I did not prove here.

### (3): ATC, and estimators attaining the known-score ATT bound

- **ATC.** No source read states an ATC bound. **[derivation]** By symmetry (exchange `D` with `1 − D` and `e(X)` with `1 − e(X)`; the roles of `Y(1)` and `Y(0)` also exchange), the ATC bounds are the ATT bounds with these exchanges. This is a symmetry argument, not a source.
- **Estimators that attain the known-score ATT bound (Imbens 2004, Section 3).**
  - **p. [17]:** "For the average treatment effect for the treated, `τ_T^P`, it is important to note that with the propensity score known, the estimator given in (3.3) [the average of the treated outcomes minus the imputed control outcomes over the treated] is generally not efficient, irrespective of the estimator for `μ_0(x)`. Intuitively, this is because with the propensity score known, the average `ΣW_iY_i/N_T` is not efficient for the population expectation `E[Y(1)|W = 1]`. An efficient estimator (e.g., Hahn, 1998) can be obtained by weighting all the estimated treatment effects, `μ̂_1(X_i) − μ̂_0(X_i)`, by the probability of receiving the treatment": `τ̃_reg,T = Σ e(X_i)(μ̂_1(X_i) − μ̂_0(X_i)) / Σ e(X_i)` (3.4). "Knowledge of the propensity score improves the accuracy because it allows one to exploit the control observations to adjust for imbalances in the sampling of the covariates."
  - **pp. [23]-[24]:** the weighting estimator for the ATT with a known score: each unit is weighted by the true `e(X_i)` "for the weights to get the appropriate estimand" and by the estimated `ê(X_i)` in the other places "to achieve efficiency"; with an unknown score "one always uses the estimated propensity score". The source gives the unknown-score form as `(1/N_1)[Σ_{i:W_i=1} Y_i − Σ_{i:W_i=0} Y_i ê/(1−ê) / Σ_{i:W_i=0} ê/(1−ê)]`. The text says Hirano, Imbens and Ridder show the corresponding ATE estimator with a nonparametric series estimate of `e(x)` is efficient, "whereas with the true propensity score the estimator would not be fully efficient".
  - **Chen-Hong-Tarozzi:** sieve CEP-GMM (conditional-expectation-projection) estimators attain the bounds of Theorems 1 and 2; the paper says the optimally weighted IPW-GMM estimator is efficient when the score is unknown (using a nonparametric score estimate), but "will be generally inefficient when the propensity score is known or belongs to a correctly specified parametric family; combinations of nonparametric and known or parametric estimated propensity scores are needed to achieve the semiparametric efficiency bounds for these cases" (Section 4, p. 818, introduction p. 809). The CEP-GMM estimator "achieves the relevant efficiency bound for all the cases we consider".
- **A caveat on Imbens (3.4).** The estimator is described as efficient with `e` known; as printed in the text layer it is `Σ e(X_i)(μ̂_1 − μ̂_0)/Σ e(X_i)`, which uses the known `e` in both weights. Its efficiency for the known-score ATT bound is claimed with a citation to Hahn (1998) and not proved in the review.

### (4): page numbers

- Hahn (1998): **none obtained.**
- Imbens, NBER TWP 294: Section 2.5 on pp. [10]-[11]; the efficient estimator comment (3.4) on p. [17]; the weighting estimator on pp. [23]-[24]. These are the working paper's page labels; the journal pages (*Rev Econ Stat* 86(1):4-29) were not checked.
- Frölich, IZA DP 548: displays (8) to (10) on p. 7, the Hahn Theorem 3 reference and "dimension reduction" discussion on p. 8, with the explanation for the gap on pp. 8 to 9.
- Chen-Hong-Tarozzi: Theorem 1 on p. 811, Theorem 2 on p. 812, Theorem 3 on p. 813, proof of Theorem 2 on p. 829 to 830.

## 2. Why the bound falls when the score is known (Frölich's account)

Frölich (IZA DP 548, abstract and pp. 8-9): "knowledge of the propensity score does not lead to a 'dimension reduction'. Instead it enables a more efficient estimation of the distribution of the confounding variables." The ATT weights the covariate effect `τ(X)` by the density of `X` among the treated, which is `f(x)e(x)/P`. With `e` unknown that density is estimated from the treated units' `X` alone; with `e` known the control units' `X` values are also informative about it. Imbens (p. [11]) gives the same account: "For PATE the weight is proportional to the density of the covariates, whereas for PATT the weight is proportional to the product of the density of the covariates and the propensity score ... Knowledge of the propensity score implies one does not need to estimate the weight function and thus improves precision." Hahn's own explanation, as relayed by Frölich (p. 8), is "dimension reduction", through the equivalence classes `{x : p(x) = c}`; Frölich argues that explanation is "misleading" because it would also lower the ATE bound. This is Frölich's argument, not a result in Hahn.

## 3. Summary for X35

- **Confirmed at second hand, by three independent open sources that agree:** the known-score ATT bound `E[ e Var(Y(1)|X)/P² + e² Var(Y(0)|X)/(P²(1 − e)) + (τ(X) − τ_T)² e²/P² ]`; the unknown-score bound with the last factor `e` in place of `e²`; the gap `E[(τ(X) − τ_T)² e(1 − e)]/P²`; the ATE bound unchanged by a known score.
- **Derived, not read:** the ATT influence functions `φ_known` and `φ_unknown`; the extra term `(1/P)(D − e(X))(τ(X) − τ_T)`; the ATC analogue by symmetry.
- **Not obtained:** Hahn (1998) itself, so Hahn's verbatim theorem statements, their numbering and page numbers; the published versions of Imbens (2004), Frölich (2004) and Hirano-Imbens-Ridder (2003).
- **Note on Hirano-Imbens-Ridder:** the NBER working-paper version has no ATT or known-score content; a published-version remark, if it exists, was not read.
