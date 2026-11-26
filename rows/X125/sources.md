# X125 source read: multiplicity control for `variable_importance`

First-hand read on Eric's machine, 2026-11-26, answering `rows/X125/reading-brief.md` (five questions).
PDFs, extracts and my scratch computations are in `cleverly-references\X125\`. **[derivation]** marks this
session's own reasoning, never a paper's claim. "Second-hand" means the fact comes from another paper that I read,
not from the source itself. "Not obtained" means exactly that, and nothing below rests on it.

## 0. What was read

| item | status |
| --- | --- |
| Benjamini and Yekutieli (2001), *Ann. Statist.* 29(4):1165-1188 | **Read first-hand** (Project Euclid PDF): Property PRDS p.1168, Theorem 1.2 p.1168, Theorem 1.3 p.1169, Cases 1, 3, 4 and Problem 4 (pp.1172-1176) |
| Sarkar (2002), *Ann. Statist.* 30(1):239-257 | **Read first-hand** (Project Euclid PDF): abstract p.239, MTP2 discussion pp.243-244, Theorems 4.1-4.2 |
| Dobriban (2026), arXiv:2607.12208v1, "The Benjamini-Hochberg Procedure Can Fail to Control the FDR for Correlated Two-Sided Gaussian Tests" | **Read first-hand, in full**, including Appendix B code. I did not re-run the Arb certificate; I reproduced the finite-m Monte Carlo and the limit independently by float computation (section 1.3) |
| Ghosh and Sarkar (2025), arXiv:2511.19960v1, "Dependence-Aware False Discovery Rate Control in Two-Sided Gaussian Mean Testing" | **Read first-hand**: Sections 1-3 (Condition 1, Remark 1, Theorem 1, Lemma 2, Definition 1, Theorem 2). Simulations and the HIV application skimmed, not checked |
| Fithian and Lei (2022, *Ann. Statist.*), arXiv:2007.10438v1, conditional calibration / dBH | **Read first-hand**: Sections 1-2 (Theorem 2), Theorem 3, Section 7; proofs and appendices not checked |
| Blanchard and Roquain (2009, *JMLR*), arXiv:0707.0536v3, adaptive FDR control | **Read first-hand**: Theorems 2.6, 2.7, Definition 4.1 and the surrounding text. This is the *JMLR* adaptive paper, **not** their 2008 *EJS* "Two simple sufficient conditions" paper (not obtained) |
| Chernozhukov, Chetverikov and Kato (2013), *Ann. Statist.* 41(6), arXiv:1212.6906, Gaussian approximation and multiplier bootstrap | **Read first-hand**: Section 5 (step-down, equations (20)-(23), condition (M), Theorem 5.1, Comment 5.1); the Gaussian-approximation theorems behind it were not read in detail |
| Fan, Han and Gu (2012, *JASA*), arXiv:1010.6056v2, FDP under arbitrary covariance | **Read first-hand**: abstract, Section 1, Theorem 1 with condition (C0), Section 4 on FDR |
| Dudoit, van der Laan and Pollard (2004), "Multiple testing. Part I", *SAGMB* 3(1):Art. 13; van der Laan, Dudoit and Pollard (2004), "Part II", *SAGMB* 3(1):Art. 14 | **Read first-hand as the Berkeley working papers 138 and 139 (2003)**, not the journal PDFs. Locators below are the working papers'. Part I: Section 2 (FDR remark), Theorems 1-2, Section 4 (bootstrap null). Part II: Theorems 1, 3, 6 |
| Williamson, Gilbert, Carone and Simon (2021), *Biometrics* 77(1), PMC7946807 (JATS XML) | **Read first-hand**: Section 2 (definition, Lemma 1, Theorem 1) and the discussion |
| Williamson, Gilbert, Simon and Carone (2023, *JASA*), arXiv:2004.03683v2 | **Read first-hand**: Theorem 1, Section 3.4 (zero-importance null), the discussion of correlated features. Section numbers are the arXiv v2's; the JASA numbering was not checked |
| Hubbard, Kherad-Pajouh and van der Laan (2016), *Int. J. Biostat.* 12(1):3-19 | **Read first-hand** (UC eScholarship copy): abstract, Theorems 1-3, Section 4.3 |
| `tmle3_vim` (tlverse/tmle3 `R/vim.R`, last changed 2020-03-07, commit `2e21f4a`) and the `tmle3mopttx` VIM vignette | **Read first-hand** (source and vignette text) |
| Romano, Shaikh and Wolf (2008), *Test* 17, "Control of the false discovery rate under dependence using the bootstrap and subsampling" | **Not obtained.** The ZORA/SSRN full text sits behind a proof-of-work bot gate, which I did not bypass. I read the RePEc abstract only. What I say about it is **second-hand** from Fithian and Lei (2022), Section 1 |
| Reiner-Benaim (2007), *Biom. J.* 49(1):107-126 | **Not obtained** (closed; no open copy). I read the PubMed abstract only. Its content is second-hand through Dobriban (2026) |
| Dudoit and van der Laan (2008), *Multiple Testing Procedures with Applications to Genomics* (book) | **Not obtained** (closed). Part I and Part II above are the article-length versions of its single-step and step-down chapters |
| van der Laan, Dudoit and Pollard (2004), "Augmentation procedures...", *SAGMB* 3(1):Art. 15 | **Not obtained** (closed). Its statement is second-hand through Part I, Section 2 |
| Sarkar (2008, *Sankhya*); Sarkar and Zhang (2025, *JSPI*) SBH; Sarkar (2023) preprint; Finner, Dickhaus and Roters (2007); Blanchard and Roquain (2008, *EJS*); Farcomeni (2006); Kim and van de Wiel (2008); Hochberg and Rom (1995); Li and Barber (2019) | **Not obtained.** Mentioned only where a paper I read describes them, and marked second-hand there |

## 1. Question 1: does BH control FDR for two-sided jointly normal statistics with arbitrary correlation?

### 1.1 What the PRDS theory covers

**Benjamini and Yekutieli (2001).** Theorem 1.2 (p.1168): if the joint law of the statistics is PRDS (positive
regression dependent) on the subset of true nulls, BH at level q has FDR at most (m0/m) q. Theorem 1.3 (p.1169):
BH run at q / (1 + 1/2 + ... + 1/m) has FDR at most (m0/m) q "for any joint distribution of the test statistics".

For normal statistics the paper gives three cases.

* **Case 1 (one-sided, pp.1172-1173).** X is multivariate normal, the alternatives are one-sided (mu_i > 0), and
  the covariance satisfies Sigma_ij >= 0 for every true null i and every j != i. Then X is PRDS on the nulls.
  Correlations among the non-nulls may have any sign.
* **Case 3 (two-sided, p.1174).** For two-sided tests the paper gives PRDS only when Sigma = I, or when the
  dependent components are all non-null and every null component is independent of all non-nulls. For
  Sigma != I with a non-null mean the |Y| vector is, in their words, MTP2 only "when all mu_i = 0" under conditions
  from Karlin and Rinott. The text after Problem 4 (p.1176) says plainly that for two-sided tests the
  problem "is more complicated, as Case 3 requires a stronger assumption".
* **Case 4 (studentized, pp.1174-1175).** Studentizing one-sided normals with nonnegative correlation keeps PRDS.

**Sarkar (2002).** Abstract (p.239): the FDR of the generalized step-up-step-down procedure is controlled under
independence, multivariate normal with positive correlations, absolute-valued multivariate t built on
*independent* normals, and multivariate F. For absolute-valued multivariate t built on dependent normals with
nonnegative correlations the abstract says the FDR "can be controlled at a value less than 0.5", not at q.
Pages 243-244 state that normals with nonnegative correlations are MTP2 (hence PRDS), and handle absolute values
only for studentized independent normals. Theorem 4.1 is the general step-up-step-down FDR formula; Theorem 4.2
covers the Benjamini-Liu step-down rule under the same dependence classes.

**Verdict, first-hand.** Neither paper proves PRDS, or any other FDR theorem for BH, for two-sided Gaussian
statistics with a general correlation matrix. A vector of two-sided Gaussian p-values is not PRDS when
correlations have mixed sign, and BY (2001) and Sarkar (2002) both stop short of that case. **[derivation]**
The reason is the folding {P_i <= t} = {X_i >= c} union {X_i <= -c}: conditioning on a large |X_i| pushes a
correlated X_j up or down depending on the sign of X_i, so |X_j| has no monotone regression on |X_i|.

### 1.2 Later results on the two-sided case

* **Reiner-Benaim (2007).** Abstract only (PubMed): a simulation study and an analytic treatment for two
  hypotheses, extended to more tests, giving "explicit upper bounds to the FDR" under correlation. Theorem
  numbers and the bounds were **not read**. Dobriban (2026, Section 2) describes it as low-dimensional analysis,
  upper bounds and simulation evidence in support of control.
* **Benjamini (2010)** is quoted by Dobriban and by Ghosh-Sarkar (both read): "convincing simutheoretical evidence
  indicates that [FDR control] holds for two-sided z-tests with any correlation structure ... but the theory awaits a
  complete proof." Second-hand.
* **Sarkar (2023), Sarkar and Zhang (2025, shifted BH).** Second-hand through Ghosh and Sarkar (Section 3) and
  Dobriban. Both give *modified* procedures with a proof, not a proof for BH, and both need the correlation matrix
  known.
* **Ghosh and Sarkar (2025), arXiv:2511.19960v1.** Introduction: "no general proof currently guarantees that the BH
  method controls the FDR in the two-sided setting". Condition 1 defines *positive left-tail dependence under the
  null* (PLTDN): for each true null, Pr(P_i <= u | P_-i) / u is decreasing in u on (0, c), or the same given any
  increasing function of P_-i. Theorem 1: if each null p-value is PLTDN, or has a stochastically smaller increasing
  surrogate that is, then a step-up test with constants i q~/d has FDR at most the sum over nulls of Pr(P_i <=
  q~/d) (or of the surrogate). Lemma 2 shows that *shifted* p-values P~_i = 1 - F(delta_i F^-1(1 - P_i))... are PLTDN
  for a Gaussian vector with **known** correlation matrix Sigma (Setting 1) or with known Sigma and an independent
  chi-square variance estimator (Setting 2). Definition 1 and Theorem 2 give the generalized shifted BH (GSBH),
  which controls the FDR at q. Conditions: exact Gaussian (or exact t), Sigma known. The theorem does not apply to
  unshifted BH.
* **Dobriban (2026), arXiv:2607.12208v1, the counterexample.** Theorem 1: take level q = 0.01 and a factor model
  with m = 100N tests. The first 96N are true nulls, X_i = (3/10) Z + (sqrt(91)/10) e_i. N have mean 12/5 and
  X_j = 12/5 - (3/10) Z + (sqrt(91)/10) e_j. 3N have mean 22/5 and X_k = 22/5 - (18/25) Z + (sqrt(301)/25) e_k.
  Z and the e's are independent standard normals. Then for all large N, BH on two-sided p-values has
  **FDR_N > 0.0104 > 0.01**. The proof is by the empirical-CDF crossing representation (Lemmas 2 and 3) with a
  strict-inequality bracket, certified by outward-rounded interval arithmetic (Appendix B, python-flint 0.8.0).
  The paper states that the proof was obtained by GPT-5.6 Pro and "carefully checked by the author".

Properties of the counterexample that matter for this row:

1. **The cross-correlation is negative.** Null-to-null correlation is +0.09. Null-to-non-null correlation is -0.09
   and -0.216. The non-nulls sit at moderate effect sizes (means 2.4 and 4.4).
2. **It is a Fatou lower bound on the m-to-infinity limit, not a finite-m statement.** The certified total
   0.0104168 is a sum over ten unit-wide bins of the common factor Z (table in Section 6; the text layer garbles
   the first-column labels, so I take the ten values in order from [-5,-4] to [4,5], which sum to the printed total).
3. **The size of the inflation is small.** Certified lim inf 0.010417, which is 4.2% above q. The paper's stratified
   Monte Carlo (Section 7, B = 100 macro-replications of K = 1000 strata, 100,000 data sets per N): N = 50
   (m = 5,000) 0.009936 (MCSE 0.000113); N = 100 (m = 10,000) 0.010129 (0.000096); N = 200 (m = 20,000) 0.010359
   (0.000103), 3.5 MCSE above q. The first two intervals overlap q.
4. **Smaller m is open.** Section 8: "additional numerical searches over related models have found similarly small
   violations"; whether a universal bound on the inflation exists, and whether BH controls the FDR for smaller m, are
   stated as future work.

### 1.3 Independent check of the counterexample

I wrote my own simulation from the model in equations (1) to (3). It uses unstratified draws and plain BH at q = 0.01
on two-sided p-values. At N = 200 (m = 20,000), 30,000 data sets, I get **FDR = 0.010268, SE 0.000208**, which is
1.3 SE above q. That agrees with the paper's 0.010359 ± 0.000103 and does not by itself establish the excess.
Conditional on Z, my FDP matches the paper's mechanism: for Z in [-3, 1] my stratified estimates agree with the
deterministic limit of the crossing representation within Monte Carlo error. For Z of 2.5 or more the finite-m FDP is
0.09 to 0.14 at m = 20,000, because the limiting BH threshold sits at extreme p-values (c of about 5 to 8.5, p of
about 1e-8 to 1e-17), which only a much larger m reaches.
I also computed the limit itself, E over Z of the deterministic crossing FDP, on a grid with c up to 30 (script
`dob/limit2.py`): **limit FDR = 0.011615**, 16% above q. Its unit-bin values track the paper's certified values from
below, as a lower bound should (for example [-1,0]: 0.002023 against certified 0.002007; [2,3]: 0.001956 against
0.001368; [3,4]: 0.000905 against 0.000509). **[derivation]** So the limit exceeds q even without the Z >= 3
strata (0.01068), and the finite-m excess at m = 20,000 (0.0103) is smaller than the limit (0.0116): the
convergence to the limit is slow, and for m in the hundreds the excess, if any, is not established by this
construction. This is a float computation and an independent simulation, not a rigorous certificate; I did not
re-run the Arb code. Scripts (`dob/limit2.py`, `dob/mc.py`, `dob/cond.py`) are in the scratchpad, not committed.

### 1.4 Verdict for Q1

* **Does a theorem cover BH for two-sided Gaussian statistics with arbitrary-sign correlation? No.** BY (2001)
  Theorem 1.2 needs PRDS and Case 1 gives it only for one-sided tests with nonnegative correlation between each
  null and everything else. Case 3 and Sarkar (2002) cover two-sided tests only for independent or very structured
  cases. The conjecture that BH controls the FDR for any two-sided Gaussian correlation was open until
  Dobriban (2026), which disproves it, with a certified inflation of 4.2% of q (limit 16% by my float computation) at q = 0.01, for m going to infinity.
* **Worst known inflation for BH with Gaussian statistics:** certified lim inf 0.0104 against 0.01 (Dobriban), limit about 0.0116 (my float computation);
  0.01036 at m = 20,000 (Monte Carlo, Dobriban); 0.01027 ± 0.0002 at m = 20,000 (mine).
* **Worst case for BH under completely arbitrary dependence (not necessarily Gaussian)** is the harmonic factor of
  BY Theorem 1.3. BY (2001), in the FWE discussion of the global test, cite Hommel (1988) for the inflation of that test
  under arbitrary dependence up to a factor sum 1/i and call the distribution attaining it "quite bizarre"
  (second-hand for Hommel). I did not verify tightness for BH.
* **Conditions under which BH stays within level, with a theorem:** independent statistics (Benjamini-Hochberg 1995,
  restated as Blanchard-Roquain Theorem 2.6: FDR at most pi0 q); PRDS on the nulls (BY Theorem 1.2); one-sided
  normals with Sigma_ij >= 0 for every null i and every j (BY Case 1); two-sided only in the special cases of
  Case 3. Nothing beyond this is proved for two-sided BH.
* **Where the shipped candidates sit.** **[derivation, OLS analogue]** For ordinary least squares the covariance of
  the coefficient estimates is sigma^2 (X'X)^-1, and its off-diagonal entries have the sign of *minus* the partial
  correlation of the regressors. Two positively correlated candidates therefore give *negatively* correlated Wald
  statistics. The TMLE with the other candidates in the adjustment set is not OLS, but its influence curves share the
  same structure: each one contains the residual of a candidate on the others, so I expect negative correlations to
  be the ordinary case for positively associated candidates, not an exotic one. The row's scope text speaks of
  "positive dependence between candidate fits"; the sign is not guaranteed positive, and it is the negative side that
  PRDS excludes. This is a reading of the structure, not a theorem; the study should measure it (Q5).

## 2. Question 2: asymptotic control from estimated, asymptotically normal statistics (fixed m, n to infinity)

**No theorem I read gives asymptotic FDR control of BH from asymptotically normal estimated statistics with an
estimated correlation.** What exists:

* **FWER, fixed m, n to infinity: yes.** Dudoit, van der Laan and Pollard (working paper 138; *SAGMB* Part I),
  **Theorem 1**: for a single-step common-quantile procedure, if the joint law Q_n of the statistics is asymptotically
  dominated, on the true nulls, by a null distribution Q0 (assumption AQ0: liminf Pr(sum over nulls of
  I(T_n(j) > c_j) <= x) >= Pr_{Q0}(...)), and the Type I error rate is a monotone, uniformly continuous functional of
  the law of the number of false rejections (AMI, ACI), then limsup of the Type I error rate is at most the level.
  **Theorem 2** constructs Q0: given known null values (lambda0, tau0) with limsup E[T_n(j)] <= lambda0(j) and
  limsup Var[T_n(j)] <= tau0(j), shift and scale the statistics to Z_n(j) = sqrt(min(1, tau0(j)/Var[T_n(j)])) (T_n(j)
  + lambda0(j) - E[T_n(j)]); if Z_n converges in law to Z, then Q0 = law of Z satisfies AQ0. Part I Section 4
  (Theorems 3-4, Corollary 1) shows the bootstrap estimate Q0n of Q0 gives cut-offs whose Type I error is
  asymptotically controlled. Part II (working paper 139) **Theorem 1** (p.12) gives the same for the step-down
  max-T procedure under assumption AT1, **Theorem 3** is the general null-distribution construction, and
  **Theorem 6** shows consistency of the step-down max-T cut-offs from a consistent estimate of Q0.
* **FDR is not in the error-rate functional.** Part I, Section 2, states that FDR "cannot be represented as a
  parameter" of the distribution of the number of false rejections V_n, because it also involves R_n. The
  article's single-step and step-down theorems therefore do **not** cover FDR. They state, second-hand, that an
  augmentation (van der Laan, Dudoit and Pollard 2004, Art. 15, not obtained) turns FWER procedures into control
  of the proportion of false positives P(V_n/R_n > q) for arbitrary dependence. That is a tail probability of the
  false discovery proportion, not the expectation.
* **Chernozhukov, Chetverikov and Kato (2013), Theorem 5.1 (Section 5).** For an estimator with an approximately
  linear form (20) sqrt(n)(theta_hat - theta) = n^-1/2 sum x_i + r_n, with influence functions x_i and estimated
  influence functions x_hat_i, the Romano-Wolf step-down with multiplier-bootstrap critical values (Gaussian
  multipliers e_i on the x_hat_i) strongly controls the family-wise error rate uniformly, with error C n^-c, under
  condition (M): the linearization error rho_1 = max|r_nj| and the influence-function estimation error rho_2 =
  max E_n[(x_ij - x_hat_ij)^2] are small at polynomial rates, together with a moment condition and (log(pn))^7 / n small.
  Comment 5.1: "no assumption that limits the dependence between x_i1, ..., x_ip or the distribution of x_i is
  made". Equalities are handled as pairs of inequalities, which gives two-sided tests.
* **Fan, Han and Gu (2012), arXiv:1010.6056v2.** Theorem 1 gives an asymptotic expression for the FDP of a
  *fixed-threshold* procedure for Gaussian statistics with **known** covariance, as m (they write p) goes to
  infinity under condition (C0) on the eigenvalue tail. It covers an m-to-infinity regime. Their Section 4 says the
  FDR procedures it suggests have validity "yet to be established". **It does not apply to fixed m.**
* **Romano, Shaikh and Wolf (2008)** (not obtained). Per Fithian and Lei (2022, Section 1): bootstrap and subsampling
  FDR methods in the regime where m is fixed *and the non-null p-values converge in probability to zero*, which they
  call "likely an optimistic assumption" in finite samples. Second-hand.

**[derivation]: a reduction of Q2 to Q1.** For fixed m and fixed non-null parameters, assume each TMLE is
asymptotically linear with influence curve phi_j (regularity and positivity conditions from the TMLE theory, not
checked here), jointly normal with covariance Sigma, Sigma_jj > 0. Then (a) for a non-null candidate the Wald
statistic diverges, so its p-value tends to 0 in probability; (b) for a null candidate the statistic converges to
N(0, 1) marginally, jointly with the other nulls to N(0, Sigma_00); (c) replacing the true by a consistent estimated
correlation changes the statistics by o_P(1). A step-up procedure's FDP is a bounded function of the p-values
that is discontinuous only on events of probability zero when the limit law is continuous, so the limit of the
FDR is the FDR of the procedure applied to the limit problem. In that limit the non-nulls are rejected with
probability one, and **only the correlation among the null statistics matters**; the null-to-non-null
correlation that drives Dobriban's counterexample drops out. The relevant limit is therefore BH on the null block
with m1 sure rejections. This is my argument; it is not in any source I read, and it holds pointwise for a fixed
data-generating law, not uniformly, and not at local alternatives or moderate effect sizes at finite n (where
the non-null statistics are O(1), as in Dobriban's example). It has two uses: it explains why simulation at
moderate effect sizes is the demanding case (Q5), and it shows how to carry BY Theorem 1.3 to estimated statistics
(Q3a).

**Verdict for Q2.** Asymptotic FWER control from asymptotically linear estimators and an estimated joint
influence-curve covariance: **yes, theorem** (Dudoit-van der Laan-Pollard Part I Theorems 1-2 and Part II
Theorems 1, 3, 6; CCK Theorem 5.1 for the multiplier bootstrap). Asymptotic FDR control of **BH** under the same
setting: **no theorem read**, only the reduction above to Q1, where BH is itself unproved.

## 3. Question 3: alternatives that use the joint influence curve

### 3a. Benjamini-Yekutieli

* **Theorem:** BY (2001) Theorem 1.3 (p.1169): BH run at q / sum_{i=1..m} 1/i has FDR at most (m0/m) q for any
  joint distribution of the test statistics, i.e. of exactly super-uniform null p-values. Blanchard-Roquain (2009)
  Theorem 2.7 generalizes it to any self-consistent procedure with shape function of the form
  beta(r) = integral over (0, r] of u dnu(u), for any prior probability measure nu on (0, infinity); BY is the
  harmonic choice. Fithian-Lei (2022) Theorem 3(3): dBY dominates BY uniformly.
* **Cost:** the divisor H_m: 2.28 (m = 5), 2.93 (m = 10), 3.60 (m = 20), 4.50 (m = 50), 5.19 (m = 100). The BH rank-r
  threshold r q/m becomes r q/(m H_m).
* **Conditions here:** the theorem is finite-sample for exactly super-uniform marginal null p-values. The shipped
  p-values are asymptotically normal. **[derivation]** By the argument in Q2, for fixed m and fixed non-nulls the
  FDR of BY tends to the FDR of BY on the limit law, and BY Theorem 1.3 applies to the limit law because the null
  marginals are exactly uniform there. So the asymptotic claim follows with the same regularity conditions as the
  TMLE's asymptotic linearity, pointwise in the data-generating law. This bridge is mine, not a published theorem
  for estimated statistics.
* **Would it make the claim `supported`?** Yes for the pointwise asymptotic statement, with the bridge labelled as a
  derivation; the exact theorem is cited for the limit law. It needs no estimate of the correlation, and it ignores
  the joint influence curve, which is its cost.

### 3b. Step-down max-T or multiplier bootstrap from the joint influence curve (FWER, which implies FDR)

* **Theorem:** Dudoit-van der Laan-Pollard Part II Theorem 1 (p.12) with assumption AT1, Theorem 3 (null-distribution
  construction) and Theorem 6 (cut-off consistency); CCK Theorem 5.1 for the multiplier bootstrap built from the
  m influence curves, which is what the shipped data already hold (condition (M) in CCK, Section 5).
  **[derivation]** FDR is at most FWER because V/max(R, 1) <= 1{V >= 1}, so FDR <= Pr(V >= 1); this is elementary, not taken from a source.
* **Cost:** the claim changes to FWER (hence an FDR bound). The procedure rejects fewer hypotheses than a working FDR
  method when many candidates are truly non-null; it gains over Bonferroni exactly when the joint influence
  curves are correlated. Two-sided tests use |T_j| (CCK handle two-sided tests as pairs; Part II is stated for general
  T_n). **[derivation]** CCK Theorem 5.1 is stated for sqrt(n)(theta_hat - theta), which is unstudentized.
  Candidates have different standard errors, so the studentized version is needed: either rescale each influence
  curve by a fixed constant (fine for fixed m) or use the Dudoit-van der Laan-Pollard statistics, which are general
  T_n and include t-statistics (Part I Theorem 5). I did not read Romano and Wolf (2005), where the studentized
  step-down is proved.
* **Conditions here:** asymptotic linearity of each TMLE with influence curve phi_j; consistent estimate of the joint
  influence-curve covariance (the m curves' empirical covariance, plus condition (M)'s rate conditions); fixed m
  is within CCK's regime (they also allow log m of order n^(1/7)). The null distribution Q0 is estimated by the
  bootstrap or the multiplier method; both theorems cover this.
* **Would it make the claim `supported`?** **Yes, directly, for FWER**, with theorem conditions that hold whenever the
  TMLEs are asymptotically linear. It is the only option for which I found a *published* asymptotic theorem about
  estimated statistics.

### 3c. A BH variant that estimates the dependence

* **Conditional calibration (dBH).** Fithian and Lei (2022), Theorem 2: if each p-value is conditionally
  super-uniform given a statistic S_i (assumption (7)) and the calibrated thresholds satisfy (8), the three-step
  procedure controls the FDR at m0 q/m, finite-sample. Theorem 3: (2) under conditional PRDS the dBH procedure is
  safe and uniformly more powerful than BH; (3) for arbitrary dependence dBY is safe and uniformly more powerful
  than BY. The setting is Gaussian with **known** covariance, one- or two-sided, with S_i = Z_-i - Sigma_-i,i Z_i.
  The conditional law then depends only on mu_i, which is zero under the null. With an *estimated* Sigma this is
  not a theorem; plugging in a consistent Sigma_hat would need its own asymptotic argument, which I did not find.
* **Shifted BH.** Ghosh-Sarkar (2025) Theorem 2 and Sarkar-Zhang (2025, second-hand): finite-sample, known Sigma,
  exact Gaussian or independent chi-square variance.
* **Bootstrap FDR.** Romano, Shaikh and Wolf (2008): fixed m, non-null p-values going to zero, not obtained.
* **PFA.** Fan, Han and Gu (2012): m to infinity, known Sigma.
* **Would any make the claim `supported`?** **No, not for this setting.** Each needs a known correlation matrix,
  or an m-to-infinity regime, or an assumption on the non-null p-values that I could not read. The influence-curve
  covariance is estimated, and m is modest.

### 3d. Summary

| option | theorem | covers estimated statistics, fixed m? | conditions hold here? | cost |
| --- | --- | --- | --- | --- |
| BH as shipped | none for two-sided mixed-sign; disproved at large m (Dobriban) | no | no theorem | none |
| BY | BY 2001 Thm 1.3; B-R Thm 2.7 | only through my limit-law bridge | yes, pointwise | divisor H_m (2.9 at m = 10, 4.5 at m = 50) |
| step-down max-T / multiplier bootstrap | DvdLP Part II Thms 1, 3, 6; CCK Thm 5.1 | yes (published) | yes, given asymptotically linear TMLEs | FWER instead of FDR; needs studentization |
| dBH, shifted BH | F-L Thms 2-3; G-S Thm 2 | known Sigma only | no | needs Sigma known |

## 4. Question 4: the per-candidate estimand and its influence curve

**Is each candidate's parameter the usual adjusted ATE?** **[derivation]** `tmle3_vim` and `variable_importance`
both reduce to the same step: in the fit for candidate j the other candidates are moved into the covariate set
(`tmle3_vim`, `adjust_for_other_A = TRUE`: `vim_node_list$W <- unique(c(W, A)); W <- setdiff(W, vim_A)`) and the usual
point-treatment spec runs. Each fit therefore targets psi_j = E_W[ E(Y | A_j = 1, W_-j) - E(Y | A_j = 0, W_-j) ] with
W_-j the baseline covariates plus all other candidates, estimated with the standard TMLE and its standard efficient
influence curve (the textbook point-treatment influence curve, for example van der Laan and Rose 2011; not re-read
in this session). The ratio estimand is the same with the usual log-scale delta method. Note three consequences.

1. **The m parameters live on different adjustment sets.** psi_j conditions on all other candidates and averages
   over their distribution, so psi_j for different j are not slices of one joint object. The null hypotheses
   "psi_j = 0" are conditional on the adjustment set.
2. **The null depends on the other candidates.** A candidate that is a proxy for another has a nonzero
   marginal effect and a zero conditional effect once the other is in W. Whether a candidate counts as a true null
   for FDR is decided by psi_j under `adjust_for_other_candidates`, not by its marginal association.
3. **ATE = 0 is weaker than "no importance".** A candidate whose conditional effects cancel on average has psi_j = 0
   although it matters. The FDR claim is about the ATE-null family only.

**Causal reading.** **[derivation]** psi_j is a causal effect of candidate j only if the other candidates are
pre-treatment for j (not mediators or descendants) and the usual identification holds. If another candidate is
downstream of j, adjusting for it blocks part of j's effect. `tmle3_vim` has the same behavior and no guard (its
header and the `tmle3mopttx` vignette describe the option as "adjust for other A" and say nothing about this).

**What the variable-importance sources say.**

* **Williamson et al. (2021, *Biometrics*)** and **(2023, *JASA*, arXiv v2)** define a different parameter: the
  nonparametric R^2-type importance psi_{0,s} = integral of {mu(x) - mu_s(x)}^2 dP / var(Y), the improvement in
  predictiveness from adding the features in s, in [0, 1]. Lemma 1 (2021) gives its efficient influence function;
  Theorem 1 (2021) gives asymptotic linearity and, **only if psi_{0,s} is in (0, 1)**, asymptotic normality.
  This is **not** the ATE and not the parameter `variable_importance` ships; I cite it for the null-boundary
  point below and for the correlated-feature discussion.
* **Correlated features.** 2021 discussion: "correlated features ... necessarily render variable importance
  assessment challenging"; the simulations show poorer point and interval performance at higher correlation, and
  the authors suggest assessing importance of groups of correlated predictors. 2023 discussion (arXiv v2, p.28):
  "Defining the importance of individual features in cases with large amounts of correlation is challenging";
  recommends grouping by scientific knowledge, clustering, marginal importance (each feature relative to the
  confounders), or Shapley-based importance. This matches the way `adjust_for_other_candidates` handles it
  (marginal importance with the other candidates as confounders is one of their named options).
* **Multiple testing in the 2021 discussion.** "A multiple testing issue arises when inference is desired on many
  feature subsets. Of course, a Bonferroni approach may be easily implemented. Alternatively, we could use a
  consistent estimator of the variance-covariance matrix for the importance of all subsets of features under study,
  obtained using the influence functions exhibited in this paper. This alternative multiple-testing adjustment has
  improved power over a Bonferroni-type approach. Strategies based on this approach are described, for example,
  in Dudoit and van der Laan (2007)." That is the joint-influence-curve route of Q3b, named by the authors of the
  variable-importance papers, without a theorem.
* **Hubbard, Kherad-Pajouh and van der Laan (2016).** This is the **data-adaptive** target parameter paper: the
  target is chosen on a parameter-generating sample and estimated on the complementary sample (Theorems 1-3 give
  asymptotic linearity of the V-fold average). It is not about a fixed list of candidates. Section 4.3 ("Variable
  reduction") uses the sample split precisely to avoid applying multiple-testing procedures across thousands of
  candidates. It has nothing on BH or on positivity for candidate fits. I find it does not bear on the shipped
  procedure except as the alternative design: select, then estimate on held-out data.
* **`tmle3_vim` (code, not a paper).** Read first-hand: it fits one point-treatment TMLE per candidate, takes the
  last row of the summary, forms `Z = tmle_est / se`, sets `p_nz = pnorm(-abs(Z))`, and adjusts by
  `p.adjust(method = "BH")`. A source comment says "TODO: think about VIM parameters where H0 is something other
  than 0" and another "TODO: consider if there should be a shared outcome model here". **Note:** `pnorm(-abs(Z))` is
  the *one-tail* area, half the two-sided p-value, so the reference implementation's BH runs on p-values that are
  not valid two-sided p-values. The shipped `variable_importance` uses a two-sided test, so it does not inherit
  this; I mention it because the reference implementation should not be cited as support for a two-sided FDR claim.
  There is no theorem or statement about FDR in its documentation.

**Positivity.** The sources are silent on positivity for candidate fits; this is **[derivation]**. With the other
candidates in the adjustment set, g_j(a | W_-j) conditions on all of them. If two candidates are strongly associated,
or one is nearly a function of the others, g_j approaches 0 or 1, the influence curve has large or infinite
variance, truncation or bounding bias enters, and the Wald interval undercovers. That is a per-candidate failure of
the asymptotic normality the BH, BY and max-T results all rest on. The study should include a collinear pair.

**Is the null on the boundary?** **No for the ATE; yes for the variance-based importance.** For the ATE the null psi_j = 0
is an interior point of the real line, and the efficient influence curve at the null is not degenerate: its variance
is positive whenever the outcome has residual variance and g_j is bounded away from 0 and 1. The Wald test is a
standard two-sided test. **[derivation]** For Williamson's psi_{0,s} the null psi = 0 is the boundary of
[0, 1], and the influence function is **identically zero** there: 2023 Section 3.4: "When psi_{0,s} = 0 ... the
influence function of psi_hat is identically zero. In these cases, even after standardization, psi_hat generally does
not tend to a non-degenerate law ... standard Wald-type confidence intervals and tests ... will typically have
incorrect coverage or type I error". Their fix is sample splitting between the two predictiveness estimators.
2021 Theorem 1(b) needs psi in (0, 1), and the 2021 discussion says "Additional work on valid estimation and testing
under this null hypothesis is necessary." So the boundary problem belongs to a variance-importance claim and does not
block the shipped ATE-null Wald test.

## 5. Question 5: what the declared study must cover

Everything here is **[derivation]** from the verdicts above, except the numbers quoted from Dobriban. The row's design
review sets the margins.

**What the sources imply the study can and cannot show.**

* No theorem covers BH, and a counterexample exists, so no simulation can *prove* FDR control for BH. The study can
  support only "no inflation beyond delta in the cells tested". The claim stays experimental if BH stays.
* If the shipped procedure changes to BY, the study validates the bridge in Q3a (finite m, estimated statistics). If
  it changes to a joint-influence-curve step-down, the study validates the estimated-covariance bootstrap in Q3b
  (FWER at m candidates). Both need the same data-generating laws.

**Correlation structures that can break BH.**

1. **Negative null-to-non-null correlation with positive null-to-null correlation and moderate effects** (the
   Dobriban mechanism): a block of nulls moving with a common factor, signal blocks moving against it, effect sizes
   in the 2 to 4 standard-error range.
2. **Negative correlation among nulls** (from positively associated candidates, Q1.4): exactly negative
   equicorrelation is bounded by rho >= -1/(m-1), so use rho in {-1/(m-1)*0.9, -0.2 (m small), 0, +0.3, +0.6} and
   a block structure with mixed signs.
3. **Collinear candidates** (positivity stress, Q4): a pair with correlation about 0.9, one non-null and one null,
   so the null candidate's psi is zero conditional on the other but its marginal association is large.
4. **Independent candidates** as the control, where BH has an exact theorem (pi0 q).
5. **Heterogeneous standard errors and discrete candidates with unequal prevalence**, because the Wald statistics
   are studentized by different standard errors.

**A control that can show the failure.** The harness must be able to see an inflation. Dobriban's own model is the
only known case: simulate it directly at the Gaussian layer at m = 5,000 to 20,000 and confirm the harness
estimates FDR above q, with stratification on the factor Z as in Dobriban Section 7. A TMLE-fit-level layer cannot
resolve a 4% relative excess at such m, so use two layers: (L1) Gaussian-level draws from N(0, Sigma_hat) with Sigma_hat
the influence-curve covariance estimated from real fits, many replications, for the FDR and FWER questions; (L2) a
smaller end-to-end layer through `variable_importance` to check coverage, standard errors, Sigma_hat's sign
structure, and the reduction in Q2 at the study's n.

**Number of candidates m.** The counterexample is an m-to-infinity result (Monte Carlo excess seen from m of about 10^4) and the sources say smaller m is open, so a
claim for shipped use (m from about 5 to a few hundred) rests on cells with m in {5, 10, 20, 50, 100, 250}, with the
null fraction in {0.5, 0.8, 0.96}. The harmonic factor makes BY's cost grow with m (H_50 = 4.5, H_250 = 6.1), so the
largest cell is where the BY and max-T alternatives differ most.

**What counts as failure, and the Monte Carlo margin.** The margin is a design decision for the row; the sources fix
the following. FDR_hat = mean of FDP over R replications has standard error sd(FDP)/sqrt(R). FDP is mostly zero or
a few discrete values, so sd(FDP) is several times FDR; Dobriban's stratified design reached SE 0.0001 at q = 0.01 with
100,000 data sets per N and needed 3.5 SE to see a 3.6% relative excess. At q = 0.05 and sd(FDP) of about 0.15 a
relative margin of 10% (0.005) at 3 SE needs about R = (3 x 0.15 / 0.005)^2 = 8,100 replications per cell
(**[derivation]**, rough). Report FDR_hat with its SE and a one-sided upper confidence bound against q (1 + delta);
judge BH, BY and the step-down each against its own target (BH and BY against q, the step-down against q for FWER
with FDR below it). A red cell for BH at the Dobriban-type structure is an expected, published result, not a defect
in the harness; per the project rules a red cell is reported as a finite-sample finding, not cured by changing the
test.

## 6. One line per question, and the recommendation

| question | does a theorem cover the shipped BH claim as stated? |
| --- | --- |
| Q1 BH under mixed-sign two-sided Gaussian dependence | **No.** PRDS fails for it (BY 2001 Cases 1, 3; Sarkar 2002), and Dobriban (2026) Theorem 1 gives a certified lim inf FDR of 0.0104 at q = 0.01 as m goes to infinity. |
| Q2 estimated statistics, fixed m, n to infinity | **No for BH FDR.** A theorem exists for asymptotic FWER (Dudoit-van der Laan-Pollard Part I Thms 1-2, Part II Thms 1, 3, 6; CCK Thm 5.1); none for BH. |
| Q3 alternatives from the joint influence curve | BY: Theorem 1.3 holds for the limit law, bridge to estimated statistics is mine. Step-down max-T: published asymptotic theorem, conditions hold. BH-with-dependence variants: known Sigma only, so not applicable. |
| Q4 per-candidate estimand | The estimand is the adjusted ATE (or ratio) with the standard efficient influence curve **[derivation]**; the null is interior for the ATE and on the boundary only for variance-based importance (Williamson 2023 Section 3.4); the sources say nothing about FDR and little about positivity. |
| Q5 the study | No theorem; a simulation can only bound inflation in the cells tested. Cells and layers above. |

**Recommendation** (the planning thread decides; this is what the sources support):

1. **Keep BH and label the FDR claim experimental now.** No theorem covers it and a published counterexample
   exists, even though the known inflation is small in absolute terms (certified 4.2% of the level, about 16% in the limit by my float computation) and is shown only as m goes to infinity.
2. **To reach `supported`, add the joint-influence-curve step-down (max-T / multiplier bootstrap) as the
   procedure with a theorem.** It rests on Dudoit-van der Laan-Pollard Part II Theorems 1, 3 and 6 and CCK Theorem 5.1,
   whose conditions (asymptotic linearity, consistent influence-curve covariance, fixed or slowly growing m) hold
   when the TMLEs are asymptotically linear. The claim becomes family-wise error control, which implies an FDR bound.
   It is the only option here with a *published* asymptotic theorem for estimated statistics.
3. **If the claim must stay an FDR claim with a theorem, switch to BY.** It rests on BY (2001) Theorem 1.3; for estimated
   p-values the step from finite-sample to asymptotic is my own argument (Q2, Q3a), stated as such. Its cost is the
   divisor H_m (2.9 at m = 10, 4.5 at m = 50).
4. dBH and shifted BH are not options here: both need a known correlation matrix.

## 7. Not obtained, and what would close it

* Romano, Shaikh and Wolf (2008) full text (bot gate on ZORA, not bypassed): would say whether their bootstrap FDR
  method covers this setting and what its non-null assumption is. A legitimate copy (Springer, author PDF) would do.
* Reiner-Benaim (2007) full text: would give the two-sided bounds and conditions.
* Dudoit and van der Laan (2008) book and the augmentation article (SAGMB Art. 15): would say what FDR statement the
  augmentation of a FWER procedure supports.
* Romano and Wolf (2005) on the studentized step-down: would remove the studentization caveat in Q3b.
* Re-run of Dobriban's Appendix B certificate with python-flint: not done. My independent checks are
  section 1.3's.
* Williamson (2023) JASA numbering of sections; Sarkar (2008), Sarkar-Zhang (2025), Blanchard-Roquain (2008, EJS).
