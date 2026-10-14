# X39 source checks (local research session, 2026-10-14)

Read on Eric's machine (files in `cleverly-references\x39`) and relayed by the coordinator. These
are the locators the X39 plan and docs may cite.

1. **Díaz, Williams, Hoffman & Schenck (2023), JASA 118(542).** The published text is paywalled
   and not in PMC. Read arXiv 2006.01366v4 (6 Jul 2021). The T&F supplement (figshare, 6 Jul 2021)
   uses the same Lemma 1, Lemma 3 and Theorem 3 headings, which suggests the numbering is unchanged.
   Cite with that caveat.
   - (a) Theorem 3 (TMLE, v4 p.22): "Assume the conditions of Theorem 2 hold. Assume that
     Σ_{t=1}^τ ||r^_t − r_t|| ||m~_t − m_t|| = o_P(n^{−1/2}) and that P{r_t < c} = P{r^_t < c} = 1
     for some c < ∞. Then √n(θ^_tmle − θ) ⇝ N(0, σ²)", σ² = Var φ_1. For TMLE, m~_t is compared
     with the true m_t. Theorem 4 (SDR, p.25) has the same form with
     Σ_t ||r^_t − r_t|| ||m̌_t − m̌_t†||. p.24 defines m̌†(a_t,h_t) = E[φ_{t+1}(Z; η̌_t) | A_t=a_t,
     H_t=h_t], with η̌ fixed. For SDR the comparison is against the true regression of the
     estimated next-node pseudo-outcome. Lemma 3 / eq (8) (p.25): Rem = O_P(Σ_t ||r^_t − r_t||
     ||m̌_t − m̌_t†||).
   - (b) §5.2 Step 3 (pp.20–21): "a generalized linear model of the pseudo-outcome … with only an
     intercept term, an offset … and weights ω_{t,i}, using all the data points in the sample".
     Initial fits are cross-fitted; the fluctuation is pooled over all n.
   - (c) §5.3 Step 3 (p.24): "θ^_sr = (1/n) Σ_i φ_1(Z_i; η̌_{j(i)})", the average of the
     uncentered EIF.
   - (d) Identification is §3 (p.11) in v4, not §2. Positivity: "If (a_t,h_t) ∈ supp{A_t,H_t} then
     (d(a_t,h_t),h_t) ∈ supp{A_t,H_t} for t ∈ {1,…,τ}". Sequential randomization: Assumption 2
     (standard), Assumption 3 (strong). Censoring is folded into A_t, with no separate C_t
     assumptions. p.11: "if a_t … includes missingness or censoring indicators, then Assumption 1
     also states that for every observed history h_t there is a probability greater than zero of
     observing a patient who is not lost-to-follow-up at time t". p.12: A_t = (A_{1,t}, A_{2,t})
     under monotone censoring, intervention A^d_t = (d{…}, 1).
   - (e) Lemma 4 (p.25, "2^τ-multiply robust consistency of SDR estimator"): "Assume the conditions
     of Theorem 2 hold. Assume that, for each time t, either ||r^_t − r_t|| = o_P(1) or
     ||m̌_t − m̌_t†|| = o_P(1). Then θ^_sr = θ + o_P(1)." The TMLE counterpart is Lemma 2 (p.22,
     "τ+1 multiply robust"), which needs a single switch point k.
   - Not verified: the published JASA numbering and pages, and whether the journal version adds
     explicit C_t assumptions.
2. **van der Laan & Gruber (2012), IJB 8(1) Art. 9, DOI 10.1515/1557-4679.1370** (publisher PDF).
   Theorem 2 (p.13): "We have for any g for which g(Ā(K)=ā(K), L̄(K)) > 0 a.e.,
   P_0 D*(Q̄^a, g, Ψ(Q̄^a_0)) = 0 if Q̄^a = Q̄^a_0 or g = g_0." This is global double robustness. The
   EIC has no equation number: Theorem 1 (p.12), unnumbered displays D*_{K+1} and D*_k. The theory
   has no separate censoring nodes; §2.1 uses generic intervention nodes A(j), and C nodes appear
   only in §5 and the code appendix.
3. **Rotnitzky, Robins & Babino, arXiv 1705.08582v1** (no published version found). §4.7.1
   (pp.33–35): consistency in the model ∩_k (H_k ∪ G_k). Lemma 2(i), eq (34): the bias "is
   comprised by a sum of K terms. Each term is equal to 0 if either h_k† = h_k or η_k† = η_k^g".
   Eq (33)/(35), citing Molina et al. 2017 Lemma 6: if each later node meets either condition,
   η_j^g equals the conditional mean of the estimated next-node pseudo-outcome. This is node-wise
   robustness, with cumulative ratios as products of h*/h. §4.7 is parametric; the machine-learning
   version is §5 Theorem 1.
4. **Luedtke, Sofrygin, van der Laan & Carone, arXiv 1705.02459v2** (17 May 2018). §2 Definition 2:
   "A sequentially doubly robust estimator of Q_0 is an estimator that is consistent if, for each
   t = 1,…,K, either OR.t or TM.t holds". §4 Theorem 2: "If FO.t and, at each time s > t, either
   TM.s or FO.s, then Q^_t → Q_t" (the source prints SP.t as "= 0" where 1 is meant). Theorem 4
   (p.17): ||Q*_t − Q_t|| ≲ Σ_{s>t} ||Q*_s − Q_s|| ||π^_s − π_s|| + o_P(n^{−1/4}). The interval rate
   condition is Remark 8 (pp.18–19), not a theorem: remainder o_P(n^{−1/2}), bounded by products
   against the true Q_s, with Donsker conditions. Right censoring is §10.
5. **Petersen et al. (2014), JCI 2(2):147–185** (publisher PDF). §2.3 (pp.153–154): the target is
   the argmin of a weighted logistic (binomial log-likelihood) loss with "a user-specified weight
   function" h(d,t,V). §3.4 (p.159): "weighted logistic regression based on the pooled sample …
   with weight h(d,t,V_i)"; §4.2.2 (p.166) the same. In code: ltmle `R/ltmle.R:1018`,
   `FitPooledMSM`, `family=quasibinomial(), weights=weight.vec[positive.weight]`; also lines 706
   and 1152.
6. **ltmle 1.3-0** (CRAN, 2023-04-15). gcomp: `man/ltmle.Rd:119–120` "if TRUE, run the maximum
   likelihood based G-computation estimate instead of TMLE". `R/ltmle.R:1147–1149` (UpdateQ): with
   gcomp, Qstar = plogis(logitQ) and the fluctuation is skipped. Line 1473 warns that gcomp
   inference uses TMLE influence curves. Clipping: `R/ltmle.R:1824–1826`
   `qlogis(Bound(x, bounds=c(0.0001, 0.9999)))` for type "link"; Q always uses "link" (line 761).
   gcomp inherits the [1e-4, 0.9999] bounds. SuperLearner predictions are first clipped to [0, 1]
   (line 1807).
