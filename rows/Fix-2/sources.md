# Fix-2 source read: degrees-of-freedom and t-reference corrections for studentized max-t bands and IC Wald intervals

**Serves Fix-2 (simultaneous bands below 0.95) and Fix-3 (Wald intervals in small strata and sparse
arms).** First-hand read on Eric's machine, 2026-11-12, for the coordinator's brief (and its addition
of Long and Ervin 2000). Files are in `cleverly-references\Fix-2\` (earlier items are in
`Fix-3\`). **[derivation]** marks this session's own reasoning, never a source's claim. "Not read"
means exactly that, and nothing below rests on it. The Fix-3 note (`rows/Fix-3/sources.md`) already
covers Bell-McCaffrey, Imbens-Kolesar, Pustejovsky-Tipton and Fay-Graubard in a first pass; this
note adds what the brief asked for and the sources found while looking.

## What was read directly, and what was not

| item | what was read | status |
| --- | --- | --- |
| Kauermann and Carroll 2001, *JASA* 96(456):1387-1396 | **SFB 386 Discussion Paper 189 (28 Feb 2000)**, the authors' earlier version, from LMU's repository copy (via the Internet Archive snapshot of 17 Nov 2023). The text layer is unreadable, so it was read from page images (pp. 1-13 of 18). | **Obtained in the earlier version.** The JASA version was **not** read; numbering and numbers may differ. |
| Long and Ervin 2000, *Am Statistician* 54(3):217-224 | **Revised draft of 22 Sep 1999**, the authors' own copy, from the Internet Archive snapshot (8 Aug 2017) of `indiana.edu/~jslsoc`. | **Obtained as a draft.** Published version not read. |
| Hothorn, Bretz and Westfall 2008, *Biom J* 50(3):346-363 | **LMU Department of Statistics Technical Report 19 (2008)**, the authors' version, and the `multcomp` vignette `generalsiminf` built from the same text (CRAN). | **Obtained as the authors' version.** The Biom J pagination is not matched. |
| Pipper, Ritz and Bisgaard 2012, *JRSS C* 61(2):315-326 | **Not obtained** (Wiley/OUP closed). Read only the `multcomp` manual entry for `mmm` and **Pallmann, Ritz and Hothorn (2018)**, which re-derives the method and extends it to small samples. | **Not read.** What is said below about it is from those two. |
| Hall 1988, *JRSS B* 50(1):35-45, and Hall 1992 §2.6, §3.6 | **Not obtained** (closed). | **Not read.** The earlier reading of Hall 1986 and Hall 1988 (*Ann. Statist.*) in `band-finite-sample-sources.md` §3 and §3a is cited, not redone. |
| van der Laan 2017, arXiv:1708.09502 v1 | Abstract, §3 (bootstrap definitions), §4 (conservative interval), §6 Discussion. | **Read.** It contains no df or t-reference rule and no simulation. |
| Tran et al. 2023, Appendix B | Theorem 1 and its proof (pp. 26-27), published version. | **Read.** No df rule. |
| Fay and Graubard 2001, Appendices A and B | Author copy (`saws` package), pp. 15-17. | **Read.** |
| Imbens and Kolesar 2016, *REStat* 98(4):701-712 | **March 2016 author draft** (Internet Archive snapshot of `princeton.edu/~mkolesar`) and the NBER WP 18478 read earlier; Kolesar's `dfadjust` vignette (CRAN) for the implemented formulas. | **Published version not read** (closed). |
| Pustejovsky and Tipton 2018, *JBES* 36(4) | arXiv v2 (6 Nov 2022), read earlier; the CRAN `clubSandwich` vignette "Wald tests of multiple-constraint null hypotheses". | **Published version not read** (closed). |
| Kish 1965, *Survey Sampling* | Not obtained (book). Cited only in Bell and McCaffrey's reference list. | **Not read.** |

## Verdict (read this first)

**1. Max-t bands: no source gives a df or t-reference rule that was validated for IC-based bands.**
The only df rules for a max-t (equicoordinate) quantile are in **Pallmann, Ritz and Hothorn (2018)**, built
on **Pipper et al.'s stacked-IC covariance**. They are the rules `ν_min = min_j(n_j - q_j)` (residual df of
the marginal models), the average, comparison-specific df with per-comparison multivariate t, and a
copula (§2.3, §2.4). All use residual df of Gaussian linear models, not an IC-based moment match, and they
were checked only on Gaussian data with 3 to 20 subjects per arm. Hothorn et al. themselves give the exact
multivariate t only when `ν = n - p - 1` for linear models and the **normal** reference for every other model
(§3). The `mmm` function documents "The reference distribution is always multivariate normal".

**2. For a single IC interval, the moment-based (Satterthwaite) df is the best-supported correction, and it
has a precise, source-supported form for a general IC term:** Fay and Graubard's Appendix A matches a Gamma to the
first two moments of the sandwich quadratic form, `d = {trace(B_1 Ψ)}² / trace(B_1 Ψ B_1 Ψ)`. Their Appendix B shows that
with the **realised** terms plugged in for the cluster variances, `d̂ = R / (1 + (R-1)/(K-1)²)` with
`R = {Σ(Z_i - Z̄)²}² / Σ(Z_i - Z̄)⁴`, which is **a Kish-type effective count of the squared centred terms**. With the working-model
(smoothed) variances `d̃ = K - 1`, exact for the balanced normal case. The realised-term version was
conservative in their simulations.

**3. A different correction, not a df, is the closest published match to the Fix-5 and Fix-3 dispersion
problem:** Kauermann and Carroll show that the coverage deficit of a sandwich interval is set by the **variance of the variance
estimate**: `P{θ ∈ CI} = 1 - α - φ(z_p) var(σ̂²) (z_p³ + z_p)/(8σ⁴) + O(n^-3/2)` (their Theorem 2, display (8)), and correct it by
choosing `p̃ > p` that solves display (9). They require `σ̂²` independent of `θ̂ - θ`.

**4. Which of these a plan can use (my reading, not a source's claim).**
- **Single IC intervals (Fix-3):** the Satterthwaite t or the Kauermann-Carroll quantile. **[derivation]** For a mean-type
  estimator with IC terms `D_i` and `σ̂² = n^-1 Σ D_i²`, the two are close relatives: `var(σ̂²)/σ⁴ = (κ - 1)/n` for IC kurtosis `κ`, so the
  moment-matched df is `ν = 2n/(κ - 1)` (equal to `n` at the normal `κ = 3`), and the Kauermann-Carroll adjustment is driven by the same
  `(κ - 1)/n`. The Kish count of the squared terms is `(ΣD²)²/ΣD⁴ ≈ n/κ`, about half the moment-matched value when `κ` is large; that
  is why Fay and Graubard's realised-term df was conservative: it is a third of `n` at the normal `κ = 3`, and a rule built on the Kish count
  alone would be conservative for the same reason.
- **Bands (Fix-2):** use the single-interval df inside a max-t with `ν` as the multivariate t's df, as Pallmann et al. do, and check
  against a design where the df differs across comparisons. The min-df rule is conservative and the average-df rule over-rejects (their Figure 3).
  None of this is validated for bands of IC estimators; the Chernozhukov-Chetverikov-Kato multiplier bootstrap in the Fix-3 note is the only
  other source and is asymptotic.

## Table of corrections

| source (version read) | rule | df or quantile | conditions | validated in | gain reported | general IC? |
| --- | --- | --- | --- | --- | --- | --- |
| Hothorn, Bretz, Westfall (TR 19, 2008) | max-t via multivariate `t_k(ν, R)` or `N_k(0, R)` | `ν = n - p - 1` for linear models; normal for all other models | asymptotic normality plus a consistent covariance; exact t only for normal linear models | worked examples | none stated | **Yes** (for estimates with a consistent covariance) but **no df rule** |
| Pipper et al. 2012, as described by Pallmann et al. | stacked IC covariance across marginal models, multivariate normal reference | none (asymptotic) | models fitted to the same data; IC from score contributions | **not read** | "less conservative than Bonferroni" (`multcomp` manual) | **Yes** (score-based IC) |
| Pallmann, Ritz, Hothorn 2018, *Stat Med* 37(9):1562-1576 (author version) | multivariate t with `ν_min = min_j(n_j - q_j)`, average, per-comparison df, or copula | residual df; `n_k - 1` for within-treatment comparisons | Gaussian marginal models; heteroscedastic, correlated | `q`, `m` in {3, 4, 5}; `n_k` in 3-20; 5000 datasets | at `n_k = 4` asymptotic FWER up to 12% (17% at `n_k = 3`); min-df holds near 5% (about 6% at `n_k = 3`) | **Partly**: the covariance is IC-based; the df is not |
| Fay and Graubard 2001 | `F(1, d)` with moment-matched `d`; bias-corrected `V_a` | `d̂_H`, `d̃_H` (Appendix A), Kish-type `R` form for realised terms (Appendix B) | `K` independent terms, working variance; independence of numerator and denominator quadratic forms | normal model, GEE, conditional logistic, Cox; K = 20 | standard sandwich size 0.071; `V_s` with `F(1, d̃)` 0.055; exact for the balanced normal case | **Closest** (estimating equations) |
| Bell and McCaffrey 2002; Imbens and Kolesar (2012/2016) | HC2 with `K_BM = tr(G'G)²/tr((G'G)²)`; IK uses a Moulton-model `Σ̂` | eigenvalue-based df | linear regression, working `V = I` (BM) | Behrens-Fisher N = 30, N_1 = 3; clustered samples | EHW normal 0.77; BM df near nominal | **No** (regression) |
| Pustejovsky and Tipton 2018 | CR2 with `ν_M` (display (11)); AHT `F(q, η - q + 1)` for `q`-dimensional tests | model-assisted Satterthwaite | working model | 15-50 clusters | AHT rejection 0.019-0.054 | **No** (regression), but the `q`-dimensional test is the multi-parameter analogue |
| Kauermann and Carroll (SFB 386 Paper 189, 2000) | adjusted normal quantile `z_p̃` from display (9) | none | `σ̂²` independent of `θ̂ - θ`; `var(σ̂²)` known or estimated by display (11) | normal, Laplace, uniform designs; logistic and Poisson | `n = 10`, nominal 90%: 88.5-88.9% versus 84.2-86.3% for `t_{n-2}`; `n = 20`: 89.5-90.3% versus 86.5-88.5% | **Yes** (GEE, quasi-likelihood), needs `var(V̂)` |
| Long and Ervin (1999 draft) | use HC3 when `N < 250` | none | OLS | `N` = 25 to 1000, 1000 reps | HC0 wrong when `N <= 250`; HC3 well-behaved down to `N = 25` | **No** (OLS) |
| van der Laan 2017 | bootstrap of the HAL-TMLE; conservative sup-norm interval | none | HAL-TMLE conditions | no simulation | none | **Yes** (HAL-TMLE) |

## 1. Hothorn, Bretz and Westfall (2008)

LMU Technical Report 19 (the authors' text); the `multcomp` vignette has the same content.
- **Framework (§2).** `Θ̂_n` asymptotically normal with a consistent covariance estimate; `T_n = D_n^-1/2(K θ̂_n - m) → N_k(0, R)`
  with `R_n` treated as the true correlation matrix; probabilities `P(max|T_n| <= t)` are continuous in `R_n`.
  "In cases where `T_n` is assumed multivariate t distributed with `R_n` treated as the estimated correlation matrix, we have similar
  convergence as the degrees of freedom approach infinity" (end of §2).
- **The df rule (§3).** "A stronger assumption ... is exact normality ... in the typical situation of linear models with normal i.i.d.
  errors ... the exact distribution of `T_n` is a k-dimensional multivariate `t_k(ν, R)` distribution with `ν` degrees of freedom
  (`ν = n - p - 1` for linear models)". The max-t statistic's distribution is `g(R, t) = ∫...∫ φ_k(x; R, ν) dx` with either the limiting normal
  (`ν = ∞`) or the exact multivariate t (`ν < ∞`) (display (5)); `R` is estimated and plugged in.
- **Software statement (`multcomp` manual, `glht`).** "`glht` extracts the number of degrees of freedom for models of class `lm`
  ... and the exact multivariate t distribution is evaluated. For all other models, results rely on the normal approximation.
  Alternatively, the degrees of freedom ... can be given by the additional `df` argument". A **single** df is used for all components.
- **No Satterthwaite or heteroscedastic df, and no simulation of coverage.** The paper's examples are worked data analyses.

## 2. Pipper et al. (2012) through Pallmann, Ritz and Hothorn (2018) and the `multcomp` manual

Pipper et al. was **not read**. What is below comes from the author version of Pallmann et al. (ORCA), whose §2.1 re-derives the method, and the
`mmm` entry of the `multcomp` manual.
- **Method (Pallmann §2.1).** Fit one marginal model per time point or endpoint; stack the per-observation IC
  `ψ_ij = -I_j^-1 ψ_ij` (score based) into `ψ_i = (ψ_i1, ..., ψ_im)`; `n^1/2(θ̂ - θ) = n^-1/2 Σ ψ_i + o_P(1) → N(0, Σ)` with `Σ̂ = n^-1 Σ ψ̂_i ψ̂_i'`.
  This is an **IC-based covariance for a max-t** across marginal models, and it needs the same observations in every model.
- **Small-sample df (§2.3, §2.4).** Replace the normal by a multivariate t. `ν_j = n_j - q_j` is the residual df of the `j`-th marginal
  model; for outcome-wise treatment comparisons use `ν_min = min_j ν_j` (conservative under imbalance) or the average
  `ν̄ = m^-1 Σ ν_j`; for treatment-wise comparisons of outcomes use `ν_k = n_k - 1`, min or average. Non-integers are rounded down. For a joint
  ("duplex") family the df differ (their example: `q = 4`, `n_k = 10` gives `ν_j = 36` and `ν_k = 9`), and the standard multivariate t takes one
  df, so they offer the minimum, a weighted average, comparison-specific df with a separate multivariate t per comparison, or a normal or t
  copula on univariate t margins with those df.
- **Evidence (§3).** Gaussian, correlated and heteroscedastic data, `q, m` in {3, 4, 5}, `n_k` from 3 to 20, 5000 datasets. The asymptotic
  procedure's size reaches 12% at `n_k = 4` and 17% at `n_k = 3` for treatment comparisons, and exceeds 50% at `n_k = 3` for outcome comparisons
  (7-9% at `n_k = 20`); the `ν_min` variant "keeps the nominal FWER very well, with only minor α inflation (around 6%) for samples as small as
  `n_k = 3`" and the `k_min` variant is "slightly conservative with test sizes between 3.5 and 4.5%" for many-to-one. Duplex (Figure 3): "the average
  DF leads to clearly too many rejections of H0, even for sample sizes of `n_k >= 10`"; the minimum is "slightly conservative"; comparison-specific
  critical values "work well unless the sample size becomes too small (`n_k < 5`)", where only the copula keeps FWER control and is conservative.
  Power is higher than Bonferroni by up to 15 points at `n_k = 5` (20 points for outcome means).
- **Limits.** All simulations are Gaussian; the df are model-based residual df, not estimated from the IC; binary or heavy-tailed data and
  an IC from a TMLE are not studied. The `mmm` entry says the "reference distribution is always multivariate normal" unless a `df` is given.

## 3. Hall (1988, 1992)

The *JRSS B* 50(1) paper and the book chapters were **not obtained**. The earlier reading of Hall (1988) and Hall (1986), both *Ann. Statist.*, in
`band-finite-sample-sources.md` §3 and §3a holds: percentile-t is second-order correct; for the studentized mean the one-sided coverage error is
`π_STUD(α) = α - n^-1(κ - (3/2)γ²)(1/6) z_α(2z_α² + 1) φ(z_α) + O(n^-3/2)`, and the equal-tailed two-sided interval has coverage error `O(n^-1)` for the
percentile-t and the normal interval alike. The symmetric-interval result (`O(n^-2)`) was **not verified**; a search snippet attributes it to Hall and
Martin (1988) *Austral. J. Statist.* ("On the bootstrap and two-sample problems") and that paper was not read.

## 4. Kauermann and Carroll (2001), read as SFB 386 Paper 189 (2000)

Read from page images (pp. 1-13). The JASA numbering may differ.
- **Abstract (p. 1).** "Under certain circumstances ... when the quasilikelihood model is correct, the sandwich estimate is often far more variable than
  the usual parametric variance estimate ... In fact the use of sandwich estimates combined with t-distribution quantiles gives confidence intervals
  with coverage probability falling below the nominal value. We propose a simple adjustment ... where the adjustment explicitly considers the variance of
  the sandwich estimate."
- **Efficiency (§1, §2.2, Theorem 1 on p. 4).** For simple linear regression the sandwich variance of the slope has asymptotic efficiency equal to
  "the inverse of the sample kurtosis of the design values" (Example 2: three times the variability of the model-based estimate for a normal design, six
  times for a Laplace design); the same holds in logistic regression at the null and is worse for Poisson. Theorem 1, display (4): under the homoscedastic linear model
  `var(V_sand,u)/var(V_model) >= {n^-1 Σ a_i⁴}{n^-1 Σ a_i²}^-2 >= 1`, with `a_i = z'(X'X)^-1 x_i`. **[derivation]** The middle factor is `n` divided by Kish's
  effective number `(Σ a_i²)²/Σ a_i⁴` of the weights `a_i²`; the paper does not name Kish. So the sandwich's variance inflation over the model-based estimate
  is, in this setting, exactly the ratio of `n` to a Kish effective sample size.
- **Theorem 2 (§4.1, p. 8), display (8).** For `θ̂ ~ N(θ, σ²/n)` and `σ̂²` an unbiased variance estimate independent of `θ̂ - θ`, the coverage of
  `[θ̂ ± z_p σ̂/√n]` is `1 - α - φ(z_p) var(σ̂²)((z_p³ + z_p)/(8σ⁴)) + O(n^-3/2)`: the undercoverage is linear in `var(σ̂²)`.
  "The postulated assumption of independence of `σ̂²` and `θ̂ - θ` holds in a normal regression model if `σ̂²` is calculated from fitted residuals".
  They state that t quantiles do not correct the undercoverage in general and cite Rothenberg (1988, p. 1005) for a related adjustment.
- **Adjustment (§4.2, p. 9), display (9).** Choose `p̃ > p` with `p = p̃ - φ(z_p̃) var(σ̂²)(z_p̃³ + z_p̃)/(8σ⁴)` (solved numerically) and use `z_p̃`; the
  unknown `σ²` cancels when `var(σ̂²)/σ⁴` is known. Example 5: with `var(σ̂²) = 2σ⁴/(n - 1)` the adjusted quantile reproduces the exact t quantile
  (Table 1: `n = 5`, p = 0.95: `t = 2.132`, `z_p̃ = 2.095`, coverage 0.948; `n = 15`: 1.761 and 1.761).
- **Variance of the sandwich estimate (p. 10, displays (10)-(11)).** `var(V_sand,u) = 2 trace(MM) + Σ_k {E(ε̇_k⁴) - 3} m_kk²`, neglecting plug-in
  effects. Example 6: with an individually balanced design the lower bound `2σ⁴/{n²(n-1)}` is reached, so `z_p̃ >= t_{p,n-1}` and "undercoverage is not an issue".
- **Simulation (pp. 11-13, Tables 2-3).** Normal responses with working independence, covariate designs normal, uniform, Laplace; `m = 4` observations per unit;
  2000 simulations; 90% interval. At `n = 10`: the adjusted quantile gives 88.5-88.9% coverage (88.5-90.2% for correlated responses) versus 84.2-86.3% for
  `t_{n-2}` quantiles and 86.4-87.6% for the jackknife of MacKinnon and White's formula (13). At `n = 20`: 89.5-90.3% versus 86.5-88.5% and 88.2-89.8%.
  For logistic and Poisson data the adjustment "shows slight overcoverage" (plug-in effects neglected), and for Poisson with Laplace covariates "can not
  entirely compensate the undercoverage"; the jackknife "behaves comparably".
- **Limits.** The independence of the variance estimate and the point estimate is assumed; **[derivation]** for a skewed IC the sample mean and sample variance
  are correlated through the skewness, a term absent from display (8); the Hall expansion above includes a skewness term `-(3/2)γ²`. Plug-in effects are neglected.

## 5. Long and Ervin (2000), read as the 22 Sep 1999 draft

The authors' own copy; the published *American Statistician* version is not read.
- **Abstract.** "HC0 often results in incorrect inferences when `N <= 250`, while three relatively unknown, small sample versions of the HCCM, and
  especially a version known as HC3, work well even for `N`'s as small as 25." Recommendations: correct with an HCCM whenever heteroscedasticity is
  suspected; do not gate on a screening test; "when `N <= 250`, the HCCM known as HC3 should be used".
- **Design.** OLS, `N` = 25, 50, 100, 250, 500, 1000, 1000 replications per cell, four heteroscedasticity patterns and a homoscedastic control.
- **Results.** Homoscedastic case: OLS tests have the best size; HC3's is "nearly as good ... even at N = 25"; HC2, HC1, HC0 have increasing
  size distortion for `N <= 100`; all tests agree for `N >= 250`. Power: HC3 and OLS have less power than HC0-HC2 until `N >= 250`, and HC0-HC2's
  advantage "is reduced by about half" once their over-rejection is adjusted for. Heteroscedastic cases: HC3 best for the coefficients most
  affected; HC2 somewhat better for others; HC0 size distortion does not decrease as `N` increases in some designs. By `N = 100` the HC tests are nearly
  identical to those using the OLS covariance in the homoscedastic case.
- **Applies to** OLS only. **[derivation]** The cross-fitted IC has no analogue of the leverage `h_ii`, so the HC2/HC3 inflation has nothing to repair (see the
  Fix-3 note's second point); HC3's rule is about a bias in the plug-in variance, not about its dispersion or the t reference.

## 6. van der Laan (2017) and Tran et al. (2023) Appendix B

- **van der Laan 2017 (arXiv:1708.09502 v1).** No df, t or Satterthwaite rule. §3 gives a bootstrap interval
  `[ψ_n + q_{0.025,n}^#/n^1/2, ψ_n + q_{0.975,n}^#/n^1/2]` for the HAL-TMLE from the bootstrap law of `n^1/2(ψ(Q_n#) - ψ(Q_n))`, and says "it is not clear if
  [studentizing by a bootstrap variance estimate] has any advantage"; §4 gives a conservative interval `ψ_n ± C(M_1, M_2, M_3) q_{n,0.95}/n^1/2` from a
  sectional-variation-norm bound (display (12)), with `q` the bootstrap or theoretical 0.95 quantile of the sup norm of an empirical process, and says its
  bound constants are not concretely specified. §3 ends with "it will be of interest to compare both bootstrap methods through a simulation study" and there is
  none in the paper. §6: "the exact second-order remainder could be easily larger than the leading empirical process term ... one has to pay a significant price for
  using the computationally attractive influence curve based confidence intervals, by generally reporting overly optimistic confidence intervals."
- **Tran et al. 2023 App. B.** Theorem 1 is the bootstrap-consistency result for the TMLE with a fixed initial estimator (Donsker and remainder conditions B0-B2); it has
  no df or finite-sample content. See the Fix-5 note (`rows/Fix-5/sources.md`).

## 7. Fay and Graubard (2001) Appendices A and B

Author copy, pp. 15-17.
- **Appendix A.** Under approximation (2), `C'(θ̂ - θ_0) ≈ U'B_0U` with `B_0 = F Vm C C' Vm F'`, and `C'V_aC = Σ U_i'H_iV_mCC'V_mH_iU_i = U'B_1U` with
  `B_1 = G'MG`, `G = I - V_mF'Ω̂`. Three conditions yield the `F_{1,d}` form: (1) `σ^-2 U'B_0U ≈ χ²_1` by the Lyapunov CLT; (2) `σ^-2 d U'B_1U ≈ χ²_d` by matching a Gamma to
  the mean `trace(B_1 Ψ)` and variance `2 trace(B_1ΨB_1Ψ)` of the weighted chi-square sum (Searle 1982, p. 355), with `Ψ = blockdiag(Ψ_1, ..., Ψ_K)` the covariance of `U`, so
  `d = {trace(B_1Ψ)}² / trace(B_1ΨB_1Ψ)`; (3) the two quadratic forms are approximately independent, which the authors say holds under correct specification of the working
  variance, through `B_0 B_1 ≈ 0` (the exact proportionality condition is garbled in the author copy's text layer and was not read from an image).
- **Appendix B (normal model, identical designs).** With `Z_i` standardized iid normal, `T_a² = ((K-1)/K)T_s² ~ F_{1,K-1}` because `H_i = I_p{K/(K-1)}^{1/2}`. The smoothed
  estimators give `d̃ = d̃_H = K - 1`, and the plug-in estimators give `d̂ = d̂_H = R/(1 + (R-1)/(K-1)²)` with `R = {Σ_{i=1}^K(Z_i - Z̄)²}² / Σ_{i=1}^K(Z_i - Z̄)⁴`.
  **[derivation]** `R` is Kish's effective number for weights `(Z_i - Z̄)²`, `(Σw)²/Σw²`; for iid normal `Z` it is about `K/3`, so the realised-term df is small and conservative, which
  matches their reported `V_s` with `F(1, d)` size 0.034 against 0.055 for the smoothed `d̃` at `K = 20`.
- **Reference given but not read:** Lipsitz and Ibrahim (1999), *The Statistician* 48:495-506, "A degrees-of-freedom approximation for a t-statistic with heterogeneous variance".

## 8. Imbens and Kolesar (2016) and Pustejovsky and Tipton (2018): what the published versions might add

- **Imbens and Kolesar, March 2016 draft.** Abstract: BM df is "a natural extension of a principled approach to the Behrens-Fisher problem"; "substantial
  improvements in coverage rates even for samples with fifty or more clusters"; "We recommend researchers routinely calculate the Bell-McCaffrey
  degrees-of-freedom adjustment to assess potential problems". Section 2.5 and the df formulas match the NBER 2012 text summarised in the Fix-3 note.
  Kolesar's `dfadjust` vignette (Dec 2024) gives the implemented forms: `f_BM = tr(G'G)² / tr((G'G)²)`; `f_IK = tr(G'Σ̂G)² / tr((G'Σ̂G)²)` with `Σ̂` from the Moulton (1986)
  model `Σ_s = σ²I + ρ ...`; and a worked example that "in spite of moderate data size, the effective number of observations is small since there are only
  three treated units" (`n = 1000`, three treated units: HC1 s.e. 0.889, HC2 s.e. 1.088, adjusted s.e. 2.374 on 2.01 df). It also says the HC2 estimate is unbiased under homoskedasticity if
  the contrast loads only on regressors with within-cluster-orthogonal partials (Lemma 1).
- **Pustejovsky and Tipton.** The `clubSandwich` vignette confirms the `HTZ` test (Hotelling-type, df from a generalised Satterthwaite) as the default for multi-constraint hypotheses. The
  published JBES version was not read.

## What a plan can take, and what it still has to derive

1. **Take:** the moment-matched df form (Fay-Graubard Appendix A; Bell-McCaffrey display; Imbens-Kolesar's `K_BM`), which is the same idea with different working variances.
2. **Take with a check:** the Kauermann-Carroll quantile adjustment, with `var(V̂)/V²` taken from the fourth moment of the IC terms, and a witness for the skewness term it omits.
3. **Derive:** a df or adjusted quantile for an IC of a cross-fitted TMLE whose terms are skewed and heavy-tailed; a df for a max-t over `k` such ICs (Pallmann's `ν_min` is the only tested
   starting point and it is for Gaussian marginal models); the handling of the dependence between `V̂` and `θ̂` for a skewed IC.
4. **Do not rely on:** Pipper et al. (not read), Hall (1988) JRSS B and Hall (1992) §2.6, §3.6 (not read), the published versions of Imbens-Kolesar and Pustejovsky-Tipton, and Kish (1965).

## Not read

Pipper, Ritz and Bisgaard 2012 (read only through two descriptions); Hall 1988 *JRSS B* and Hall 1992 §2.6, §3.6; Hall and Martin 1988; Kish 1965; Lipsitz and Ibrahim 1999; Rothenberg 1988;
the JASA version of Kauermann and Carroll (2001); the published versions of Long and Ervin (2000), Imbens and Kolesar (2016), Pustejovsky and Tipton (2018) and Hothorn, Bretz and Westfall (2008);
Kauermann and Carroll's pp. 14-18 (appendix proofs).
