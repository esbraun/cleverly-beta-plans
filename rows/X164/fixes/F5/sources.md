# X164-F5 sources: the sample-size truncation rule and cumulative-g bounds

Read first-hand on 2026-12-09 by the local reading thread, for the literature task in
`rows/X164/fixes/F5/plan.md` (branch `claude/x164-f5`, section 2(b)). Statements without a tag are
those of the source named. **[derivation]** marks the reading thread's own reasoning, which the plan
review should check.

## Summary

- **Gruber et al. (2022) rule.** The lower bound on the propensity score is `5/(sqrt(n) ln n)`,
  where `n` is the number of **observed outcomes** when outcomes are missing. The paper is about
  marginal point treatment effects. It says the rule will "also apply" to longitudinal IPW
  estimators but that the constant "will require separate simulations" (printed p. 1642).
- **The constant 5** comes from a single-time-point simulation of the unstabilized **IPW**
  estimator, where MSE was lowest for `c` from 4 to 7. It was not derived, and was not tuned for
  coverage or for TMLE (Section 1.3).
- **ltmle** applies `gbounds = c(0.01, 1)` to the **cumulative** product of the g factors. No bound
  in the package depends on `n`. Its own safeguard is a robust variance estimator that is the
  package default (Section 2).
- **No published `n`-rate rule for cumulative or longitudinal weights was found.** The paper's own
  suggestion is a time-varying bound based on the number of observations at each node. The
  longitudinal packages use fixed or quantile bounds (Section 3).

## What was read

| source | version read | page numbers cited | not read |
| --- | --- | --- | --- |
| Gruber, Phillips, Lee and van der Laan (2022), Am J Epidemiol 191(9), 1640-1651, DOI 10.1093/aje/kwac087 | typeset PDF, 12 pp (md5 `ea8bfa18...`), the article page text and the Web Material, 9 pp (md5 `28faeaea...`) | printed pages; Web Material pages | Web Appendix 2 (the CTMLE strategy) |
| Xu, Gruber and van der Laan, "Investigating targeting strategies and truncation in TMLE for the average treatment effect under practical positivity violations" | arXiv 2604.20059v2, 24 Apr 2026 (md5 `8d42378f...`) | arXiv pages | appendices |
| R package `ltmle` 1.3-0, dated 2023-04-15, current on CRAN on 2026-12-09 | CRAN source tarball (md5 `c74e7aed...`): `R/ltmle.R`, `man/ltmle.Rd`, `NEWS`; pkgdown article `a02_intro`; the JSS paper, Lendle, Schwab, Petersen and van der Laan (2017), 81(1) (md5 `cba69b6a...`) | file and line numbers; JSS PDF page 13 | the other articles beyond a search for bounds |
| R packages `tmle` 2.1.1 (2025-08-30), `lmtp` 1.5.4 (2026-05-07), `survtmle` (GitHub master man pages) | CRAN sources (md5 `82aa0d48...`, `f27a9f9c...`) and `benkeser/survtmle` Rd files | source lines | survtmle source code |
| Tran, Petersen, Schwab and van der Laan, robust variance estimation (published as J Causal Inference 11(1), 20210067, 2023) | arXiv 1810.03030v1, 2018 only | arXiv pages | **the published version** |
| Schomaker, Luque-Fernandez, Leroy and Davies, LTMLE with dynamic interventions | author preprint (md5 `64eccaba...`) | preprint sections | the published version |
| Cole and Hernán (2008), Am J Epidemiol 168(6), 656-664 | publisher PDF (md5 `82d135f3...`) | printed | - |

Local copies are under `cleverly-references\X164-F5`, `Fix-18` and `X80` on the Windows machine.

## 1. Gruber et al. (2022)

### 1.1 The rule, where it is stated, and its scope

- **Abstract** (p. 1640): "sets the upper bound on IP weights at sqrt(n) ln n / 5. For TMLE, the
  lower bound on the PS should be set to 5/(sqrt(n) ln n / 5)". Read literally, the second
  expression is `25/(sqrt(n) ln n)`. The body, the figure captions and the data example use
  `5/(sqrt(n) ln n)`, and the data example's value 0.062 at `n = 225` matches that form
  (pp. 1642, 1645). The abstract's second expression looks like a typesetting slip for the
  reciprocal of the weight cap.
- **Section "A sample-size-based truncation strategy"** (p. 1642): "Our analysis shows that MSE can
  be optimized (in rate) by setting `b = 1/(sqrt(n) log_x n)`". "Through a change of base, b can
  also be written in terms of the natural log as `c/(sqrt(n) ln n)`. The value of the constant, c,
  in the numerator is unimportant asymptotically. However, at small sample sizes it can have a
  pronounced effect. In simulation studies, we found good practical performance by setting c equal
  to 5 (Web Appendix 3, Web Table 1)."
- **Stated condition** (p. 1642): the parameter is "practically identifiable from data; thus,
  sqrt(n)-estimation is feasible (see Web Appendix 1)". The claim is that "in any scenario where
  sqrt(n) estimation is possible" the bias is negligible relative to the SE and Wald inference is
  preserved.
- **Scope.** The title says "marginal point treatment effects". The analysis is for the marginal
  mean under treatment, extended to functions of two such means (ATE, relative risk, odds ratio).
  It "extends to data structures with missing outcomes, where the bound is with respect to the
  product of the G components". The paper adds: "The sample-size-based strategy will also apply to
  more general IPW estimators (e.g., those used for longitudinal data analyses), but the tuning of
  the constant will require separate simulations tailored towards the specific IPW estimator
  considered" (p. 1642).
- **n or effective n.** "When there is missingness in the outcome, n in our formula should be set to
  the number of observed outcomes rather than the total number of observations" (p. 1642). Neither
  the paper nor the `tmle` package uses a weight-based effective sample size. The package code is
  `5/sqrt(sum(Delta))/log(sum(Delta))`, with `Delta` the observed-outcome indicator, in
  `tmle` 2.1.1 (`R/tmle.R`, lines 1747-1749).
- **Discussion** (pp. 1648-1649): the `tmle` package default is this bound. `survtmle` and `ltmle`
  "accept fixed user-specified upper and lower bounds, with suggested default lower bounds of 0.001
  (survtmle) and 0.01 (ltmle)". The authors "hypothesize that for these TML estimators, a time-varying
  bound on the G components of the likelihood based on the number of observations contributing to
  the targeting step at each time t would have good performance", as future work, along with
  data-adaptive estimation of `c`. They also state that a bound "is not a panacea when there is a
  sparsity of information".

### 1.2 The supporting analysis (Web Appendix 1, Web Material pp. 2-6)

- **Setting:** the unstabilized IPTW estimator of `E[Y1]`, no missingness, **known** `g`.
  `B(b) = -f(b) b^{-1} integral_0^b F(x) dx`, which behaves like `-f(b) F(b)`, with
  `F` the cdf of `g(W)` and `f(g) = E(Y | A = 1, g)`. These steps use `f(x) ~ f(b)` on `(0, b]`.
- **Variance** `V(b)` is `O(1)` only if `F(b) = o(b)` in the sense `integral_b^1 F(x)/x^2 dx = O(1)`.
  With `F(b) ~ b` it grows like `log(1/b)`.
- **Rate:** with `F(b) = o(b)`, `b ~ n^{-1/2}` gives `B(b) = o(n^{-1/2})` and MSE `O(1/n)`. To also
  cover `F(b) ~ b` they recommend `b = n^{-1/2} / log n`, which costs at most a `log n` factor in
  the variance, in the case where the variance already grows like `log n`.
- **Estimated g** (p. 6): an informal decomposition argues the bias and variance have the same rates
  as with known `g`. There is no theorem for TMLE, none for a Super Learner `g`, and none for a
  product of time-specific factors.

**[derivation]** The condition is on the law of the propensity near 0. It is weaker than strict
positivity, and the plan's strict-positivity condition is a special case. The rule's bias bound
makes `sqrt(n) b_n = c / ln n`, which agrees with the plan's 0.48 at `n = 32,000` for `c = 5`. So
"negligible" holds only as `ln n` grows, and the paper's own simulation shows a bias to SE ratio near
0.27 at `c = 5` for the IPW estimator (Section 1.3).

### 1.3 Where the constant 5 comes from (Web Appendix 3, Web Material p. 9)

- `c` from 1 to 10 was evaluated for the **unstabilized IPW estimator** on the data-generating
  processes of simulation studies 1 and 2, with and without 15% missing outcomes, at `n` = 100, 1,000
  and 10,000 combined. "MSE was optimized at values c = 4, 5, 6, 7."
- Web Table 1, study 1 (continuous outcome, ATE), no missing outcomes: `c = 5` gives bias 0.061,
  variance 0.050, MSE 0.054 and bias to SE 0.27 (`c = 1`: 0.08; `c = 10`: 0.50). With missing outcomes
  the ratio at `c = 5` is 0.30. Study 2 (odds ratio): 0.17.
- The main simulations (p. 1642-1646) used **correctly specified** logistic models for `g` and the
  missingness. Study 1 had three covariates and a true PS from 0.01 to 0.99. Study 2 had five
  covariates and a PS from 0.0008 to 0.99. `n` was 100, 1,000 and 10,000, 500 draws each.
- **No source states that 5 was set for propensities near 0.5.** The constant is empirical, for the
  point-treatment IPW MSE.

### 1.4 The 2026 follow-up (Xu, Gruber and van der Laan, arXiv 2604.20059v2)

- Point-treatment ATE, continuous outcome, `n` = 500, 1,000 and 2,000, 500 draws. `c = 5` and `c = 6`
  are called "robust fixed truncation rules across many settings", but "the optimal truncation level
  varies with sample size": `c = 5` has the smallest mean MSE at `n = 500` and gets worse at 1,000
  and 2,000, where `c = 7` to 10 do best (p. 11). The paper proposes a Lepski-type adaptive selection
  with a brake.
- The EIF variance "may underestimate variability" under practical positivity violations. They
  compare a plug-in and a targeted-bootstrap variance estimator (their ref. 26, Tran et al.) and
  find the targeted bootstrap stable across truncation levels.
- It is a point-treatment study. It says nothing about cumulative weights.

## 2. R `ltmle` (version 1.3-0)

- **Default and wording.** `ltmle(..., gbounds = c(0.01, 1), ...)` and `ltmleMSM(..., gbounds =
  c(0.01, 1), ...)` (`R/ltmle.R` lines 331 and 463; `man/ltmle.Rd` lines 19 and 43). The argument
  text: "lower and upper bounds on estimated cumulative probabilities for g-factors. Vector of length
  2, order unimportant" (`man/ltmle.Rd` lines 93-94). The JSS paper's description is shorter,
  "lower and upper bounds on estimated g components" (PDF p. 13).
- **Code.** `CalcCumG <- function(g, gbounds) { cum.g <- rowCumprods(g); return(list(unbounded=cum.g,
  bounded=Bound(cum.g, gbounds))) }` (`R/ltmle.R` lines 2009-2012), called per regime at lines 1695
  and 1700. So the bound applies to the **cumulative product** at each A or C node. The unbounded
  cumulative g is also returned (NEWS, `cum.g.unbounded`). In the package's own `a02_intro` article,
  a row with unbounded cumulative g of 0.00399 shows bounded 0.01000.
- **No `n`-rate.** The bound is the fixed `gbounds` argument. The code has no `sqrt` or `log` of
  `n` in any bound computation (searched `R/ltmle.R`, `R/ltmle_sg.R`). The pkgdown listing puts
  `gbounds` under "Rarely needed (simple)".
- **Variance.** The default is `variance.method = "tmle"`: "compute both the robust variance estimate
  using TMLE and the influence curve based variance estimate (use the larger of the two)".
  `"ic"` "is fastest, but may be substantially anti-conservative if there are positivity violations
  or rare outcomes" (`R/ltmle.R` lines 208-216, signature line 331). With `"ic"`, a warning is raised
  when more than 1% of the cumulative-g ratios (unbounded over bounded) are below 1, that is when
  more than 1% of values are truncated (`CheckForVarianceWarning`, lines 641-643; NEWS entry for
  positivity warnings). The robust variance is unavailable for non-binary outcomes,
  `stratify = TRUE`, `gcomp = TRUE`, or a `deterministic.Q.function`.
- **Other packages.** `tmle` 2.1.1: lower bound `5/sqrt(n)/log(n)` with `n = sum(Delta)`, upper bound
  1 for the mean and ATE; for the ATT and ATC the pair is `c(lb, 1 - lb)` (`R/tmle.R` lines
  1841-1850; `man/tmle.Rd` "Details"). `survtmle`: `gtol = 0.001`, "the truncation level of predicted
  censoring survival". `lmtp` 1.5.4: `.trim = 0.999`, trimming density ratios above the 0.999
  quantile; the stored ratios are non-cumulative, n x tau (`R/lmtp_control.R`, `R/density_ratios.R`,
  `R/utils.R` lines 41-43).

**Observation outside the question [derivation]:** `src/cleverly/utils/bounds.py` states that
`"auto"` uses a fixed 0.025 for the ATT and ATC, as in R `tmle`. In `tmle` 2.1.1 the ATT/ATC lower
bound is the same rate `lb`, with upper bound `1 - lb`. The 0.025 may come from an older `tmle`
release, which was not checked. The same docstring says `tmle` resolves the rule at the row count;
`tmle` 2.1.1 uses the number of observed outcomes, which equals the row count when none are missing.

## 3. Longitudinal or cumulative-g `n`-rate rules

Searched: web search, OpenAlex works citing Gruber et al. (2022) filtered on longitudinal,
sequential, time-varying, weight and bound terms (55 citing works), and the package sources above.
**No published rule that lets a cumulative-g or longitudinal bound shrink with `n`, and no
`K`-dependent constant, was found.** A search cannot show that none exists.

What exists:

- **Gruber et al. (2022)**, p. 1649: the hypothesis above, with no rule, no theory and no simulation.
- **Package defaults:** fixed 0.01 on cumulative g (`ltmle`), fixed 0.001 on the censoring survival
  (`survtmle`), a 0.999 quantile cap on per-time density ratios (`lmtp`).
- **Schomaker et al. (preprint)**: LTMLE with fixed truncation 0.01 (automated) and 0.05 (manual),
  and a simulation grid of 0.01, 0.025 and 0.04 for `n` of 200, 600 and 1,000. They report that
  cumulative probabilities become small as time points are added. In their data analysis, for the
  manual LTMLE with poor weights, "most of them get truncated" so the clever covariate "can
  therefore hardly update the initial g-formula estimate". Truncation is described as reducing
  variability at the cost of bias.
- **Cole and Hernán (2008)**, pp. 660-661: for marginal structural models, weights are "progressively
  truncated" at percentiles `p` and `100 - p` to explore a bias-variance trade-off, with a suggestion
  of the 1st and 99th percentiles in their example. No sample-size rule.
- **Tran et al. (arXiv v1, 2018)**: a longitudinal TMLE simulation with a fixed truncation 0.001 on
  `g_{0:t}` (p. 9). At a null effect the coverage of the EIF-based interval fell from 0.93 at
  positivity parameter `beta_p = -2` to 0.78 at `beta_p = 0` (p. 13). The robust EIF approach reached
  coverage 1.00 at higher positivity stress, and the bootstrap gave 0.95 at `beta_p = -2` and 0.98
  at `beta_p = 0`. Two authors, Schwab and van der Laan, are also `ltmle` authors, but the `ltmle`
  documentation does not cite this paper. Only the 2018 version was read.
- Found by search and **not read**: Xiao, Moodie and Abrahamowicz (2013) on weight truncation for
  marginal structural Cox models; Léger et al. (2022); Ju, Schwab and van der Laan (2019) on adaptive
  truncation, which the plan already cites for the collaborative approach.

## What the plan can rely on

- The rule's text, its `n` (observed outcomes), the stated condition, and its scope as quoted in
  Section 1. The plan's wording "the code attributes it to Gruber et al." is correct.
- `ltmle` bounds the cumulative g at a fixed 0.01, with no `n` dependence, and takes the larger of
  the IC and robust variances by default.
- The extension to cumulative g is the project's own. The paper says the longitudinal constant needs
  separate simulations, and the 2026 follow-up shows `c` depends on `n` even for point treatment.

## Points for the plan review [derivation]

- The plan's "constant 5 was set for single-time propensities near 0.5" has no support in these
  sources. The accurate statement is Section 1.3.
- Kish `n_eff` is the project's choice. The paper and `tmle` use the number of observed outcomes. The
  paper's own hypothesis would use the number of observations at each node.
- The paper's theory assumes `F(b) = o(b)` for the law of the propensity near 0, derived for known
  `g` and unstabilized IPW. The plan's section 2(b) restates it as strict cumulative positivity, which
  is sufficient and stronger.

## Not read

- The published version of Tran et al. (2023) and of Schomaker et al.
- Web Appendix 2 of Gruber et al. (the CTMLE truncation strategy).
- Xiao et al. (2013), Léger et al. (2022), Ju et al. (2019).
- Earlier `tmle` releases, which would explain the 0.025 for the ATT.
