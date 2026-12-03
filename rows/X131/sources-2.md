# X131 source read 2: time-t calibration under censoring (Austin et al. 2020, Graf et al. 1999, Andres et al. 2018)

Local research session on Eric's machine, 2026-12-02. **[derivation]** marks this session's own
reasoning; every other statement is read from the named source. This follows `rows/X131/sources.md`
(Haider et al.).

## What was and was not read

| item | requested source | read? | what was read |
| --- | --- | --- | --- |
| 1 | Austin, Harrell and van Klaveren (2020), *Stat Med* 39(21):2714-2742, doi:10.1002/sim.8570 | **yes**, the open-access publisher PDF (CC BY-NC-ND; Erasmus University repository, `repub.eur.nl/pub/129441/Repub_129441_O-A.pdf`) | all 29 pages, including Appendices A and B (the R code) |
| 2 | Graf, Schmoor, Sauerbrei and Schumacher (1999), *Stat Med* 18:2529-2545 | **no**. Wiley is closed; the Semantic Scholar and OpenAlex records say "closed" with no repository full text. No shadow library was used | a second-hand account only: Kvamme and Borgan (arXiv:1912.08581v1), Section 3.1, which defines the IPCW Brier score and attributes it to Graf et al. and to Gerds and Schumacher (2006). It is a description of Graf's estimator, not Graf's text, and says nothing on locators in Graf |
| 3 | Andres et al. (2018), *PLoS ONE* 13(3):e0193523 | **yes**, open access: the article (14 pages) and `S1 File` (the supplementary Word file) | main text pp. 1-11 and Supporting Information paragraphs E to H |

Files are in `cleverly-references\X131\`. Someone with access to Graf et al. would need to supply
item 2; see "Not obtained" for the substitutes that exist.

## 1. Austin, Harrell and van Klaveren (2020)

All locators are journal pages of the publisher PDF.

**Scope.** The paper is about calibration of a model that gives, for each subject, the predicted
probability `P_t0 = F(t0 | X)` of an event before a fixed time `t0` (Section 3.1, p. 2716). Calibration
is "the agreement between predicted probabilities and observed event rates ... within a given
duration of time" (Abstract). It is assessed at one time at a time: "if multiple time points are of
interest clinically, one would need to assess calibration at each of these time points" (Section 2.2,
p. 2716). The predicted risk can come from "a Cox proportional hazard regression model or ... a random
survival forest" (p. 2716).

**The older stratified approach, named but not used** (Section 2.2, p. 2716). Divide subjects into
strata of `P_t0`, take the mean predicted probability in each stratum, and estimate the observed
probability by fitting a **Kaplan-Meier** curve to the subjects in the stratum. The paper calls the
arbitrary strata and the loss of precision limitations.

**The estimator** (Section 3.1, pp. 2716-2717). The observed outcome of each subject is the censored
time-to-event, not a probability, so the paper regresses the **hazard** of that outcome on the
predicted risk. With `h(t)` the hazard,

- *hazard regression* (Kooperberg, Stone and Truong 1995): `log h(t) = g( log(-log(1 - P_t0)), t )`,
  a flexible adaptive linear-spline and tensor-product model that contains proportional hazards as a
  subclass and needs no proportional-hazards form;
- *restricted cubic splines*: a Cox proportional-hazards model with the same
  `log(-log(1 - P_t0))` entered through a restricted cubic spline, which "assumes proportional
  hazards"; three knots are chosen in the simulations (set up in Section 4.1, concluded in Section 5.1,
  p. 2721).

From the fitted model the estimate of the probability of an event before `t0` is read off at each
observed `P_t0`, giving the smoothed calibration curve `P^c_t0`. The paper reports results on the
probability scale and says the complementary log-log link lessens the number of knots needed and
may make the relation closer to linear. R code for both curves is in Appendix A (restricted cubic
splines, `rms`, pp. 2737-2740) and Appendix B (hazard regression, `polspline`, pp. 2740-2742).

**The metrics** (Section 3.2, p. 2717). With `N` subjects:

- `ICI = (1/N) Σ_i | P^c_t0,i - P_t0,i |`, the mean absolute difference between the smoothed observed
  and the predicted probability, equal to the difference weighted by the distribution of the
  predicted probabilities;
- `E50` is the median and `E90` the 90th percentile of `| P^c_t0 - P_t0 |` over the sample.

**Censoring: what the paper says.** No inverse-probability-of-censoring weights and no
pseudo-observations are used. The censored times enter through the likelihood of the Cox or hazard
regression fit. **The paper states no censoring assumption.** **[derivation]** That fit is a
likelihood-based model for the observed `(time, status)`, which treats the censoring as non-informative
for the event hazard given the modelled covariate `P_t0`, so what each method needs is conditionally
independent censoring given `P_t0` and, for the Cox form, a proportional-hazards relation between the
hazard and `log(-log(1 - P_t0))`.

**The simulations** (Sections 4-5, pp. 2717-2729). One covariate `x ~ N(0,1)` and a Cox-Weibull
event time (hazard ratio 1.5 per unit of `x`; median event time about one year); `N` of 500, 1000 and
10,000; 1000 replications; calibration at the 10th, 25th, 50th, 75th and 90th percentiles of event
time. Censoring times were "simulated from an exponential distribution", with the rate set by
bisection so that the proportion censored was 0 to 0.60 in steps of 0.10 (Section 4.2, p. 2718); the
text describes no dependence of the censoring time on `x` or on the event time. With censoring, the
calibration times are percentiles of the observed survival time in the super-population (p. 2718).

- Correctly specified model: both curves were close to the diagonal where the predicted probabilities
  lie. ICI tended to zero with the sample size, and was closer to zero with splines than with hazard
  regression. At the 75th and 90th percentiles the spline-based ICI increased with the censored
  fraction, and at lower percentiles the converse held (Section 5.2, p. 2724). The paper says
  censoring "was shown to have no effect" (Section 4.3, p. 2718-2719).
- Omitted quadratic term: the curves departed from the diagonal and the metrics registered it
  (Section 5.3, Table 1).
- Omitted interaction: "despite the omission of an interaction, the resultant models were, in general,
  well-calibrated" (Section 5.4, p. 2728), and the true calibration curve differed from the diagonal
  (Section 5.4, p. 2728). The authors warn that "the omission of a variable can result in a
  mis-specified model that still displays good calibration" and that calibration plots mainly assess
  "overall model accuracy (calibration-in-the-small)" (Discussion, pp. 2735-2736).
- The simulations compute the curve in the same sample the model was fitted to; the case study (heart
  failure, 5-year follow-up, a Cox model and a random survival forest fitted on one cohort and assessed
  on a later one) uses an independent validation sample (Section 6.2, p. 2732).

**Variance and intervals.** The paper gives **no standard error, confidence band or test** for the
curve or for ICI, E50 or E90. Sampling variability appears only as the spread across simulation
replicates (error bars in the simulation figures). It says it "did not focus on formal goodness-of-fit
tests" and lists the Gronnesby-Borgan, D'Agostino-Nam, Demler et al. and May-Hosmer tests as the
alternatives (Discussion, p. 2735). It says there is "no reference value for what constitutes an
acceptable value of ICI, E50, or E90", so the metrics suit comparing models more than judging one
(p. 2735).

**What it does not cover.** No competing risks (a later competing-risks paper by Austin and co-authors
treats that; **not read**), no time-varying covariates, no dependence of censoring on covariates, and no
censoring weights. It says nothing on a cross-fitted prediction.

## 2. Graf et al. (1999): not obtained; what the second-hand account gives

**Not read.** The statements below come from Kvamme and Borgan (arXiv:1912.08581v1), Section 3.1 and
3.1.2 (pp. 5-7 of the arXiv PDF), which is a restatement and not Graf's text. Graf's own sections,
equations and pages are therefore **not available** and must not be cited from here.

**The IPCW Brier score at time `t`** (Kvamme and Borgan Section 3.1, eq (3), p. 5), attributed there to
Graf et al. (1999) and Gerds and Schumacher (2006). With observed time `T~_i = min(T_i, C_i)`, event
indicator `D_i = 1{T_i ≤ C_i}` (an event and a censoring at the same time count as an event),
predicted survival `Ŝ_i(t)` and censoring survival `G_i(t) = P(C_i > t) > 0`:

`BS_IPCW(t) = (1/n) Σ_i [ Ŝ_i(t)^2 · 1{T~_i ≤ t, D_i = 1} / G_i(T~_i -)  +  (1 - Ŝ_i(t))^2 · 1{T~_i > t} / G_i(t) ]`.

- The expectation equals that of the uncensored Brier score: `MSE(t) + (1/n) Σ S_i(t)(1 - S_i(t))`
  (their derivation, p. 6), for **known** `G_i`, which needs `C_i` independent of `T_i` given the
  covariates and `G_i(t) > 0`. The derivation uses `P(T_i ≤ t, T_i ≤ C_i) = ∫_0^t G_i(u-) f_i(u) du`,
  that is, that independence.
- **Censoring model.** Graf et al. "proposed to use the Kaplan-Meier estimates of the censoring
  distribution", which assumes all individuals share one censoring law; Gerds and Schumacher (2006)
  addressed that this can be biased (Kvamme and Borgan Section 3.1.2, p. 7). Kvamme and Borgan name
  Cox regression as a simple censoring model, without saying which covariate model Gerds and
  Schumacher use.
- **Where the censoring model is fitted.** Both Graf et al. and Gerds and Schumacher "use the test set
  to estimate the censoring distribution" (p. 7), which Kvamme and Borgan say is reasonable for simple
  models and risks overfitting for flexible ones (a neural logistic hazard), noting no best practice
  has been addressed.
- **Failure case.** When the censoring times can be identified from the covariates (administrative
  censoring, `G_i(t) = 1{C_i > t}`), the weights violate `G_i > 0`, the expectation is no longer
  that of the uncensored score, and the IPCW estimate fails (Kvamme and Borgan Section 3.1.1,
  pp. 6-7; their abstract).
- Kvamme and Borgan give no variance or interval for the score; they study bias in simulation.
- They also say Graf et al. (1999) proposed an IPCW binomial log-likelihood, which they suspect has
  the same issues (their Section 7); Graf's calibration-related content, if any, was not seen.

**[derivation]** A time-`t` calibration table built from IPCW weights (the observed event indicator by
`t` among rows with known status, weighted by `1 / G(min(T~, t))`, grouped by predicted risk) reads the
**censoring model** as a nuisance, which is why `scope.md` notes that an IPCW table reads the
censoring model the same row tests. This is the row's own reasoning; neither source here defines such a
table.

## 3. Andres et al. (2018)

**Definition of D-calibration** (main text, pp. 5-6). The population-level idea is a Kaplan-Meier
curve with about half the patients dying before its median (p. 5). For individual curves, "we are
considering the set of `{ P^(d_i | x_i) }` values over all the patients" and expect them uniform on
`[0, 1]`; ten bins are used, each expecting 10% of patients, with a `χ²` test, and "p < 0.05 suggest[s]
the learned model is not D-calibrated, while a value of 1.0 indicates perfect D-calibration" (p. 6).
The results use 5-fold cross-validation (the average over runs; the D-calibration p-value of the model
is 1.0, p. 7).

**Censoring weights** (Supporting Information, paragraph G, "Censored patients"; paragraphs F to H
carry the measure's details). The paragraph states the assumption: "we make the standard assumption
that the time of the event (death) is independent of the time of measurement", citing Klein and
Moeschberger (2005). It gives the weights **only by worked example**. A patient censored with model
probability 0.555: because the patient is alive at that point, "he has 10% risk of dying in the current
quartile [50,75] (as 5.5% of the 55.5% is in this quartile, ...), a 45% risk of dying in the quartile
[25,50] ... and a 45% risk of dying in the quartile [0,25]". The patient adds those fractions to the
bins. A patient censored at the end of the first quartile adds "0.33" to each of three quartiles (the
text lists [50,75], [25,75] and [0,25], as written). The same rule is then applied with 10 bins. **No general formula is given**; the
general weights are in Haider et al. (JMLR eqs (21)-(23)).

**Paragraph H.** The model is declared D-calibrated if a `χ²` test of the bin proportions against the
uniform null is not rejected; large p-values are good. Nothing on the null law with fractional counts.

**1-calibration with censoring** (Supporting Information, paragraph E). Patients are sorted into deciles
by predicted survival at 5 years and the mean predicted probability per bin is compared with the
observed. "Simply removing censored patients from the calculation entirely biases the evaluation data."
A patient censored at `c < 5` years adds a fractional observation `KM(5 years) / KM(c)` to the number
alive at 5 years, with `KM` "the Kaplan-Meier estimate of survival at time `t`" (population level as
written; the paragraph does not say whether it is bin-specific). The Hosmer-Lemeshow test is used.

**What it does not give.** No theorem and no proof of uniformity (Haider et al. supply Theorem B.3);
no variance; no covariate-dependent censoring.

## Locator summary

| need | source and place |
| --- | --- |
| calibration curve by hazard regression or Cox-spline of the observed time on `log(-log(1 - P_t0))` | Austin et al. 2020, Section 3.1, pp. 2716-2717; R code Appendix A pp. 2737-2740, Appendix B pp. 2740-2742 |
| ICI, E50, E90 | Austin et al. 2020, Section 3.2, p. 2717 |
| censoring assumption of the curve | not stated in Austin et al.; [derivation] conditional non-informative censoring given `P_t0` |
| any variance or interval for the curve or the ICI | none in Austin et al.; sampling spread by simulation only |
| IPCW Brier score and its assumption | second-hand: Kvamme and Borgan 2019, eq (3), Section 3.1; Graf et al. itself not read |
| D-calibration censoring weights | Andres et al. 2018, Supporting Information G (example only); Haider et al. 2020 eqs (21)-(23) (general) |
| D-calibration null law with censoring | not derived by any of the three |

## Not obtained

- Graf, Schmoor, Sauerbrei and Schumacher (1999), the IPCW Brier score and any fixed-time calibration
  material in it: closed, no repository copy.
- Gerds and Schumacher (2006), *Biometrical Journal* 48(6):1029-1040, the covariate-dependent
  censoring weights: not opened.
- Austin et al.'s later competing-risks version (PMC8762819, stated by the search to be open access):
  not read.
- Pseudo-observation estimators of the time-`t` risk (Andersen, Klein and Rosthoj 2003; Royston-style
  calibration): no source was requested or read here, so the pseudo-observation form the coordinator
  named has no source in this note.
- Klein and Moeschberger (2005), which Andres et al. cite for the independence assumption.
