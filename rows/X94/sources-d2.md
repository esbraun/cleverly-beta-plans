# X94 part D2 sources (questions in `plan-d2-draft.md`)

Read first-hand on 2026-12-03 by the local reading thread, for the four questions about candidate H
in `rows/X94/plan-d2-draft.md` (branch `claude/project-thread-icanou`, commit `e8287f40`).
Statements without a tag are those of the source named. **[derivation]** marks the reading
thread's own reasoning, which the plan review should check.

## Summary

- **Benkeser et al. (2017)** has two extra equations, not one. One fluctuates `g` and uses the
  outcome residual regressed on `g`. The other fluctuates `Q` and uses the treatment regressed on
  `Q`. Section 1 gives both, with the condition they must meet.
- **Undersmoothing paper.** Volume 19, issue 1, pages 261-289 is correct. The authors are van der
  Laan, Benkeser and Cai, in that order. It is a theorem about the highly adaptive lasso (HAL),
  whose basis grows. It covers no fixed set of bins (Section 2).
- **arXiv 2411.02771v3.** The calibration condition fits each nuisance against its **own** fitted
  values: `µ` against `µ`, and the Riesz representer against itself (Section 3).
- **Longitudinal version.** No published iterated-mean TMLE version of H was found. The nearest
  works are a dissertation chapter, a survival-analysis paper and a multiple-imputation method
  (Section 4).
- **The draft's account of H needs four edits [derivation]** (Section 5): a sign, the conditioning
  variable in the Benkeser analogy, the arXiv analogy, and what happens when bin means of the
  weight error do not vanish.

## What was read

| source | version read | page numbers cited | not read |
| --- | --- | --- | --- |
| Benkeser, Carone, van der Laan and Gilbert (2017), "Doubly robust nonparametric inference on the average treatment effect", Biometrika 104(4), 863-880, DOI 10.1093/biomet/asx053 | typeset article from PMC5793673 (md5 `cf1a7585...`) | printed | separate supplementary material |
| van der Laan (2014), "Targeted estimation of nuisance parameters to obtain valid statistical inference", Int J Biostat 10(1), 29-57, DOI 10.1515/ijb-2012-0038 | publisher PDF (md5 `9b777d8a...`) | printed | sections not cited below were not checked |
| van der Laan, Benkeser and Cai (2023), "Efficient estimation of pathwise differentiable target parameters with the undersmoothed highly adaptive lasso", Int J Biostat 19(1), 261-289, DOI 10.1515/ijb-2019-0092 | publisher PDF (md5 `2d21ed08...`) | printed | appendix proofs |
| L. van der Laan, Luedtke and Carone, "Doubly robust inference via calibration" | arXiv 2411.02771v3, 20 Aug 2026 (md5 `3ce3890a...`) | arXiv pages | appendices, except where cited |
| Benkeser (2015), PhD thesis, University of Washington, `http://hdl.handle.net/1773/35141` | repository PDF (md5 `a10d7eb1...`) | printed (PDF page minus 12) | chapters other than 3 and its appendix |
| Díaz (2019), doubly robust survival estimation, Statistics in Medicine, DOI 10.1002/sim.8156 | arXiv 1709.00401v3 (md5 `d1d693b6...`) | arXiv pages | **the published version** |
| Zhou, Elliott and Little (2019), "Penalized spline of propensity methods for treatment comparison", JASA 114(525), 1-19, DOI 10.1080/01621459.2018.1518234 | abstract (OpenAlex) and the authors' supplement from figshare article 8016437 (md5 `447e2f71...`) | supplement pages | **the main article (not open)** |

Local copies are under `cleverly-references\X94\d2`, `Fix-3` and `Fix-18` on the Windows machine.

## 1. The extra score equations

Setup (Benkeser et al., pp. 865-867): `O = (W, A, Y)`, `Q(w) = E(Y | A = 1, W = w)`,
`g(w) = P(A = 1 | W = w)`, `ψ = E Q(W)`, `D* = a/g (y - Q) + Q - ψ`, `g_0 > δ`. A subscript 0 is
the truth.

### 1.1 The bivariate construction of van der Laan (2014)

- `g^r = E(A | Q(W), g(W))` and `Q^r = E(Y - Q(W) | A = 1, g(W))` (Benkeser eqs. (2) and (3),
  p. 869; van der Laan Theorem 3, p. 39). `Q^r` conditions on `g` alone. `g^r` conditions on both.
- `g`-side score, `D_A = Q^r/g (a - g)`. It is solved by a logistic fluctuation of **`g`** with
  covariate built from `Q^r`.
- `Q`-side score, `D_Y = a/g^r · (g^r - g)/g · (y - Q)`. It is a second clever covariate in the
  fluctuation of **`Q`** (van der Laan p. 40).
- The TMLE iterates until `P_n D*`, `P_n D_A` and `P_n D_Y` are all `o_P(n^{-1/2})`. If one of
  `g`, `Q` is consistent, the influence function is `D* - D_A - D_Y` at the limits (van der Laan
  pp. 40-41; Benkeser eq. (4) and p. 870). `D_Y` is zero when `g = g_0`, and `D_A` is zero when
  `Q = Q_0`.
- Section 3 of van der Laan (Theorem 2, from p. 37) is the `g`-consistent case alone: only `g` is
  re-targeted, with `Q^r`.
- Van der Laan p. 41: `D_Y` is also zero if `g` is a true conditional probability of `A` given
  some function of `W` of which `Q(W)` is itself a function. If the algorithm arranges `g = g^r`,
  the extra `Q` targeting is not needed.

### 1.2 The univariate construction of Benkeser et al. (2017)

- `g_1 = E{A | Q(W)}`, `g_2 = E{(A - g)/g | Q(W)}`, and
  `D_Y = a/g_1 · g_2 · (y - Q)` (p. 870). `D_A` is unchanged.
- **Theorem 1** (p. 870): suppose `Q = Q_0` or `g = g_0`. If
  `B_n = B_{A,n} = B_{Y,n} = o_P(n^{-1/2})`, that is the three score means above (eq. (5)), and the
  second-order terms of Appendix B are `o_P(n^{-1/2})`, then the estimator is asymptotically linear
  with influence function `D* - P_0 D* - I(g = g_0) D_A - I(Q = Q_0) D_Y`. The variance estimator
  is `P_n{D* - P_n D* - D_A - D_Y}^2`.
- **Algorithm** (p. 871): covariates `H1 = a/g` and `H2 = a g_2/g_1` fluctuate `Q` in turn,
  `H3 = Q^r/g` fluctuates `g`, and the three reduced regressions are refitted at each pass.
- Appendix B (pp. 878-879) gives the second-order terms. Section 4 (pp. 871-873): a one-step
  estimator cannot do this without knowing which nuisance is wrong.
- Longitudinal treatments are named as future work only (p. 870, "may also pave the way", and
  p. 877).

## 2. The undersmoothing paper

**Bibliography.** Int J Biostat 2023; **19(1): 261-289**, DOI 10.1515/ijb-2019-0092, published
online 15 July 2022. Authors: **Mark J. van der Laan, David Benkeser and Weixin Cai**. Crossref
agrees. The draft's citation is right.

**What it shows.**

- The estimator is the zero-order-spline HAL maximum likelihood estimator `Q_n`, an L1-constrained
  fit over indicator basis functions, used as a plug-in without a targeting step.
- **Theorem 1** (p. 268). Let `D*_n(Q_n, G_0)` be an approximation of the efficient influence
  function lying in the span of the scores of the selected basis functions. If
  `min_j |P_n dL/dQ_n(φ_j)| = o_P(n^{-1/2})` over the basis functions with nonzero coefficient
  (eq. (5)), and the approximating direction is bounded, then `P_n D*_n = o_P(n^{-1/2})`.
- **Theorem 2** (p. 272). Efficiency then needs, as separate assumptions, that
  `R_2((Q_n, G_{0n}), (Q_0, G_0)) = o_P(n^{-1/2})`, where `G_{0n}` is the version of the nuisance
  that the selected basis can express, an L2 consistency condition and a Donsker condition.
- **Treatment-specific mean** (Theorem 3, pp. 275-276): `||G_{0n} - G_0|| =
  o_P(n^{-1/6} (log n)^{-k/2})`, and `min_j P_n φ_j = o_P(n^{-1/3} (log n)^{-k})`, so the L1 bound
  must admit sparse enough basis functions.
- **Practical selector** (p. 263; simulation form p. 279): the smallest L1 bound at or above the
  cross-validated one with `P_n D*(Q_{C,n}, G_n) < {P_n D*^2}^{1/2} / (n^{1/2} log n)`, with `G_n`
  a cross-validated HAL fit of the propensity.
- **On the remainder** the paper is more cautious than "solve the scores the remainder needs": in
  many problems it "appears" that undersmoothing also reduces the second-order remainder, because
  the remainder can be written as a score (p. 272). That is a remark, not a theorem. It also warns
  that too much undersmoothing harms the Donsker condition (p. 272).
- Joining this with a targeting step is left to a later article (p. 283).

## 3. arXiv 2411.02771v3: the calibration condition

`µ` is the outcome regression and `α` the Riesz representer. The remainder is the cross product
`<α_0 - α_n, µ_n - µ_0>` (eq. (3), p. 13).

- **Orthogonality conditions** (p. 14). With `s_{n,0} = Π_{µ_n}(α_0 - α_n)` and
  `r_{n,0} = Π_{α_n}(µ_0 - µ_n)`: (4) `(1/n) Σ s_{n,0} (Y - µ_n) = 0`; (5)
  `ψ_n(r_{n,0}) - (1/n) Σ r_{n,0} α_n = 0`. The authors note that Benkeser et al. (2017) solves
  approximate analogues by TMLE (Appendix C.6).
- **Calibration** (p. 19): (10) `Σ (Y - µ_n)^2 = min_θ Σ (Y - θ(µ_n))^2`; (11)
  `Σ α_n^2 - 2 ψ_n(α_n) = min_θ Σ (θ∘α_n)^2 - 2 ψ_n(θ∘α_n)`.
- **Score form** (p. 20), under their linearity condition B2: (12)
  `(1/n) Σ θ(µ_n) (Y - µ_n) = 0` and (13) `(1/n) Σ θ(α_n) α_n - ψ_n(θ∘α_n) = 0` for every `θ`.
  Lemma 2: (10) implies (4); (11) with B2 implies (5). Histogram binning satisfies them exactly.
- The theory also needs the coupling Condition B1 (pp. 15-18), and C1-C2 with Theorem 3 for the
  limit distribution (pp. 25-27). Under misspecification the estimator can be irregular (p. 29).
- **Open problems** (Conclusion, p. 35): isotonic calibration and TMLE targeting "enforce
  different, and generally incompatible, score equations", and extending the framework to
  "multiple and sequential robustness in longitudinal data structures" is named as future work.

## 4. Is there a published longitudinal version?

Searched: web search, arXiv listings, and OpenAlex works citing Benkeser et al. (2017) and van der
Laan (2014), filtered on longitudinal, sequential, survival and time-varying terms. **No published
iterated-mean (sequential regression) TMLE that targets within bins of the estimated propensity,
or calibrates the outcome regression against it, was found.** A search cannot show that none
exists.

The nearest works:

- **Benkeser's thesis (2015), chapter 3** (pp. 41-70; general number of time points in Appendix
  L), "Towards doubly-robust inference for counterfactual means in longitudinal settings". It
  takes the iterated-mean parameter. When `Q` is wrong (pp. 53-56) the reduced regressions are
  regressions of the weighted residual on **node-specific** propensities (with past treatment), not
  the cumulative one, and they feed `g`-side scores. When `g` is wrong (pp. 57-61) the regressions
  condition on the outcome regressions and feed `Q`-side scores, plus an extra iterated remainder
  at the earlier node (eq. (3.9)). The TMLE is only described (pp. 65-66); simulations are
  one-step (pp. 67-70), and TMLE stability is future work (p. 70). It is not peer reviewed.
  **[derivation]** Some printed powers of `g` at the later nodes look inconsistent (p. 55 and
  Appendix L, p. 111). Use the structure and re-derive the powers.
- **Díaz (2019), discrete-time survival with baseline treatment.** Censoring is confounded by
  baseline covariates only. Eq. (7), p. 8, regresses the weighted hazard residual on the
  **cumulative** treatment-censoring probability at each time, with companion regressions for the
  censoring and treatment residuals; Theorem 1 (p. 9) gives the drift representation and the TMLE
  (pp. 11-12) tilts `g_A`, censoring and hazard. These again feed several fluctuations, not one
  binned `Q` fluctuation. Time-varying confounding is called "unfortunately not trivial" (p. 17).
- **PENCOMP (Zhou, Elliott and Little 2019).** Multiple imputation for sequential treatments, with
  the outcome and intermediate-covariate models containing a penalized spline of the logit of the
  estimated regimen propensity, claimed doubly robust. It is an outcome regression on the
  estimated propensity in longitudinal data, but not a fluctuation and not iterated-mean TMLE.
  The supplement's longitudinal argument (supplement pp. 4-8) is an outline with a linear
  covariate part and approximate equalities. **[derivation]** One step of its balancing result
  (supplement p. 5) takes the time-`t` propensity outside an expectation whose conditioning set
  does not contain the time-`t` covariates. I did not check the main article, and I would not rest
  a claim on this.

## 5. What this means for candidate H **[derivation]**

Single time point notation, `g` the estimate, `g_0` the truth, `ρ = g/g_0 - 1`, bins of `g`.

### 5.1 The sign in the decomposition

Each bin solves `P_n[I H 1_j (Z* - Q*)] = 0`, so for bin-constant `m`,
`P_n[I H m (Z* - Q*)] = 0`, while `P_0[I H m (Z* - Q*)] = P_0[I H m (Q̄ - Q*)]`. Hence

`R2 = +(P_n - P_0)[I H m (Z* - Q*)] + P_0[I H (ρ - m)(Q* - Q̄)]`.

The draft prints a minus on the first term. Its order is unaffected, but the sign matters for 5.4.

### 5.2 Relation to the published `Q`-side equation

H is closer to the published `Q`-side equation than to the `g`-side one. Suppose `Q` is consistent,
`g_0` is a function of `g`, and the bins refine, so `m -> ρ`. Then the first term of 5.1 gives
influence function `D* + a/g · ρ (y - Q) = a/g_0 (y - Q) + Q - ψ`. In the same case Benkeser's
`D* - D_Y` is `D* - a (1/g - 1/g_0)(y - Q)` when the reduced treatment regressions are taken given
a variable that determines `g` and `g_0`. The two are the same function.

The difference is the **conditioning variable**. Benkeser conditions the reduced treatment
regressions on `Q`, and van der Laan on `(Q, g)`. H conditions on `g` alone. The reason to condition
on the outcome side is that in `P_0[(1 - g_0/g)(Q_n - Q_0)]` the weight error can be averaged
exactly over level sets that determine `Q_n - Q_0`, and the published theorems then control the
step to level sets the data identify by second-order conditions (Appendix B). Averaging over level
sets of `g` gives no such step: `P_0[I H (ρ - E[ρ | g])(Q* - Q̄)]` stays of the order of the `Q`
error whenever the `g` error is not a function of `g` and the `Q` error is correlated with the part
left over. The draft's "level-set-breaking" failure is exactly this. Bins crossed with the outcome
fit would be nearer to van der Laan's `g^r`; whether that helps here is a design question for the
plan, and it was not examined.

The draft's phrase "with a fixed bin sieve instead of a fitted `Q_r`" names the other equation's
nuisance. `Q^r` belongs to the `g`-side score. H touches it too: its bin equations force the
`H`-weighted bin means of `Y - Q*` to zero, which is a binned `Q^r`, so the binned `g`-side score
vanishes without fluctuating `g` (the mirror of van der Laan's p. 41 remark). With a fixed number
of bins the within-bin part of `Q^r` is not removed.

Suggested wording: "H adds to the `Q` fluctuation a bin sieve in `π̂` whose scores play the role
of the `Q`-side extra equation of van der Laan (2014) and Benkeser et al. (2017), with the weight
error projected on `π̂` rather than on the outcome regression."

### 5.3 What a fixed number of bins can remove

`m_t` is a bin mean. The remaining `ρ - m` contains the variation of `E[ρ | π̂]` inside bins as
well as the part of `ρ` that is not a function of `π̂`. So with `J` fixed H removes the
**bin-average** calibration error, not all of the calibration error. "Removes the remainder carried
by the calibration error" holds only as `J` grows, with enough followers per bin.

The first term is negligible only if `||m_t|| -> 0`, that is if `π̂` is calibrated in bins in the
limit, as under a consistent `π̂`. If it is not, the term is a mean-zero linear term of order
`n^{-1/2}`: not bias, but missing from the efficient influence function. The draft's "the IC is
unchanged" then gives a standard error that can err in either direction.

### 5.4 The arXiv and undersmoothing analogies

- **arXiv 2411.02771.** H is neither (12) nor (13). Their `Q`-side calibration makes the residual
  orthogonal to functions of `µ_n`; H makes it orthogonal to functions of `π̂`. "Resembles
  calibrating Q against the Riesz representer" should not be attributed to that paper. Its
  condition (4), which `µ`-calibration solves, is the analogue of Benkeser's `Q`-side equation.
- **Undersmoothing.** The shared idea is real but narrow: solve more scores in the `Q` fit so that
  a needed score equation is nearly solved. In the paper the span of solved scores must come to
  express the true nuisance (`G_{0n} -> G_0`). H's span, `a/π̂` times functions of `π̂`, can
  express `a/π_0` only if `π_0` is a function of `π̂` and the bins refine. No theorem there covers
  a fixed `J`, a non-HAL fit, or iterated means.

## What the plan can rely on

- The two extra equations, their conditioning variables and the influence function in Section 1,
  for a single time point.
- The bibliography of all three papers the draft cites.
- That the longitudinal, binned-fluctuation version is, as far as this search found, unpublished,
  so its derivation is the project's own and needs the project's own remainder argument, witness
  and study.
- Section 5 only after the plan review has checked it.

## Not read

- The main PENCOMP article and the published version of Díaz (2019).
- The separate supplementary material of Benkeser et al. (2017).
- The appendix proofs of the undersmoothing paper.
- The repository's `dr-tmle/theorem.md` claim that a fitted `Q_r` is first order under a
  data-adaptive mechanism, which was not part of the question.
