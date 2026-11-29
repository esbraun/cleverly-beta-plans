# X80 source read: trimming the weight of a hazard-based TMLE

Local research session on Eric's machine, 2026-11-28, for the question the planning thread asked.
Files are in `cleverly-references\X80\` (and `X6\`, `X70\`, `X91\` for papers read before).
**[derivation]** marks this session's own reasoning. Software code is not re-read here
(`lmtp`, `survtmle`, `concrete`: see `progress.md`).

**Question.** Does the source define or discuss trimming or truncation of the hazard clever
covariate weight q(a|W)/(g(a|W) G_k(a,W)) or of its per-node factors? If so: the rule, where it
is evaluated, and what it says on estimand, consistency, remainder and inference.

## Answer

**No source read defines a trim of this weight by a quantile, per node or cumulative, and none
gives a remainder or inference argument for a trimmed hazard TMLE.** What exists:

| source | what it says about bounding | form | hazard TMLE? |
| --- | --- | --- | --- |
| Moore and van der Laan (2009) | check Ḡ(t−∣A,W) > 0.1; no rule | diagnostic only | yes |
| Benkeser, Carone and Gilbert (2018) | nothing on weights; bounds are on incidence and hazards | none | yes (appendix) |
| Rytgaard, Gerds and van der Laan (2022) | positivity assumption only | none | yes (continuous time) |
| Rytgaard and van der Laan (2024); Cai and van der Laan (2020) | positivity assumption only | none | yes |
| Díaz et al. (2023) | **no density-ratio trim in the paper**; bounded ratios assumed | none | no (sequential regression) |
| Petersen et al. (2012) | bound g_n to [γ, 1 − γ] for DR estimators | fixed level, per probability, point treatment | no |
| Gruber et al. (2022) | b = 5/(√n ln n) on the product of the G components | fixed, n-based, point treatment | no; survival left open |
| Talbot et al. (2025), forward citation | `gbound` replaces small exposure and censoring probabilities | fixed level, per probability | discrete-time survival tutorial |
| Hoffman et al. (2023), forward citation | "truncate the density ratios", e.g. the 98th quantile | quantile, no formula | no (LMTP, covers survival outcomes) |
| `concrete` paper (arXiv:2310.19197v2) | lower bound on π times lagged censoring survival | fixed level, cumulative product | yes (continuous time) |

So the per-node quantile rule on the hazard path is this package's step. The only support for
"per-node quantile" outside `lmtp` code is the one sentence in Hoffman et al., and the only
remarks on inference after quantile truncation that this read found (Gruber et al.) are against
it.

### For the plan (rev 1)

- **Section 0 and 2:** nothing found overturns the plan. Section 9 Q1 (a source defines another
  hazard-weight trim) does not trigger.
- **Attribute the quantile trim to `lmtp` software, not to Díaz et al. (2023)**, which does not
  define it. The shipped `ratio_trim.py` docstring already does.
- **Observed arm or every arm:** no source answers, because none trims. The algorithms of
  Moore and van der Laan (Section 4.1) and Cai and van der Laan (Algorithm 1) fit on the observed
  rows and then apply the covariate at the target arm to every W, so the weight is a function of
  the arm there, as plan 2.2 uses it.
- **Consistency (plan 2.3):** Petersen et al., Section 3.3, can be cited for the general
  statement that a DR estimator stays consistent when Q_n is consistent and g_n converges to some
  g* satisfying positivity. **[derivation]** A trimmed g_n is such a case. It is stated for a
  point treatment and gives neither the hazard remainder of plan 2.3 nor a rate.
- **Inference:** Gruber et al. state that truncation introduces asymptotic bias and that, as n
  grows, it "eventually swamps
  variance, rendering nominal confidence interval coverage and hypothesis tests invalid", and call
  the quantile rule a "popular but flawed" heuristic. Their own bound avoids this by shrinking with
  n, which a fixed quantile does not do. This supports point-only status and should appear where
  the docs describe the option.

## Versions read

| # | source | version read | published version |
| --- | --- | --- | --- |
| 1 | Moore and van der Laan, "Increasing power in randomized trials with right censored outcomes through covariate adjustment" | PMC2895464 author manuscript, full text | J Biopharm Stat 19(6):1099-1131 (2009), doi:10.1080/10543400903243017 (not accessed) |
| 2 | Benkeser, Carone and Gilbert, "Improved estimation of the cumulative incidence of rare outcomes" | PMC5735003 author manuscript, full text, and its one deposited supplement | Stat Med 37(2):280-293 (2018), doi:10.1002/sim.7337 |
| 3 | Rytgaard, Gerds and van der Laan, continuous-time TMLE | **published PDF**; supplement searched for positivity and bounds | Ann Stat 50(5):2469-2491 (2022), doi:10.1214/21-AOS2114 |
| 4a | Rytgaard and van der Laan, one-step TMLE | arXiv:2107.01537v2 | Biometrika 111(1):129-145 (2024), doi:10.1093/biomet/asad033 (closed) |
| 4b | Cai and van der Laan, one-step TMLE for time-to-event outcomes | arXiv:1802.09479v3 | **Biometrics** 76(3):722-733 (2020), doi:10.1111/biom.13172 (closed) |
| 4c | Cai and van der Laan, HAL-TMLE bootstrap | arXiv:1905.10299v2, searched only | Int J Biostat 16(2) (2020), doi:10.1515/ijb-2017-0070 |
| 5 | Díaz, Williams, Hoffman and Schenck, LMTPs | arXiv:2006.01366**v4** and the JASA supplement | JASA 118(542):846-857 (2023), doi:10.1080/01621459.2021.1955691 (main text closed) |
| 6 | Petersen, Porter, Gruber, Wang and van der Laan | PMC4107929 author manuscript, full text | Stat Methods Med Res 21(1):31-54 (2012), doi:10.1177/0962280210386207 |
| 7 | Gruber, Phillips, Lee and van der Laan | **published full text**; Web Appendices not read | Am J Epidemiol 191(9):1640-1651 (2022), doi:10.1093/aje/kwac087 |

**Correction to the brief.** The one-step survival paper that `hazard.py` and
`docs/references.md` cite as Cai and van der Laan (2020) is in **Biometrics**, not Int J Biostat.
The Int J Biostat paper of the same authors and year is the HAL bootstrap (4c), which has no
time-to-event weight.

Locators below are those of the version read. Journal numbering can differ.

## 1. Moore and van der Laan (2009)

- Clever covariates (11)-(12): h = −I(A = a)/(g(a) Ḡ(t−∣A,W)) × S(t_k∣A,W)/S(t∣A,W) × I(t ≤ t_k),
  with g(a) the marginal randomization probability (the paper is about randomized trials).
- Section 4.1: both arms are targeted jointly by the logistic fluctuation (13); the covariate
  depends on S and is rebuilt each iteration; g and Ḡ are not updated. The efficient influence
  curves are (15)-(16).
- Section 4.1.3: with g known and G estimated, the Wald interval from the empirical variance of
  the influence curve is conservative.
- Section 7: positivity is Ḡ(t−∣A,W) > 0. "We recommend that one should check that
  Ḡ(t_ | A, W) > 0.1 in practice." The remedy named is collaborative TMLE, not truncation.
- No trim or truncation of any weight appears in the paper, its appendices or its simulations
  (censoring was generated so that Ḡ > 0).

## 2. Benkeser, Carone and Gilbert (2018)

- Section 4.4: H_{2,n} = I(T = 1, A_1 = A_2 = 1)/∏_{k=0}^{2} π_{k,n}(B), and H_{1,n} likewise.
  The cumulative product is used as it stands.
- The "bounded" model (3) and the appendix model M^B_haz bound **cumulative incidences** and
  **cause-specific hazards**, not treatment or attendance probabilities. This is what
  `node_bounds=` follows.
- Section 4.3 states positivity and leaves the estimators of π unspecified.
- Appendix, "A bounded TMLE based on cause-specific hazards": says the details are in the Web
  Supplement. The one supplement deposited at PMC
  (`NIHMS874568-supplement-Supp_info.html`) is a `survtmle` usage script with no hazard
  derivation, no trim and no `gtol`. **The hazard-TMLE derivation itself was not found or read.**
- Section 5 refers inference to other work.

## 3. Rytgaard, Gerds and van der Laan (2022)

- Assumption 1 (p. 2476): positivity is absolute continuity of P_{Q,G*} with respect to P_{Q,G}.
- Remark 1 (p. 2480): when ḡ_t is bounded away from zero, Cauchy-Schwarz bounds the remainder by
  the product of the errors of ḡ and q.
- (15): the "clever weights" are the **cumulative** ratio ∏_{s<t} dG*_s/dG_s over treatment and
  censoring. Sections 5.2 and 7.2 put them in the intensity submodel (20) and its score.
- No truncation rule in the article. The supplement assumes the ratio is uniformly bounded for its
  Donsker argument.

## 4. One-step TMLE papers

- Rytgaard and van der Laan, arXiv v2: the covariate has π(A∣L) S_c(s−∣A,L) in its denominator
  (Section 3.1). Assumption 1 (Section 3.2): S_c(τ∣a,L) π(a∣L) > κ > 0 for a = 0, 1 and
  S(τ∣A,L) > κ > 0. The bound is a condition on the **cumulative product** at **both arms**. No
  truncation of the estimate is described.
- Cai and van der Laan, arXiv v3: h_t(k, A, W) = −I(A = 1) I(k ≤ t)/(g(1∣W) S_c(k−∣A,W)) ×
  S(t∣A,W)/S(k∣A,W) (equation (3)). Algorithm 1 evaluates h at (k, A_i, W_i) for the fit; Section
  4.3 defines the updated hazard with h(k, 1, W) for every W. Positivity is assumed. The only
  "truncation" in the paper is of follow-up time in the data example (observations past 160
  months are censored there for a practical positivity violation), not of a weight.

## 5. Díaz, Williams, Hoffman and Schenck (2023)

Read in arXiv v4 (p. numbers are that PDF's).

- **There is no density-ratio trim in the paper or its supplement.** `.trim` is `lmtp` software
  behaviour with no statement here.
- Assumption 1 (p. 11) is a support condition on the policy. The abstract says
  a policy can be designed to satisfy positivity.
- Survival is covered (p. 12): event-free indicators Y_t and a censoring indicator in A_{2,t},
  by sequential regression with deterministic values after an event. No hazard model.
- TMLE Step 2 (p. 20): weights ω_s = ∏_{k≤s} r̂_k, used untrimmed.
- Theorems 3 and 4 (and Lemma 3) require P{r_t < c} = P{r̂_t < c} = 1 for some c < ∞, with
  product-rate remainders; the standard error is the empirical variance of the influence function.
- The one mention of truncation (end of Section 5.3, p. 26) is a possible remedy for SDR
  pseudo-outcomes that leave the outcome bounds when ratios vary much.
- Application (Section 6): no trim reported; the largest cumulative weight is 97.7.

## 6. Petersen et al. (2012)

- Section 3.2.1: IPTW weights are truncated at fixed or relative levels (1st and 99th
  percentiles); the cost is bias from a misspecified g_n "that does not decrease with increasing
  sample size".
- Section 3.3: DR estimators stay consistent if g_n is consistent and g_0 satisfies positivity,
  or Q_n is consistent and g_n converges to a g* that satisfies positivity. A g_n bounded to
  [γ, 1 − γ] "can improve finite sample performance".
- Section 5.1: in one point-treatment simulation, bounding g_n lowered the MSE of A-IPTW and
  TMLE although it made g_n inconsistent, while truncating IPTW weights raised its MSE.
- Section 5.2: standard errors from the influence curve treat g_n as fixed. No inference theory
  for a truncated estimator is given.
- Section 7: longitudinal weights are products, and positivity bias there needs further
  research. Nothing on survival or
  hazard models.

## 7. Gruber et al. (2022)

- Rule: upper bound √n ln n / 5 on inverse-probability weights; for TMLE, lower bound
  5/(√n ln n) on the propensity score. With missing outcomes the bound applies to the **product
  of the G components** and n is the number of observed outcomes.
- The rate argument is made for the IPTW estimator of one marginal mean (Web Appendix 1, not
  read). The bound shrinks with n, so the bias-to-SE ratio becomes negligible and Wald inference
  is preserved.
- Quantile truncation: introduction and discussion argue against it. In simulation study 1 the
  95th and 99th quantiles leave biases that persist as n grows, for IPTCW and for TMLE with a
  misspecified outcome regression, not for TMLE with a correct one (Table 2).
- Extension: it "will also apply to more general IPW estimators (e.g., those used for
  longitudinal data analyses), but the tuning of the constant will require separate simulations".
  For longitudinal and time-to-event TMLE the discussion only **hypothesizes** "a time-varying
  bound on the G components of the likelihood based on the number of observations contributing to
  the targeting step at each time t" and names it as future work.
- So the rule is not established for a survival TMLE clever covariate.

## 8. Forward citations

**Method.** Semantic Scholar citation lists (Benkeser 2018: 32 citing works; Díaz et al.: 179),
filtered on title and abstract for survival or hazard work with targeting or positivity;
OpenAlex full-text search within the citing works for "truncation" and "trimming" (Benkeser: 10
and 0 hits; Díaz: 50 and 15). Hits that are applications, IPW methods or trimmed-estimand
proposals by their titles were not opened. **This is a targeted search, not a reading of every
citing work.**

| work | read | finding |
| --- | --- | --- |
| Talbot et al. (2025), TMLE for time-to-event outcomes, Stat Med, doi:10.1002/sim.70034 | PMC11905698 | `gbound` in their R function replaces exposure and censoring probabilities "too close to zero" by a fixed value, "an ad-hoc solution to near-positivity violations". No theory |
| Hoffman et al. (2023), applied LMTP guide, Epidemiology, doi:10.1097/EDE.0000000000001764 | arXiv:2304.09460v3 | "Practical guidance and considerations": if design cannot remove violations, "truncate the density ratios as a certain threshold, e.g. the 98th quantile"; "may have potential for biases". Its limitations paragraph calls such thresholds "arbitrary and the potential for bias is unclear" |
| Díaz, Hoffman, Hejazi and Williams (2024), competing risks under LMTPs, Lifetime Data Anal, doi:10.1007/s10985-023-09606-7 | arXiv:2202.03513 (latest) | no trim; √n-consistency requires the weights and their estimators bounded above |
| Rytgaard and van der Laan (2024), one-step TMLE (4a) | above | no trim |
| Rytgaard, Eriksson and van der Laan (2023), Biometrics, doi:10.1111/biom.13856 | arXiv:2106.11009 | no trim |
| Wang et al., longitudinal mediation TMLE, doi:10.1515/jci-2023-0013 | arXiv:2304.04904 | no trim |
| Benkeser et al. (2020), doi:10.1111/biom.13377; Díaz et al., JRSSA, doi:10.1111/rssa.12915; vaccine sieve analysis, doi:10.1002/sim.9302 | PMC pages, searched | no weight trim |
| "Beyond the Cox hazard ratio" (2023), doi:10.1080/19466315.2023.2173644 | journal page, searched | no weight trim |
| arXiv:1910.08877, 2407.18389, 2510.10372 | searched | no weight trim |
| Rytgaard and van der Laan (2022), Lifetime Data Anal, doi:10.1007/s10985-022-09576-2 | **not read** (closed). Its web appendix code, read for X91, has `cut.off.cens = 1e-3` on the censoring survival (`X91-sources.md`, 8.4) | |

**`concrete` paper** (Chen et al., arXiv:2310.19197v2, not a forward citation of either source):
`MinNuisance` is "a lower bound, with a mirrored 1 − MinNuisance upper bound, for the product of
the propensity score and lagged survival probability for remaining uncensored", the denominator of
the influence function; bounding "improves estimator stability at the cost of introducing bias".

Titles seen but not read, on trimmed **estimands** rather than trimmed weights: "Longitudinal
weighted and trimmed treatment effects with flip interventions" (JASA 2026,
doi:10.1080/01621459.2026.2719783) and "Propensity score weighting across counterfactual worlds"
(arXiv:2507.10774). Neither title names a hazard model.

## Not read

- The published main texts of sources 4a, 4b and 5, and the journal version of source 1.
- The hazard-TMLE derivation that source 2 places in its Web Supplement.
- Gruber et al.'s Web Appendices.
- Rytgaard and van der Laan (2022), Lifetime Data Anal.
