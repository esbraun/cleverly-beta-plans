# X92 and X93 source read: targeting curves and the smooth dose-response curve (research session on Eric's machine, 2026-11-07)

First-hand read on Eric's machine, because arxiv is blocked in the cloud. Files are in
`cleverly-references\X92\` (PDFs, `pdftotext -layout` extracts, and the comparator code under
`econml\` and `grf\`). **[derivation]** marks this session's own reasoning, which no source states
and which the PR-5 plan amendment's Opus review must check. Everything else is quoted or
paraphrased from the named locator.

| # | source | version read | published version (not read) |
| --- | --- | --- | --- |
| 1 | Yadlowsky, Fleming, Shah, Brunskill and Wager, "Evaluating treatment prioritization rules via rank-weighted average treatment effects" | arXiv:2111.07966**v2** (28 Nov 2023) | JASA 120(549):38-51 (2025), doi:10.1080/01621459.2024.2393466 |
| 2 | Imai and Li, "Experimental evaluation of individualized treatment rules" | arXiv:1905.05389**v6** (5 May 2021) | JASA 118(541):242-256 (2023), doi:10.1080/01621459.2021.1923511 |
| 3 | Kennedy, Ma, McHugh and Small, "Non-parametric methods for doubly robust estimation of continuous treatment effects" | arXiv:1507.00747**v3** (11 Aug 2016), with its appendix | JRSS-B 79(4):1229-1245 (2017), doi:10.1111/rssb.12212 |
| 4a | van der Laan, Bibaut and Luedtke, "CV-TMLE for nonpathwise differentiable target parameters" | **not read**: chapter 25 of *Targeted Learning in Data Science* (Springer 2018), pp. 455-481, doi:10.1007/978-3-319-65304-4_25. Paywalled; no open copy found (arXiv, Crossref, the publisher page). Only its abstract was read. It is a book chapter, not an Int J Biostat article. | |
| 4b | Bibaut and van der Laan, "Data-adaptive smoothing for optimal-rate estimation of possibly non-regular parameters" (the open paper on the same method, same group, with a CV-TMLE section and the dose-response example) | arXiv:1706.07408**v2** (12 Jul 2017; pdf dated 8 Jan 2018) | none found |
| 5 | EconML `DRTester` (`econml/validate/drtester.py`, `utils.py`, `results.py`) | tag v0.17.0 (latest release; main at 0b45f834) | |
| 6 | grf `rank_average_treatment_effect` (`r-package/grf/R/rank_average_treatment.R`) | master 5bee99b5 | |

The published JASA and JRSS-B texts were not read. Locators below are the arXiv versions', and
section, equation and theorem numbers can move in the journal version (memory note
"preprint-and-published-section-numbers-differ"). Cite the published article with the arXiv
locator and that caveat, or have someone with access confirm the numbers.

## Answers in brief

| question (X92-plan.md 5.1, coordinator brief) | answer | where |
| --- | --- | --- |
| Is the pointwise TOC at a fixed q asymptotically linear with an estimated quantile? | The paper says yes (Example 1 calls it a RATE; Section 8 says "This estimator is a RATE and so the tools for inference as discussed in Section 3 apply"), but **its proof does not cover it**: Term 2 of Theorem 3's proof uses Shorack and Wellner's Theorem 1 under Assumption E, which needs a weight with a continuous derivative on (0, 1), and the fixed-q weight is a step. The result still holds under conditions this session derived (section 1.4) **[derivation]**. | 1: Ex. 1 p.6, Sec 8 p.23, App B.2 pp.28-29 |
| What is the half-sample bootstrap for? | Inference without a closed-form variance. The paper calls Var(ψ) "cumbersome to understand and estimate in closed form"; it contains μ at the quantile (fixed q) or a dμ integral (areas). The half-sample bootstrap is valid from asymptotic linearity alone (Lemma 4, after Chung and Romano 2013); the authors only conjecture that the ordinary bootstrap works. | 1: Sec 3 p.12, Lemma 4, Cor 5 |
| Uniform band in any source? | None in 1 or 2 (pointwise intervals only). EconML has a sup-t multiplier band and **cites no source for it**; it is for the fixed-threshold estimand, and its TOC influence function is off by a term that vanishes only where TOC = 0. Kennedy et al. give no band (uniform consistency is sketched; weak convergence is left to future work). A sup-t over a finite q grid from the same half-sample draws follows from Lemma 4 by Cramér-Wold **[derivation]**. | 5; 1; 3 App. 8 |
| One-sided claim "targeting beats random"? | Paper 1 writes H0: θ_α(S) ≤ 0 but gives the two-sided p-value 2Φ(−\|θ̂\|/σ*), and its tables report two-sided p-values. EconML's `ucb1` is a lower one-sided sup band. No source gives a theorem for a one-sided band. | 1: App A.4 pp.26-27; 5 |
| Route 1 (score fitted on other rows) | The setting of 1 (S "fixed and deterministic … our n samples will only be used to evaluate S", results "conditional on S") and of 2, Section 3 (fixed ITR). | 1: Sec 2 p.5; 2: Sec 3 p.12 |
| Route 2 (declared sample split) | The applied setting of 1 (50/50 split in Secs 5 and 7; cross-trial in Sec 6). The inference is then route 1 on the evaluation half. | 1: Secs 5-7 |
| Cross-fitted estimand (fold average) | Only 2, Section 4: completely randomized experiments, difference-in-means scores, estimand = the learning algorithm's PAPE averaged over training sets, with an exact Neyman variance (Theorems 3, 4, A4-A6). No source covers DR scores or observational data. | 2: Sec 4 |
| Sampling weights, clusters | No theorem in any source (1 and 2 assume iid units). grf implements both: weighted cumulative sums with fractional observations at grid points, and half-sampling of clusters. | 6 |
| Ratio scale | Every source defines the TOC, RATE and PAPE on the difference scale. Nothing for a ratio. | 1, 2 |
| Multi-arm | 1 and 2 are binary-treatment. EconML forms each arm's DR score against the lowest-valued arm (control) and draws one curve per arm. | 5: `utils.calculate_dr_outcomes` |
| Paired comparison of two scores | 1: paired half-sample bootstrap of the AUTOC difference (Sec 7, Criteo) and the comparison use case (Sec 8). grf: both priorities on the same half-samples. 2: PAPD with a conservative variance bound (Thm A3; CV version Thm A6). | 1, 2, 6 |
| Is Kennedy's estimator a TMLE? | **No.** It regresses a doubly robust pseudo-outcome on the dose with a local linear kernel smoother: two steps, no fluctuation of an initial fit. The appendix offers an optional TMLE variant, without its own theory. The CV-TMLE of 4a/4b targets the kernel-smoothed parameter with a least favorable submodel and undersmooths by design, so its interval is for the unsmoothed curve. Section 3.4 sets out the contrast. | 3: Sec 3.2, App 4; 4b: Sec 4 |

## 1. Yadlowsky, Fleming, Shah, Brunskill and Wager (RATE)

### 1.1 Estimands

| item | content | locator |
| --- | --- | --- |
| data | iid (X_i, Y_i, W_i), binary W; potential outcomes; τ(x) = E[Y(1) − Y(0) \| X = x] | Sec 2, eq (2.1) |
| prioritization rule | a fixed score S: X → R; units are treated in decreasing order of S(X_i) | Def 1 |
| TOC | TOC(u; S) := E[Y(1) − Y(0) \| F_S(S(X_i)) ≥ 1 − u] − E[Y(1) − Y(0)], for 0 < u ≤ 1 with F_S⁻¹(u) defined; TOC(1; S) = 0 | Def 2, eq (2.2), p.5 |
| RATE | θ_α(S) = ∫₀¹ α(u) TOC(u; S) du | Def 3 |
| high-vs-others | α a point mass at u: θ(S) = TOC(u; S) | Ex 1 |
| AUTOC | ∫₀¹ TOC(u; S) du (α ≡ 1); also in Zhao et al. (2013) | Ex 2 |
| Qini | QINI(S) = ∫₀¹ u TOC(u; S) du (α(u) = u), equal to the area under the cumulative-gain curve above the random line | Ex 3 |
| AUPEC | 2's budget-thresholded area; with a score threshold s > −∞ it depends on score values, not ranks, so it is **not** a RATE | Ex 4 |
| weighted-ATE form | θ_α(S) = E[w(1 − F_S(S(X_i))) (Y(1) − Y(0))] with w(t) = ∫_t¹ α(u)/u du − ∫₀¹ α(u) du (2.3), under Prop 2's integrability conditions | Prop 2, eqs (2.3)-(2.4) |
| weights | AUTOC: w(t) = −log(t) − 1; Qini: w(t) = (1 − t) − 1/2, i.e. E[(F_S(S) − 1/2) τ] | eq (2.5) |
| centered w ⇒ RATE | any centered w (∫ w = 0) gives a RATE with α(t) = −t w′(1 − t) | eq (2.6), Prop 9 (App A.1) |
| null | if τ is constant, TOC ≡ 0 and every RATE is 0; if E[τ \| S = s] is non-decreasing, TOC ≥ 0 and non-increasing, and RATEs with α ≥ 0 are ≥ 0 | Remark 1 |

Convention check for the plan **[derivation]**: G(q) := q·E[τ \| top q] satisfies G(q) − q·ATE =
q·TOC(q), and ∫₀¹ q·TOC(q) dq is the Qini RATE. The random-targeting line on the gain scale is
q·ATE; on the TOC scale it is 0. This matches X92-plan.md 5.1 and 2's PAPE (section 2.1 below).

### 1.2 Estimators and scores

| item | content | locator |
| --- | --- | --- |
| score condition | Γ_i with E[Γ_i \| X_i] ≈ τ(X_i) | eq (2.7) |
| TOC estimator | TOC^(u; S) = (1/⌊un⌋) Σ_{j=1}^{⌊un⌋} Γ_{i(j)} − (1/n) Σ_i Γ_i, for 1/n ≤ u ≤ 1, ranks by decreasing S | eq (2.8) |
| RATE estimator | θ^_α = (1/n) Σ_j α(j/n) TOC^(j/n; S), for smooth α | eq (2.9) |
| weighted form | θ^_w = (1/n) Σ_j w(j/n) Γ_{i(j)}; general form with w_n (3.1) | eqs (2.10), (3.1) |
| AUTOC empirical weight | w_n(t) = H_n − H_{nt} − 1 (harmonic numbers) | Prop 8 |
| RCT scores | IPW Γ = W Y/π − (1 − W) Y/(1 − π), exact; AIPW (2.11) with known π is exact under cross-fitting | Sec 2.2, eq (2.11) |
| observational scores | AIPW (2.12), oracle (2.13) | eqs (2.12)-(2.13) |
| survival scores | AIPW for absolute risk 1{T ≤ t0} or RMST min{T, t0} under censoring | App A.3, eq (A.3) |
| cross-fitting | K folds; needed for Assumption C | Sec 2.3 end |
| recommendation | AIPW scores over IPW in RCTs and observational studies (Fig 3) | Sec 4 |

Ties (App A.2): ties are broken by averaging over all orderings within a tied set. The TOC becomes
(A.1): (P(S > q_u)/u) E[τ \| S > q_u] + ((1 − P(S > q_u))/u) E[1{S = q_u} τ] − ATE with
q_u = sup{q : F_S(q) ≤ u} (checked against a second text extraction). The estimator (A.2) averages Γ within the tied block that straddles the cut, which is what
grf does (`estimate_rate`: "taking ties into account amounts to using the average DR.scores within
each tied group"). The weighted form replaces w at an atom with its average over the atom. The
asymptotic results assume no ties (Assumption A) and "extend immediately" through randomized
tie-breaking; no separate proof is given.

### 1.3 Asymptotics (Theorem 3) and what it needs

Theorem 3 (p.12, eq (3.2)): under Assumptions A-C, √n(θ^ − θ) = n^{−1/2} Σ ψ_i + o_P(1) with

ψ_i = w(1 − F_S(S(X_i))) (Γ*_i − τ(S(X_i))) + ∫_{S(X_i)}^{∞} w(1 − F_S(q)) dτ(q) − θ,

where τ(q) := E[τ(X) \| S(X) = q] (overloaded notation in the paper) and Γ* is the oracle score.

| assumption | content (paraphrase) | locator |
| --- | --- | --- |
| A (weights) | **no ties**, F_S continuous; w, w_n square-integrable; \|w(t)\| ≤ M (t(1 − t))^{−b}, b < 1; (1/n) Σ (w_n(j/n) − w(1 − F_S(Q_{i(j)})))² → 0 in mean; Σ_j \|w_n(j/n) − w(j/n)\|^p bounded for some p > 2 | p.11 |
| B (data) | Var(Γ* \| X) ≤ C; q ↦ τ(q) of bounded variation; E\|τ(Q)\|^r < ∞ with 1/r + b < 1/2 | p.11 |
| C (nuisance) | random K-fold partition with scores independent within a fold given the other folds; √n bias of the weighted score error → 0; moment bounds. Satisfied by IPW with known propensity, or cross-fitted AIPW with ‖ê − e‖·max‖μ̂_w − μ_w‖ = o_P(n^{−1/2}) and overlap | p.11 |
| D, E (used in the proof) | Shorack-Wellner Assumptions 1 and 2′: E(a) "w has a continuous derivative on (0, 1)" with \|w′(1 − t)\| ≤ B(t)/(t(1 − t)) | App B.2 p.28 |

Inference (Sec 3, Lemma 4, Corollary 5, App A.4): CI θ^ ± z_{1−α/2} σ*, σ* the standard deviation
of half-sample estimates (n/2 drawn without replacement). No rescaling: √n(θ~ − θ^) has the same
limit as √n(θ^ − θ) (Lemma 4), so the SD of the half-sample estimates estimates the SE of θ^.
Lemma 4's proof (App B.3) "binomializes" the half-sample into Rademacher multipliers and applies
the multiplier CLT (van der Vaart and Wellner Lemma 2.9.5). The applications use 10,000 half-samples
(Sec 5). Lemma 6: uniformly continuous, square-integrable w ≥ 0 satisfies A's convergence condition,
so the Qini is √n-consistent and asymptotically linear (Cor 7). Prop 8: the AUTOC's weight
satisfies A, though it is not uniformly continuous.

### 1.4 The pointwise TOC with an estimated quantile

The fixed-q TOC is a RATE with weight w(t) = 1{t ≤ q}/q − 1 in the weighted form. That weight is a
step, so Assumption E fails. Lemma 6 (uniform continuity) does not apply either. Theorem 3's
statement lists only A-C, and the text applies it to high-vs-others (Section 8), but the proof's
Term 2 needs E. The paper's proof does not cover the fixed-q TOC.

**[derivation]** The influence function Theorem 3 would give, with s_q := F_S⁻¹(1 − q) and
μ(s) := E[τ(X) \| S = s]:

ψ = 1{S ≥ s_q} Γ/q − E[τ \| S ≥ s_q] − μ(s_q)(1{S ≥ s_q} − q)/q − (Γ − ATE),

which has mean zero and equals Theorem 3's ψ with the step weight plugged in.

The middle term is the quantile-estimation term X92-plan.md 5.1 states. Standard L-statistic and
quantile theory gives the same expansion for a step weight (Stigler 1974 for trimmed-type
L-statistics; the quantile delta method, van der Vaart 1998 ch. 21) when: F_S is continuous with no
atom at s_q and strictly increasing near s_q (a unique quantile), μ is continuous at s_q, and the
scores meet Assumption C. These are the conditions under which the curve point is asymptotically
linear, which is all Lemma 4 needs. With an atom at s_q (ties at the cut) the tie-averaged estimand
(A.1) is still well defined, but this session has not derived its expansion; the PR-5 review must.

Why not a plug-in Wald interval at fixed q: the variance contains μ(s_q), a regression of τ on S at
one point, which needs a smoother and a tuning choice. The half-sample bootstrap avoids it.

### 1.5 Bands, tests and paired comparisons

- No uniform band anywhere in the paper. TOC curves (Fig 4) are point curves; tables report RATEs
  with half-sample intervals and two-sided p-values.
- **[derivation]** A sup-t band over a finite grid q_1 < … < q_K < 1: if each grid point is
  asymptotically linear (1.4), the vector is jointly asymptotically linear, and Lemma 4 applies to
  every linear combination, so by Cramér-Wold the half-sample distribution of the vector converges
  to the same Gaussian limit. The sup over grid points of \|θ~_k − θ^_k\|/σ*_k then has a consistent
  quantile when every limiting variance is positive. That excludes q = 1 (TOC ≡ 0, zero variance)
  and any q whose variance is zero under the law. This licenses a grid-only band; nothing here
  licenses a band over continuous q.
- Test (App A.4): H0: θ_α(S) ≤ 0, but the p-value given is two-sided, 2Φ(−\|θ^\|/σ*). A one-sided
  test would be 1 − Φ(θ^/σ*) **[derivation]**. The paper notes that θ = 0 can mean no
  heterogeneity or a score unrelated to it, and points to Ding et al. (2016) for a test of
  heterogeneity itself.
- Paired comparison: Sec 7 (Criteo) reports the AUTOC difference of two rules with a paired
  half-sample interval ("paired bootstrapping is more precise and detects a significant contrast"),
  and Sec 8 lists comparing two rules as a use case. grf computes both rules on the same half-sample
  indices and takes the SD of the per-draw differences (`rank_average_treatment.R`, the
  `boot_grf` call with two priority columns).
- Metric choice (Sec 4, Sec 8, Fig 5): AUTOC has more power when a small fraction has large
  effects; Qini when effects are spread. The authors recommend starting with AUTOC.

### 1.6 grf's implementation (comparator facts)

From `rank_average_treatment.R` at master 5bee99b5: default grid `q = seq(0.1, 1, by = 0.1)`;
`R = 200` half-samples by default; `half.sample = TRUE` draws floor(n_clusters/2) **clusters**
without replacement (`boot_grf`); the DR scores are computed once and not refit inside the
bootstrap, but ranks and the quantile are recomputed in each half-sample; sample weights enter as
weighted cumulative sums with a fractional observation at each grid point
(`estimate_rate`); the RATE is the weighted mean of the TOC over j/n (AUTOC) or with cumulative
weight (QINI); std.err is the SD of the half-sample draws. The cluster and weight handling has no
theorem in the paper.

## 2. Imai and Li (PAPE, PAPD, AUPEC)

Setting: completely randomized experiment, n1 of n treated (Assumption 3), iid sampling from a
super-population (Assumption 2), no interference (Assumption 1). Inference is Neyman repeated
sampling: an exact finite-sample variance and a bias bound, no CLT and no asymptotics (Yadlowsky
et al. note this, p.5). Estimators are difference-in-means; there is no covariate adjustment, no
DR score and no observational setting. Paper 1 extends the PAPE/Qini to DR scores.

### 2.1 Estimands

| item | content | locator |
| --- | --- | --- |
| ITR | f: X → {0, 1}; from a score, f(X, c) = 1{s(X) > c}; s assumed bijective (no ties) | Sec 2.1, 2.3 |
| PAPE (no budget) | τ_f = E{Y(f(X)) − p_f Y(1) − (1 − p_f) Y(0)}, p_f = Pr(f(X) = 1); WLOG ATE > 0 | eq (2) |
| budget threshold | c_p(f) = inf{c : Pr(f(X, c) = 1) ≤ p}, the population quantile | Sec 2.3 |
| PAPE (budget p) | τ_fp = E{Y(f(X, c_p(f))) − p Y(1) − (1 − p) Y(0)} | eq (3) |
| PAPD | Δ_p(f, g) = τ_fp − τ_gp = E{Y(f(X, c_p(f))) − Y(g(X, c_p(g)))} | eq (5) |
| AUPEC | Γ_f = ∫₀^{p_f} E{Y(f(X, c_p(f)))} dp + (1 − p_f) E{Y(f(X, c*))} − E(Y(0) + Y(1))/2, c* a minimum score for treatment | eq (6) |
| Qini link | with c* = −∞ and p_f = 1 the AUPEC equals the Qini coefficient up to the factor n | Sec 2.4 |
| normalized AUPEC | shift by E Y(0) and divide by the ATE; in [0, 1] | Sec 2.4 |

**[derivation]** τ_fp = p·(E[τ \| top p] − ATE) = p·TOC(p) = G(p) − p·ATE, so the PAPE curve is the
plan's cumulative gain above the random line, and with c* = −∞ the AUPEC is the Qini RATE of 1.

### 2.2 Estimators and variances (fixed ITR, Section 3)

| item | content | locator |
| --- | --- | --- |
| PAPE estimator | eq (7), with the sample threshold ĉ_p(f) = inf{c : Σ f(X_i, c) ≤ np} | eq (7) |
| Theorem 1 | bias bound via incomplete beta functions, involving max of E(τ \| s(X) = c) near c_p; exact variance V = E(S²_fp1)/n1 + E(S²_fp0)/n0 + [⌊np⌋(n − ⌊np⌋)/(n²(n − 1))] {(2p − 1) κ_f1(p)² − 2p κ_f1(p) κ_f0(p)}; the last term "accounts for the variance due to estimating c_p(f)"; κ_ft(p) = E(τ \| f(X, ĉ_p) = t) | Thm 1, p.13 |
| bias estimate | needs continuity of the CATE in the score (E(τ \| s(X) = c) continuous in c) or a known bound | p.13 |
| PAPD estimator | eq (8); Theorem A3: bias bound and exact variance, estimated with a conservative bound because Pr(f = g = 1) has no usable identity | eq (8), Thm A3 (App A.3) |
| AUPEC estimator | eq (9); Theorem 2: bias bound (zero bias when c* = −∞, the Qini case) and exact variance with sums over z and a Binomial(n, p_f) term, estimated by plug-in (10) with Monte Carlo over Z | eq (9), Thm 2, eq (10) |
| normalized AUPEC | eq (11), variance by a Taylor expansion of the ratio | eq (11) |

Intervals in the paper are pointwise: Figure 3 draws the PAPE over the budget "with the pointwise
95% confidence intervals". No uniform band and no one-sided procedure.

### 2.3 Cross-validated evaluation of an estimated ITR (Section 4)

- Estimands are of the **learning algorithm**, not of one fitted rule: f̄_Fp(x) =
  Pr{f̂_Ztr(X, c_p(f̂_Ztr)) = 1 \| X = x}, averaged over training sets; PAPE τ_Fp; PAPD (12); AUPEC
  (13). "This evaluation metric corresponds to neither that of a specific ITR estimated from the
  whole experimental data set nor its expectation."
- Algorithm 1: K folds, fit on K − 1, evaluate on the held-out fold, average (eqs (14), (15), (17)).
- Theorem 3 (CV PAPE) and Theorem 4 (CV AUPEC): bias bounds and exact variances that subtract
  ((K − 1)/K) E(S²_F), the across-fold variance of the fold estimates. CV PAPD: Theorem A6 (App A.7).
  No budget: Theorems A4, A5 (App A.5).
- This is the only source for a cross-fitted, fold-averaged targeting estimand, and only for a
  completely randomized trial with difference-in-means. **[derivation]** It does not carry over to
  DR scores from estimated nuisances: the exact-variance argument rests on complete randomization.

## 3. Kennedy, Ma, McHugh and Small (smooth dose-response curve)

### 3.1 Estimand, identification and estimator

| item | content | locator |
| --- | --- | --- |
| data | Z = (L, A, Y), continuous A with compact support | Sec 2.1 |
| estimand | θ(a) = E(Y^a), identified as E{μ(L, a)} with μ(l, a) = E(Y \| L = l, A = a) | Sec 2.2 |
| assumptions | consistency (A1); positivity π(a \| l) ≥ π_min > 0 for all l (A2), conditional density of A; ignorability (A3) | Sec 2.2 |
| pathwise differentiability | θ(a) is not pathwise differentiable without parametric assumptions; no √n estimator | Sec 3.1 |
| doubly robust mapping | ξ(Z; π, μ) = {Y − μ(L, A)}/{π(A \| L)/ϖ(A)} + ∫ μ(l, A) dP(l), ϖ(a) = ∫ π(a \| l) dP(l); E{ξ \| A = a} = θ(a) if π or μ is correct | Thm 1, Sec 3.1 |
| Theorem 1 | the EIF of ψ = ∫∫ μ(l, a) ϖ(a) dP(l) da (eq (2)) is ξ − ψ + ∫ {μ(L, a) − ∫ μ(l, a) dP(l)} ϖ(a) da | Thm 1, eq (2) |
| estimator | two steps: (1) estimate π, μ (any learner); (2) local linear kernel regression of ξ^ on A: θ^_h(a) = g_ha(a)ᵀ β^_h(a), β^_h(a) = argmin P_n[K_ha(A){ξ^ − g_ha(A)ᵀβ}²], g_ha(t) = (1, (t − a)/h)ᵀ | Sec 3.2, eq (3) |
| other second steps | any nonparametric regression (splines, Super Learner) is allowed in principle; theory is for the kernel | Sec 3.2 |

### 3.2 Rate, normality and the interval

- **Theorem 2** (consistency and rate, p.6): at an interior a, with (a) π̄ = π or μ̄ = μ, (b) h → 0
  and nh³ → ∞, (c) K a continuous symmetric density on [−1, 1], (d) θ twice continuously
  differentiable and the needed densities continuous, (e) nuisance estimators in uniformly bounded
  classes with finite uniform entropy integrals (and 1/π^ bounded):
  \|θ^_h(a) − θ(a)\| = O_P(1/√(nh) + h² + r_n(a) s_n(a)), r_n and s_n the local sup-norm rates of
  π^ and μ^ near a. h ∼ n^{−1/5} gives the optimal n^{−2/5}.
- **Theorem 3** (asymptotic normality, p.8): adds (f) r_n(a) s_n(a) = o_P(1/√(nh)). Then
  √(nh){θ^_h(a) − θ(a) + b_h(a)} → N(0, σ²(a) ∫K²/ϖ(a)), with b_h(a) = θ″(a)(h²/2)∫u²K(u)du + o(h²)
  and σ²(a) = E[ {τ²(L, a) + (μ̄(L, a) − μ(L, a))²} / ({π̄(a \| L)/ϖ̄(a)}² / {π(a \| L)/ϖ(a)}) ]
  − {θ(a) − m̄(a)}², with τ²(l, a) = var(Y \| L = l, A = a), ϖ(a) = E π(a \| L), m(a) = E μ(L, a); bars
  mark the nuisance limits (the bars are lost in text extraction; check them in the PDF). The text refers to this rate condition as "condition (g)", a typo for (f).
  With h ∼ n^{−1/5}, local nuisance rates of o(n^{−1/5}) suffice (versus o(n^{−1/4}) for √n
  problems).
- **Interval, and undersmoothing.** The estimator is centered at the smoothed curve
  θ_h(a) = θ(a) + b_h(a), with bias O(h²) of the same order as its SE at the MSE-optimal
  h ∼ n^{−1/5}. Undersmoothing (nh⁵ → 0) would make the bias negligible, but "there is little
  guidance about how to actually undersmooth in practice, so it is mostly a technical device". The
  paper instead follows Wasserman (2006): the pointwise Wald interval θ^_h(a) ± 1.96 σ^/√n
  **covers the smoothed parameter θ_h(a), not θ(a)**. σ^² is the (1, 1) element of the sandwich
  P_n{φ^_ha(Z)²} with the estimated influence function of θ_h(a) given after Theorem 3 (p.9), which
  includes a term ∫ g_ha(t) K_ha(t){μ^(L, t) − m^(t)} ϖ^(t) dt for the estimated marginals. So: the
  pointwise interval is **not** valid for θ(a) without undersmoothing; it is valid for θ_h(a).
- **Bandwidth** (Sec 3.5): leave-one-out CV treating ξ^ as known,
  h^_opt = argmin_{h∈H} Σ_i {(ξ^(Z_i) − θ^_h(A_i)) / (1 − Ŵ_h(A_i))}², Ŵ_h the hat-matrix diagonal
  (after Härdle et al. 1988; unnumbered display). Alternatives: estimate nuisances on one half and
  run LOOCV on the other, or k-fold CV of the whole procedure (van der Laan and Dudoit 2003). The
  simulation searches H = [0.01, 50] numerically (Sec 4). LOOCV targets MSE, so it does not
  undersmooth.
- **Uniform statements**: App 8 sketches sup_a \|θ^_h − θ\| = O_P(√(log n/(nh)) + h² + r_n s_n) and
  leaves weak convergence to a Gaussian process, and hence bands, to future work.
- **Bounds on Y**: θ^_h can leave the outcome range under near-positivity violations; App 4 gives a
  TMLE variant and two simpler fixes (an expit link in the local fit, or projection onto the range).

### 3.3 The appendix TMLE variant (App 4)

Fit π^, μ^; fit a logistic regression of Y on the clever covariate
ĉ_ha(L, A) = g_ha(A) K_ha(A) / {π^(A \| L)/ϖ^(A)} with offset logit μ^(L, A) and no intercept,
which solves P_n[ĉ_ha {Y − expit(logit μ^ + ε^ᵀ ĉ_ha)}] = 0; set μ^*_ha = expit(logit μ^ + ε^ᵀ ĉ_ha);
then θ^_h(a) = g_ha(a)ᵀ P_n{g_ha K_ha g_haᵀ}⁻¹ P_n{g_ha K_ha m^*_ha(A)} with m^*_ha(t) = P_n μ^*_ha(L, t).
It is fitted separately for each a. The paper gives no theorem for it; it is offered for
finite-sample stability when Y is bounded.

## 4. CV-TMLE for a kernel-smoothed dose-response curve

### 4.1 What was read

The requested source (4a, the 2018 book chapter by van der Laan, Bibaut and Luedtke) is paywalled
and was not read. Its abstract confirms the topic: TMLE for nonpathwise differentiable targets
(density or regression curve at a point) with a smoothing level that adapts to unknown smoothness.
The open paper 4b (Bibaut and van der Laan, arXiv:1706.07408v2) develops the same method, including
a CV-TMLE (its Section 4) and the dose-response example, and is read below. The chapter's own
equation and theorem numbers are therefore **not available**; X93's plan must either get the chapter
(a library copy) or cite 4b.

### 4.2 Estimand and approximating family (4b)

| item | content | locator |
| --- | --- | --- |
| target | Ψ_{a0}(P) = E_P E_P[Y \| A = a0, W] at a fixed dose a0 ∈ [0, 1]; not pathwise differentiable | Ex 3, Secs 1.1-1.2 |
| known treatment mechanism | "We assume that g0 is known here too" (Ex 3); Section 5.3 keeps it | Ex 3, Sec 5.3 |
| smoothed family | Ψ_{a0,h}(P) = ∫ K_{h,a0}(a) Ψ_a(P) da, K_{h,a0}(a) = h⁻¹K((a − a0)/h): the kernel-smoothed curve, pathwise differentiable for each h > 0 | Sec 1.3, Sec 5.3 |
| canonical gradient | D_h(P) = K_{h,a0}(A)/g0(A \| W) (Y − Q̄(A, W)) + ∫ K_{h,a0}(a) Q̄(a, W) da − Ψ_{a0,h}(P); Var D_h ≤ C h⁻¹ | Sec 1.3, Ex 3 |
| expansion | Ψ_h(P) − Ψ_h(P0) = −P0 D_h(P) + R_h(P, P0) (eq (1)); for this linear parameter with g0 known, R = 0 | eq (1), Sec 5.3 |

This is a different parameter from Kennedy's local linear θ_h(a): Kennedy smooths by local linear
regression on A of the pseudo-outcome; 4b smooths the curve itself with a kernel, which has a
canonical gradient for fixed h **[derivation from the two definitions]**.

### 4.3 Estimator, bandwidth and inference (4b)

- **Sample split** (Sec 2.1): three subsamples S1, S2, S3 (proportions p1, p2 − p1, 1 − p2). S1
  and S2 estimate the bias and variance rates; S2 fits P^_2; S3 evaluates.
4b writes the smoothing level (the bandwidth) as δ and the undersmoothing increment as ε; this
section keeps those symbols.

- **Bandwidth selection** (Sec 2.2, eqs (2)-(4)): Assumption A1 models σ0(δ) ≈ C_σ δ^{−γ0},
  σ0′(δ) ≈ C_σ′ δ^{−ν0} and b0′(δ) ≈ C_b′ δ^{β0−1}. The exponents and constants are estimated from
  cross-validated one-step estimates along two slowly vanishing sequences δ~_{1,n}, δ~_{2,n}, with
  finite differences at gap Δ_n = (l2,n − l1,n)^{−1/4}. The estimated MSE-optimal rate is
  r^_n = 1/(2β^_n − 1 + γ^_n − ν^_n) (target r0 = (2β0 − 1 + γ0 − ν0)^{−1}) and the level is
  C^_n (l3,n − l2,n)^{−r^_n}.
- **Undersmoothing by design**: the estimate uses δ^_{ε,n} = C^_n (l3,n − l2,n)^{−r^_n − ε}, "a slightly
  faster-than-optimal smoothing rate … to make bias vanish relatively to standard error" (end of
  Sec 2.2; the bias step is eqs (8)-(9) in Theorem 1's proof).
- **Theorem 1** (one-step, eq (5)): under A1-A7,
  {C_σ,n (δ^_{ε,n})^{−γ^_n} (l3,n − l2,n)^{−1/2}}⁻¹ (Ψ_n(δ^_{ε,n}) − Ψ(P0)) → N(0, 1), centered at
  the **unsmoothed** Ψ(P0). The Wald interval Ψ_n ± q_{1−α/2} C_σ,n (l3,n − l2,n)^{−1/2 + (r^_n + ε)γ^_n}
  has asymptotic coverage 1 − α for Ψ(P0) (Sec 3.2, "Confidence intervals").
- **Theorem 2** (MSE, Sec 3.3): under A1-A8 the δ-estimator's MSE is within a factor of the
  oracle's; ε = 0 is rate-optimal. An alternative interval centered at the ε = 0 estimate with the
  ε-width has coverage tending to one (conservative).
- **Rate** (Sec 6): if a ↦ Ψ_a is J times differentiable at a0 and K is orthogonal to
  polynomials of degree ≤ J − 1, h_n ∼ n^{−1/(2J+1)}; twice differentiable with a second-order
  kernel gives n^{−1/5}. The estimator's rate is slightly slower than the optimal one because of
  the ε-undersmoothing. The selector adapts to the local smoothness at a0 (the cusp simulation), which
  the paper argues Kennedy's global LOOCV does not.
- **CV-TMLE** (Sec 4, Theorem 3): V-fold splits B_n; initial fit on training; one-dimensional
  universal least favorable submodel through it; ε_n maximizes the cross-validated log-likelihood
  over validation folds, which solves E_{B_n} P¹_{n,B_n} D_h(P*_{n,B_n}) = 0; estimate
  Ψ^{CV-TMLE} = E_{B_n} Ψ_{δ^}(P*_{n,B_n}). Theorem 3: asymptotically normal with the same scaling
  under A1-A4 and A9-A12; the authors **conjecture** (do not prove) that A9 and A12 hold for kernel
  smoothing. The simulations (Sec 6) include the TMLE alongside one-step estimators.
- **Dose example** (Sec 5.3, Corollary 4): with g0 known, positivity ‖1/g0‖_∞ < ∞, and Q̄^_n
  uniformly consistent at a polynomial rate, A2-A8 hold, and A1 is assumed.
- **Band**: none. Inference is at one fixed a0.

### 4.4 The contrast Eric asked about

| | Kennedy et al. 2017 | CV-TMLE (4b, and the 4a chapter by title and abstract) |
| --- | --- | --- |
| kind of estimator | two-step pseudo-outcome regression (a "DR-learner" style smoother); **not a TMLE** | targeted: fluctuates an initial outcome fit along a least favorable submodel, cross-validated |
| parameter smoothed | local linear regression of ξ on A | kernel-weighted integral of the curve, pathwise differentiable for fixed h |
| treatment mechanism | estimated (doubly robust: π or μ) | known g0 in 4b's dose example; estimated g is not covered there |
| bandwidth | LOOCV on the pseudo-outcome, MSE-optimal (global) | estimated MSE-optimal rate at a0, then undersmoothed by ε (local) |
| what the interval covers | the smoothed θ_h(a) | the unsmoothed Ψ_{a0}(P0) |
| undersmoothing | not used (called "mostly a technical device") | built in |
| curve or point | the whole curve at once; pointwise intervals | one point a0 per fit |
| bounds on Y | can leave the range; App 4 TMLE variant fixes it | respected (substitution estimator) |
| theory gaps | no band; TMLE variant has no theorem | CV-TMLE theorem rests on conjectured A9, A12; known g0 in the worked example |

## 5. EconML DRTester (comparator, and the uniform-band question)

From `econml/validate` at v0.17.0:

- **No citation for the band.** The class docstring cites Chernozhukov et al. (2022, BLP;
  arXiv:1712.04802), Dwivedi et al. (2020, calibration; arXiv:2008.10109) and Radcliffe (2007,
  Qini). `calc_uplift` (`utils.py`) computes the band with no reference. Its construction is a
  Gaussian multiplier bootstrap of the studentized influence-function matrix: `mboot =
  (toc_psi / toc_std) @ N(0,1)[n × B] / n`, two-sided critical value = 95th percentile of
  max_k \|mboot_k\| (`ucb2`), one-sided = \|5th percentile of min_k mboot_k\| (`ucb1`, drawn as a
  lower error bar only in `results.plot_uplift`). That is the sup-t multiplier bootstrap of
  Chernozhukov, Chetverikov and Kato type, **but EconML does not say so**; the attribution is this
  session's.
- **Estimand is fixed-threshold.** Thresholds are percentiles of the **training** CATE predictions
  (`qs = np.percentile(cate_preds_train, percentiles)`); on validation the group is
  `qs[it] <= cate_preds_val`, whose share `group_prob` is estimated, not equal to q. The x axis
  labels the curve "Percentage treated" = 100 − percentile regardless. Default `percentiles =
  np.linspace(5, 95, 50)` (the docstring says "intervals of 5%", which does not match).
- **Influence functions** **[derivation]**. For θ = E[Γ \| S ≥ c] − ATE with p = P(S ≥ c) estimated,
  the IF is 1{S ≥ c}(Γ − μ_c)/p − (Γ − ATE), μ_c = E[Γ \| S ≥ c]. EconML uses
  (Γ − ATE)(1{S ≥ c}/p − 1) − θ, which differs from it by θ·(1{S ≥ c}/p − 1): correct when TOC = 0
  (the null), wrong away from it. Its Qini IF, (Γ − ATE)(1{S ≥ c} − p) − θ, is correct for the
  fixed-threshold Qini. Neither includes a quantile term, consistent with fixed thresholds. A
  comparison against EconML must match its threshold rule and either reproduce or report the TOC
  SE difference.
- **Areas**: a left Riemann sum over the percentile grid, `coeff = Σ toc[:-1]·diff(percentiles)/100`,
  SE from the summed IF.
- **DR scores**: AIPW per arm against the lowest-valued arm, with propensities clipped at 0.01
  (`calculate_dr_outcomes`); nuisances are cross-fitted on the validation sample.
- **Calibration plot**: groups by quantiles of out-of-sample predictions, GATE with intervals
  against the mean prediction, calibration R² = 1 − Cal_G/Cal_O (class docstring).

## 6. What this licenses for X92 PR-5 and X93 (for the plan amendments)

| item | licensed by | status |
| --- | --- | --- |
| TOC(q), G(q) − q·ATE, AUTOC, Qini on the difference scale, routes 1 and 2 | 1 (Defs 2-3, eqs (2.8)-(2.9)), 2 (eqs (3), (6)) | published |
| tie rule: average Γ within the straddling tied block | 1 App A.2 (A.1)-(A.2); grf | published, no proof with ties |
| half-sample bootstrap SEs for AUTOC and Qini | 1 Thm 3, Lemma 4, Cor 5, Cor 7, Prop 8 | published |
| half-sample SEs at fixed q | 1 asserts; proof gap at Assumption E; conditions in 1.4 | **[derivation]**, needs Opus review |
| sup-t band over a finite q grid from the same draws, q = 1 excluded | Lemma 4 + Cramér-Wold | **[derivation]**, needs Opus review |
| paired differences of curves and areas | 1 Sec 7; grf | published (areas); curve points as above |
| cross-fitted fold-average estimand | 2 Sec 4, RCT difference-in-means only | not for DR scores; refuse |
| sampling weights, clusters | grf code only | no theorem; label experimental or refuse |
| ratio scales, one-sided bands | none | refuse ratio; one-sided only as **[derivation]** |
| X93 Kennedy interval | covers θ_h(a) without undersmoothing | published (Thm 3, p.8-9) |
| X93 CV-TMLE interval for θ(a0) | 4b Thm 1 (one-step), Thm 3 (CV-TMLE, conjectured A9/A12), known g0 | published with gaps; 4a unread |
