# Fix-3 source read: small-sample corrections for influence-curve Wald intervals and bands

**Serves Fix-2 (simultaneous bands below 0.95) and Fix-3 (Wald intervals in small strata and sparse
arms).** First-hand read on Eric's machine, 2026-11-12, for the coordinator's brief of that date (12
sources). Files are in `cleverly-references\Fix-3\` (PDFs and `pdftotext` extracts). **[derivation]**
marks this session's own reasoning, never a source's claim. "Not read" means exactly that, and
nothing below rests on it.

**Access.** Four items were not obtained: Kauermann and Carroll (2001), Long and Ervin (2000),
Hall (1992), and the Springer chapter of Coyle and van der Laan (2018). Several others were read
in a working-paper, arXiv or author-hosted version, listed in the table. Hosts with certificate errors
(`jslsoc.sitehost.iu.edu`, `qed.econ.queensu.ca`, `www.princeton.edu`) were not bypassed. No shadow
library was used. Eric can supply the missing items through a library.

## Verdict (read this first)

**No source validates a small-sample correction for an influence-curve (IC) interval of a TMLE or
DR-TMLE in a stratum of about 400 rows with a bounded mean near 1.** The corrections that carry the
most evidence (HC2/HC3, Bell-McCaffrey, CR2, Fay-Graubard) are validated for least squares, GEE, Cox
and conditional logistic regression. The two sources that do test TMLE (Tran et al.; Coyle) use
parametric or kernel nuisances, binary outcomes with mid-range means, n = 100 to 1000, and do not
reach the sparse-arm regime. What a choice for Fix-3 can rest on, in order of strength:

1. **A Satterthwaite-type t reference distribution on the existing Wald interval** (Welch 1951 as
   used by Imbens and Kolesar; Bell and McCaffrey 2002; Fay and Graubard 2001; Rothe 2017). It keeps
   the point estimate, needs no bias-reduction step, and has simulation evidence across many
   settings. Its failure mode is documented: it is conservative when the estimated df drops below
   about 5 (Bell and McCaffrey, Discussion), and a df estimated from the realised residuals is noisy
   and conservative (Bell and McCaffrey §4; Imbens and Kolesar §3.3). **This is the correction I
   would register for Fix-3**, with the df taken from a working model and not from the realised
   IC terms. The df rule for a general IC is **[derivation]**, not in any source; see "What the pick
   needs" below.
2. **Leverage-type inflation of the residual (HC2, HC3, CR2).** These repair the bias of the
   plug-in variance when the fitted model overfits its own observation (`E û² = (1 - h_tt) σ²`,
   MacKinnon and White §2). **[derivation]** With cross-fitted nuisances, a unit's residual does not
   enter its own nuisance fit, so the shrinkage that HC2 corrects is largely absent and the correction
   has nothing to repair. Do not carry it over without a witness cell.
3. **Tran et al. (2023) robust EIF variance and modified-TMLE bootstrap.** Aimed at positivity
   violations, where the empirical IC variance is anti-conservative (coverage 0.945 falling to 0.872).
   The robust variance over-covers (0.98 to 1.00 under strong violations) by construction, so it is a
   diagnostic or an upper bound, not a calibrated interval. The bootstrap held 0.95 to 0.97 in the
   authors' simulations (n = 500, correct parametric nuisances).
4. **Targeted bootstrap with BCa (Coyle).** Evidence at n = 100, 250, 1000 for one smooth design. Joint
   targeting of the parameter and its variance is required for non-Wald intervals.
5. **Bounded mean near 1.** Only Brown, Cai and DasGupta (2001) speak to it, for an i.i.d. Bernoulli
   mean: the Wald interval's worst-case coverage is 0.905 with np >= 10 and 0.870 with np >= 5; the
   Wilson interval's is 0.938 and 0.936. The arcsine interval fails at the edge and the logit
   interval is long. These facts do not transfer to a weighted IC without a derivation.
6. **Bands (Fix-2).** Chernozhukov, Chetverikov and Kato give a multiplier-bootstrap theory whose
   bound is of order `(n^-1 B_n² log^7(pn))^{1/6}`. **[derivation]** At n = 400 and p = 11 the
   `log^7` factor alone makes the bracket `7.3e3`, so the bound exceeds 1 and says nothing at this
   size. The theory is asymptotic only; it cannot be the small-sample argument for a band.

**What the pick needs (not in any source).** (a) A df rule for a scalar IC estimator. **[derivation]**
Under working normality of independent terms `D_i ~ N(0, s_i²)`, `V̂ = n^-2 Σ D_i²` has
`E V̂ = n^-2 Σ s_i²` and `Var V̂ = 2 n^-4 Σ s_i⁴`, so Satterthwaite gives `ν = (Σ s_i²)² / Σ s_i⁴`.
Plugging in the realised `D̂_i²` for `s_i²` is the "feasible Welch" df that Bell and McCaffrey and
Imbens and Kolesar found conservative. Bell and McCaffrey instead take `s_i²` from the working model.
For a TMLE the model-assisted `s_i²` would be the fitted conditional variance of `D_i` given
`(A_i, W_i)`. With a bounded mean near 1 and 9 expected non-events, most `s_i²` mass sits on a few
units, so `ν` is small and the t quantile widens the interval; this is the effect the Fix-3 cells
need, but whether the size is right is an empirical question. (b) A registered study with a cell on
a non-H1 law, per `guide/science.md`, because Fay and Graubard find the F-correction too
conservative in unbalanced designs. (c) A refusal or withholding status when the estimated `ν` is
below about 5, per Bell and McCaffrey.

## Table of sources

For each item: the exact correction, its conditions, where it was validated, the coverage gains
reported, and whether it applies to a general (nonparametric) IC. "IC" means an asymptotically
linear estimator with an influence curve, as in `tmle`.

| # | source (version read) | correction | conditions | validated in | coverage gain reported | general IC? |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tran, Petersen, Schwab, van der Laan 2023, *J Causal Inference* 11(1) (published OA version) | (a) "robust" plug-in EIF variance; (b) bootstrap of the targeting step of a modified TMLE with non-robust clever covariate, Wald on the bootstrap variance | (a) both `g_n` and `Q̄_n` consistent; (b) same as asymptotic linearity of the TMLE | point treatment n = 500, 1000 reps, correct parametric `g` and `Q`, positivity parameter `p` from -2 to 0; 3-time-point longitudinal, misspecified `Q` | empirical EIF 0.945 to 0.872; robust 0.95-0.96 up to at least 0.99; bootstrap 0.95-0.97 | **Yes** (any asymptotically linear estimator solving the EIF; stated for TMLE and AIPW) |
| 2 | Rothe 2017, *Econometrica* 85(2):645-660 (**IZA DP 8758, Jan 2015**; journal version not read) | Student t quantile with df from the smallest cell (conservative) or Welch-Satterthwaite df over cells | covariate partition into cells; finite-sample guarantee needs outcomes to be a scale mixture of normals; otherwise first-order coverage error equals the normal interval's | SATE, one binary covariate, n = 1000, N_1(1) from 250 down to 2, 100,000 reps | standard interval off by almost 25 points at N_1(1) <= 24; conservative interval within 1 point above nominal | **No** (cell means; df from cell sizes) |
| 3 | Kauermann and Carroll 2001, *JASA* | | | | | **Not obtained** |
| 4a | MacKinnon and White 1985, *J Econometrics* 29(3):305-325 (**QED WP 537, 1983**; journal version not read) | HC1 `n/(n-k)`; HC2 `û²/(1 - k_tt)`; HC3 jackknife `(n-1)/n [X'ΩX - n^-1 X'uu'X]` | OLS with independent errors | OLS, n = 50, 100, 200, 2000 reps, six error designs | worst case n = 50: HC3 rejects 3.1% at nominal 1%; HC2 4.7%; HC1 6.8%; OLS 27.2% | **No** (needs `h_tt` of a linear smoother) |
| 4b | Long and Ervin 2000, *Am Statistician* 54(3):217-224 | | | | | **Not obtained** |
| 5a | Bell and McCaffrey 2002, *Survey Methodology* 28(2):169-181 (published) | BRL: residuals `r_i* = (I - H_ii)^-1/2 r_i`; Satterthwaite df from eigenvalues of `G`, with `V = I` | unbiased when `V = kU` for the working `U`; linear regression, multi-stage samples | n = 20 PSUs, m = 10, 100,000 reps | linearization with n - 1 df: Type I error up to 16%; BRL with Satterthwaite df about 5% (3% for the worst coefficient) | **Partly**: weighted regression shown; GLM "the obvious choice" is the final IRLS step, **not tested** |
| 5b | Imbens and Kolesar 2016, *REStat* 98(4):701-712 (**NBER WP 18478, Oct 2012**; journal version not read) | `V̂_HC2` with t quantile at `K_BM`, the BM df | linear regression, homoskedastic working model for df | Behrens-Fisher N = 30, N_1 = 3; Cragg designs; clustering | EHW normal 0.77 and HC2 normal 0.82 at `σ(0) = 0.5`; BM or Welch df close to nominal | **No** (linear regression, clusters) |
| 6 | Pustejovsky and Tipton 2018, *JBES* 36(4) (**arXiv v2, Nov 2022**; journal version not read) | CR2 with Moore-Penrose adjustment matrices; Satterthwaite df, model-assisted; AHT for F-tests | working model for the errors; fixed-effects regression, WLS | 15, 30, 50 clusters, 6-30 units each, 50,000 datasets | AHT rejection 0.019 to 0.054 for >= 30 clusters; standard test far above nominal | **No** (regression with clusters) |
| 7 | Fay and Graubard 2001, *Biometrics* 57(4):1198-1206 (**author copy**, "the same as Biometrics 2001 except formatting and contact information") | `V_a`: residual factor `H_i = diag(1 - min{b, [Ω_i V_m]_jj})^-1/2`, `b = 0.75`; `F(1, d)` with Satterthwaite-type `d̂_H` or smoothed `d̃_H` | `K` independent terms in an estimating equation; a model-based `V_m` and `Ω_i = -∂U_i/∂θ` | normal model, GEE (Poisson, binomial), conditional logistic, Cox; K = 20 | standard sandwich size 0.071; with `F(1, d̃)` 0.055; exact for the balanced normal case | **Closest**: any estimating equation of `K` independent terms, but needs a working model |
| 8 | Coyle and van der Laan 2018, *Targeted Learning in Data Science* ch. 28 (Springer, **not read**; read **Coyle 2017 UC Berkeley dissertation, ch. 1**, same title) | targeted bootstrap: sample from a distribution targeted to the parameter and its asymptotic variance; Wald, percentile, bootstrap-t and BCa intervals | TMLE of the variance consistent; joint targeting needed for non-Wald intervals | treatment-specific mean, n = 100, 250, 1000, kernel regression `Q̄`, correct `g`, 1000 reps | NP bootstrap intervals 4%, 21%, 39% longer than IC intervals; Wald under-covers by >= 2.5% at n = 100; joint targeted + BCa closest to nominal | **Yes** (any asymptotically linear estimator), shown for the TSM |
| 9 | Hall 1992, *The Bootstrap and Edgeworth Expansion*, ch. 3 | | | | | **Book not read**; Hall 1988 and 1986 *AoS* read earlier (see §9) |
| 10 | Brown, Cai and DasGupta 2001, *Statist. Sci.* 16(2):101-133 | Wilson, Agresti-Coull, Jeffreys intervals; modified Wilson/Jeffreys at the boundary | i.i.d. Bernoulli mean | exact binomial coverage, n up to several hundred | Wald worst-case coverage 0.905 (np >= 10), 0.870 (np >= 5); Wilson 0.938, 0.936 | **No** (binomial mean) |
| 11 | Chernozhukov, Chetverikov and Kato 2013 *AoS* 41(6):2786-2819 and 2017 *AoP* 45(4):2309-2352 | Gaussian approximation and multiplier bootstrap for the max of normalised sums | independent vectors; `log p` small relative to `n` | asymptotic theory | bound `n^-1/8` (2013), `n^-1/6` (2017) | **Yes** for sums of independent terms; nuisance error handled as "approximate averages" (2013 Thm 3.2, **not read in detail**) |
| 12 | Benkeser, Carone, van der Laan and Gilbert 2017, *Biometrika* 104(4):863-880 (PMC author manuscript, published pagination) | variance estimator that adds the reduced-dimension nuisance IC terms; extra TMLE targeting steps | `Q̄` or `g` inconsistent, one consistent; remainders `o_P(n^-1/2)` | n = 250 to 9000 (two scenarios), 100 to 1000 (third), 5000 datasets | uncorrected estimators' coverage is U-shaped and below nominal; corrected TMLEs near nominal in moderate and large samples | **Yes** (DR-TMLE of the ATE), but it is a bias correction, **not** a small-sample correction |

## 1. Tran, Petersen, Schwab and van der Laan (2023)

*J Causal Inference* 11(1), doi:10.1515/jci-2021-0067, open access; read the published version
(27 pages). The 2018 arXiv v1 (1810.03030) was downloaded and not used.

- **Problem.** The empirical-IC variance `var[D(P_n)]/n` is anti-conservative under practical
  positivity violations and with rare outcomes (§1, citing van der Laan and Gruber and Petersen et
  al.), even when asymptotic assumptions hold.
- **Robust EIF variance (§3).** Express `σ_0² = P_0[D*(P_0)]²` as a mean over the *post-intervention*
  distribution and estimate that mean (by TMLE in the longitudinal case, §3.1.1). For the point
  treatment mean `E[Y^a]` (display after (8) on p. 9):
  `σ̂_n²* = n^-1 Σ_i (Y_i - Q̄_n*(a, L_i))² / g_n(a | L_i) + n^-1 Σ_i (Q̄_n*(L_i, a) - ψ̂_n*)²`.
  The sum runs over **all** `i`, not only the units with `A_i = a`, so units that would rarely take
  the regimen still contribute large terms. **[derivation]** As printed, the first term evaluates the
  residual at the observed `Y_i` for units with `A_i != a`; the paper does not discuss this
  and says the initial fit "is exactly" `(Y - Q̄_n(a, L))² / g_n(a | L)`.
- **Properties the paper states.** Consistent if both `g_n` and `Q̄_n` are consistent ("our derived
  expression requires both", §1); it blows up when `g_n` reflects positivity violations, so it serves
  as a "red flag"; its stated disadvantage (§3.2) is that it gets "too large relative to real finite sample variance of
  the TMLE" under positivity violations; it can
  overestimate the variance of a substitution estimator (§4).
- **Modified TMLE bootstrap (§4).** Fit all initial regressions first, then target them in a separate
  step with the clever covariate denominator `g_n` (a "non-robust" update, so large values arise for
  units unlikely to follow the regimen). Bootstrap only the targeting step (steps 3-5), `B = 1000`;
  variance of the draws; Wald interval. Consistency is claimed when the original TMLE is asymptotically
  linear (Appendix B, **not read**). It is conservative relative to the variance of a TMLE that refits
  `g_n` on each sample.
- **Simulation (§5).** Point treatment: baseline `W_1` (bounded normal), `W_2` (binary) and `L_1(0), L_2(0)`, binary
  `Y`, `ψ_0 = E[Y^1 - Y^0]` (additive scale), truncation 0.001, `n = 500`, 1000 simulations, `B = 1000`.
  Nuisances are correctly specified parametric models; the longitudinal case misspecifies `Q̄`. Machine
  learning nuisances are not evaluated (§6).
- **Results (§5.3).** Point treatment: empirical-EIF coverage 0.945 at `p = -2` falling to 0.872 at
  `p = 0`; robust 0.95-0.96 at low `p`, 0.98 at `p = -0.7` and at least 0.99 for `p >= -0.1`; bootstrap
  between 0.95 and 0.97 throughout. Power at `ψ_0 = 1, p = -1`: 0.71 (empirical), 0.51 (robust),
  0.51 (bootstrap). Longitudinal null: empirical 0.91 (`p = -2`) and 0.87 (`p = 0`); robust up to 1.00;
  bootstrap 0.97 and 0.95; Type I error of the empirical approach up to 0.14.
- **Not in the paper.** A degrees-of-freedom or leverage correction; any case with a mean near 1 or
  a sparse arm defined by count; a comparison with Wilson-type intervals. The authors name a
  convex combination of the empirical and robust variances as having "good performance" in
  supplementary analyses and decline to present it as ad hoc (§6).

## 2. Rothe (2017), robust confidence intervals under limited overlap

Read the IZA discussion paper DP 8758 (January 2015); the *Econometrica* version is closed to this
machine and may differ in statements and numbering.

- **Claim (§3, Propositions 1-2).** The coverage error of the normal interval is driven by the number
  of observations in the thinnest covariate cell, `n_d(x) = n f(x) p_d(x)`, not by `n` (a sample of
  effective size `n_d(x)`); under limited overlap inference is "essentially a small sample problem".
- **Conservative interval `I_{S,2}` (§4.1.2).** `θ̂ ± c(ν_min) σ̂/√n` with `c(ν) = t_{1-α/2, ν}`,
  `ν_min = min_{d,j}(N_d(x_j) - 1)` and a rescaled standard error; `c(1)/z = 6.48` at α = 0.05.
  Proposition 3(i): `P(θ_S ∈ I_{S,2}) >= 1 - α` in every finite sample under Assumption 5 (outcome a scale
  mixture of normals). Without Assumption 5 (Proposition 3(ii)) its coverage differs from the standard
  interval's by `O(n^-2)`, so it is no better than the standard interval to first order.
- **Welch interval `I_{S,3}` (§4.1.3).** t quantile with Welch-Satterthwaite df between `ν_min` and
  `n - 2J`, built from cell variances. Proposition 4: coverage error `O(n^-2)` for normal outcomes
  (the normal interval's is `O(n^-1)`); Proposition 5: it behaves like a sample of size
  `n_d(x)²`, not `n_d(x)`.
- **Extension (§5).** Continuous covariates through partitioning regression (polynomial of order
  `K_dj` per cell) under Assumption 6; df use `N_dj - K_dj`.
- **Simulation (§6.1).** SATE, `X` binary, `n = 1000`, `N_1(1)` in {250, 125, 75, 25, 15, 10, 8, 6, 4,
  3, 2}, 100,000 replications, errors normal and a normal/exponential mix. The standard interval is
  near nominal for `N_1(1) >= 25`, then falls, "by almost 25 percentage points". The conservative
  interval stays above nominal, never more than one point above. The Welch interval is distorted for
  `N_1(1) <= 4`. The mixed-error design adds mild distortion.
- **Use for a general IC.** None directly: the method is cell-based and the finite-sample guarantee needs
  normal scale mixtures. The transferable idea is that coverage is set by the count of contributing
  units, which is what the Fix-3 cells exhibit **[derivation]**.

## 4a. MacKinnon and White (1985): HC0-HC3, read in the 1983 working paper

QED WP 537 via EconStor; the published version is not read, so HC2/HC3 definitions below are the
working paper's.
- **Definitions (§2).** HC0 is the White estimator. HC1 scales by `n/(n - k)`. HC2 uses
  `ũ_t² = û_t² / (1 - k_tt)`, "unbiased when the `u_t` are in fact homoskedastic"; HC1 is unbiased
  only for balanced designs (`k_tt = k/n`). HC3 is the jackknife
  `((n-1)/n)(X'X)^-1 [X'ΩX - n^-1 X'uu'X] (X'X)^-1`.
- **Naming.** The modern HC3 is `û_t² / (1 - h_t)²`, a Davidson-MacKinnon redefinition; the working
  paper's HC3 is the jackknife (MacKinnon 2011, §2, read as a secondary source).
- **Evidence (§3-5).** OLS, `n` = 50, 100, 200, 2000 replications, six error designs (homoskedastic,
  step changes, regressor-linked). The standard deviation of the quasi-t statistic falls
  HC1 > HC2 > HC3 in every case, so "HC3 is clearly the procedure of choice"; "when there is no
  heteroskedasticity, all the HC estimators are less reliable than OLS, but HC3 does not seem to be
  much less reliable". Worst case (case 5, `n = 50`): HC3 rejects 3.1% at nominal 1%.
- **Applies to** least squares only. Long and Ervin (2000), the source usually cited for "use HC3 below
  n about 250", was **not obtained**.
- **Secondary read (not on the brief).** MacKinnon (2011), *Thirty Years of Heteroskedasticity-Robust
  Inference*, QED WP 1268: HC2 and HC3 coverage rises with the index; HC4 can over-cover; "even a single
  point of high leverage ... can greatly distort the distributions of test statistics"; HC3 and the
  jackknife can over-cover; bias-corrected HCCMEs show no evidence of better coverage; "it may be useful
  to see whether the largest value of `h_i` is unusually large"; wild bootstrap combines with HC2/HC3.

## 5a. Bell and McCaffrey (2002)

Published version (Statistics Canada).
- **BRL (§3).** `v_L* = l'(X'X)^-1 (Σ X_i' A_i r_i r_i' A_i X_i)(X'X)^-1 l` with `A_i` solving
  `A_i [(I - H)_i U (I - H)_i'] A_i' = U_i` (Theorem 3: unbiased if `V = kU`). With `U = I`,
  `A_i A_i' = (I_i - H_ii)^-1`; use the symmetric square root. Linearization, BRL and jackknife are
  `c · l'(X'X)^-1 Σ X_i' A_i r_i r_i' A_i X_i (X'X)^-1 l` with `A_i = I`, `(I - H_ii)^-1/2`, `(I - H_ii)^-1`
  and `c = n/(n-1)`, 1, `(n-1)/n`: "BRL can be viewed as a compromise" between linearization
  (negative bias) and the jackknife (positive bias).
- **df (§4).** Under normal errors `v*` is a weighted sum of independent `χ²_1` with weights the
  eigenvalues of `G = {g_i' V g_j}`; Satterthwaite df `f = (Σλ)²/Σλ²`. `V` must be specified: the
  block-diagonal estimate from residuals "produced tests that were extremely conservative", so they
  set `V = I`.
- **Simulation (§5-6).** Balanced two-stage design, `n = 20` PSUs, `m = 10`, intra-cluster correlation
  0, 1/9, 1/3, 100,000 replications. Linearization with `n - 1 = 19` df has Type I error as high as 16%
  (coefficient `β_2`) and 7.0-8.8% for others; linearization with Satterthwaite df 5.7-6.4%; BRL with Satterthwaite
  "very good ... except for `β_2`, where the Type I error falls to about 3 percent". The authors say
  the Satterthwaite approximation "may overcompensate" and "the problem does not seem noteworthy until
  the Satterthwaite degrees of freedom drop below 5 (based, in part, on simulations not reported)".
- **Extensions (§8).** Weighted regression "extends immediately" with `H = X(X'WX)^-1 X'W`; for GLMs the
  "obvious choice" is BRL on the final iteratively reweighted least squares step. Neither is tested.
  Stratification is not expected to lessen the bias.

## 5b. Imbens and Kolesar (2016)

NBER WP 18478 (October 2012); the REStat version and the 2016 Princeton draft (host returned a
certificate error) are not read.
- **Recommendation (§1).** Use `V̂_HC2` and the t distribution with the BM df: `K_BM`
  matches the first two moments of `K · V̂_HC2/V` to `χ²_K` under homoskedasticity. Reported as a
  scaled standard error `V̂_BM = V̂_HC2 (t_{K_BM}^{0.975} / 1.96)`.
- **Behrens-Fisher case (§2).** `K_BM = (N_0 + N_1)² (N_0 - 1)(N_1 - 1) / [N_1²(N_1 - 1) + N_0²(N_0 - 1)]`
  (their (2.6)); `K_BM -> N_1 - 1` as `N_0 >> N_1`, `= N - 2` when balanced. The feasible Welch df
  replaces variances by estimates and "often leads to substantially conservative confidence
  intervals"; the BM df "does not depend on the conditional variances, it varies less across repeated samples".
- **Regression case (§3.3).** `K_BM = (Σλ_i)²/Σλ_i²` with `λ_i` eigenvalues of `σ² G'G` (equation (3.2)).
- **Simulation (§2.6, §3.4).** `N = 30, N_1 = 3`: at `σ(0)/σ(1) = 0.5`, the EHW normal interval covers
  0.77, HC2 normal 0.82, and only Welch or BM df get "that close to the nominal level". Median interval
  widths 6.45 (Welch) versus 3.71 (BM); 95th percentiles 14.89 versus 7.59. A balanced `N_0 = N_1 = 15`
  design is near nominal for all procedures. Cragg (1983) designs: same ranking.
- **Applies to** linear regression and clusters. Appendix A: `V̂_HC3` has `(1 - P_ii)²`, "in simple cases
  ... upwardly biased"; the wild bootstrap is also reported.

## 6. Pustejovsky and Tipton (2018)

arXiv v2 (6 Nov 2022, with a corrected Theorem 2); the JBES version is not read.
- **CR2 (§2).** Adjustment matrices `A_i` satisfying `R̈_i' W_i A_i (I - H_X)_i Φ (I - H_X)_i' A_i W_i R̈_i
  = R̈_i' W_i Φ_i W_i R̈_i` (6) for a working covariance `Φ`; solved by `A_i = D_i B_i^{+1/2} D_i'` through a
  Moore-Penrose inverse, so it exists in fixed-effects models where the original BRL criterion (5) has
  no solution (Angrist and Pischke's state-by-year panels; Young 2016). Exactly unbiased under the
  working model (Theorem 1).
- **df (§3.1), display (11).** `ν_M = (Σ_i p_i'p_i)² / Σ_i Σ_j (p_i'p_j)²` with `p_i` from the adjustment
  matrices: "model-assisted", using the same working model as `A_i`. The paper states that prior
  studies found Type I error "nearly always less than or equal to the nominal α, so long as the degrees of
  freedom are larger than 4 or 5".
- **Simulation (§4).** Three designs (randomised block, cluster-randomised, difference-in-differences),
  `m` = 15, 30, 50 clusters, `n` = 6, 18, 30 units, intra-class correlation 0.05-0.25, 50,000 datasets.
  AHT rejection rates 0.019-0.054 with at least 30 clusters; "close to 0 in unbalanced CR and DD designs"
  at the smallest size; AHT df "often far less than `m - 1`"; CR1 with AHT df improves "drastically" but can
  stay above nominal. Working-model misspecification shows "no clear pattern".
- **Limits stated (§6).** CR2 is costly or infeasible when within-cluster sizes are large; the
  Satterthwaite df can be conservative; the method is regression-specific.

## 7. Fay and Graubard (2001)

Author copy, shipped as `inst/doc/FayGraubard.pdf` in the CRAN package `saws` (0.9-7.0); its first page
says it is "the same as Biometrics, 2001, 57: 1198-1206, except for the formatting and the contact
information". Locators are the author copy's section numbers.
- **Setting (§1-2).** Estimating equations `Σ_{i=1}^K U_i(θ) = 0` with `K` independent or approximately
  independent terms; the sandwich Wald test is "valid as `K` goes to infinity" and can have
  greater than nominal size when `K` is small or when the parameter is "essentially estimated from a
  small number of terms".
- **Bias-corrected sandwich (§2.2).** `V_a = V_m (Σ_i H_i U_i U_i' H_i) V_m` with `H_i` diagonal with
  `jj` element `{1 - min(b, [Ω_i V_m]_jj)}^-1/2`, `b = 0.75` (arbitrary; "rarely reached"). It is
  motivated when the working variance is within a scale factor of the truth.
- **Reference distribution (§2.3).** `T_a² ≈ F(1, d)` with `d̂_H = (trace B_1 Ω̂)² / trace(B_1 Ω̂ B_1 Ω̂)`
  (eq. 5) or the smoothed `d̃_H`, which replaces each cluster's `Ω_i` by a share of the total set by weights
  `w_i`, the proportional reduction in the model-based variance when cluster `i` is added. The `B` matrices are in their
  Appendix A (**not reproduced**). As `K -> ∞` the corrections vanish.
- **Exactness (§3.1).** Normal model, same design per cluster: `T_a² = ((K-1)/K) T_s² ~ F(1, K-1)`, and
  `d̃_H = K - 1`, so the corrected test is exact for any `K`. At `K = 20`: standard `χ²_1` test size 0.071;
  `V_s` with `F(1, d)` 0.034; `V_s` with `F(1, d̃)` 0.055; `V_a` with `F(1, d_H)` 0.031.
- **GEE and logistic (§3.2).** `K = 20` clusters, Poisson and binomial; a logistic design on the GUIDE
  data (137 patients, 38 practices, 54 responders). All modified tests are less liberal than the standard
  test. In unbalanced designs the bias-corrected `V_a` with `F(1, d̃_H)` is "quite conservative"; the
  authors write "unless the data are fairly well balanced, we favor the use of [test 3, `V_s` with
  `F(1, d̃)`], which appears to be less liberal ... but not overly conservative even for unbalanced
  equations". They also note that both `V_a` and Mancl-DeRouen "appeared to overcorrect for bias in
  most [unbalanced] cases".
- **Use for a general IC.** The framework is general in `U_i`, but needs `V_m` and `Ω_i`, which exist for
  GEE and Cox. For an IC estimator the analogue is **[derivation]** a one-parameter estimating equation
  with `U_i = D_i(ψ)` and `V_m` equal to the inverse of the sum of the derivatives, which needs a
  stated working model for `Var(D_i)`.

## 8. Coyle and van der Laan: the targeted bootstrap

The Springer chapter is not read. Chapter 1 of Coyle's 2017 UC Berkeley dissertation
("Computational Considerations for Targeted Learning", eScholarship qt9kh0b9vm), titled "Targeted
Bootstrap for the Sampling Distribution of an Asymptotically Linear Estimator", was read. The
chapters may differ.
- **Idea (§1.1, Introduction).** The naive nonparametric bootstrap makes Super Learner behave "more
  like a resubstitution estimator". The targeted bootstrap samples from a model-based
  distribution `P̃_n` whose `Q(P̃_n) = Q_n*`, so consistency of the bootstrap needs only the consistency of
  the TMLE of the asymptotic variance. A joint TMLE targets the parameter and its variance.
- **Intervals (§1.4).** Wald with bootstrap variance, Efron percentile, bootstrap-t, BCa. Orders of
  accuracy are quoted from Hall (1988) for "the smooth functions setting", which "does not include the
  TSM or other kinds of Targeted Learning parameters": Wald and percentile are first-order accurate,
  bootstrap-t second-order.
- **Simulation (§1.5).** `W ~ U(-1,1)²`, `A | W` Bernoulli(`expit(-0.5 W*)`), binary `Y`,
  `0.26 < g < 0.74`, treatment-specific mean, kernel regression with 30 bandwidths, correct logistic `g`,
  `n` = 100, 250, 1000, 1000 simulations. Nonparametric-bootstrap Wald intervals are 4% longer than
  IC intervals at 1000, 21% at 250, 39% at 100. For non-Wald intervals the variance-only targeted
  bootstrap "has very poor coverage" because it is not centred on the estimate; the joint version is.
  At `n = 100` "the asymptotic Wald intervals have lower than nominal coverage, with all methods
  under-covering by at least 2.5%" yet "only modestly anti-conservative" since the sampling
  distribution is "very close to normal". Bootstrap-t over-covers at modest sizes; BCa was closest to
  nominal, "recommended ... with the Joint Targeted Bootstrap".
- **Not covered.** Positivity violations, sparse arms, means near 1.

## 9. Hall (1992, ch. 3) and Hall (1988, 1986)

The book is closed and **not read**. For the accuracy orders, the reading in
`band-finite-sample-sources.md` §3 and §3a of Hall (1988) and Hall (1986), *Ann. Statist.*, applies:
percentile-t is second-order correct; the equal-tailed two-sided interval has coverage error `O(n^-1)`
for the percentile-t and the normal interval alike; the symmetric-interval claim needs Hall (1988),
*JRSS B* 50, or Hall (1992) §3.6, neither read.

## 10. Brown, Cai and DasGupta (2001)

Read in the earlier session's extract (`cleverly-references/band-finite-sample/bcd2001_statsci_flow.txt`)
and re-checked here for the edge claims.
- **Wald.** "The error is most evident when the true `p` is close to 0 or 1"; coverage is erratic and
  persistent. The limiting infimum of coverage over `p` with `np >= γ` at 95% is 0.860, 0.870, 0.905 for
  `γ = 1, 5, 10` (Wald) versus 0.92, 0.936, 0.938 (Wilson).
- **Edge spikes.** The Wilson interval has deep downward spikes (`p = 0.1765/n`: limiting coverage 0.838);
  the modified Wilson interval substitutes a one-sided Poisson bound for `x <= x*` (`x* = 2` for
  `n < 50`, `x* = 3` for `51 <= n <= 100+`). The arcsine interval's coverage "drops to zero" near the
  boundary. The logit interval is fine "for `p` away from 0 or 1" but longer than Clopper-Pearson.
  Agresti-Coull is the most conservative at the edge. For `n > 40` Wilson, Jeffreys and
  Agresti-Coull are close.
- **Not covered.** Anything beyond the i.i.d. Bernoulli mean: no weights, no estimated nuisance. The
  Wilson interval inverts the score test with the null variance `p_0(1 - p_0)/n`; a TMLE IC has no variance
  function of `ψ` alone, so a direct analogue does not exist **[derivation]**.

## 11. Chernozhukov, Chetverikov and Kato (2013, 2017)

Read in the earlier session (`cleverly-references/band-finite-sample/`); only the bound statements
were re-read here. `band-finite-sample-sources.md` holds the fuller reading.
- **2013 (AoS 41(6)).** Theorem 2.2: for sums of independent vectors, the Kolmogorov distance between the max
  and the Gaussian max is `<= C n^-1/8 M_3^{3/4}(...)`; display (11): `sup_t |P(T_0 <= t) - P(Z_0 <= t)|
  <= C (n^-1 log^7(pn))^{1/8} (Ē S_i³)^{1/4}`. Theorem 3.1 treats exact averages; "approximate
  averages" (Theorem 3.2) cover estimated nuisance terms.
- **2017 (AoP 45(4)).** Theorem 2.1 and Proposition 2.1: `ρ_n(A^re) <= K (n^-1 B_n² log^7(pn))^{1/6}`; Remark 2.1:
  the `n^-1/6` rate does not recover Berry-Esseen for fixed `p`, but "the rate `n^-1/6` is optimal (in a
  minimax sense) in CLT in infinite dimensional Banach spaces". The multiplier bootstrap bound is of the
  same order (a `C n^-1/6 log^{5/6}(pn) log^{1/3}(1/α)` bound appears in the 2017 paper; its exact
  setting was not re-read).
- **Reading for Fix-2.** **[derivation]** `log(4400)^7 / 400 = 7.3e3` at `n = 400`, `p = 11`; the bound is far above
  1 before constants and `B_n`. These results justify the max-t construction asymptotically and say
  nothing at this size. A small-sample band correction has no source here.

## 12. Benkeser, Carone, van der Laan and Gilbert (2017)

PMC author manuscript (PMC5793673), published pagination.
- **Content.** When one nuisance is inconsistent, the TMLE's bias term is not `o_P(n^-1/2)` and naive Wald
  intervals fail. A TMLE with extra targeting steps of reduced-dimension nuisances `(Q̄_{n,r}, g_{n,r})`
  has IC `D - D_A(Q̄_{n,r}, g_n) - D_Y(Q̄_n, g_{1,n,r}, g_{2,n,r})`; the variance estimator is
  `σ̂_n² = P_n{D(Q_n, g_n) - P_n D - D_A(...) - D_Y(...)}²` (§4, display after (5)).
- **Simulation (§5).** Nadaraya-Watson nuisances; `n` = 250, 500, 1000, 3000, 5000, 9000; 5000 datasets.
  Uncorrected estimators' coverage is "not only far from the nominal level but also U-shaped"; the variance
  estimators for uncorrected estimators "are liberal"; corrected TMLEs have near-nominal coverage "in moderate
  and large samples". The one-step estimator cannot be guaranteed DR inference.
- **Relevance.** It is the linear-remainder correction for the `drtmle` cell, not a small-sample
  correction. It does not address strata of 400 rows.

## Also found, not on the brief

- **van der Laan (2017), "Finite sample inference for targeted learning", arXiv:1708.09502 v1.** Four
  bootstrap-based finite-sample intervals for a HAL-TMLE, including conservative ones. Only the abstract
  and outline were read; nothing here rests on it. It is the closest open relative of item 8.
- **Kauermann and Carroll (2001).** Not obtained. A web-search snippet attributes to it the fact that the
  sandwich variance of a regression slope has asymptotic efficiency equal to the inverse kurtosis of
  the design; that claim is **unverified** and is not used.

## Not read

Kauermann and Carroll (2001); Long and Ervin (2000); Hall (1992); the published versions of
Rothe (2017), MacKinnon and White (1985), Imbens and Kolesar (2016), Pustejovsky and Tipton (2018),
and Coyle and van der Laan (2018, chapter); Tran et al. Appendix B (bootstrap consistency proof); Fay and
Graubard Appendix A (the `B_0`, `B_1` matrices); CCK 2013 Theorem 3.2 in detail.
