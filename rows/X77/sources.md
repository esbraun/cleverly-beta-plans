# X77 source read: censoring in Díaz, Williams, Hoffman and Schenck (2023)

First-hand read on Eric's machine, 2026-11-14, for the coordinator's X77 brief (locators only). The files
are in `cleverly-references\Fix-9\` (read earlier for Fix-9; see `rows/Fix-9/sources.md`).
**[derivation]** marks this session's own reasoning, never the paper's claim.

## 0. What was obtained

| source | version | status |
| --- | --- | --- |
| Díaz, Williams, Hoffman and Schenck (2023), "Nonparametric causal effects based on longitudinal modified treatment policies", *JASA* 118(542):846-857, doi:10.1080/01621459.2021.1955691 | **arXiv:2006.01366v4** (6 Jul 2021): main text pp. 1-31 and the appendix; and the **JASA supplementary material** (figshare 15031732, file `uasa_a_1955691_sm2520.pdf`, 1,376,303 bytes) | **The JASA main text was not obtained.** It is closed access; Unpaywall lists only arXiv and the figshare supplement, Europe PMC has no record, and the figshare record holds only the supplement. **No JASA page number (846-857) can be given for any item below.** All locators are arXiv v4's. |

The supplement's numbering matches arXiv v4 (its Theorem 1, 2, 3 proofs are "Identification (Theorem 1)", "Efficient influence functions (Theorem 2)", "Asymptotic Normality of TMLE (Theorem 3)").

## 1. (a) The paragraph after Theorem 1 that folds censoring into `A_t`

**arXiv v4, Section 3 "Identification of causal effects", p. 12**, the paragraph immediately after Theorem 1 (Theorem 1 starts p. 12; the page-11 footer sits just above it). It reads:

"The identification expression given in Theorem 1 in terms of sequential regressions is an alternative expression of the extended g-formula of Robins et al. (2004) and Richardson and Robins (2013). In addition to allowing for a variety of interesting interventions, this setup allows for a variety of data structures. In particular, it can handle loss-to-follow-up, survival analysis, and missing exposures as follows. Let `A_t = (A_{1,t}, A_{2,t})`, where `A_{1,t}` denotes the exposure at time `t`, and `A_{2,t}` is equal to one if the unit remains uncensored at time `t + 1` and zero otherwise. Assume monotone loss-to-follow-up so that `A_{2,t} = 0` implies `A_{2,k} = 0` for all `k > t`, in which case `(L_k, A_{1,k})` and `Y` become degenerate for `k > t`. In this case we could be interested in a hypothetical world in which there is no loss-to-follow-up and the exposure `A_{1,t}` is shifted as in (1) or any other intervention of interest. In particular, we can define `A^d_t = (d{A_{t,1}(Ā^d_{t−1,1}), H_t(Ā^d_{t−1,1})}, 1)`. Time-varying outcomes can be incorporated by letting `L_t = (X_t, Y_{t−1})` ... Time-to-event analysis may be performed by letting `Y_t` denote an indicator that a unit is event free at time `t`, and letting `A_{2,t}` denote an indicator that the unit is uncensored at time `t + 1`. This definition of the random variables imposes restrictions on the functions `m_t` and `r_t`, which must be taken into account in estimation. For example, we know by definition that `m_t(a_t, h_t) = 1` for `h_t` such that `y_s = 1` for any `s < t`."

(Quoted from the extracted text, with the symbol layout of the PDF; the intervention `A^d_t = (d{...}, 1)` is as printed, the second component being the constant 1: the intervention sets "uncensored" to 1.)

Related locators in the same section:
- **Assumption 1 discussion, p. 11** (just before Theorem 1): "if `a_t` is multivariate and includes missingness or censoring indicators, then Assumption 1 also states that for every observed history `h_t` there is a probability greater than zero of observing a patient who is not lost-to-follow-up at time `t`." So the positivity condition for the censoring component is stated here.
- The unit's observed data are `Z = (L_1, A_1, L_2, A_2, ..., L_τ, A_τ, Y)` with `A_t` described as a variable "such as treatment and/or censoring status" (Section 2, p. 6).

## 2. (b) Section 5.4, density ratio estimation via classification

**arXiv v4, Section 5.4 "Density ratio estimation via classification", pp. 27-28** (the heading is on p. 27; the cross-fitting paragraph is on p. 28). Content, as in `rows/Fix-9/sources.md` section 1(b): the `2n` augmented data set with one copy keeping `A_{i,t}` and one given `A^d_{i,t}`, an indicator `λ` of the intervened copy, `u_t(a, h) = P(λ = 1 | A_t = a, H_t = h)`, `r_t(a, h) = u_t/(1 − u_t)` using `P(λ = 1) = P(λ = 0) = 1/2`, and cross-fitting on the original index `{1, ..., n}`.

## 3. Does the paper or its supplement say anything on censoring in the classifier, the TMLE or the SDR steps?

**No.** Searched the full arXiv v4 text (main and appendix) and the JASA supplement for `censor`, `uncensored`, `loss-to-follow-up`, `survival` and `missing`:

- **Section 5.4 (classifier):** no mention of censoring. Nothing says how `A_{2,t}` enters the augmented data, whether the classifier is fitted only among uncensored rows, or how the intervened copy's `A_{2,t} = 1` is handled.
- **Section 5.2 (TMLE) and Section 5.3 (SDR):** no censoring-specific step. Censoring appears only through the definition of `A_t` above, so the nuisance functions `r_t` and `m_t` are those of the general formulas with `A_t = (A_{1,t}, A_{2,t})`.
- **Application (Section 6, pp. 29-30):** "Patients are censored at their day of hospital discharge, as vital status was unknown after this point" (p. 29) and "Using SDR to adjust for right censoring, we estimated the 14-day survival under no intervention on P/F ratios to be 88.3% (95% CI 87.5, 89.0%)" (p. 30). The supplement is cited for the learner weights (Figure 3). No detail on how censoring was coded in the classifier is given.
- **Section 5.3 (SDR), p. 26, a related caution:** the sequential-regression pseudo-outcome "may be outside the bounds of the original outcome ... especially problematic if the intervention `d` is allowed to yield near violations of the positivity assumption, in which case the density ratio `r_t` may be highly variable. While this can be remedied using truncation ..." No rule is given.
- **Supplement:** its simulation (Section 1 of the supplement) has no censoring; the `A_2`, `L_2` in its proof of Theorem 1 are the time-2 exposure and covariate, not the censoring indicator.
- The reference list cites Díaz, "Statistical inference for data-adaptive doubly robust estimators with survival outcomes" (*Stat Med*, 2019) and Díaz's work on sequential double robustness in right-censored longitudinal models; **neither was read**.

**[derivation] What this means for X77.** The paper licenses treating loss to follow-up as a component `A_{2,t}` of the exposure that the intervention sets to 1, under monotone loss to follow-up and positivity of remaining uncensored (Assumption 1 discussion, p. 11). It gives no guidance on estimating the censoring part of `r_t` with the classifier of Section 5.4, on clipping, or on cross-fitting by cluster or by censoring pattern. Those choices would be the row's own, not the paper's.

## 4. Not obtained or not read

- The JASA main text (pp. 846-857), so no published section numbers or page numbers for (a) or (b).
- Díaz (2019, *Stat Med*) and the sequential-double-robustness-with-censoring paper cited by Díaz et al.
