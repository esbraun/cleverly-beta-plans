# X130 sources

Read first-hand in the cloud on 2026-11-29 (arXiv and PMLR are reachable from this container;
ScienceDirect and Project Euclid return 403). Each entry gives the version read, the locator, and
what the plan takes from it.

## [1] Schuler, Jung, Tibshirani, Hastie and Shah (2017), synth-validation

"Synth-Validation: Selecting the Best Causal Inference Method for a Given Dataset", arXiv
1711.00083v1 (31 Oct 2017). No published version found; cite the arXiv version.

- Section 3.1: the generative law factors as `P(W, A) P(Y | W, A)`. `P(W, A)` is the empirical
  law (bootstrap of rows), `Y = mu_A(W) + eps` with `eps` drawn from the empirical law of the
  residuals `y_i - mu_{w_i}(x_i)`, a "semi-parametric bootstrap" (eq. 5). The residuals are
  in-sample residuals, and one residual law serves every row (homoscedastic noise).
- Eq. 4 and section 3.1.2: the outcome surfaces are fitted under a constraint that fixes the
  synthetic ATE `tau~`; "fit-plus-constant" adds arm constants to an unconstrained fit (eq. 7),
  constrained gradient boosting keeps the constraint at every stage (eqs. 8 to 10).
- Section 3.1.1: synthetic effects span the median of the candidate methods' estimates plus or
  minus `gamma` times their range, `Q` evenly spaced values.
- Section 3.2: `K` bootstrap samples per synthetic law; method chosen by mean absolute error.
- Section 6.1.1: the generator class biases the selection. FPC-linear favours covariate-adjusted
  linear regression; FPC-treeboost favours boosting under randomized treatment; the authors posit
  that the generator whose synthetic data best "looks like" the real data selects best.
- Section 6.1.1 and figure 5: constrained boosting moves the potential outcomes most where
  support for an arm is low.
- Section 6.2: unmeasured confounding can be simulated by dropping covariates from the analysis.

## [2] Athey, Imbens, Metzger and Munro, Wasserstein GANs for Monte Carlo design

Read: arXiv 1909.02210v3 (22 Jul 2020). Published: *Journal of Econometrics* 240(2), 105076
(2024), DOI 10.1016/j.jeconom.2020.09.013 (Crossref). The published text is behind ScienceDirect
(403 here); its section numbering is not verified. Locators below are arXiv v3.

- Introduction, paragraph 3: an applied researcher can use generated data that resembles the data
  set to assess "the coverage rate of confidence intervals or the bias of an estimator" in that
  finite-sample setting. This is the tool's use case.
- Section 2.1: the bootstrap "cannot generate observations that differ from those seen in the
  original sample", so a large generated sample holds many identical points, and the population
  propensity is then 0 or 1 at each point, which breaks overlap. This is the case for drawing
  covariates from a smoothed law rather than the empirical one.
- Section 2.6 and Algorithm 2: conditional WGANs, conditioning by concatenating the labels to the
  generator and critic inputs.
- Section 3.1: critique of synth-validation: residual draws impose homoscedasticity, and the
  empirical law of `(W, A)` can violate overlap with continuous covariates. Knaus et al. (2018)
  use the empirical covariate law with a flexibly estimated propensity.
- Section 3.3 ("A conditional WGAN for the LDW data"): generate `X | W` then `Y | X, W` with
  separate generators; draw a population of `N = 10^6` units, draw both potential outcomes for
  each, and take the population average as the truth; the bias, SD, RMSE and coverage are over
  2,000 samples of the original size.
- Section 3.3, Table 3: exact Wasserstein distances of generated against real data, with a
  multivariate normal fit as a baseline.
- Section 5: robustness of the metrics to the training subsample (5.1, ten 80% subsamples), to the
  architecture (5.2) and to the training size (5.3, smaller training sets give smoother
  generators). The ranking of estimator families holds while the metrics vary across generators.
- Section 6 ("Imposing restrictions"): shape restrictions through a penalty in the generator loss.

## [3] Neal, Huang and Raghupathi (2020), RealCause

"RealCause: Realistic Causal Inference Benchmarking", arXiv 2011.15007v2 (29 Mar 2021). No
published version found; cite the arXiv version.

- Section 4, "Architecture": `W` is drawn from the real data; `P(T | W)` and `P(Y | T, W)` are
  neural conditionals with a shared representation and separate heads for `Y | T = 0` and
  `Y | T = 1` (TARNet structure), because concatenating `T` to `W` tends to underestimate the
  effect. Outputs parameterize a Bernoulli, a Gaussian or a sigmoidal flow; mixed outcomes use a
  mixture with atoms.
- Section 4, "Optimization": 50/10/40 train, validation, test split; model selection by validation
  likelihood with a two-sample-test p-value above 0.05.
- Section 4, "Tunable knobs": an overlap knob `p'_i = beta p_i + (1 - beta) 1{p_i >= 0.5}`
  (eq. 9), a heterogeneity knob that interpolates each CATE toward the ATE, and an effect scale
  knob (eqs. 10, 11).
- Section 5 and Tables 1 to 2: realism checked with univariate (KS, Epps-Singleton) and
  multivariate permutation two-sample tests (Wasserstein-1 and -2, Friedman-Rafsky, kNN, energy)
  on `(T, Y)` and on `(W, T, Y)`. Table 2 refits a linear Gaussian model to show the tests have
  power; the `(W, T, Y)` tests lose power in high dimension.
- Section 3 notes that ground truth comes from `mu` itself: the generated law gives the CATE
  exactly, so the truth needs no draw of potential outcomes.

## [4] Parikh, Varjao, Xu and Tchetgen Tchetgen (2022), Credence

"Validating Causal Inference Methods", *Proceedings of the 39th International Conference on
Machine Learning*, PMLR 162:17346-17358 (2022). Read the PMLR PDF
(proceedings.mlr.press/v162/parikh22a) and arXiv 2202.04208v5; the section numbers below are the
PMLR ones.

- Section 2.1: the generator is chosen to minimize a distance to the empirical law plus penalties
  `alpha` and `beta` that shrink the CATE toward a user function `f(x)` and the confounding bias
  `E[Y(z) | X, Z = z] - E[Y(z) | X, Z = 1 - z]` toward a user function `g(x, z)` (eq. 1).
- Section 2.2: conditional VAEs for `P(X | Z)` and `P(Y(1), Y(0) | X, Z)`; `P(Z)` is the sample
  proportion. The `f` and `g` penalties are what tie the two potential outcomes together.
- Section 3: the generator is trained on bootstrap resamples of the one observed sample. On
  synthetic laws it reproduces the oracle ranking of estimators when its constraints broadly agree
  with the true law (section 3.1). TMLE is one of the compared methods.
- Section 4: choose `f` and `g` as a suite, or adversarially within a class (min-max); `g` can be
  set to the largest omitted-variable bias seen when dropping one observed covariate.

## [5] Cai and van der Laan (2020), bootstrap of the HAL-TMLE

Read: arXiv 1905.10299v2 (7 Feb 2020), abstract and section 1. Published as *The International
Journal of Biostatistics* 16(2), 2020 (locators there not verified).

- Abstract: the nonparametric bootstrap of the HAL-TMLE, with the sectional variation norm fixed
  at or above its cross-validated value, consistently estimates the normal limit. The result rests
  on the HAL class (bounded sectional variation norm, a Donsker class), not on a general learner.
  The plan uses it only to say that a refit bootstrap has a theorem for HAL-type fits and none for
  a general adaptive learner, which is why the SE check uses subsampling.

## [6] Lopez-Paz and Oquab (2017), classifier two-sample tests

"Revisiting Classifier Two-Sample Tests", ICLR 2017; read arXiv 1610.06545v4 (13 Mar 2018), the
version marked "Published as a conference paper at ICLR 2017".

- Section 3: train a binary classifier to tell the two samples apart on a training split; the
  statistic is its held-out accuracy. Section 3.1: under the null each held-out term is
  Bernoulli(1/2), so `n_te t` is Binomial(`n_te`, 1/2), approximately `N(1/2, 1/(4 n_te))`.
- Section 3.2, Theorem 1: approximate power as a function of `n_te`, the effect size and alpha.
- The plan uses it for the realism check of a learned law: real rows against one generated draw
  of the same size, a cross-fitted classifier, held-out accuracy against 1/2. RealCause [3]
  section 5 is the motivation (two-sample tests falsify realism, and lose power in high
  dimension).

## [12] Advani, Kitagawa and Słoczyński (2019), empirical Monte Carlo studies for estimator selection

**Advani, A., Kitagawa, T. and Słoczyński, T., "Mostly Harmless Simulations? Using Monte Carlo
Studies for Estimator Selection", arXiv:1809.09527v2 [econ.EM], 17 April 2019** (title-page note:
"This version: April 4, 2019"; previously "... On the Internal Validity of Empirical Monte Carlo
Studies"). The supplementary appendix is cited as forthcoming in the *Journal of Applied
Econometrics*; the published locators were not verified. Read first-hand from the arXiv PDF
(33 pages), 2026-12-02, cloud, X130 A3 review 1.

- **Sec. 1 (pp. 2 to 5).** Placebo and structured empirical Monte Carlo studies (EMCS) are "worse
  than random at selecting estimators which minimise absolute bias", better for MSE, and "a simple
  bootstrap is at least as good and often better". A more fruitful path is sensitivity to
  simulation parameters, such as `n` and heteroskedasticity (pp. 4 to 5).
- **Sec. 2.1 (p. 5), the placebo design (Huber et al. 2013).** `(X_i, Y_i)` are resampled with
  replacement from the control observations. A propensity is estimated (for example, a logit), and
  placebo treatment is `D_i = 1[pi + lambda X_i phi_hat + eps_i > 0]`, eqs. (1) and (2). The true
  effect is zero.
- **Sec. 2.2 (p. 6), the structured design (Busso et al. 2014).** A parametric approximation of
  the joint law is built, conditional on treatment status.
- **Sec. 3.1 (pp. 6 to 9).** Bivariate Gaussian estimators. EMCS selection is valid
  (`Pr(j0_hat = j0) = 1`) when the biases and the variance ordering are replicated (Scenario 1,
  eq. 5). It fails if the variance ordering is wrong (Scenario 2) or a misspecification bias is not
  replicated (Scenario 3).
- **Sec. 3.2.1 (pp. 10 to 13).** With heteroskedastic potential outcomes (`c ≠ 1`), the placebo
  "fails to replicate the variance of the treatment outcomes" (eq. 11). EMCS then picks OLS over an
  efficient semiparametric estimator: placebo 1.9% correct, structured 3.0% (p. 13).
- **Sec. 3.2.2 (pp. 13 to 14).** With non-parallel outcome equations (eq. 12), the placebo
  "removes the misspecification issue of the OLS estimator", and "the simulated distribution ...
  fails to replicate the bias". The same holds for a structured DGP that is additive in `D`:
  placebo 2.3% correct, structured 0.2%.
- **Sec. 4.2 (pp. 16 to 17).** The NSW–CPS data are treated as a finite population, with 1,000
  samples of 100 treated and 1,900 comparison units. There are three truths: the experimental
  $1,794, the NSW controls (true zero), and a constructed population with unconfoundedness by
  design. That population imputes the missing potential outcomes by 4-nearest-neighbour matching
  and assigns treatment to the top quarter of a logistic-perturbed estimated propensity, with ATT
  truth `Pr(D=1)^{-1} E[e(x)(Y(1) - Y(0))]`.
- **Sec. 4.4 (p. 18).** The placebo is run with `lambda = 1` and a logit propensity, as in Huber et
  al.
- **Sec. 5.1, Table 1 (p. 21).** Absolute-bias average regret is 3,067% (placebo) and 3,766%
  (structured), against random 1,184% and bootstrap 1,000%. Kendall's tau is -0.214 and -0.372.
  For MSE, regret is 18.2% and 16.3%, against bootstrap 7.9% and random 141.9%. For variance,
  Kendall's tau is 0.767 and 0.812, against bootstrap 0.883.
- **Sec. 5.2, Table 2 (p. 23).** With a true zero, the same pattern holds: bias Kendall's tau is
  -0.274 and -0.466.
- **Sec. 5.3, Table 3 (p. 24).** With unconfoundedness by construction, bias selection is about
  random (Kendall's tau -0.003 and 0.057), and MSE is better than random.
- **Sec. 6 (pp. 24 to 25).** "No silver bullet". Use a range of estimators, and see Schuler et al.
  (2017) on synth-validation.
- **Appendix A.** Derivations of (8) to (10): the ATT semiparametric efficiency bound, and OLS's
  asymptotic variance under a linear-probability propensity.

What A3 takes from it:

- The reassignment design is a generalized placebo design. It keeps the treated rows (answering
  the dropping part of sec. 3.2.1), but its constant effect gives parallel surfaces (sec. 3.2.2
  applies) and its shared row deviation equalizes arm variances (the sec. 3.2.1 mechanism, in
  another form).
- Their EMCS-validity criterion is taken over repeated original samples, which matches A3's pilot
  over `O` samples. S4 is Scenario 1's "replicate the bias" condition, read as a fraction.
- Their variance results favour the bootstrap over EMCS for the SE question (M4).

## [L11] Zhao, Dalmasso, Izbicki and Lee (2021), diagnostics for conditional density models

"Diagnostics for Conditional Density Models and Bayesian Inference Algorithms", Proceedings of
the 37th Conference on Uncertainty in Artificial Intelligence (UAI 2021). Read first-hand in the
cloud on 2026-12-02 by the Part B plan review (`plan-review-B1.md`): arXiv 2102.10473v6
[stat.ME], 23 Jul 2021, 16 pages (main text and supplementary materials A to C). Locators below
are arXiv v6. The survey (`survey.md` sec. 1, row L11) and the split review read the same version
earlier.

- Section 2, Notation: the test data `D` is an i.i.d. hold-out set not used to train `f_hat`.
  Definition 1 (global consistency): `H0: f_hat(y|x) = f(y|x)` for every `x, y`. Definition 2:
  `PIT(y; x) = int_{-inf}^{y} f_hat(y'|x) dy'`. Definition 3: local consistency at a fixed `x`.
- Theorem 1 (insensitivity to covariate transformations): if `f_hat(y|x) = f(y|g(x))` for some
  `g`, then `PIT(Y; X) ~ Unif(0, 1)`. So a global PIT uniformity test can pass a misspecified
  model at any `n`. Examples given: a linear model (`g(x) = beta' x`) and variable selection
  (`g(x) = x_S`). Proof in Supp. A.
- Theorem 2: `H0(x)` holds iff the law of `PIT(Y; x)` given `x` is `Unif(0, 1)`. Corollary 1:
  `r_alpha(x) := P(PIT(Y; x) < alpha | x) = alpha` for every `alpha` in `(0, 1)` iff
  `f_hat(.|x) = f(.|x)`. Equation 5 defines `r_alpha` as the regression of
  `I(PIT(Y; X) < alpha)` on `X`. Proofs in Supp. A.
- Section 3.1: regress the indicators on `X` with any regression method ("kernel smoothers to
  random forests to neural networks"), on an i.i.d. test sample not used to construct `f_hat`.
  Local statistic `T(x) = |G|^-1 sum_{alpha in G} (r_hat_alpha(x) - alpha)^2`. Global statistic
  `S = n^-1 sum_i T(X_i)`. For several local tests the authors advocate Benjamini-Hochberg.
  Empirically, power tracks the regression's MSE (citing Kim et al. 2019, Thms. 3.3 and 4.1), and
  they recommend choosing the regressor with the smallest validation MSE. Run the global test
  first, then local tests where it rejects.
- Algorithm 1 (local coverage test p-values) and Algorithm 3 (Supp. B, global coverage test): the
  null is simulated by drawing `U_1..U_n ~ Unif[0, 1]` independently of `X`, forming
  `I(U_i < alpha)`, and refitting the same regression for each of `B` draws. The p-value is
  `B^-1 sum_b I(stat < stat^(b))`, with no `+1`. The grid `G` is left to the user.
- Section 3.3 and Theorem 3: for multivariate `Y` the paper uses HPD values instead of the PIT.
  Theorem 4 (Supp. A): HPD values are also insensitive to covariate transformations.

What X130 Part B takes from it: Theorem 1 (why the global PIT test is dropped), Theorem 2 and
Corollary 1 (the regression target `r_alpha`, regressed on the full `X`), and Algorithms 1 and 3
(the statistics `T` and `S` and the Monte Carlo null by redrawn uniforms and a refitted
regression, on held-out PITs). Not from it: the randomized-tie `(1 + #) / (M + 1)` p-value, the
fixed linear-smoother regressor, the per-factor PITs of a vector dose, the randomized PIT at
atoms, and the one-row-per-cluster rule. These are Part B's own.

## Not read here (blocked, requested from the local research thread)

- Politis and Romano (1994), "Large sample confidence regions based on subsamples under minimal
  assumptions", *Annals of Statistics* 22(4):2031-2050, DOI 10.1214/aos/1176325770. Needed for the
  conditions of subsampling validity (a limit law at a known rate, `m -> infinity`, `m/n -> 0`).
- Bertail, Politis and Romano (1999), "On subsampling estimators with unknown rate of
  convergence", *JASA* 94(446):569-579, DOI 10.1080/01621459.1999.10474151. Needed for estimating
  the rate from the spread at several subsample sizes.
- Silverman and Young (1987), "The bootstrap: to smooth or not to smooth?", *Biometrika*
  74(3):469-479, DOI 10.1093/biomet/74.3.469; and the shrunk smoothed bootstrap that keeps the
  covariance (Silverman 1986, *Density Estimation*, section 6.4.1). Needed for the covariate law.
- Gneiting, Balabdaoui and Raftery (2007), "Probabilistic forecasts, calibration and sharpness",
  *JRSSB* 69(2):243-268, DOI 10.1111/j.1467-9868.2007.00587.x. Needed for the PIT check of a
  conditional density.
- Franklin, Schneeweiss, Polinski and Rassen (2014), "Plasmode simulation for the evaluation of
  pharmacoepidemiologic methods in complex healthcare databases", *Computational Statistics and
  Data Analysis* 72:219-226, DOI 10.1016/j.csda.2013.10.018. The plasmode lineage [1] cites.
- The published version of [2], for its section numbers.
