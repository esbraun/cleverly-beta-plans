# Fix-20 source read: outcome-adaptive lasso (Shortreed and Ertefaie 2017) and variable selection for propensity score models (Brookhart et al. 2006)

First-hand read on Eric's machine, 2026-11-25, for the Fix-20 thread ("Fix correlation screening defaults"). Files are in
`cleverly-references\Fix-20\`. **[derivation]** marks this session's own reasoning, never a paper's claim. "Not read" means exactly
that, and nothing below rests on it.

## 0. What was obtained

| source | version read | status |
| --- | --- | --- |
| Shortreed SM and Ertefaie A (2017), "Outcome-adaptive lasso: variable selection for causal inference", *Biometrics* 73(4):1111-1122, doi:10.1111/biom.12679 | **Author's accepted manuscript on PMC (PMC5591052)**, full text (displays, Theorem 1, Tables 1 and 2, references) from NCBI's article XML. **It is not the journal's typeset version: it has no journal page numbers**, so locators are section and display numbers. | Read in full except the **Web-Based Supplementary Material** (proof of Theorem 1, R code, the other 118 simulation settings), which was **not obtained**. |
| Brookhart MA, Schneeweiss S, Rothman KJ, Glynn RJ, Avorn J and Stürmer T (2006), "Variable selection for propensity score models", *Am J Epidemiol* 163(12):1149-1156, doi:10.1093/aje/kwj149 | **The publisher's typeset PDF (8 pages, journal pagination 1149-1156)**, as downloaded by McGill University Libraries and hosted on a course page (SISCER 2021); the PMC copy (PMC1513192) cannot be fetched automatically (bot check) and has no XML full text. Provenance of the course copy is as stated; its text matches the published article. | Read in full. |

Neither paper mentions "correlation screening". Neither uses the word "instrument" in its text (Shortreed and Ertefaie list Myers et al. 2011, "Effects of adjusting for
instrumental variables on bias and precision", in their references). Both call the covariates that predict exposure but not outcome "variables related only to exposure".

## 1. The question: does each condition on treatment when it asks how a covariate relates to the outcome?

### Shortreed and Ertefaie (2017): **yes, explicitly.**

- **Section 3, display (3) and the text after it.** The penalty weights are `ŵ_j = |β̃_j|^{−γ}`, `γ > 1`, where `(β̃, η̃) = argmin_{β,η} ℓ_n(β, η; Y, X, A)`: "We use `β̃` to refer to the coefficient
  estimates of the relationship between the covariates and the outcome **conditional on treatment**, with `η̃` the coefficient estimate corresponding to treatment." The outcome model is
  fitted on the covariates **and the treatment** `A` (unpenalized maximum likelihood, "the unpenalized estimates of the relationship between the covariates and outcome conditional on treatment", Section 3.1).
  In the simulations (Section 4.1) the outcome is `Y_i = ηA + Σ_j β_j X_j + ε_i`, `ε ~ N(0, 1)`, `η = 0` or `2`, so the fitted outcome model is linear in `X` and `A`.
- **Where the weights enter.** Display (3): the penalized logistic propensity-score likelihood `Σ_i {−a_i x_iᵀα + log(1 + e^{x_iᵀα})} + λ_n Σ_j ŵ_j |α_j|` (the penalty is on the propensity-score
  coefficients, with weights from the outcome model); and in the tuning criterion of Section 3.1, the weighted absolute mean difference
  `wAMD(λ_n) = Σ_j |β̃_j| |weighted mean of X_j among the treated − weighted mean of X_j among the untreated|` with the inverse-probability-of-treatment weights of display (4), so that covariate imbalance counts in
  proportion to the covariate's association with the outcome.
- **Effect heterogeneity (Section 5, Discussion).** With evidence of treatment effect heterogeneity the outcome model includes `A × X` interactions, `ℓ_n(Y, βX + ηAX)`, and the weights become
  `ŵ_j = (|β̃_j| + |η̃_j|)^{−γ}`, "which imposes heavier penalties on covariates that are neither strong effect modifiers nor have strong main effects on the outcome".
- **A limitation the authors state (Section 5).** "When the postulated association form is drastically misspecified, the outcome-adaptive lasso may under-select important covariates."
  The design matrix may include higher-order and interaction terms "if necessary".
- **Dimension.** The weights use the **unpenalized** outcome-model MLE, which needs more observations than parameters, and the theory takes the number of covariates `d` **fixed** while `n → ∞` (Section 5:
  "We assumed the number of covariates d was fixed while n goes to infinity. One important expansion of this work is to develop extensions and study the asymptotic behavior of our approach when both the covariate dimension and the sample size can go to infinity"). The simulations have `n > d`
  (`n = 200, d = 100`; `n = 500, d = 200`; `d = 20` with `n = 200, 500, 1000`).

### Brookhart et al. (2006): **no selection rule; the roles are defined by the data-generating process, and "related to the outcome" is read from the outcome model that includes the exposure.**

- The paper proposes **no data-driven selection algorithm.** It compares **fixed propensity score specifications** (all seven subsets of three covariates; Section "Simulation experiment 1", p. 1151-1152) and gives
  advice from the results. It states its conclusion as a rule about variable types: include variables related to the outcome whether or not they are related to exposure, and do not include variables related only
  to exposure (Abstract, p. 1149; Discussion, pp. 1155-1156).
- **How "related to the outcome" is defined there.** Through the simulated outcome model `E(Y | A, X1, X2, X3) = exp{a0 + a1(…X1…) + a2 X2 + a3 X3 + a4 A}` (Poisson; p. 1151): `X1` is a true confounder (related to
  exposure and outcome), `X2` is outcome-only (`a2 = 1`, `b2 = 0`), `X3` is exposure-only (`a3 = 0`, `b3 = 0.75`). So the outcome relation is the coefficient in the outcome mean **given the exposure `A`**. There
  is no step in which a covariate's outcome association is estimated, with or without treatment in the model.
- **Outcome analysis used.** The estimated propensity score enters a Poisson outcome model together with `A` as a cubic spline (three interior knots at quartiles), or the effect is estimated within quintile strata
  (p. 1151; Table 1 p. 1152 and Table 2 p. 1153). Experiment 1 gives the confounder an S-shaped (nonlinear) relation to the log outcome mean (p. 1151); no outcome model with additional covariates is studied.
- The authors say so: "matching and other PS methods can be used in conjunction with standard multivariable outcome models containing additional covariates. The variable selection problem in these situations is more
  complex, as variables can appear in the PS model, the outcome model, or both. The results presented in this paper do not offer insight into the variable selection problem for such hybrid analytical methods" (p. 1156).

## 2. The stated reasons

### Brookhart et al. (2006)

- **Why outcome-only variables are included (p. 1155, Discussion; results p. 1152).** For any one data set "there will usually be some small, statistically insignificant association between such a covariate and the
  exposure. If that covariate is also related to the outcome, then it is an empirical confounder for that particular study. Including such a covariate in a PS model removes the nonsystematic bias due to the chance
  association between the covariate and exposure. ... the removal of this nonsystematic bias tends to bring the estimator closer to its mean, thereby decreasing its variance." Related to "the theoretical finding that it is better to use an estimated PS
  than a known PS (5, 18)". Result (p. 1152): the unbiased estimator with the confounder and the outcome-only covariate had "approximately 30 percent (`n = 500`) and 25 percent (`n = 2,500`) less variance" than the
  confounder-only estimator.
- **Why exposure-only variables are excluded (p. 1155).** "If a variable unrelated to the outcome but related to exposure is added to a PS model, it will increase the variance of an estimated exposure effect without
  decreasing bias. Including such a variable ... adds noise to the estimated PS and causes an unnecessary increase in the correlation between the estimated PS and the exposure. In the context of an analysis in
  which the PS is included as a covariate in an outcome model, increasing the covariance between the exposure and the estimated PS increases the variance of the estimated exposure effect. In the context of a stratified
  or matched PS analysis, adding noise to the estimated PS may cause subjects to be randomly misclassified or mismatched with respect to important confounders." Result (p. 1152): the estimator with all three covariates had
  "approximately 40 percent greater" variance than the one with the confounder and the outcome-only covariate, at both sample sizes. With subclassification adding the exposure-only variable "was more detrimental in a relative MSE sense" (p. 1153).
- **Small studies and weak confounders (Abstract p. 1149; Simulation experiment 2, p. 1153; Discussion p. 1156).** "In very small studies, the inclusion of variables that are strongly related to the exposure but only
  weakly related to the outcome can be detrimental to an estimate in a mean squared error sense", because "the addition of these variables removes only a small amount of bias but can increase the variance". Figure 3
  (spline) and Figure 4 (subclassification), p. 1155: the relative MSE exceeds 1.1 in the region of large exposure association and small outcome association at `n = 500`; at `n = 2,500` that region is "greatly reduced".
  The conclusion (p. 1156): "in moderate-sized studies, one would not want to exclude any covariate related to exposure from a PS model unless it was known a priori to be unrelated to the outcome", because the variance
  falls at rate `1/n` and the bias of an omitted confounder does not.
- **Why prediction-based selection is not the right tool (Abstract; p. 1149 and p. 1156).** The model with the best exposure prediction (highest c statistic, 0.8 with all covariates) was not the best in MSE; the best
  model (the confounder plus the outcome-only covariate) had c = 0.67 (p. 1152). "The goal of a PS model is to efficiently control confounding, not to predict treatment or exposure. A variable selection criterion based on
  prediction of the exposure will miss variables related only to the outcome and could miss important confounders that have a weak relation to the exposure but a strong relation to the outcome" (p. 1156).
- **Prior guidance they cite (p. 1150).** Rubin and Thomas (1996): include all variables thought related to the outcome whether or not related to exposure; Rubin (1997): variables strongly related to exposure and unrelated to the
  outcome can reduce efficiency, but "if such a variable had even a weak effect on the outcome, the bias resulting from its exclusion would dominate any loss of efficiency for a reasonable-sized study"; Robins, Mark and Newey (1992):
  the asymptotic variance of an estimator based on an exposure model "is not increased and is often decreased as the number of parameters in the exposure model is increased".
- **Bias under outcome misspecification: not studied.** Experiment 1 uses a flexible (spline or stratified) adjustment for the estimated PS and a correctly specified outcome family; the authors list as limitations that the
  simulation used "only three covariates" and "a constant exposure effect" and that "the specific numbers are dependent on the specification of the data-generating process and the choice of parameter values" (p. 1156).
  **The word "instrument" does not appear**; the exposure-only variable is `X3`.
- **Sensitivity analyses (Table 3, p. 1154):** nine perturbations at `n = 500` (covariate variances ±50%, treatment effect 0.25 and 1, exposure prevalence 20%); "the same essential pattern prevailed".

### Shortreed and Ertefaie (2017)

- **Abstract and Section 1.** "Traditionally, a 'throw in the kitchen sink' approach has been used" (Abstract); "recent work shows including unnecessary covariates can impact both the bias and statistical efficiency of propensity score
  estimators. In particular, the inclusion of covariates that impact exposure but not the outcome, can inflate standard errors without improving bias, while the inclusion of covariates associated with the outcome but
  unrelated to exposure can improve precision." "De Luna et al. (2011) and Patrick et al. (2011) highlight the variance inflation caused by including variables associated with exposure ... but not the outcome **and show this may additionally cause bias**."
  "Simulation studies in Brookhart et al. (2006) suggest that inclusion of variables related only to the outcome may lead to efficiency gains. This implies that an efficient variable selection method should take in to
  account both outcome-covariate and treatment-covariate relationships."
- **Section 2.2 (positivity).** "Methods must select covariates to ensure the no unmeasured confounding assumption is met, yet exclude covariates that may lead to **unnecessary violations (or near violations) of the positivity assumption**."
  The PS "analytic goal is to eliminate bias due to confounding rather than produce a prediction model for the treatment assignment mechanism".
- **Section 3 (target set).** Index sets `C` (confounders), `P` (outcome-only predictors), `I` (exposure-only predictors), `S` (spurious). "The ideal PS includes all confounders `X_C` to avoid bias and all predictors `X_P` to increase
  statistical efficiency, while excluding predictors of exposure not associated with outcome `X_I` and spurious variables `X_S`." Why keep `X_P`: "inclusion of these variables in the PS model reduces finite sample bias caused by
  random confounding and decreases the variance of the estimator. In fact, projecting the treatment onto the space of outcome predictors increases the correlation between the outcome and the PS reducing the variance of the estimator."
  "Standard prediction variable selection techniques applied to the PS model set the coefficients corresponding to `X_P` to zero. The main challenge is to design a penalty function that imposes heavier penalty on variables that
  predict only treatment than variables that predict only the outcome."
- **Theorem 1 (Section 3).** If `λ_n/√n → 0` and `λ_n n^{γ/2−1} → ∞` for `γ > 1`, then under mild regularity conditions (a) `lim_n P{α̂_j^{OAL} = 0 | j ∈ I ∪ S} = 1` (selection consistency: exposure-only and spurious
  covariates are dropped) and (b) `√n(α̂^{OAL} − α*_A) →_d N(0, I_{11}^{−1})` (asymptotic normality of the reduced propensity score, `I_{11}` the Fisher information of the parsimonious PS). The outcome predictors `X_P` are
  **not** set to zero because `ŵ_j = O_p(1)` for `j ∈ P`. "Our proposed method requires a heavier penalty: `λ_n n^{γ/2−1} → ∞`" than the adaptive lasso's `λ_n n^{(γ−1)/2} → ∞`, "because we want to exclude variables that
  predict exposure, but are unrelated to outcome". The proof is in the supplement (not obtained).
- **Why the tuning parameter is not cross-validated (Section 5).** "Standard criteria to select the tuning parameter such as the predictive performance of the treatment model do not optimize the desired property of the
  propensity score"; cross-validation "may not have ideal characteristics for the causal inference setting (Häggström and de Luna, 2014)". The criterion is covariate balance weighted by outcome association (wAMD, Section 3.1).
- **Section 4.3 (finite-sample behaviour).** With `d = 20`: "Between 15 and 20% of variables related to exposure but not outcome and spurious variables are included in the OAL PS model when `n = 200`. This is halved
  when `n = 500`, and further decreased when `n = 1000`." With `n = 200, d = 100` the OAL estimator's variability lies between the efficient model `Targ` (confounders plus outcome predictors) and the all-potential-confounders model
  `PotConf`; with `n = 500, d = 200` OAL "performs much like Targ". Comparators: de Luna et al.'s two `CovSel` algorithms often excluded outcome-only variables and included exposure-only variables about 60% of the time; BCEE excluded exposure-only variables about 60% of the time; BAC selected all potential confounders including exposure-only ones; Wilson-Reich excluded exposure-only variables about half the time.
- **Inference after selection (Section 5).** Intervals use a smoothed bootstrap that accounts for selection (Efron 2014); "further work on the exact and asymptotic construction of CIs for the outcome-adaptive lasso could be a topic of future work".
- **Application (Section 4.4 and 4.5).** MASCOT opioid cohort, 425 individuals, 37 covariates; OAL selection percentages in 10,000 bootstrap replications from 29.0% to 100.0%.

## 3. What the two papers do not say (to avoid over-reading them)

- **Neither** screens covariates by a marginal or partial correlation, and neither mentions a correlation threshold.
- **Brookhart et al.** contains no statement about conditioning an outcome model on treatment when choosing covariates because it has no selection step; it gives variable-type advice.
- **Shortreed and Ertefaie** state that the outcome association is estimated "conditional on treatment" and show how it is used, but **do not give a reason for conditioning on `A`** in the text I have (the supplement may).
- **Neither** shows what happens when the outcome association is estimated **without** the treatment in the model; neither studies instrument-like covariates under a nonzero treatment effect as a separate named case.
- Both papers' evidence is for **fixed-`d`, correctly or flexibly specified low-dimensional outcome models** with inverse-probability-weighted (Shortreed and Ertefaie) or spline and stratified (Brookhart et al.) estimators of an average effect; **no TMLE or cross-fitted estimator is studied.**

## 4. [derivation] Why the conditioning matters, as an inference from the papers' setup (not stated in either)

In the outcome-adaptive lasso simulations the true treatment effect is `η = 0` or `2`. With `η = 2`, a covariate that predicts exposure only (`X_5`, `X_6`; `ν = 1`, `β = 0`) is **associated with the outcome through the
treatment**, so its **marginal** association with `Y` is nonzero, while its association with `Y` **given `A`** is zero. An outcome weight built from a marginal (treatment-unadjusted) association would therefore not
downweight exposure-only covariates when the effect is large: the covariate would pass an outcome-association screen without being an outcome predictor in the sense of the `P` and `C` sets, which are defined by the coefficient in
the outcome model that contains `A` (Section 3, "predictors of outcome", Section 4.1). This is the reading consistent with fitting `(β̃, η̃)` jointly; the papers do not argue it. Whether Fix-20's default should condition on treatment,
and how it behaves for `n` close to `d`, is the row's decision, not these papers'.

## 5. Not obtained

The Web-Based Supplementary Material of Shortreed and Ertefaie (proof of Theorem 1, the full list of 120 simulation settings, R code); the journal typeset version of that paper (so no journal page numbers); the
cited works (Rubin and Thomas 1996; Rubin 1997; Robins, Mark and Newey 1992; De Luna et al. 2011; Patrick et al. 2011; Myers et al. 2011; Häggström and de Luna 2014).
