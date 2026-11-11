# X97 source read: cross-validated selection of CATE learners (local research session, 2026-11-11)

First-hand read on Eric's machine for `research-brief.md` (plans main, after PR #547). Files are in
`cleverly-references\X97\` (PDFs and `pdftotext -layout` extracts). **[derivation]** marks this
session's own reasoning, never a source's claim. "Not read" means exactly that.

## Verdict (answers first)

**Short answer for part C.** One published statement does cover cross-validated selection from a
finite library with an *estimated, loss-indexed nuisance*: van der Laan and Dudoit (2003),
UC Berkeley Div. Biostat. WP 130, Theorems 1 and 2. It is a working paper and was never published
with the nuisance in a journal. The published siblings (van der Vaart, Dudoit and van der Laan 2006;
the epsilon-net paper) are nuisance-free, and Nie and Wager (2021, §3) say so in print. WP 130's
worked bound for a doubly robust loss (Corollary 8) is for the counterfactual-mean predictor
`E(Y_a | V)`, not for the CATE pseudo-outcome loss, and it is a crude bound. Nothing covers the EP
risk. Nothing gives an interval for the selected learner. The empirical record is mixed: the best
selectors still land far from the oracle choice, and they fail in named regimes. **My reading: the
one-step (DR) selector can be shipped only as a labelled, non-inferential utility with the
conditions below; the EP selector has no source theorem and should not ship as theory-backed.**
Eric's drop condition ("the method proves unreliable") is not met for the DR selector as a utility
and is met for any claim of an interval or oracle guarantee on the selected CATE.

**Q1. Is there an oracle inequality for a CV selector with an estimated nuisance in the loss?**
Yes, in WP 130 only.
- **Theorem 1** (WP 130 pp. 21-23, quadratic losses; Theorem 2 pp. 33-35, general losses). Setting:
  loss `L(O, ψ | η)`, library `ψ_k(· | P_n)`, `k = 1..K(n)`, `η_n` fitted **on the training split**
  together with the candidates, validation risk computed on the held-out split, split fraction `p`
  fixed. The selector `k̂` minimises the split-averaged validation risk. The benchmark `k̃` is the
  selector that knows `P_0`, at training size `n(1-p)`.
- **Conditions.** A1: the limit `η_0` of `η_n` lies in `Γ(P_0)`, the set of nuisance values that still
  make `ψ_0` the risk minimiser (for a doubly robust loss, "either `g` or `Q` correct"; it need not be
  the truth). A2: bounded loss difference. A3 (Theorem 1 only): `Var(L) ≤ M_2 · E(L)`. Library size
  enters as `log K(n)`; K may grow (Luedtke and van der Laan use polynomial K).
- **Extra term from the estimated nuisance** (Theorem 1, display (10) and "Asymptotic Implication",
  p. 23). With `r_1(n) = E∫(L*_{η_n} − L*)(ψ_k̄) dP_0 / sqrt(E∫L*(ψ_k̄) dP_0)`,
  `r_2(n) = E max_k sqrt(∫(L*_{η_n} − L*)²(ψ_k) dP_0)` and `r̃(n) = sqrt(E d̃)` (the benchmark's root
  excess risk):
  `E d(ψ_k̂) ≤ (1+2δ) E d(ψ_k̃) + O(H(n))`, `H(n) = max(log K/(np), log K · r_2/(np)^0.5, r_1², r_1 r̃,
  r_1^1.5 r̃^0.5, sqrt(log K) r_1/(np)^0.5, sqrt(log K · r_2^0.5) r_1/(np)^0.25)`.
  So the nuisance enters as **r_1 squared plus cross terms**, where `r_1` is the nuisance-induced bias
  of the risk difference scaled by the root excess risk. Asymptotic equivalence (ratio → 1) needs
  `max(r_1², log K · r_2²) = o(r̃²)` (p. 24), i.e. the nuisance term must be smaller than the best
  candidate's own error.
- **Is `r_1` a product of two nuisance errors?** The paper does not show it. For the doubly robust
  counterfactual-predictor loss, Corollary 8 (pp. 50-52) bounds `r_1 ≤ 4 C_0 sqrt(E∫ h*_n² / g_0 dP)`
  with `h*_n` **linear in `(g_n − g_1)` and in `(dF_n − dF_1)`** (absolute deviations from the
  estimators' *limits*). That is a sum-of-squares form, not a product, and it does not use the
  double-robust cancellation. **[derivation]** If `r_1` were computed exactly for a DR loss, the bias
  of the risk difference would be a product `‖g_n − g_0‖ ‖Q_n − Q_0‖ ‖ψ − ψ_0‖`, giving `r_1` a
  product form and `r_1²` fourth-order, which is what Foster and Syrgkanis (item 6) prove for a
  single split. WP 130 does not do this step.
- **Which risk does the guarantee concern?** Excess risk of the candidate fitted on `n(1-p)`
  observations. For the full-sample refit, Corollary 1 (pp. 38-39) needs `p_n → 0` and a regularity
  condition (22). With fixed `p` (5- or 10-fold) the statement is about the training-size oracle.

**Q2. Which losses, and must nuisances be fitted separately from the candidates?**
- WP 130 proves the statement for any loss that satisfies A1-A3 and works out `r_1, r_2` for:
  weighted multivariate squared error with an estimated weight matrix (Corollary 7, Lemmas 9-10), and
  the **DR-mapped counterfactual-predictor loss** (Corollary 8). It lists IPCW and DR censored-data
  losses in §9 (Theorems 3-4, **not read in detail**). **It never works out the CATE pseudo-outcome
  loss `(τ̂(V) − φ(O; η))²`** (the R-loss and the EP plug-in loss are also absent). **[derivation]**
  Theorem 1 would apply to them once A1-A3 and `r_1, r_2` are verified; that verification is the gap.
- Luedtke and van der Laan (2016): Theorem 2 (§3.1, manuscript pp. 9-10) is the same inequality, **stated
  for a loss that "relies on g_0" (known)**, as "a special case of Corollary 3.2 in van der Laan,
  Dudoit and van der Vaart [9]" (the epsilon-net paper). For unknown `g` they use `g_{n,u}` fitted on
  training fold `u` (display (6)) and say the rate "will be upper bounded by the rate at which `g`
  converges" (IPCW) and "by a product of the rate of ... the treatment/censoring mechanism estimate
  and the outcome regression estimate" (DR) (§4, p. 13); the DR "oracle inequalities ... are
  straightforward extensions" (§3.1), with no theorem. §3.2 states that reusing a full-sample nuisance
  estimate in every fold "invalidates the oracle inequality and necessitates empirical process
  conditions on the candidates".
- So yes: the nuisance must be fitted on the training split with the candidates (WP 130) and not on
  data that includes the validation fold. **van der Laan, Carone and Luedtke (item 4) violate this on
  purpose:** their Algorithm 4 fits the cross-fitted nuisances once on the whole sample and says
  "there is some data leakage across the training folds" (§4, p. 20); re-estimation per training fold
  is offered as a costly alternative.

**Q3. Arbitrary learners or only ERMs?** WP 130 Theorems 1-2 and van der Vaart et al. (2006) Theorem 2.3
treat *any* estimators `ψ_k(· | P_n)` with bounded range; no ERM, no complexity condition on the
candidates. Foster and Syrgkanis (item 6), Nie and Wager (item 5) and the EP papers' theorems are for
ERM, penalised ERM over an RKHS, or aggregation, with a black-box guarantee assumed at fixed nuisance.
The Luedtke and van der Laan simulations (Table 1) use GLMs, GAM, MARS, a neural network and stepwise regressions as candidates, in an RCT with known treatment mechanism, so they do not exercise an estimated nuisance.

**Q4. An interval for the risk of the selected learner or for the selected CATE?** None. WP 130 §10.1
(pp. 68-69) only sketches a Wald interval for the *conditional risk* `θ̃_{n(1-p)}` of a candidate,
"suppose that we can establish a first order linear expansion", and says the expansion is proved
(Dudoit and van der Laan 2003) only for losses without a nuisance. It is an interval for the
estimator fitted on `n(1-p)`, valid for the full-sample estimator only if the difference is second
order. No source gives a band for a selected CATE curve. Alaa and van der Schaar (item 11) give a
√n-efficient estimator of the risk of a **fixed** model (Theorem 1, needing a separate fitting
sample and a minimax-optimal plug-in), not of a selected one. Interval methods for cross-validated
test error (Bayle et al. 2020, Dudoit and van der Laan 2005 *Statistical Methodology* 2(2)) are
out of scope and **not read**.

**Q5. Empirical record.** Summary by source; details in sections 8-12.
- Selectors using a pseudo-outcome (R or DR) usually beat factual (outcome-prediction) selection but
  not always; none picks the oracle model reliably. In Mahajan et al. the best single-level metric
  (DR T-score, TMLE T-score) is still about **56% above** the PEHE of the best candidate on the 75
  ACIC 2016 datasets (normalised PEHE 0.56), and **R-score is 4.0** there.
- Failure modes named in the sources: complex true effect with small n (factual selection is better
  than any surrogate, Curth and van der Schaar Q&A); weak heterogeneity or small effect relative to
  prognostic signal (R/DR pseudo-outcome helps, Curth and van der Schaar); limited overlap with
  small samples (pseudo-outcome selectors underperform on IHDP, Curth and van der Schaar App. E;
  propensity clipping needed, Mahajan et al. §5.2.1); **congeniality bias**, where a surrogate
  favours learners that resemble its nuisance (plug-in surrogates worst, pseudo-outcome least,
  Curth and van der Schaar Fig. 4); Qini and value-type criteria can fail badly (Mahajan Table 1).
- Schuler et al.: R-loss selector best in 9 of 16 designs for test PEHE, but outcome-prediction risk
  wins 6 of 16 and once by a factor of about 100 (design 11: 0.020 versus 1.986).

**TMLE and EP status.** The selectors here are not TMLE. The DR/one-step pseudo-outcome loss and the
R-loss are non-TMLE utilities (`guide/science.md`: allowed only as auxiliaries). The EP risk
(van der Laan, Carone and Luedtke) is an EP form but is the item with no selection theorem.
Mahajan et al. include a TMLE-targeted pseudo-outcome score; it is statistically indistinguishable
from the DR score (ACIC 2016 normalised PEHE 0.64 versus 0.56, both listed as dominating).

**What would make C theory-backed (decision for the X97 plan).** Either (1) derive `r_1, r_2` for the
CATE pseudo-outcome loss and verify A1-A3 inside Theorem 1, with nuisances fitted on each training
split, giving the label "oracle comparison at training size `n(1-p)`, no interval" **[derivation
needed, not in any source]**, or (2) use Foster and Syrgkanis's single-split Theorem 1 with the
selector applied on the second half given a first-half nuisance (**[derivation]**: it needs a
star-shaped or well-specified target class, which a finite non-convex library is not, so the
library would be its convex hull or an aggregation, not a pick). Either route keeps the output
non-inferential. The EP selector stays unsupported until a source or a plan-level proof covers it.

## Table of sources

| # | source | version read | published version | TMLE/EP? |
| --- | --- | --- | --- | --- |
| 1 | van der Laan and Dudoit (2003), UC Berkeley Div. Biostat. WP 130 | working paper (bepress, 3.8 MB, 106 pp.), April 2003 | none with the nuisance extension; nuisance-free siblings in item 2 and the epsilon-net paper | no |
| 2 | van der Vaart, Dudoit and van der Laan (2006) | **published version**, Statistics & Decisions 24(3):351-371, doi:10.1524/stnd.2006.24.3.351 (Leiden repository copy) | same | no |
| 3 | Luedtke and van der Laan (2016) | **author manuscript** PMC6056197 (nihms979189), Int J Biostat 12(1):305-332, doi:10.1515/ijb-2015-0052 (manuscript pagination) | same | selector no; §6 CV-TMLE of risk yes |
| 4 | van der Laan, Carone and Luedtke, arXiv:2402.01972 | **v2**, 19 Mar 2026 (no journal version found) | none | EP-learner yes; the CV step uses a one-step risk |
| 5 | Nie and Wager (2021) | arXiv:1712.04912 **v4**, 6 Aug 2020 (Biometrika 108(2):299-319 closed access, not read) | doi:10.1093/biomet/asaa076 | no |
| 6 | Foster and Syrgkanis (2023) | arXiv:1901.09036 **v4**, 6 Jun 2023 (AoS 51(3):879-908 not read) | doi:10.1214/23-AOS2258 | no |
| 7 | Kennedy (2023) | arXiv:2004.14497 **v5**, 21 Aug 2023 (EJS 17(2):3008-3049 not read) | doi:10.1214/23-EJS2157 | no |
| 8 | Schuler, Baiocchi, Tibshirani and Shah (2018) | arXiv:1804.05146 v2, 13 Jun 2018 | arXiv only | no |
| 9 | Mahajan, Mitliagkas, Neal and Syrgkanis (2024) | arXiv:2211.01939 **v3**, 29 Apr 2024, ICLR 2024 format | ICLR 2024 | includes a TMLE score |
| 10 | Curth and van der Schaar (2023) | arXiv:2302.02923 v2, 6 Jun 2023 | ICML 2023, PMLR 202 | no |
| 11a | Alaa and van der Schaar (2019) | **PMLR version**, ICML 2019, PMLR 97:191-201 | same | no (one-step influence correction) |
| 11b | Saito and Yasui (2020) | **PMLR version**, ICML 2020, PMLR 119 | same | no |
| 12 | Kraev et al., arXiv:2212.10076 | v1, 20 Dec 2022 | none | no |

Also read, not in the brief: the epsilon-net paper as UC Berkeley WP 142 (2004), only its §6 and
Acknowledgement text on the nuisance extension. The published version (Statistics & Decisions
24(3):373-395) is closed access and **not read**; Luedtke and van der Laan's Theorem 2 cites its
Corollary 3.2, so that locator is **unverified**.

## 1. van der Laan and Dudoit (2003), WP 130 (unified CV methodology)

Locators are the working paper's own page numbers.

- **Setting (§1-2, pp. 1-14).** `L(O, ψ | η)` with nuisance `η_0 = η(P_0)`; the CV selector averages
  the validation risk of the training-fitted `ψ_k(· | P_{n,S_n^0})` at the training-fitted
  `η_{n,S_n^0}` (display after (7), p. 19-20).
- **Theorem 1 (quadratic loss), Definition 1, A1-A3, p. 21-23.** Quoted in the verdict. `r̃(n)` is
  defined as a square root, so `H(n) = o(r̃²)` is the asymptotic-optimality condition (11), p. 24.
  Known `η_0`: the bound reduces to `(1+2δ)E d(ψ_k̃) + 2c(M_1,M_2,δ)(1+log K)/(np)`.
- **Theorem 2 (general loss), pp. 33-35, page image read.** Assumptions A1-A2 only (no variance
  condition). `f(M_1*, K, np) = 4 M_1*² sqrt(log K / (np))`, `ε_n = r̃² + f + r_1 r̃`. Finite-sample
  result (17): `sqrt(E d(ψ_k̂)) ≤ (r_1 + sqrt(r_1² + 4 ε_n))/2`; known `η_0`: `E d(ψ_k̂) ≤ E d(ψ_k̃) +
  f`. Asymptotic implication: `E d(ψ_k̂) ≤ E d(ψ_k̃) + O(H(n))`, `H(n) = max(log^0.5 K/(np)^0.5,
  r_1 r̃, r_1², r_1 log^0.25 K/(np)^0.25, r_1^1.5 r̃^0.5)`. The remainder is `sqrt(log K / np)`, slower than
  Theorem 1's `log K / np`, and there is no `(1+2δ)` factor.
- **Corollary 7** (multivariate predictor with estimated weight matrix, Lemmas 9-10, pp. 55-56):
  `r_1 ≲ (E∫‖(Σ_n^{0.5} − Σ_0^{0.5})(ψ − ψ_0)‖²)^{1/2}` times a constant, i.e. the deviation of the
  weight from its limit.
- **Corollary 8 (counterfactual predictor), pp. 50-52, page images read.** Full-data loss
  `Σ_a (Y_a − ψ(a, V))²`, DR mapping, assumptions: bounded `Y`, `ψ_k`, `ψ_0`, `Q`, strong positivity
  for `g_1` and `g_{n,S_n^0}`, `(g_1, Q_1) ∈ Γ(P_0)`, `dF_1/dF_0 < ∞`. Result: if
  `max(r_1, r_2, log²K/(np)) / E d(ψ_k̃) → 0` then `E d(ψ_k̂)/E d(ψ_k̃) → 1`. The bounds for `r_1` and
  `r_2` use `h*_n` and `h_{1n}` linear in the nuisance deviations (verdict, Q1).
  **Note** the corollary's own displayed "Results" condition is stronger than Theorem 1's
  `r_1² = o(r̃²)`; this session did not reconcile the two.
- **Corollary 1 (asymptotic equivalence to the full-sample oracle), pp. 38-39.** Needs `p_n → 0` and
  condition (22). Proof is by reference to Dudoit and van der Laan (2003) and van der Laan, Dudoit and
  Keles (2003), **neither read**.
- **§10.1 (pp. 68-69).** Interval for the conditional risk, quoted in Q4.
- **Not read in detail:** §9 (censored-data Theorems 3-4), §11-16 (epsilon-net).

## 2. van der Vaart, Dudoit and van der Laan (2006), multi-fold CV oracle inequalities

Published version, read in full for the statements below.
- **Setting (§1).** Loss `L(x, θ)` **without nuisance**, estimators `θ_k(P_S^0)` applied to the
  training split, selector minimises the validation risk (1.3). "The only assumption is that S is
  stochastically independent of the observations": any estimators, any split law.
- **Lemma 2.1 and Theorem 2.3 (§2, journal p. 358, page image read).** For a Bernstein pair
  `(M(θ), v(θ))` of `x ↦ L(x, θ)` with `R(θ) ≥ 0`, any `δ > 0` and `1 ≤ p ≤ 2`:
  `E R(θ_k̂(P_S^0)) ≤ (1+2δ) E R(θ_k̃(P_S^0)) + (1+δ) E[ (16/(n_1)^{1/p}) log(1+#K)
  sup_θ ( M(θ)/(n_1)^{1-1/p} + (v(θ)/R(θ)^{2-p})^{1/p} ((1+δ)/δ)^{2/p-1} ) ]`.
  Remainder `O(n^{-1/p} log #K)`, `O(n^{-1})` at `p = 1`, and the bound needs `v(θ) ≤ D R(θ)^{2-p}`
  (display (2.5)).
- **Corollary 4.2 (§4).** Squared-error regression with bounded regression functions and exponential
  error tails: `E‖θ_k̂ − θ_0‖² ≤ (1+2δ) inf_k E‖θ_k − θ_0‖² + O(log(1+#K)/n)`.
- **No nuisance-dependent loss appears anywhere.** The abstract and text cover regression, absolute
  deviation, Tsybakov classification and penalised CV for unbounded loss.

## 3. Luedtke and van der Laan (2016), super-learning of an optimal dynamic treatment rule

Author manuscript; locators are sections and display numbers (the published pagination differs).
- **Theorem 2 (§3.1, manuscript pp. 9-10):** the oracle inequality for `L_{2,g_0}` with **`g_0` in
  the loss**: `E E[P_0(L(f(P_n,Bn^0)) − L(f_0))] ≤ (1+δ) E min_α E[P_0(L(f_α(P_n,Bn^0)) − L(f_0))] + C(δ) log K(n)/(n p_n)`,
  conditions (4) uniformly bounded loss difference and (5) `Var ≤ const × mean` of the loss
  difference. "A special case of Corollary 3.2 in van der Laan, Dudoit, and van der Vaart [9]." `K(n)`
  is "a grid ... of polynomial size" on the simplex (convex combinations of candidates).
- **Nuisance estimated (§3.1 display (6), §3.2, §4 intro, Appendix A).** `g_{n,u}` fitted on training
  fold `u`; DR versions "of all the loss functions and theorems" are in Appendix A with proofs of the
  *validity* of the loss (`E L_{Q,g} = E L^F` when `Q = Q_0` or `g = g_0`). **No oracle inequality for
  estimated nuisances is proved.** §5 verifies (4) and (5) for IPCW squared error (Example 1: bound
  `Var ≤ M_1 E[L − L_0]`, assumptions A1-A3, strong positivity) and others, all with `g_0`.
- **Example 1 and Theorem 3 (§4).** The CATE (blip) loss `h(D(g) − Q)²` with the pseudo-outcome
  `D(g)` is the IPCW blip loss; its DR version is in Appendix A.1.
- **§6 CV-TMLE of risk.** A CV-TMLE estimate of the (negative) mean performance risk of a fitted rule,
  "The conditions for the validity ... are not presented here, but are analogous to those presented
  in Diaz et al. [39]". This is the one TMLE item in the selection literature read here; it concerns
  rule value, not CATE squared-error risk.
- **§9 Discussion:** "our theoretical claim suggests that stronger conditions are needed for the oracle
  inequality for this selector [mean performance] to hold."

## 4. van der Laan, Carone and Luedtke, arXiv:2402.01972v2

- **Algorithm 4 (§4, p. 20, cross-validated sieve dimension).** Nuisances cross-fitted once on all data
  (steps 1-2), then for each sieve dimension `k` and fold `j` the debiased regression
  `μ̄_{n,j,k}` and minimiser `θ_{n,j,k}` are fitted on `D_n \ D_n^j`; step 9 picks
  `k_cv(n) = argmin_k (1/n) Σ_i L_{ν_{n,j(i)}, μ̄_{n,j(i)}}(O_i, θ_{n,j(i),k})`, "a one-step debiased
  estimate of the risk function" (p. 19). The text admits "some data leakage across the training
  folds" and says re-estimating nuisances per training fold "would come at a possibly significant
  computational cost" (p. 20).
- **§5.1, p. 34, the "it can be shown" claim, verbatim:** "However, the precise choice of k(n) depends
  on ... which are typically unknown. However, under mild conditions, using arguments similar to those
  in van der Laan and Dudoit (2003), it can be shown that the cross-validated EP-learner is equivalent
  to the infeasible EP-learner that uses an oracle selector of k(n) minimizing the population risk."
  **No theorem, no appendix argument.** Theorems 3-6 cover the oracle learner, a *deterministic* sieve
  growth rate, and ERM-based EP-learners (Theorem 5, oracle efficiency); none covers the CV choice.
  §8 (Conclusion): the CV risk estimator is "proposed" for sieve specification.
- **Empirical (§7.1, Figure 1).** One run, n = 1500, random forest depth chosen by 10-fold CV:
  MSE 0.0021 (EP), 0.012 (DR), 0.005 (T). The text says DR-learner depth selection failed because
  pseudo-outcomes reach magnitude 6 and CV picks depth 1. The experiments tune "using 10-fold
  cross-validation based on the DR-learner loss" for all learners (p. 30-31), so the EP learner's CV
  choice was not made by an EP risk in those runs. **[note]** Confirm in the appendix before relying
  on this reading.
- **No journal version found** (web search, 2026-11-11).

## 5. Nie and Wager (2021), quasi-oracle estimation

arXiv v4. Published Biometrika version closed access; section numbers below are arXiv's.
- **§1 and §3 (Related Work):** "In an early technical report, van der Laan and Dudoit (2003) discuss
  choosing the best among a potentially growing set of generic statistical rules by cross-validating
  on a doubly robust objective. **In the case without nuisance components**, an ε-net version of this
  procedure was shown to have good asymptotic properties (van der Laan and Dudoit, 2003; van der Laan,
  Dudoit, and van der Vaart, 2006)." They add that Luedtke and van der Laan (2016c) discuss "properties
  of model averaging and cross-validation with these objectives".
- **R-loss (§2, display (4)):** they say one can "tune any of these methods by cross validating on the
  loss `L̂_n`" with cross-fitted nuisances. No selection theorem.
- **§4.1:** the cross-validated R-loss differences are stable (0.1816 vs 0.1818) and the noise term
  cancels when comparing two models "a phenomenon [that] plays a key role in understanding the behavior
  of model selection via cross-validation (Wager, 2020; Yang, 2007)". A remark, not a result.
- **§4.2, display (8):** a stack (positive linear combination of K estimators) by the R-loss with
  out-of-fold `τ̂_k^{(-i)}`, `ê^{(-i)}`, `m̂^{(-i)}`; simulations only (n = 10,000, smooth and
  discontinuous τ).
- **Theorem 3 (§5), Lemma 2.** For penalised kernel regression with RKHS ball `H_c`: with L2 nuisance
  rates `a_n = O(n^{-κ})`, `κ > 1/4`, `ê` uniformly consistent, overlap, Assumptions 2-3, the feasible
  regret satisfies the oracle bound `R(τ̂) = O_P(n^{-(1-2κ)/(p+(1-2κ))})` with a higher penalty. The
  nuisance enters through the quasi-isomorphism `|R̂_n − R̃_n| ≤ 0.125 R + o(ε_n(c))`, uniform over
  `H_c` (this is an ERM-over-a-class result, not selection from a library of arbitrary learners).
- Not TMLE, not EP.

## 6. Foster and Syrgkanis (2023), orthogonal statistical learning

arXiv v4 (AoS version not read).
- **Related work (§1.1):** van der Laan and Dudoit (2003) "provide finite-sample oracle rates for the
  excess risk in the case where the target parameter belongs to a finite class ... `log|Θ|/n` for a
  class of square losses and `sqrt(log|Θ|/n)` for general losses" with nuisance and candidates fitted
  on a training sample and selection on a validation sample. They claim as improvements the
  black-box split meta-theorem and rich target classes.
- **Meta-Algorithm 1 and Theorem 1 (§3.1).** Sample split into `S_1` (nuisance) and `S_2` (target);
  Assumptions 1-4 (Neyman orthogonality of `L_D`, first-order optimality, higher-order smoothness,
  strong convexity). Result: `‖θ̂ − θ*‖² ≲ Rate(Θ, S_2; ĝ) + Rate(G, S_1)^{4/(1+r)}`; for `r = 0`,
  "the impact of the unknown nuisance parameter ... is of second-order": excess risk
  `≲ Rate(Θ) + ‖ĝ − g_0‖⁴`, so `‖ĝ − g_0‖² = o(n^{-1/2})` suffices when the oracle rate is `O(n^{-1})`.
  The nuisance error is in `L^4`-type norms of **all** nuisance components, "second-order but not
  doubly robust" (Kennedy, item 7).
- **Selection or aggregation.** The target stage is a black-box `Alg(Θ, S_2; g)` with an assumed rate.
  Aggregation appears in §5 (Skeleton Aggregation of ε-nets, Appendix M.4), a different mechanism
  from a CV pick. No CV-selector theorem.
- Not TMLE; compares with TMLE in §1.1 only descriptively.

## 7. Kennedy (2023), DR-learner

arXiv v5.
- **Theorem 2 (§4):** for arbitrary first-stage estimators and a "stable" second-stage regression,
  `τ̂_dr(x) − τ̃(x) = Ê_n{b̂(X) | X = x} + o_P(R_n*(x))`, where `b̂(x)` is the propensity error times the regression error, summed over arms with weights `1/π` or `1/(1-π)`: a smoothed
  **product** of propensity and regression errors, relative to the oracle regression on the true
  pseudo-outcome. It is about one fixed learner, **not selection**.
- **Remark 4:** "Several important oracle inequalities for cross-validated selection of estimators
  exist in the literature [Díaz et al., 2018, Luedtke and van der Laan, 2016, van der Laan and Dudoit,
  2003]. These are relevant for cross-validated CATE estimation, but are conceptually different ...
  they use a different oracle." And §1: van der Laan (2005, 2013) and Luedtke and van der Laan (2016)
  "did not give specific error guarantees for the CATE".
- **§5, after Corollary 2:** "use cross-validation or other approaches to select h ... however we leave
  a formal study of this to future work". (Díaz et al. 2018 not read.)

## 8. Schuler, Baiocchi, Tibshirani and Shah (2018)

arXiv v2. Page images of Table 1 read.
- **Design.** 16 simulations from Powers et al. (8 randomised, 8 with non-random assignment),
  100 repetitions each, 1000 train / 1000 validation / 1000 test (a single split, no CV). Candidates:
  S-, T- and R-learners with elastic net or boosted trees over a hyperparameter grid. Metrics: random,
  μ-risk (factual MSE), IPTW μ-risk, IPTW value, DR value, matching τ-risk (Rolling and Yang),
  IPTW τ-risk, R τ-risk. Nuisances for the metrics estimated by cross-estimation on the validation set.
- **Findings (§3.2, Table 1, Table 2).** R τ-risk "most consistently selects models with low τ-risk and
  high value". Counting Table 1's best entries: R τ-risk best in 9 of 16, μ-risk best in 6
  (designs 1, 3, 10, 11, 13, 15), IPTW τ-risk best in design 14 and tied in 6. Design 11: R 1.986
  versus μ-risk 0.020; design 10: 0.348 versus 0.288. IPTW value and DR value selectors are "generally
  suboptimal" even for value. All τ-risk estimators are biased upward but track the ranking.
- **Not studied:** a DR pseudo-outcome loss (the `v̂_DR` is a policy-value metric), EP or TMLE
  criteria, weak overlap, n < 1000. They state the limit: results rely on simulations.

## 9. Mahajan, Mitliagkas, Neal and Syrgkanis (2024)

arXiv v3 (ICLR 2024 layout).
- **Design (§5.1).** 34 metrics, 415 CATE estimators, 78 datasets (75 ACIC 2016 with `Var(τ) ≥ 0.01`,
  LaLonde PSID, LaLonde CPS, Twins via RealCause), 20 seeds. Nuisances of every metric are tuned with
  AutoML (FLAML) on the validation set. Metrics include DR, DR Switch, DR CAB, TMLE (S and T), R,
  Influence, IPW, Match, Value, Value DR, Calibration, Qini scores.
- **Findings (§5.2, Tables 1-3).** "Doubly Robust and TMLE variants are globally dominating metrics";
  plug-in T/X scores with a well-tuned nuisance are "rarely dominated". Normalised PEHE of the chosen
  estimators (mean, SE): ACIC 2016: DR T 0.56 (0.02), TMLE T 0.64 (0.03), T 0.56, R 4.0 (0.11), Match
  3.60, IPW 3.21, Value 1.05e7. LaLonde CPS: DR T 0.16, R 0.83, Qini DR 2.87 (1.53). TWINS: Qini DR
  2.08e7. T-learner-based metrics beat S-learner-based in all cases. A two-level strategy (first pick
  within each meta-learner class by its own criterion, then across classes) is never worse and is
  better in about 28.7% of cases.
- **Reading.** Normalised PEHE of 0.56 means the best selector's pick has 56% higher PEHE than the
  oracle-best candidate on average. Weak-overlap propensity clipping (DR Switch/CAB) gives "not
  significant" gains but "might be better suited" when many propensities are tiny (§5.2.1).
- Includes the only TMLE-based score read; no theory.

## 10. Curth and van der Schaar (2023)

arXiv v2.
- **Design.** Four DGP setups (A-D) crossing randomised versus confounded and simple versus complex
  effect, with linear and gradient-boosting learners (10 learner-method pairs), n = 1000 + 500 default,
  n = 500 + 250 and n = 2000 + 1000 in App. D.2, 20 seeds; ACIC and IHDP in App. E. Selectors: factual,
  plug-in surrogates (T, ES, R, DR), pseudo-outcome (R, DR).
- **Findings.** "There are no magic bullets" (App. A Q&A). Pseudo-outcome R and DR criteria work best
  when the effect is simple and data are confounded (also when heterogeneity is small relative to
  prognostic signal); when the effect is complex, factual selection can beat any surrogate,
  especially with small datasets. **Congeniality bias** (Fig. 4): plug-in criteria favour learners
  built like their plug-in (S and ES plug-ins worst, then R plug-in; DR plug-in less); pseudo-outcome
  criteria least. Limits: on IHDP (small n, limited overlap, imbalanced arms) the R and DR
  pseudo-outcome criteria "perform worse than expected" (App. E).
- Sample-size effect (Fig. 7, App. D.2): present, **numbers not extracted** by this session.

## 11. Alaa and van der Schaar (2019); Saito and Yasui (2020)

**11a Alaa and van der Schaar (PMLR 97).**
- **Criterion:** a PEHE estimate for a model `τ̂` by a first-order von Mises (influence-function)
  correction of a plug-in estimate `Φ(τ̂) + (1/n) Σ φ^(1)(Z; τ̂)` (display (9), `m = 1`); Theorem 2 gives
  the first-order influence function (no dependence on the covariate law).
- **Theorem 1 (§3.3):** for Hölder `μ_0, μ_1, π` on `[0,1]^d` with exponents `β_0, β_1, β_π`, if (i) the
  plug-in `ᾱ` and `τ̃` are fitted on a **separate sample** from the one computing the estimate and (ii)
  `τ̃` is minimax optimal, then `Φ̂_n^(m)(τ̂) − Φ(τ̂)` converges at the rate below and for
  `m ≥ d/(2(β_0 ∧ β_1))` is √n-consistent and efficient (rate
  `O_P(n^{-(β_0∧β_1)(m+1)/(2(β_0∧β_1)+d)})`, read from the text extraction). This guarantees the **risk estimate of a
  fixed model**, not a selector. Selection experiment: 77 ACIC datasets × 10 realisations, 10 candidate
  models, 5-fold influence-function validation, selected by smallest estimated PEHE; they report 47%
  lower PEHE than the best single model, and the plug-in estimate alone "selects models almost
  arbitrarily".
- Not TMLE (one-step bias correction).

**11b Saito and Yasui (PMLR 119).**
- **Criterion** (counterfactual CV): the performance estimator preserves the true ranking in
  expectation if `E[R̂_b(τ̂)] = R_true(τ̂) + (a term independent of τ̂)` (Eq. (4)); this needs a plug-in
  CATE `τ̃` that is **unbiased** (Proposition 1). Their DR plug-in is unbiased "given true propensity
  scores and a regression function" (Proposition 3). Theorem 2 bounds the variance of the
  uncertainty term; Theorem 5 bounds a loss term. **No result for estimated nuisances or for the
  selector's excess risk.**

## 12. Kraev et al., arXiv:2212.10076 (causaltune energy score)

- **No theorem.** The energy-distance score is motivated for a randomised experiment (and IV with a
  randomised instrument): "the conditional distribution of the corrected outcome ŷ := y − dy given the
  customer features ... will be identical between the sets X0 and X1" (§2.3); a model's score is the
  energy distance between the two arms' distributions of `(x, ŷ_m)`. Nothing states it is minimised at
  the true CATE. Their own text on confounded CATE: "neither the Qini score, nor the above derivation
  of the energy score are strictly speaking applicable to this case ... in this case none of the
  scores perform that well" (§4).
- Evidence is one synthetic dataset per setting plus real data (§5) in a Wise Plc product setting.

## Not read, and open

- Published epsilon-net paper (S&D 24(3):373-395), vdL-Dudoit-Keles (2003), Dudoit and van der Laan
  (2005), Díaz et al. (2018), WP 130 §9 (censored-data Theorems 3-4), Biometrika/AoS/EJS versions of
  items 5-7. Reading Theorems 3-4 of WP 130 would settle whether the paper's censored-data general
  theorem gives a product-form `r_1` for a DR loss.
