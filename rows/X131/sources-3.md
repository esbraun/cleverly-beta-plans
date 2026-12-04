# X131 source read 3: Gerds and Schumacher (2006), IPCW Brier score with a covariate-dependent censoring model

Local research session on Eric's machine, 2026-12-02. **[derivation]** marks this session's own
reasoning or computation; every other statement is read from the named source. This follows
`rows/X131/sources.md` and `sources-2.md`.

## Short answer

**The paper itself was not obtained.** Gerds and Schumacher (2006), *Biometrical Journal*
48(6):1029-1040, doi:10.1002/bimj.200610301, is closed: Wiley refuses automated access, and the
OpenAlex and Semantic Scholar records give no repository copy and no open link (searches for an author
or preprint copy found none). No shadow library was used. What was read:

- the paper's **abstract**, first-hand, from the PubMed record (PMID 17240660);
- a **first-hand-adjacent restatement** by Gerds himself: Mogensen, Ishwaran and Gerds (2012),
  "Evaluating Random Forests for Survival Analysis Using Prediction Error Curves", *J Stat Softw*
  50(11):1-23, open access (Section 4.1, eq (3), p. 11; Section 6.2, p. 19). It states the weights and
  the advice on the censoring model and cites Gerds and Schumacher (2006) for the weights; it is a
  software article, not the paper, and **its pages and equation numbers are not the paper's**;
- Kvamme and Borgan (2019), arXiv:1912.08581v1, Section 3.1 (already used in `sources-2.md`), and a
  one-sentence description in Thomas, Bommert, Rahnenführer and Schmid (2025), *PLoS ONE* 20(1):
  e0318349, which are second-hand.

Nothing below is a locator in Gerds and Schumacher (2006). Cite that paper only for what its abstract
says; for the weights, cite Mogensen et al. (2012) and say so.

## What the abstract says (PubMed record, first-hand)

"In survival analysis with censored data the mean squared error of prediction can be estimated by
weighted averages of time-dependent residuals. Graf et al. (1999) suggested a robust weighting scheme
based on the assumption that the censoring mechanism is independent of the covariates. We show
consistency of the estimator. Furthermore, we show that a modified version of this estimator is
consistent even when censoring and event times are only conditionally independent given the
covariates. The modified estimators are derived on the basis of regression models for the censoring
distribution. A simulation study and a real data example illustrate the results."

So the paper (i) proves consistency of Graf et al.'s Kaplan-Meier-weighted estimator when censoring is
independent of the covariates, (ii) proves consistency of a modified estimator when censoring and event
times are only conditionally independent given the covariates, with weights from regression models for
the censoring distribution, (iii) has a simulation study and a real example. **The abstract mentions no
variance, standard-error or interval result, and the full text was not seen, so whether the paper has
one is unknown.**

## The weights, as restated by a co-author (Mogensen, Ishwaran and Gerds 2012)

**The estimand** (Section 4, p. 10): the time-dependent expected Brier score
`BS(t, Ŝ) = E (Y_i(t) - Ŝ(t | X_i))²`, with `Y_i(t)` the true survival status of subject `i` at `t` (the
comparison sign in the indicator was lost in text extraction), the expectation over a subject not in
the training set.

**The estimator** (Section 4.1, eq (3), p. 11, attributed to "IPCW, Gerds and Schumacher 2006"). With
observed `T~_i = min(T_i, C_i)`, event indicator `δ_i`, observed status `Y~_i(t) = I(T~_i > t)` and
`Ĝ(t | x)` "an estimate of the conditional survival function of the censoring times", `P(C_i > t | X_i = x)`:

`W_i(t) = (1 - Y~_i(t)) δ_i / Ĝ(T~_i - | X_i)  +  Y~_i(t) / Ĝ(t | X_i)`

and, on an independent test set `D~_M` of `M` subjects,

`BS^(t, Ŝ) = (1/M) Σ_{i ∈ D~_M} W_i(t) { Y~_i(t) - Ŝ(t | X_i) }²`.

**Choice of the censoring model** (Section 4.1, p. 11; Section 6.2, p. 19). The weights may be
estimated by the marginal Kaplan-Meier estimator (ignoring the predictors), a Cox regression model, or
an additive Aalen regression model; with only discrete covariates, a stratified Kaplan-Meier; with a
single continuous covariate, a kernel-type estimator. The default is a Cox model, which reverts to
Kaplan-Meier when there are no predictors.

**The conditions, in Section 6.2** (p. 19), in Gerds's own words:

- "If there are good reasons to believe that the censoring times `C_i` are mutually independent of the
  event times `T_i` and the covariates `X_i`, then marginal Kaplan-Meier weights yield consistent
  estimates of the Brier score (Graf et al. 1999). The result may not be asymptotically efficient
  (van der Laan and Robins 2003; Gerds and Schumacher 2006) but the advantage is that no further
  modeling is needed."
- "However, if the censoring times are only conditionally independent of the event times given the
  covariates then marginal Kaplan-Meier weights will introduce a bias. Instead a so-called working
  model could be used for the weights, ... as obtained by a Cox proportional hazard or an additive Aalen
  regression model. However, a different bias will be introduced if the working model is mispecified."
- When comparing prediction models, "the same IPCW weights are used for all models"; if the models use
  different subsets of predictors, "the working model for the censoring distribution should include and
  combine all the predictor variables".
- By default the weights are estimated on all subjects when bootstrap or cross-validation is used; a
  newer release can estimate them separately in each test sample, and "there were no great differences
  between the two options" (p. 19).

**No variance or interval** for the Brier-score estimate was found in Sections 4 and 6.2 of that
article (only those sections and the weights were read closely); its bootstrap and cross-validation
material concerns the apparent-error problem (Section 4.2), not a standard error.

## Second-hand statements about the paper

- Kvamme and Borgan (2019) Section 3.1.2: Graf et al. proposed Kaplan-Meier censoring estimates, "the
  Kaplan-Meier estimator disregards the covariates", which "can lead to biased censoring estimates, as
  addressed by Gerds and Schumacher (2006)"; both Graf et al. and Gerds and Schumacher "use the test set
  to estimate the censoring distribution", reasonable for simple models and risking overfitted
  censoring estimates for flexible ones (their p. 7). Their eq (3), the same weights, and their
  derivation of the unbiasedness for **known** `G_i(t) > 0` are in `sources-2.md`.
- Thomas et al. (2025), PLoS ONE e0318349 (Introduction and Discussion, not paginated here): Gerds and
  Schumacher "demonstrated that the inverse-probability-of-censoring weighted Brier score is consistent
  (`n_test → ∞`) and robust against model misspecification", and, with Mogensen et al., argued that
  "only estimating the marginal censoring distribution can lead to biased estimates of the IPCW Brier
  score". **[derivation]** "Robust against model misspecification" can only mean the **prediction** model
  `Ŝ` being misspecified: the Brier score is consistent for the expected Brier score of whatever `Ŝ` is
  given. It does not extend to a misspecified censoring model, which Mogensen et al. say gives "a
  different bias".
- Lillelund, Qi and Greiner (arXiv:2502.19460v4), Section 3.1: "Conditional IPCW estimators [Gerds and
  Schumacher, 2006] attempt to address" the dependent-censoring bias "by estimating `S_C(t | X)`, but two
  limitations remain: (1) model misspecification ... and (2) residual dependence, where unobserved
  factors induce dependence not captured by the conditional model."

## Conditions, as far as the sources go

| condition | source |
| --- | --- |
| `C` independent of `T` **and** of `X`: marginal Kaplan-Meier weights are consistent for the expected Brier score | Graf et al. 1999 as stated in Mogensen et al. 2012, Section 6.2 (Graf not read); Gerds and Schumacher show consistency of this estimator, abstract |
| `C` independent of `T` **given** `X`, and a **correct** model for `G(t | x)`: the modified estimator with regression-model weights is consistent | Gerds and Schumacher, abstract; Mogensen et al. 2012, Section 6.2 |
| a misspecified censoring working model gives "a different bias" | Mogensen et al. 2012, Section 6.2 |
| `G(t | x) > 0` (positivity of remaining uncensored) | Kvamme and Borgan 2019, Section 3.1 (stated there for the unbiasedness derivation); not in the abstract |
| the prediction model `Ŝ` may be misspecified without invalidating the estimate of its Brier score | **[derivation]**, see below; Thomas et al. 2025 say the same loosely |
| an independent test set (or cross-fitted predictions) for `Ŝ`; the censoring model is fitted on the test data in Gerds and Schumacher and Graf et al. | Mogensen et al. 2012, eq (3) and p. 19; Kvamme and Borgan 2019, p. 7 |

## Checks run here (**[derivation]**)

**1. Why the conditions are these.** With `G(· | x)` known, conditional independence of `C` and `T` given
`X = x` and `G(t | x) > 0`: `E[ δ I(T~ ≤ t) / G(T~- | X) | T, X ] = I(T ≤ t)` because
`P(C ≥ T | T, X) = G(T- | X)`, and `E[ I(T~ > t) / G(t | X) | T, X ] = I(T > t)` because
`P(C > t | T, X) = G(t | X)` on `{T > t}`. So the weighted residual has the full-data conditional mean
whatever `Ŝ` is, and its average estimates the expected Brier score of that `Ŝ`. The same argument
fails if `G` is estimated with a model that is wrong, or if the model ignores a covariate that
predicts censoring and the event: the Kaplan-Meier weights are then wrong for each `x`.

**2. Marginal Kaplan-Meier weights are biased under covariate-dependent censoring**
(`rows/X131/ipcw_brier_check.py`). `x ~ N(0,1)`, event time exponential with rate `exp(x)`, censoring
exponential with rate `0.6 exp(b x)` (independent of the event time given `x`), a deliberately
miscalibrated forecast `Ŝ = S^1.4` at `t0 = 0.6`, `n = 2000`, 300 replications. Mean estimates of the
Brier score: **`b = 0`** (censoring independent of `x`): full data 0.1891, Kaplan-Meier weights 0.1891,
true-`G` weights 0.1894, working-model weights 0.1892. **`b = 1`** (censoring depends on `x`, still
independent of the event time given `x`): full data 0.1887, **Kaplan-Meier weights 0.1780** (biased
down by about 0.011), true-`G` weights 0.1889, correctly specified working-model weights (exponential
censoring, log-rate linear in `x`, fitted by maximum likelihood) 0.1889. The covariate-dependent
weights track the full-data score; the marginal weights do not. This is the single scenario Gerds and
Schumacher's abstract describes, not a test of the paper.

## What this changes for X131

1. **A time-`t` IPCW calibration or Brier table needs the censoring model `G(t | x)` to be correct and
   the censoring conditionally independent of the event given the model's covariates.** That is the same
   nuisance the row's global PIT test examines, as `scope.md` already says; the Kaplan-Meier form needs
   censoring independent of the covariates, which is false in the family's setting.
2. **No variance for the estimate is available from these sources.** If the part reports an interval, the
   row must derive it (the influence curve of a weighted mean with an estimated `G` is not given by any
   source read), or label the table descriptive, as `scope.md` proposes.
3. **Out-of-fold use.** The sources fit `G` on the test data. A cross-fitted design that fits the
   censoring model out of fold is not covered by any of them (Kvamme and Borgan say the topic has not
   been addressed in the literature, p. 7).

## Not obtained

- Gerds and Schumacher (2006) itself: the theorem statements, regularity conditions, any variance result,
  the simulation design, and every locator in the paper.
- Graf et al. (1999), still closed (see `sources-2.md`).
- van der Laan and Robins (2003), cited by Mogensen et al. for efficiency; not read.
