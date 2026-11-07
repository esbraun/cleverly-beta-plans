# X91 source read: survival estimands (research session on Eric's machine, 2026-11-07)

First-hand read on Eric's machine for the brief `X91-research-brief.md` (branch
`claude/project-thread-9h4v0k`, e24af0a). Files are in `cleverly-references\X91\` (PDFs and
`pdftotext -layout` extracts). **[derivation]** marks this session's own reasoning. "Abstract only"
means only the abstract was read (via OpenAlex or arXiv metadata), never the paper.

**Access.** The De Gruyter, PMC and bepress copies sit behind bot-check pages ("Just a moment",
"Preparing to download"). This session did not try to get around them. Item 1 is therefore
**not read**, and items 2 and 3 are read from arXiv, not the DOI version. To finish item 1, save
the open-access PDF from https://doi.org/10.2202/1557-4679.1249 (De Gruyter marks it open access)
in a browser to `cleverly-references\X91\stitelman2010.pdf`. A local session can then add section 1.

| # | source | version read | published version | TMLE? |
| --- | --- | --- | --- | --- |
| 1 | Stitelman and van der Laan (2010), C-TMLE for time to event data | **not read** (blocked) | Int J Biostat 6(1), Art. 21 (2010), doi:10.2202/1557-4679.1249 (open access, not reachable here) | yes by title (C-TMLE); unverified |
| 2 | Young, Stensrud, Tchetgen Tchetgen and Hernán (2020) | arXiv:1806.06136**v3** (7 Nov 2019) | Stat Med 39(8):1199-1236, doi:10.1002/sim.8471; author manuscript PMC7811594 (blocked) | **no**: parametric g-formula and IPW |
| 3 | Stensrud, Young, Didelez, Robins and Hernán (2022) | arXiv:1901.09472**v3** (13 Feb 2020) | JASA 117(537):175-183, doi:10.1080/01621459.2020.1765783 | **no**: parametric g-formula and two IPW estimators |
| 4 | Stensrud, Hernán, Tchetgen Tchetgen, Robins, Didelez and Young (2021) | **published version** (Springer open access; Lifetime Data Anal 27(4):588-631) | doi:10.1007/s10985-021-09530-8 | **no**: g-formula and weighted estimators; EIF estimators named as future work |
| 5 | Wang, van der Laan, Petersen, Gerds, Kvist and van der Laan, "TMLE for longitudinal mediation analysis" | arXiv:2304.04904**v1** (11 Apr 2023) | J Causal Inference 13(1):20230013 (2025), doi:10.1515/jci-2023-0013 (not reachable) | **yes**: iterative and one-step TMLE |
| 6a | Díaz (2019), "Statistical inference for data-adaptive doubly robust estimators with survival outcomes" | arXiv:1709.00401**v3** (29 Jan 2019) | Stat Med 38(15):2735-2748, doi:10.1002/sim.8156 | **yes**: drift-corrected TMLE |

Section and equation numbers in the brief for items 2 and 3 were checked against the arXiv text.
Item 2's numbering matches the brief. Item 3's does not (section 3 below). Journal numbering can
move (memory note "preprint-and-published-section-numbers-differ").

## Answers in brief

| brief item | finding |
| --- | --- |
| 1 Stitelman and van der Laan 2010 | Not read: the publisher, bepress and PMC copies are all behind bot checks. Nothing is recorded from it. |
| 2 Young et al., eliminated competing events | Risk under elimination, eq (5); direct effect (6); identification (20)-(22); g-formula (23); IPW form (24)-(25), treating the competing event exactly like loss to follow-up; estimators (36) and (37) in Sec 8.1. Node order: (C_{k+1}, D_{k+1}, Y_{k+1}) then L_{k+1}. Not a TMLE. For DR estimators, Sec 8.1 points to earlier work that treats the competing event "like loss to follow-up". |
| 3 Stensrud et al. 2022, separable effects | In arXiv v3 the separable-effect g-formula is **(8)** in Sec 5.2; **(5) is the estimand** Pr(Y^{aY,aD}_{k+1} = 1). With censoring, (10) in Sec 5.4. Conditions: exchangeability, consistency, positivity (6) and (7), dismissible components Δ1, Δ2 (Sec 5.1). The treatment is split into A_Y and A_D (A ≡ A_Y ≡ A_D observed). Baseline L only. Not a TMLE. |
| 4 Stensrud et al. 2021, time-varying common causes | Confirmed in the published text: Sec 6.2, eq **(19)**, with a user-chosen partition L_k = (L_{Y,k}, L_{D,k}) under the assumed order (L_{D,k}, L_{Y,k}); dismissible conditions (14)-(17); strong positivity (18); censoring version (20); weighted estimators (21) and (22), Sec 7; sensitivity analysis Sec 7.3 and App F. Not a TMLE. |
| 5 Wang et al. | **Not a separable-effects paper.** It is a TMLE of longitudinal natural direct and indirect effects defined by random (stochastic) interventions on the mediator, with sections on right censoring (2.2) and competing risks (2.3). The words "separable" and "dismissible" never appear. Its EIC (Thm 3.2), iterative TMLE (5.1), one-step TMLE (5.2), conditions B1-B3 and simultaneous bands (5.3), and multiple robustness (Sec 7) are recorded below. |
| 6a DR inference (Benkeser et al. 2017) on censored survival | **Exists**: Díaz (2019) gives a drift-corrected TMLE of the treatment-specific survival P(T¹ > τ) in discrete time with right censoring, asymptotically normal at √n when one of {propensity and censoring} or {hazard} is consistent at o_P(n^{−1/4}) (Thms 1-3; cross-fitted version Thm 3). Point treatment, one arm, no competing events. |
| 6b adaptive truncation (Ju, Schwab and van der Laan 2019) on censored survival | **Nothing found.** No citing work of Ju et al. (OpenAlex, 37 citing works) extends it to censored survival. Gruber et al. (2022, AJE, doi:10.1093/aje/kwac087) gives a fixed n-based truncation rule (weights ≤ √n·ln n/5) that "naturally extends to data structures with missing outcomes" (abstract only). Collaborative selection for survival is item 1 itself (unread). |
| 7 sensitivity analysis for survival fits | Díaz and van der Laan (2013) is general (it can be used "in conjunction with any existing asymptotically linear estimator", abstract only) and does not specifically cover survival. Survival-specific sources found: Stensrud et al. 2021 Sec 7.3/App F (violations of the dismissible conditions); Amoafo, Xu, Platz and Scharfstein, arXiv:2403.02539 (unmeasured confounding with time-to-event outcomes, influence-function based, not TMLE; abstract only); Jin and Fang, arXiv:2601.06296 (TMLE of an RMST difference via pseudo-observations, with a copy-reference sensitivity analysis **for censoring**; abstract only); Scharfstein, Rotnitzky and Robins (1999), cited by item 2 for sensitivity bounds under violations of (20) (not read). |

## 2. Young, Stensrud, Tchetgen Tchetgen and Hernán (2020)

**Data and order (Sec 2, Sec 5).** Discrete intervals k = 0, …, K + 1; Y_k event of interest, D_k
competing event, L_k time-varying covariates, L0 before baseline treatment A; D0 ≡ Y0 ≡ 0. Within
an interval the order is (D_k, Y_k, L_k) (Sec 2). With loss to follow-up C_{k+1}, the order
(C_{k+1}, D_{k+1}, Y_{k+1}) (Sec 5), so per interval: **C, D, Y, then L**. If D_k = 1 with Y_{k−1} = 0,
then all future Y are 0 (deterministic).

**Estimands (Sec 4, Table 1).** Risk under elimination of competing events Pr[Y^{a,d=0}_{k+1} = 1]
(5) ("marginal cumulative incidence", "net risk"); direct effect (6), a controlled direct effect
not through the competing event. Total effect (8) uses Pr[Y^a_{k+1} = 1] (cause-specific cumulative
incidence). Every estimand is also indexed by c = 0 under loss to follow-up (Sec 5).

**Censoring definition (Sec 5, def (19)).** A censoring event is one that makes all future
counterfactual outcomes of interest unknown even under intervention a. Under the direct effect, D
is a censoring event; under the total effect, it is not.

**Identification of (6) (Sec 6.1).**

| condition | content | eq |
| --- | --- | --- |
| Exchangeability 1 | Y^{a,c=d=0}_{K+1} ⊥ A \| L0; Y^{a,c=d=0}_{k+1} ⊥ (C_{k+1}, D_{k+1}) \| L̄_k, Ȳ_k = C̄_k = D̄_k = 0, A = a. Fails by design even in a trial ("loss to follow-up and competing events cannot be randomly assigned") | (20) |
| Positivity 1 | f(a, l̄_k, 0, 0, 0) ≠ 0 ⇒ Pr[C_{k+1} = 0, D_{k+1} = 0 \| l̄_k, C_k = D_k = Y_k = 0, A = a] > 0 | (21) |
| Consistency 1 | A = a and C_{k+1} = D_{k+1} = 0 ⇒ L̄_{k+1}, Ȳ_{k+1} equal their counterfactuals; needs a well-defined intervention to eliminate the competing event | (22) |
| g-formula | Σ_{l̄_K} Σ_{k=0}^{K} Pr[Y_{k+1} = 1 \| L̄_k, C_{k+1} = D_{k+1} = Y_k = 0, A = a] × Π_{j=0}^{k} {Pr[Y_j = 0 \| L̄_{j−1}, C_j = D_j = Y_{j−1} = 0, A = a] f(l_j \| l̄_{j−1}, C_j = D_j = Y_j = 0, a)} | (23) |
| IPW form | Σ_k h_k(a) Π_{j<k}[1 − h_j(a)], h_k(a) = E[Y_{k+1}(1 − Y_k) W_k \| A = a]/E[(1 − Y_k) W_k \| A = a], W_k = W^C_k × W^D_k: products over j ≤ k of I(C_{j+1} = 0)/Pr[C_{j+1} = 0 \| …] and I(D_{j+1} = 0)/Pr[D_{j+1} = 0 \| L̄_j, C_{j+1} = D_j = Y_j = 0, A = a] | (24), (25) |

If only L0 is measured, exchangeability must hold with L0 alone, "often an implausible
assumption, particularly when competing events are defined as censoring events" (end of 6.1).

**Total effect (Sec 6.2).** Exchangeability 2 (26) needs only C_{k+1} independent of the future;
D_k enters as a covariate. Positivity 2 (27), consistency 2 (28). g-formula (29), simplified to
(30) with the competing-event hazard Pr[D_{k+1} = 0 \| …] inside the product. IPW forms (31)-(32).

**Estimation (Sec 8.1).** Parametric g-formula (36) under exchangeability given L0: a pooled
logistic model for the cause-specific hazard of Y. IPW (37): the complement of a weighted
Kaplan-Meier, weights from pooled logistic models for the C and D hazards; stabilized weights
allowed. Consistency needs the weight models correct. "Alternative estimators … with double-robust
properties follow from previous work by treating competing events like loss to follow-up" (Robins
and Rotnitzky 1992; Robins 1993; van der Laan and Robins 2003; Bang and Robins 2005; Schnitzer et
al. 2015). **Not a TMLE.** **[derivation]** The direct-effect estimand is the treatment-specific
risk with D folded into the censoring indicator, so a longitudinal survival TMLE that treats
(C, D) jointly as censoring targets (23) under (20)-(22).

## 3. Stensrud, Young, Didelez, Robins and Hernán (2022)

**Numbering.** The brief's "Section 5.2 formula (5)" does not match arXiv v3: there, (5) is the
estimand Pr(Y^{aY,aD}_{k+1} = 1) (start of Sec 5) and the identification formula in Sec 5.2 is (8).
Check the JASA text for the published numbers before citing.

**Setup (Secs 2-4).** Baseline covariates L only; binary A randomized; Y_k, D_k as in item 2. The
treatment decomposition assumes A ≡ A_Y ≡ A_D in the observed data, with A_Y acting on Y only
through its own paths and A_D on D. Separable direct effect: A_Y varied at fixed A_D; separable
indirect: A_D varied at fixed A_Y. Their sum is the total effect (Sec 4).

**Conditions (Sec 5.1).** Exchangeability Ȳ^a_{K+1}, D̄^a_{K+1} ⊥ A \| L; consistency; positivity (6)
for A given L and (7) for A given L among those event-free (D_{k+1} = Y_k = 0). The stricter
positivity for (A_Y, A_D) jointly fails by construction and is replaced by:
- Dismissible component condition 1 (Δ1): the counterfactual discrete hazard of Y is the same
  under a_D = 0 and a_D = 1 at every k.
- Dismissible component condition 2 (Δ2): the counterfactual discrete hazard of D is the same
  under a_Y = 0 and a_Y = 1.

An unmeasured common cause of D and Y violates both. Separate unmeasured causes of Y alone or D alone
do not. The conditions are not testable unless A_Y and A_D are randomized separately (Sec 5.1).

**Identification (Sec 5.2, eq (8)).** Pr(Y^{aY,aD}_{k+1} = 1) =
Σ_l Σ_{s=0}^{k} Pr(Y_{s+1} = 1 \| D_{s+1} = Y_s = 0, A = a_Y, L = l)
× Π_{j=0}^{s} Pr(D_{j+1} = 0 \| D_j = Y_j = 0, A = a_D, L = l) Pr(Y_j = 0 \| D_j = Y_{j−1} = 0, A = a_Y, L = l)
× Pr(L = l). The Y-hazards come from arm a_Y and the D-hazards from arm a_D. Censoring: (10) (Sec 5.4),
the same with C̄ = 0 in every condition, under censoring independent of the future given L.
Weighted forms (11) and (12) (Sec 5.5).

**Estimation (Sec 6).** Parametric g-formula; IPW estimator θ̂_1 from (11) (D-hazard ratio weights
plus censoring weights); θ̂_2 from (12) (Y-hazard ratio weights). 95% intervals by nonparametric
percentile bootstrap (Sec 6.2; App F uses 500 resamples). **Not a TMLE**; no DR estimator.

## 4. Stensrud et al. (2021), generalized separable effects (published version)

**Data (Sec 2).** Order (D_k, Y_k, L_k) in each interval; L0 before A. Works for terminal (competing
risks) and nonterminal (semicompeting) events of interest. Loss to follow-up from Sec 6.3.

**Isolation and Z_k partition (Secs 5.1-5.5).** Z_k partition (conditions (8)-(9)): the only causal
paths from A_Y to D and Z_D go through Y or Z_Y, and from A_D to Y and Z_Y through D or Z_D. Z_k
partition is necessary but not sufficient for the dismissible conditions (Sec 6.1, App C).

**Identification (Sec 6).** Exchangeability (11), consistency (12), positivity (13), dismissible
component conditions (14)-(17) defined in a hypothetical four-arm trial G, and strong positivity
(18): f(l̄_k, D_{k+1} = 0, Y_k = 0) > 0 ⇒ Pr(A = a \| D_{k+1} = Y_k = 0, L̄_k = l̄_k) > 0. Strong
positivity can fail even in a randomized trial but is checkable in the data. The dismissible
conditions hold only when L_{D,k} and L_{Y,k} are independent of each other given the measured past
(Sec 6.1).

**The g-formula (Sec 6.2, eq (19)).** For a **user-chosen partition** L_k = (L_{Y,k}, L_{D,k}) under the
assumed temporal order (L_{D,k}, L_{Y,k}):

Pr(Y^{aY,aD}_{k+1} = 1) = Σ_{l̄_k} Σ_{s=0}^{k} Pr(Y_{s+1} = 1 \| D_{s+1} = Y_s = 0, L̄_s, A = a_Y)
× Π_{j=0}^{s} [ Pr(D_{j+1} = 0 \| D_j = Y_j = 0, L̄_j, A = a_D)
  × Pr(Y_j = 0 \| Y_{j−1} = D_j = 0, L̄_{j−1}, A = a_Y)
  × f(L_{Y,j} \| Y_j = D_j = 0, L̄_{j−1}, L_{D,j}, A = a_Y)
  × f(L_{D,j} \| Y_j = D_j = 0, L̄_{j−1}, A = a_D) ].

So the L_Y density takes the a_Y arm and the L_D density the a_D arm. Appendix C: choosing
L_{D,k} = L_k (L_Y empty) implies A_Y partial isolation; L_{Y,k} = L_k implies A_D partial isolation.
With censoring: (20) (Sec 6.3).

**Estimation (Sec 7).** Weighted estimators (21) and (22) generalize those of item 3; Sec 7.1 gives
simplified versions under assumptions on L_k; pooled logistic models; 95% intervals from 500
nonparametric bootstrap samples. **Not a TMLE.** Discussion: "In future work, we aim to derive new
estimators from the efficient influence function". Sensitivity analysis for violations of
condition (14) (Sec 7.3, App F): a selection-bias function t_k(l̄_k, a_Y), the difference of the
counterfactual Y-hazards under a_D = 0 and 1, inspired by Tchetgen Tchetgen (2014), re-estimating θ̂_2
over a range of t_k.

## 5. Wang et al. (arXiv:2304.04904; JCI 2025)

**Not separable effects.** The paper targets natural direct and indirect effects with random
interventions on the mediator distribution (Didelez et al. 2006; Zheng and van der Laan 2017).
**[derivation]** Separable effects identify through formulas of the same form as interventionist
mediation effects (item 4, Sec 6.2 says (19) "is equivalent to identification formulas for
path-specific effects … and interventionist's mediation effects (Robins et al. 2020)"), so this
TMLE's machinery is the nearest TMLE template, but the paper does not derive a separable-effects
estimator, and the identification conditions differ. An X91 separable-effects TMLE would be new
work.

**Data and order (Sec 2).** O = (L0, A1, R1, Z1, L1, …, A_K, R_K, Z_K, L_K): treatment A_t,
pre-mediator covariates R_t, mediator Z_t, post-mediator covariates L_t. Censoring (Sec 2.2):
A_t = (A^C_t, A^E_t), the uncensored indicator first, then the treatment. Survival: Y_t = I{T > t}
inside L_t. Competing risks (Sec 2.3): Y_t = (N_t(1), N_t(2)) in L_t; the targets are the
cumulative incidences of every cause at every time.

**Estimands (Sec 3.1).** NIE = E[Ȳ(a, Γ^a) − Ȳ(a, Γ^{a′})], NDE = E[Ȳ(a, Γ^{a′}) − Ȳ(a′, Γ^{a′})],
Γ^{a′} the counterfactual mediator densities under the control intervention; NIE + NDE = total
effect. Identification (Sec 3.2): sequential exchangeability (A1), mediator randomization (A2),
strong positivity (A3), from Zheng and van der Laan (2017). Theorem 3.1 (g-computation formula,
eq (2)): the L and R densities under a, the Z densities under a′.

**EIC (Thm 3.2, Sec 3.4).** A sum over t of components D_{s,R_t}, D_{s,Z_t}, D_{s,L_t}: each a
treatment-weight indicator I{Ā_t = ā_t}/Π p_A, times ratios of mediator densities (for R and L
components) or of L and R densities (for Z components) between arms, times a difference of
sequential regressions Q. Sequential-regression form in Sec 3.3, eq (3).

**Estimators.**
- Iterative TMLE (Sec 5.1, Algorithm 1): a multivariate locally least favorable submodel
  (1 + ε·D)p for **every** conditional density factor (R_t, Z_t, L_t), over all outcome components s
  and all three interventions at once, iterated until P_n D = o_P(n^{−1/2}) (stop at
  σ_n/(√n log n)).
- One-step TMLE (Sec 5.2, Algorithm 2): small fixed steps along a universal least favorable path
  for the stacked EIC vector.
- It updates densities, not regressions, so all targets come from one likelihood: survival
  estimates are monotone in t, and cause-specific incidences sum correctly (Sec 3.3).
- HAL-EIC (Sec 6, Lemma 6.1): a projection representation of the EIC, approximated with HAL,
  to avoid nested integrals.

**Inference (Sec 5.3).** Expansion (4). Asymptotic linearity under (B1) EIC convergence in L2(P0)
and a Donsker class; (B2) remainders o_P(n^{−1/2}); efficiency under (B3). Simultaneous 95% band:
Ψ(P*_n) ± q_{0.95,n} σ_n/√n with q the Monte Carlo 0.95 quantile of max\|Z\|, Z ~ N(0, the
correlation of the EIC covariance P_n D D^T).

**Rates (Sec 7).** Multiple robustness: the remainders are o_P(n^{−1/2}) if two of three sets
{p_{A_t}}, {p_{Z_t}}, {p_{R_t}, p_{L_t}} are consistent at o_P(n^{−1/4}) in L2(P0) (App E).
HAL in the super learner is recommended so all rates hold. Even in an RCT only p_A is known, so
the robustness is not automatic.

## 6. Source audit: DR inference and adaptive truncation for censored survival

**Method.** OpenAlex lists of works citing Benkeser et al. (2017, Biometrika,
doi:10.1093/biomet/asx053; 116 citing works), Ju, Schwab and van der Laan (2019, SMMR,
doi:10.1177/0962280218774817; 37) and Díaz and van der Laan (2013, IJB, doi:10.1515/ijb-2013-0004;
50), filtered by title for survival, censoring, time-to-event, hazard and competing; plus arXiv
searches. Citation lists can be incomplete; this is a search, not a proof of absence.

### 6a. Díaz (2019), DR inference for survival (read)

| item | content | locator |
| --- | --- | --- |
| data | O = (W, A, Δ, T̃), discrete T in {1, …, K}, censoring C; coded longitudinally as (W, A, R0, L1, R1, …, R_{K−1}, L_K), R_t censoring and L_t event indicators | Sec 2, eq (1) |
| estimand | θ0 = P0(T¹ > τ), the survival curve at τ under A = 1 with censoring set to K; A = 0 symmetric | Sec 2 |
| nuisances | g_A(w) = P(A = 1 \| W), censoring hazard g_R(t, w), event hazard h(t, w) | Sec 2 |
| problem | DR consistency does not give DR asymptotic normality: if one nuisance is inconsistent, the drift term is not √n | Sec 3, Remark 1 |
| Theorem 1 | the drift term equals a sum of scores in the tangent spaces of g_A, g_R and h with weights built from auxiliary univariate regressions (eqs (7), (8)) plus o_P(n^{−1/2}), under C3: ‖ĝ_A − g_{A,1}‖, ‖ĝ_R − g_{R,1}‖, ‖ĥ − h_1‖ = o_P(n^{−1/4}) toward their limits | Sec 4, Thm 1 |
| estimator | "drift-corrected" TMLE: iterative targeting that also solves the extra score equations (Sec 5) | Sec 5 |
| Theorem 2 | asymptotic distribution of the drift-corrected TMLE under C2-C4 (C4 a Donsker condition): √n-normal if (g_A, g_R) or h is consistent | Thm 2 |
| Theorem 3 | cross-fitted version without Donsker, under C3 and C4 | Sec 5.1, Thm 3 |
| scope | binary point treatment, right censoring, one survival probability; no competing events, no time-varying covariates | |

**TMLE: yes.** This is the survival extension of Benkeser et al. (2017) the brief asks about.

### 6b. Adaptive propensity truncation

Nothing extends Ju, Schwab and van der Laan (2019) to censored survival. Gruber et al. (2022, AJE
191(9):1640) propose a fixed truncation level from n (weights at most √n ln n/5; for TMLE a lower
propensity bound 5/(√n ln n/5)), extended in its abstract to missing outcomes, not to survival
(abstract only). Longitudinal C-TMLE: Schomaker et al., "Data-adaptive longitudinal model selection
in causal inference with collaborative targeted minimum loss-based estimation", Biometrics
76(1):145-157 (2019), doi:10.1111/biom.13135 (first 700 characters of the abstract only; it
selects confounders for longitudinal LTMLE, and that part says nothing about censoring or survival). The C-TMLE for survival with collaborative
selection of the treatment and censoring mechanisms is item 1 (unread).

## 7. Source audit: sensitivity analysis covering survival

| source | covers survival? | estimator | read |
| --- | --- | --- | --- |
| Díaz and van der Laan (2013), IJB 9(2), doi:10.1515/ijb-2013-0004 | not specifically; usable "in conjunction with any existing asymptotically linear estimator" | general | abstract only |
| Stensrud et al. (2021) Sec 7.3, App F | yes (competing events; violations of dismissible condition (14)) | weighted estimator θ̂_2 re-estimated over a bias function | read |
| Amoafo, Xu, Platz and Scharfstein, arXiv:2403.02539 | yes (unmeasured confounding, time-to-event, censoring mapped through the influence function) | influence-function based, not TMLE | abstract only |
| Jin and Fang, arXiv:2601.06296 | yes, but for **censoring** (copy-reference), not confounding | TMLE on pseudo-observations, RMST difference | abstract only |
| Scharfstein, Rotnitzky and Robins (1999), JASA | yes (informative censoring) | cited by item 2, Sec 8.1, for bounds under violations of (20) | not read |
