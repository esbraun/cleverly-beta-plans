# X15 source locators (known treatment mechanism), read first-hand 2026-10-07

Scope: X15-plan.md section 1.2 claims C1-C8 and X15-plan-review.md findings 1-5, 18.
Access was anonymous only. "Published-confirmed" means I read the publisher's version of record (VoR)
or a copy that carries the journal's own pagination. "Not confirmed" means I read only a manuscript
or preprint. Quotes are verbatim, except that pdftotext and PMC strip some math symbols. A symbol
I restored from a rendered equation image or a UTF-8 re-extraction is marked [restored].

## Summary table

| # | source | copy read (URL) | version | published numbering |
| --- | --- | --- | --- | --- |
| 1 | Moore & van der Laan (2009) Stat Med 28(1):39-64 | https://pmc.ncbi.nlm.nih.gov/articles/PMC2857590/ (HTML) | NIH author manuscript (NIHMS188469), "Published in final edited form as: Stat Med. 2009 Jan 15;28(1):39-64" | **NOT confirmed** (see 1.4) |
| 2 | Hahn (1998) Econometrica 66(2):315-331 | abstract only: https://www.econometricsociety.org/publications/econometrica/1998/03/01/role-propensity-score-efficient-semiparametric-estimation | full text **not accessible** (JSTOR 2998560 paywalled, no open copy found) | theorem numbers from secondary sources only |
| 3 | van der Laan & Gruber (2012) Int J Biostat 8(1), Art. 9 | Wayback copy of the De Gruyter PDF: http://web.archive.org/web/20200318001935id_/https://www.degruyter.com/downloadpdf/j/ijb.2012.8.issue-1/1557-4679.1370/1557-4679.1370.pdf | VoR (journal header, "(c)2012 De Gruyter", printed pages) | **confirmed** |
| 4 | Petersen et al. (2014) J Causal Inference 2(2):147-185 | PMC4405134 (author manuscript) **and** a Wayback copy of the De Gruyter VoR PDF: http://web.archive.org/web/20180726163746id_/https://www.degruyter.com/downloadpdf/j/jci.2014.2.issue-2/jci-2013-0007/jci-2013-0007.pdf | VoR ("J. Causal Infer. 2014; 2(2): 147-185") | **confirmed**; the section numbers match the PMC manuscript |
| 5 | Kennedy (2019) JASA 114(526):645-656 | https://arxiv.org/pdf/1704.00211 (v3, 18 Jun 2018) | arXiv preprint | **NOT confirmed** (tandfonline 403; no PMC; no Wayback copy) |
| 6 | Tsiatis, Davidian, Zhang & Lu (2008) Stat Med 27(23):4658-4677, **doi:10.1002/sim.3113** | https://pmc.ncbi.nlm.nih.gov/articles/PMC2562926/ | NIH author manuscript | **NOT confirmed** |
| 7 | Benkeser, Carone, van der Laan & Gilbert (2017) Biometrika 104(4):863-880 | https://pmc.ncbi.nlm.nih.gov/articles/PMC5793673/ and the Europe PMC fullTextXML | publisher version (PMC XML `is-manuscript = no`, OUP courtesy) | **confirmed** (equations read from the rendered images) |

Note: the plan does not give a DOI for Tsiatis et al. The correct DOI is 10.1002/sim.3113.

---

## 1. Moore & van der Laan (2009), C1-C3

| claim | manuscript locator | verbatim quote |
| --- | --- | --- |
| C1: known g gives consistency for any Q | **Section 2** "TARGETED MAXIMUM LIKELIHOOD ESTIMATION", 2nd paragraph | "When the treatment is assigned completely at random, the treatment mechanism, P(A\|W) = P(A), is always known and thus the targeted maximum likelihood estimator is always consistent whatever the estimator for Q on which it relies." / "More specifically, if Q̂(A, W) converges to Q*(A, W) ≠ Q(A, W) then targeted maximum likelihood estimators remain asymptotically linear and consistent in randomized trials." |
| C2: inference with the true g is not conservative; with estimated g it is conservative | **Section 5** "TESTING AND INFERENCE", 2nd paragraph | "We note that if the true treatment mechanism is used, inference based on the corresponding influence curve is not conservative whereas with an estimated treatment mechanism the corresponding influence curve is conservative." |
| known g with data-adaptive Q | Section 5, 3rd paragraph | "Fortunately in the case that the treatment mechanism is known we have found that neither the estimator nor the inference are affected by the second-order terms suggesting that fairly data-adaptive regression approaches can be used." |
| C3: estimating g gains efficiency when Q is misspecified (claim) | **Section 4.2** "Estimating the treatment mechanism as well", 1st paragraph | "Even when the treatment mechanism (the way treatment was assigned) is known as it is in a randomized trial, it has been shown that efficiency is increased when estimating it from the data if Q(A, W) is not correctly specified [7]." |
| C3: g model used in 4.2 is parametric | Section 4.2 | "The treatment mechanism can be estimated from the data using a logistic regression model; for example, g0(1\|W) = 1/1+exp[−(α1W1+α2W2)]" |
| C3: simulation evidence | **Section 7.3** "Simulation 3: Estimating the treatment mechanism as well", **Table IV** | "The efficiency is increased when estimating the treatment mechanism, from approximately 1.0 to 1.5." |

Table IV (RD, n = 250 / 500 / 1000): "Mis-spec RE" is 1.01 / 1.03 / 1.01 and "Est tx RE" is 1.42 / 1.47 / 1.46.
Coverage of a 95% interval (in parentheses after "Rej") is 0.94 / 0.95 / 0.95 for Mis-spec and
**0.98 / 0.98 / 0.98 for Est tx**. That is direct numeric evidence of the conservative SE in C3. In
Section 7.3 the g model is "g(A\|W) = 1/{1+exp[−(γ0+γ1W1+γ2W2+γ3W3)]}", a parametric logistic MLE
that contains the true constant g0. Section 7.5 states: "Estimating the treatment mechanism provides
a further small increase in efficiency over targeting only Q(A, W)."

Reference [7] in Section 4.2 is "van der Laan MJ, Robins JM. Unified Methods for Censored
Longitudinal Data and Causality. New York: Springer; 2002." Section 5 also says "we apply Theorem
2.4 as provided in [7]". That is a secondary pointer to the book's theorem number, and I did not
verify it.

### 1.4 Corrections and the published-version status

- **Locator correction:** Simulation 3 and Table IV are in **Section 7.3**, not Section 4.2. Section
  4.2 holds the claim sentence. The plan/review wording "Section 4.2 (Simulation 3, Table IV)"
  should read "Section 4.2; Section 7.3, Table IV".
- **Published numbering not confirmed.** The Wiley page (onlinelibrary.wiley.com/doi/10.1002/sim.3445)
  returned a Cloudflare 403 to both curl and WebFetch. The PMC PDF is behind a proof-of-work page.
  The Europe PMC PDF render returned 403, and Europe PMC has no fullTextXML (500). The Wayback copy
  of the Wiley page holds only a compressed landing page, and no Wiley PDF is archived. The bepress
  preprint (UCB WP 215) returned 403.
- **Evidence the numbering moved during revision:** the manuscript is internally inconsistent. The
  Section 1 roadmap says "In Section 2 we provide a brief overview of methods for covariate
  adjustment...", but that material is Section 3 ("CURRENT METHODS..."). Section 7.3 says that
  h(A, W) is "provided in Section 3.4", but the manuscript has no Section 3.4, and h(A, W) appears in
  Section 4. The PMC page carries "Copyright © 2008 John Wiley & Sons, Ltd." and Stat Med house
  style (SUMMARY heading, Roman table numbers), so it is probably close to the final text. Still,
  cite these as "PMC author manuscript sections" until someone with Wiley access checks them.

## 2. Hahn (1998), C2 and C4: full text not accessible

- Published abstract (Econometric Society page, read first-hand): "Under the assumption that the
  treatment is ignorable given some observed characteristics, it is shown that the propensity score
  is ancillary for estimation of the average treatment effects. The propensity score is not ancillary
  for estimation of average treatment effects on the treated." This supports "ATE bound unchanged,
  ATT bound changes" at the abstract level. It gives no theorem numbers.
- Theorem numbers come from **secondary sources only**:
  - Liu & Qin, arXiv:2205.13200v1, Section 2.2 (PDF p.7): "Hahn (1998) derived the semiparametric
    efficiency lower bound for the estimation of [the ATT] when the propensity score is unknown (his
    Theorem 1) and when it is known (his Theorem 2)."
  - Frölich (2004), Econometric Reviews 23:167-174, preprint at
    https://alexandria.unisg.ch/server/api/core/bitstreams/2f01ea6d-4e0b-48db-b2fd-06eb0e14bdb0/content.
    On PDF p.4 (printed p.3) it writes the ATE bound (5) and states: "This variance bound is the same
    for known and for unknown propensity score". The ATT bound is (6) when the score is unknown,
    "while it is lower when the propensity score is known" (7). On PDF p.6 it cites
    **"Hahn 1998, Theorem 3"** for the case of random assignment, p(x) = p.
- **Action:** Hahn's numbering is unverified. A Theorem 3 on random assignment is the one most
  relevant to a randomized trial with known g, and someone with JSTOR access should check it. Until
  then, the cite "Theorems 1 and 2 compared" rests on secondary sources.

## 3. van der Laan & Gruber (2012), C7 (published-confirmed)

| item | locator (printed page) | verbatim quote |
| --- | --- | --- |
| canonical gradient is unchanged when g0 is known | **Section 2.3**, p.12 | "In particular, the canonical gradient in the model in which g0 is known equals the canonical gradient in our model M, which assumes some model G, possibly a nonparametric model (Bickel et al. (1997))." |
| EIF (ICE / sequential-regression form) | **Theorem 1**, Section 2.3, p.12 | "The efficient influence curve is given by D* = Σ_{k=0}^{K+1} D*_k" with D*_{K+1} = I(Ā(K)=ā(K))/g_{0:K} (Y − Q̄_{K+1}) and D*_k = I(Ā(k−1)=ā(k−1))/g_{0:k−1} (Q̄_{L(k+1)} − Q̄_{L(k)}). Theorem 1 also says that the IPW function D(Q, g) "is a gradient of the pathwise derivative of Ψ in the model in which g is known." |
| double robustness | **Theorem 2**, Section 2.3, p.13 | "We have for any g for which g(Ā(K) = ā(K), L̄(K)) > 0 a.e., P0D*(Q̄a, g, Ψ(Q̄a0)) = 0 if Q̄a = Q̄a0 or g = g0." |
| gn = g0 gives the IC at the misspecified Q limit | **Section 4**, p.19 | "In addition, under regularity conditions, if gn = g0, Ψ(Q̄a*n) will also be asymptotically linear with influence curve D*(Q̄a*, g0, ψ0), where Q̄a* is the possibly misspecified limit of Q̄a*n" |
| parametric MLE g gives the projected IC and a conservative SE (C3, longitudinal) | Section 4, p.19 | "...the TMLE Ψ(Q̄a*n) is asymptotically linear with influence curve D*(Q̄a*, g0, ψ0) − Π(D*(Q̄a*, g0, ψ0) \| Tg(P0))..."; "Therefore, under the assumption that G contains the true g0, we can conservatively estimate the asymptotic covariance matrix..." It cites "van der Laan and Robins (2003) (Theorem 2.3 section 2.3.7)" (I did not verify this) |

**Flag for C7:** the paper does **not** write the remainder as a sum of terms that each carry a
(g_{1:t} − g0_{1:t}) factor. Theorem 2 (DR at g = g0) and Section 4 (gn = g0 gives the IC
D*(Q̄*, g0)) are the published statements. Present the product-form remainder as a derivation, and
cite Theorem 2 and Section 4 for it. Petersen et al., Appendix B (below), gives the exact identity at g0.

## 4. Petersen et al. (2014), C7 and C3 (published-confirmed, journal pages)

| item | locator | verbatim quote |
| --- | --- | --- |
| the model may assume a known g0 | **Section 2.1** "Statistical model", p.152 | "We consider a statistical model M for P0 that possibly assumes knowledge on the intervention mechanism g0. For example, the treatment of interest, such as switch time, may be known to be randomized, or to be assigned based on only a subset of the observed past." |
| exact identity at g0 (remainder zero) | **Appendix B, Corollary 1**, p.180 (general Theorem 1 on p.178) | "The efficient influence curve is double robust. In other words we have that − P0 D*(Q, g0) = Ψ(Q) − ψ0, so that, in particular, if Ψ(Q) = ψ0, then P0D*(Q, g0) = 0." |
| parametric (correctly specified) MLE g gives the projected IC and a conservative SE | **Section 3.7** "Statistical inference for pooled TMLE", p.162 | "...if gn is a maximum likelihood estimator of g0 according to a correctly specified semiparametric model for g0, and Q̄n* converges to some possibly misspecified Q̄, then under regularity conditions the TMLE ψn* is asymptotically linear with an influence curve given by D*(Q̄, g0, ψ0) minus its projection onto the tangent space of this semiparametric model for g0." It continues "...is an asymptotically conservative 95% confidence interval" |
| data-adaptive g: no theorem | Section 3.7, p.162 | "In the case that gn is a data-adaptive estimator converging to g0, we suggest (without proof), that this variance estimator will still provide an asymptotically conservative confidence interval under regularity conditions." |

The paper has no statement about `ltmle`'s numeric `gform`. The software surface needs its own
locator, the `ltmle` 1.3-0 documentation (review finding 18).

## 5. Kennedy (2019), C6 (arXiv v3 only; JASA numbering not confirmed)

| item | arXiv v3 locator | verbatim quote |
| --- | --- | --- |
| EIF of ψ(δ), unknown propensity | **Theorem 2**, Section 3.3 "Efficiency Theory" (PDF p.8) | "Theorem 2. The efficient influence function for ψ(δ) under a nonparametric model (with unknown propensity scores) is given by ..." |
| the bound differs when π is known | Section 3.3, text after Remark 2 (PDF p.10) | "This is due to the fact that the functional ψ(δ) itself depends on the observational treatment process, which means for example that double robustness is not possible (though second-order bias still is) and that the efficiency bound is different when the propensity scores are known versus unknown." |
| T = 1 EIF and its mechanism term | **Corollary 2**, Section 3.3 (PDF p.10) | [restored via UTF-8 extraction] [δπ(X)φ1(Z) + {1 − π(X)}φ0(Z)] / [δπ(X) + {1 − π(X)}] + δγ(X){A − π(X)} / {δπ(X) + 1 − π(X)}² − ψ(δ), where γ(x) = µ(x,1) − µ(x,0) |
| known π removes the mechanism term | text after Corollary 2 (PDF p.10) | "If the propensity scores were known, the efficient influence function would just be the first weighted average term in Corollary 2." |
| EIF for a known stochastic intervention (any T) | **Lemma 2**, Appendix Section 8.2 "Proof of Theorem 2" | "Lemma 2. Suppose Q is a known stochastic intervention not depending on P. ... Then the efficient influence function for ψ(Q) = m0 is ..." Lemma 4 gives the extra contribution when Q depends on P |
| randomized trial remark | Section 4.3 (PDF p.14) | "If the propensity scores are known as in a randomized trial, then Assumption 4 will necessarily hold; in this case, the result of the theorem follows with φ(z; η̄, δ) evaluated at m̄t the limit of the estimator m̂t, which may or may not equal the true pseudo-regression mt." |

C6 is supported directly: with known π, the curve is the first term of Corollary 2 (T = 1), or
Lemma 2 in general. JASA theorem and corollary numbers are unverified (tandfonline 403).

## 6. Tsiatis et al. (2008), the second C3 source (manuscript; weak for C3)

| item | manuscript locator | verbatim quote |
| --- | --- | --- |
| augmented class uses the **sample** proportion Z̄ | **Section 3** "SEMIPARAMETRIC INFERENCE", eq. (5) | "...all reasonable consistent and asymptotically normal estimators for β either can be written exactly as or are asymptotically equivalent to an expression of the form Ȳ(1) − Ȳ(0) − Σ(Zi − Z̄){n0⁻¹h(0)(Xi) + n1⁻¹h(1)(Xi)}, (5)" |
| consistent for any working model (C1 analogue) | Section 3 | "Because Z ⫫ X by randomization, the "augmentation" term converges in probability to zero, so that (5) is consistent for β for any h(k), k = 0, 1 (see the Appendix)." |
| misspecification costs efficiency, not consistency | Section 3 | "However, failure to specify these models correctly will not affect consistency; the estimator will have larger variance than the "optimal," but will still be consistent and asymptotically normal by virtue of being in class (5)." |

**Flag:** I found **no** sentence in Tsiatis et al. (2008) saying that estimating the known
randomization probability improves efficiency, or that the SE is conservative. Its estimators
plug in Z̄ (= n1/n), and the Appendix uses Z̄ →p δ. Do not cite it for the C3 "direction" claim.
Cite it only for consistency under any working model, or drop it from C3. Petersen et al. Section 3.7
and van der Laan & Gruber Section 4 are better second sources for C3 (both published-confirmed).

## 7. Benkeser et al. (2017), C5 (publisher version)

| item | locator | content (images rendered and read) |
| --- | --- | --- |
| main result | **Theorem 1**, **Section 3.2** "Novel reduced-dimension construction" | "Suppose that either [Q̄ = Q̄0] or [g = g0]. Provided that the nuisance estimators [(Q̄n*, Q̄n,r*, gn*, g1,n,r*, g2,n,r*)] satisfy [Bn(Qn*, gn*) = BA,n(Q̄n,r*, gn*) = BY,n(Q̄n*, g1,n,r*, g2,n,r*) = op(n^−1/2)] (5) and that the second-order terms [RQ,n] and [Rg,n] described in Appendix B are [op(n^−1/2)], the plug-in estimator [ψn*,c = Ψ(Qn*)] is asymptotically linear with influence function [D*,#(Q, g)]." The variance estimator is σn² = Pn{D*(Qn*, gn*) − PnD*(Qn*, gn*) − DA(Q̄n,r*, gn*) − DY(Q̄n*, g1,n,r*, g2,n,r*)}² |
| g fluctuation along Q̄_r / g | Section 3.2, algorithm **Step 6** (H3 is defined just before Step 1) | H3(Q̄, g)(w) = Q̄(w)/g(w); Step 6 fits a logistic regression with outcome A, covariate H3n,k = H3(Q̄n,r^k, gn^k)(W), and offset logit gn^k(W), and sets gn^{k+1}(w) = expit{logit gn^k(w) + ε3n,k H3(Q̄n,r^k, gn^k)(w)} |
| known g in a trial | Section 4 "Doubly robust inference via one-step estimation" | "Such information will generally not be available, except in the case of a randomized trial, where [g0] may be known to the experimenter." |

**Locator correction:** the published main text has numbered displays **(1)-(7)** only, plus (A1)
and (A2) in Appendix A. **There is no equation (9).** Cite the g fluctuation as "Section 3.2, Step 6
of the algorithm after Theorem 1". The "(9)" may come from a preprint, which I did not read.

## Open items for the implementer

1. Moore & van der Laan: check Sections 2, 4.2, 5 and 7.3 / Table IV against the Wiley VoR. This
   needs institutional access.
2. Hahn: read Theorems 1, 2 and 3 first-hand (JSTOR 2998560).
3. Kennedy: check the Theorem 2, Corollary 2 and Lemma 2 numbering in JASA 114(526).
4. Tsiatis: remove it as a C3 direction source, or keep it only for consistency under any working model.
