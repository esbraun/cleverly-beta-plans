# X90 source read: adaptive TMLE for an RCT augmented with real-world data (research session on Eric's machine, 2026-11-05)

First-hand read of M. van der Laan, S. Qiu, J. M. Tarp and L. van der Laan, "Adaptive-TMLE for the
Average Treatment Effect based on Randomized Controlled Trial Augmented with Real-World Data",
arXiv:2405.07186 **v2** (posted 2025-01-18; v1 2024-05-12). Files on Eric's machine:
`cleverly-references\X90\` (`2405.07186.pdf` = v2, `2405.07186v2.html`, text extract `x90u.txt`).
Released code read at the commit named in section 8.

Citation status: ~~preprint; no journal version~~ **[Corrected by the third read below]** The
paper **is published**: Journal of Causal Inference 14(1), article 20240025 (2026),
doi:10.1515/jci-2024-0025, CC BY 4.0, online 2026-02-02 (Crossref). The first read's web search
missed it. The locators in this file are arXiv v2's; the journal text has not yet been read
first-hand (see "Third read"). The general A-TMLE theory it rests
on is reference [9], L. van der Laan, Carone, Luedtke and M. van der Laan, "Adaptive debiased
machine learning using data-driven model selection techniques", arXiv:2307.12544; **not read in
this session**. **[derivation]** marks this session's own reasoning.

HAL: the paper's recommended working-model selector is relaxed HAL, but the released code fits the
working model with `cv.glmnet` (lasso) over a HAL-style basis enumeration, then refits. The
selector is the lasso; HAL only supplies the dictionary. Nuisances may be any super learner
(Sec 7). See section 5.

## 1. Data, estimand and identification

| item | content | locator |
| --- | --- | --- |
| data | O = (S, W, A, Y) iid; S=1 RCT (or a well-designed unconfounded study), S=0 external RWD; A binary, Y real. External data may have both arms or controls only (then P(A=1 given S=0, W)=0) | Sec 2 |
| SCM | S = f_S(U_S), W = f_W(S, U_W), A = f_A(S, W, U_A), Y = f_Y(S, W, A, U_Y) | Sec 2.1 |
| A1 | (Y0, Y1) independent of A given S=1, W (randomization in the RCT) | Sec 2.2 |
| A2 | 0 < P(A=1 given S=1, W) < 1, P_W-a.e. | Sec 2.2 |
| A3 | P(S=1 given W) > 0, P_W-a.e. (trial enrollment positivity in the pooled population; support of W given S=0 inside support of W given S=1) | Sec 2.2 |
| not assumed | mean exchangeability over S, E(Y_a given S=0, W) = E(Y_a given W). Bias from unmeasured confounding in RWD, outcome measurement, adherence, non-concurrency is all allowed | Sec 2.2, Sec 1.1 |
| model | M = distributions satisfying A2, A3; only knowledge used is on p_A (randomization probability in S=1) | Sec 2.2 |
| causal targets | Psi^F = E_W E(Y1 - Y0 given S=1, W) (covariate-pooled, W averaged over RCT+RWD); Psi^F_2 = E[E(Y1 - Y0 given S=1, W) given S=1] (RCT-only population) | Sec 2.3 |
| estimand (main) | Psi(P0) = E0[ E(Y given S=1, W, A=1) - E(Y given S=1, W, A=0) ], W averaged over the pooled sample | Sec 2.4 |
| estimand 2 | Psi_2 = same contrast averaged over W given S=1; needs only A2. The paper focuses on Psi and says results "can be easily generalized" to Psi_2 (no derivation given) | Sec 2.4, end of 2.5 |

The paper's choice of Psi over Psi_2 is for efficiency: Psi's EIF has a smaller W-component but a
Y-component weighted by 1/P(S=1 given W); it is preferable when S is nearly independent of W
(Sec 2.5 discussion).

## 2. Efficient influence functions

Lemma 1 (model restricting at most g(A given S, W)); Q(S,W,A) = E(Y given S,W,A):
- D_Psi = Q(1,W,1) - Q(1,W,0) - Psi + S/P(S=1 given W) * (2A-1)/g(A given 1, W) * (Y - Q(S,W,A)).
  Also the canonical gradient if S independent of W is assumed.
- D_Psi2 = S/P(S=1) * (Q(1,W,1) - Q(1,W,0) - Psi_2) + S/P(S=1) * (2A-1)/g(A given 1,W) * (Y - Q).
Variance comparison right after Lemma 1 (Sec 2.5). These are stated "for completeness"; A-TMLE
does not use them.

Decomposition (Sec 3, Lemma 2): Psi = Psi~ - Psi#, with
- pooled ATE Psi~ = E[ E(Y given A=1, W) - E(Y given A=0, W) ] = E[tau_A(W)];
- bias Psi# = E[ Pi(0 given W, 0) tau_S(W, 0) - Pi(0 given W, 1) tau_S(W, 1) ], where
  tau_S(W, A) = E(Y given S=1, W, A) - E(Y given S=0, W, A) and Pi(s given W, A) = P(S=s given W, A).
  Controls-only RWD: Psi# = E[Pi(0 given W, 0) tau_S(W, 0)].

Working models and projection parameters:
- Sec 4.1, Lemma 3: working model Q~_w = {theta(W) + A * sum_j beta_j phi_j(W)} for E(Y given W, A).
  The squared-error projection equals E(Y given W) + (A - g(1 given W)) sum beta_j phi_j(W) with
  beta the g(1-g)-weighted L2 projection of tau_A onto span(phi). Learning loss is the **R-loss**
  [Y - theta(W) - (A - g(1 given W)) tau(W)]^2, double robust in (theta, g).
- Lemma 4: EIF of beta: I^{-1} (A - g) phi(W) (Y - Q~_w(W, A)), I = E[g(1-g) phi phi'].
- Lemma 5: EIF of Psi~_{M_A,w} = tau_{A,beta}(W) - E tau_{A,beta} + sum_j D_beta,j E phi_j(W).
- Sec 5.1, Lemma 6: same construction for tau_S with working model {theta(W,A) + S sum beta_j phi_j(W,A)},
  weight Pi(1-Pi)(1 given W, A); loss [Y - Q~(W,A) - (S - Pi(1 given W,A)) tau]^2 (no inverse
  weighting by Pi, which is why it is stable near enrollment-positivity violations).
- Lemma 7: EIF of beta_S. Lemma 8: EIF of Psi#_{M_S,w} = W-component + Pi-component
  [A/g(1 given W) tau_S(W,1) - (1-A)/g(0 given W) tau_S(W,0)](S - Pi(1 given W,A)) + beta-component.
- Final: Psi_{M_w}(P) = Psi~_{M_A,w}(P) - Psi#_{M_S,w}(P) (Sec 5.4). Option: regular TMLE for Psi~
  and A-TMLE only for Psi# (end of Sec 5.4).

## 3. Algorithm (Algorithm 1, Sec 7)

1. Pooled ATE part: estimate g_n(1 given W) = P(A=1 given W) and theta_n(W) = E(Y given W) on the
   pooled data; pseudo-outcome (Y - theta_n)/(A - g_n), weight (A - g_n)^2; fit relaxed HAL on W
   (lasso with CV-chosen L1 bound over the basis, then OLS on the nonzero basis = the learned
   working model and its MLE). Psi~ estimate = mean of tau_{A,beta*}(W_i). Because the relaxed fit is
   an MLE in the working model, the beta-score is solved and no further targeting of Psi~ is needed.
2. Bias part: Pi_n(1 given W, A) and Q~_n(W, A) = E(Y given W, A); pseudo-outcome (Y - Q~_n)/(S - Pi_n),
   weight (S - Pi_n)^2; relaxed HAL on (W, A); initial Psi# = mean[Pi_n(0 given W,0) tau_S(W,0) -
   Pi_n(0 given W,1) tau_S(W,1)].
3. Target Pi: clever covariate C = A/g_n(1 given W) tau_S(W,1) - (1-A)/g_n(0 given W) tau_S(W,0);
   TMLE update of Pi_n along C; recompute Psi# with Pi*_n.
4. Estimate Psi~* - Psi#*; 95% Wald CI with variance Pn(D_{M_A,w,Psi~} - D_{M_S,w,Psi#})^2 / n.

Remarks in Sec 7: nuisances by HAL or super learner; "we applied cross-fitting when estimating the
nuisance parameters" in simulations and the application; cross-fitting may replace the Donsker
condition. To guard against too-small working models: choose a larger model than CV indicates
(undersmoothing, ref [25]), or force a minimal working model by leaving domain-required terms
unpenalized (glmnet penalty factors).

Adaptive CV-TMLE (App C, Theorem 2): learn the working model on each training fold, target on the
validation fold, average; recommended when working models are highly data-adaptive, and
"to minimize reliance on Donsker class conditions". Appendix D: alternative working-model
constructions, including a working model learned on an **independent** prior study (Theorem 3;
gives asymptotic normality without the working model converging to a fixed oracle model), and
dimension-reduction working models from any ML density fit.

Missing outcomes (App B): O = (S, W, A, Delta, Delta Y); target conditions on Delta=1 with MAR
(Y1,Y0) independent of Delta given W, S=1; IPCW factors Delta/g^Delta multiply both losses and the
Y-components of the EIFs. The DEVOTE application handles censoring this way (Sec 9).

## 4. Conditions and results

Theorem 1 (Sec 6), for the A-TMLE Psi_{M_w}(P*_n) with Pn D_{M_w,P*_n} = o_P(n^{-1/2}):
- **Oracle model approximation**: with P0,n = projection of P0 onto M_w and P~0,n its projection onto
  an oracle model M0 containing P0: Psi(P~0,n) - Psi(P0,n) = o_P(n^{-1/2}) and
  (P~0,n - P0)(D_{M0,P~0,n} - D~_{M_w,P0,n}) = o_P(n^{-1/2}). Then the working-model bias
  Psi_{M_w}(P0) - Psi(P0) is second order (argument in Sec 6 before Thm 1; needs M_w to approximate
  P0 at n^{-1/4}).
- **Rate**: P*_n -> P0 at o_P(n^{-1/4}) so the exact remainder is o_P(n^{-1/2}).
- **Donsker**: D_{M_w,P*_n} in a P0-Donsker class w.p. -> 1; then sqrt(n)-consistency.
- **Asymptotic normality**: if n^{1/2} Pn D_{M_w,P0} / sigma_{0,n} => N(0,1) with sigma^2_{0,n} =
  P0 D^2_{M_w,P0}, Wald intervals are valid even though D_{M_w,P0} stays random.
- **Asymptotic linearity / super-efficiency**: if D_{M_w,P0} -> D_{M0,P0} (working model stabilizes),
  the estimator is asymptotically linear with influence function the EIF of Psi under the oracle
  model M0, i.e. efficient as if M0 were known.
- Regularity is lost along perturbations outside the learned working model; the paper argues this
  is "generally not a problem" because the oracle model contains only relevant perturbations
  (Sec 10), and says one should choose a larger working model than CV suggests to reduce
  finite-sample bias.

Theorem 2 (App C) gives the same chain for the adaptive CV-TMLE with a fold-conditional ("very
weak") Donsker condition. Theorem 3 (App D) covers a working model fixed in advance from external
data.

**[derivation]** The oracle-approximation condition is untestable and is the whole price of the
efficiency gain. For a nonparametric claim the dictionary must be rich enough (growing with n)
that the selected working model can approach P0; a fixed small dictionary (say, main terms only)
gives valid inference for the **projection parameter** Psi_{M_w}(P0), and for Psi only when the
true tau_A and tau_S lie in its span. cleverly's evidence must label which of these two estimands
an interval covers, and the bias between them is exactly what the paper's scenarios (c), (d) probe.

## 5. Non-HAL estimators the paper allows

| role | allowed | locator |
| --- | --- | --- |
| nuisances g, theta, Pi, Q~ | HAL or a super learner with any library ("a rich library of flexible machine learning algorithms"); HAL guarantees the rate but is not required; cross-fitting to avoid Donsker | Sec 7 |
| working-model selector | relaxed HAL recommended (Sec 4.1, Sec 7). Any data-adaptive selection that makes the oracle approximation hold; "sensible nonparametric method for model selection ... such as cross-validation among a set of candidate working models" | Sec 1, Sec 4.1 |
| alternatives | meta-HAL with cross-fitted offset; discrete super learner over subspace-specific fits; working model learned on an independent dataset; dimension reductions from super learner, deep learning or other density fits; adaptive CV-TMLE for highly adaptive selectors | App C, App D |
| what the code does | lasso (`cv.glmnet`, alpha=1) over an enumerated spline/interaction dictionary, relaxed (refit) or TMLE targeting of the selected coefficients | section 8 |

**[derivation]** So the shipped lasso with a declared dictionary (main terms, splines, pairwise
interactions) plus a relaxed OLS refit is exactly the paper's construction with a different basis;
the paper's HAL-specific rate claims (n^{-1/3}(log n)^{...} for 0th-order HAL, Sec 7) do not transfer
and must not be cited for it.

## 6. Simulation designs (App B, Sec 8)

Estimators compared: A-TMLE; ES-CVTMLE (experiment-selector CV-TMLE, Dang et al., arXiv:2210.05802);
PROCOVA (prognostic-score adjustment, Schuler et al. 2022); regular TMLE for Psi; TMLE on RCT only
(reference). Metrics: MSE, relative MSE (efficiency gain vs RCT-only TMLE), 95% CI coverage and
width (Table 2, Sec 8). Nuisances cross-fitted.

| scenario | design | locator |
| --- | --- | --- |
| (a), (b) simple bias | W1,W2,W3 iid N(0,1); A ~ Bern(0.67) if S=1, Bern(expit(0.5 W1)) if S=0; Y = 2.5 + 0.9W1 + 1.1W2 + 2.7W3 + 1.5A + U_Y + I(S=0) B, U_Y ~ N(0,1); (a) B = 0.2 + 1.1 W1 I(A=0); (b) B = 0.5 + 3.1 W1 I(A=0) + 0.8 W3. RWD size 1x, 2x, 3x RCT; plotted total n 800-1600, 1200-2400, 1600-3200 | App B, Fig 1 |
| (c), (d) complex bias | W iid U(0,1)^3; A ~ Bern(0.67) if S=1, Bern(expit(W1)) if S=0; Y = 1.9 + 4.2A + 0.9W1 + 1.4W2 + 2.1W3 + U_Y + I(S=0) B; (c) B = 0.3 + 0.9 W2 I(A=0) + 0.7 W3 I(W2 > 0.5); (d) B = 0.3 + 1.1 W1 I(A=0) + 0.9 W2^2 W3; working model by first-order-spline HAL; total n 2400-4800 | App B (formulas from HTML LaTeX), Fig 2 |
| positivity stress | U_Y ~ N(0, 0.2^2); W iid U(-1,1)^3; S ~ Bern(expit(alpha(-2 + W1 + W2 + sin 2W1 + sin 2W2))), alpha in {0.5, 1} giving inf P(S=1 given W) about 0.05 and 0.003; A ~ Bern(0.67) if S=1, Bern(expit(-0.5 W1)) if S=0; B = 0.2 + 2.1 W1 A; Y = 1.9 + 1.5A + 0.9W1 + 1.4W2 + 2.1W3 + U_Y + I(S=0) B; n about 2000-4000 | App B, Sec 8.1, Fig 3 |

Gaps a cleverly study must fill itself: the paper **does not state** the S mechanism or the RCT/RWD
split rule for (a)-(d) (W's law does not depend on S there, so S is independent of W; the split is
implied only by "RWD = k x RCT"), the **number of Monte Carlo replications**, the working-model
dictionary settings, or the true Psi values. Results are read off figures only (no tables except
the application). Reported pattern: A-TMLE lowest MSE everywhere; efficiency gain about 1.1x to
2x in (a)/(b) as RWD grows from 1x to 3x; smaller gain in (c)/(d); coverage "close to 95%".

Application (Sec 9): DEVOTE trial (degludec vs glargine, n = 3,818 + 3,817) augmented with Optum
Clinformatics; 1-, 1.5-, 2-year MACE risk differences with IPCW; Table 3 gives estimates. Not
reproducible (proprietary data).

## 7. What X90 needs from this read **[derivation]**

- Estimand: Psi of Sec 2.4 (pooled-W average of the trial CATE), with Psi_2 as the RCT-population
  alternative. Psi_2's A-TMLE is not derived in the paper; the released code computes both.
- Assumptions to surface to users: A1-A3 only; the method's selling point is that no
  exchangeability across S is assumed. A3 (every RWD covariate profile could have enrolled in the
  trial) is the user's design burden.
- Implementation from shipped pieces: R-loss pseudo-outcome regression with the shipped lasso over a
  declared dictionary, relaxed refit, one TMLE fluctuation of Pi, EIF-based Wald variance. The
  adaptive CV-TMLE (App C) is the more defensible default for a data-adaptive dictionary.
- Evidence must report coverage for **both** Psi and the working-model projection, and include a
  complex-bias scenario like (c)/(d) where the selected working model can miss the truth.

## 8. Released code (comparator candidates)

| code | what | state read | use |
| --- | --- | --- | --- |
| `tq21/atmle` (R, MIT, v0.1.1.9001; authors Qiu, L. and M. van der Laan) | `atmle_ate_fusion` R6 class: sl3 nuisances (`g_bar`, `theta`, `Pi`, `Q_bar`), working models by `cv.glmnet` lasso over `hal9001::enumerate_basis` (defaults max_degree 3, smoothness 1, num_knots 20; option to force the A main effect unpenalized), relaxed or TMLE targeting, optional sequence of lambdas (`n_lambda`), controls-only detection, results for both Psi and Psi_2 (S=1 average) with EIF-based Wald CIs; folds default by n (n<=30: leave-one-out, n<=500: 20, <=1000: 10, <=10000: 5, else 3), stratified by S (and Y if binomial) | commit `845280889d2fb7d929adb494759b1588ab776f43` (pushed 2026-10-22) | primary comparator. Depends on `hal9001` only for basis enumeration and on `sl3` (tlverse, GitHub-only) |
| `tq21/regATMLE` | A-TMLE for other settings (description empty) | not read | none yet |
| ES-CVTMLE, PROCOVA | competitors in Sec 8 | not read | possible secondary comparators |

Code-versus-paper differences: code bounds the R-loss denominator at 5/(sqrt(n) log n); code offers
lambda-sequence targeting (`n_lambda`) not described in the paper; README example uses GLM, earth
and GAM nuisances (no HAL nuisances). A comparator run must pin the dictionary arguments,
`target_method`, `n_lambda = 1`, and the folds.

## Second read (implementation details)

Second session, 2026-11-05, answering the X90 row thread's questions (1)-(7). Sources: the same
arXiv:2405.07186v2 (formulas checked against the v2 HTML LaTeX, `cleverly-references\X90\x90_html.txt`),
`tq21/atmle` at `845280889d2fb7d929adb494759b1588ab776f43` (`R/atmle_ate_fusion.R`,
`R/fit_regression.R`), and ref [9] read first-hand as **arXiv:2307.12544v2** (posted 2026-03-18;
v1 2023-07-24), file `cleverly-references\X90\ref9\2307.12544.pdf`. The X90 paper cites the 2023
v1; v2 is restructured, so the ref [9] locators below are v2's only.

### (1) Appendix C adaptive CV-TMLE, step by step

The appendix is generic: it is written for any data-adaptive working model M_w(P_n), not
specialized to the (Psi~, Psi#) pair or to g, theta, Pi, Q~. What it says (App C, first three
paragraphs):

1. V-fold split; P_{n,v} = training empirical measure, P^1_{n,v} = validation.
2. Working model M_{w,n,v} = M_w(P_{n,v}), selected on the **training** sample only, so any lasso
   lambda choice happens inside the training fold.
3. Initial estimator P^0_{n,v} "based on P_{n,v}": all nuisances are fit on the **training** fold.
   The paper does not name g, theta, Pi, Q~ individually. **[derivation]** For X90 that means
   g, theta, Pi, Q~ and the initial working-model coefficients all come from the training fold.
4. Targeting on the **validation** fold, two options: (a) a per-fold TMLE update, so that
   P^1_{n,v} D_{M_{w,n,v}, P*_{n,v}} = o_P(n^{-1/2}); or (b) a **pooled** update, one epsilon minimizing
   (1/V) sum_v P^1_{n,v} L(P^0_{n,v}(epsilon)) along the same least favorable path. Either way
   (1/V) sum_v P^1_{n,v} D_{M_{n,w,v}, P*_{n,v}} = o_P(n^{-1/2}).
5. Relaxed-refit analogue: "if M_{w,n,v} is a parametric model, and a sample size of n/V is large
   enough to train the parameters of this working model, then one could estimate P0 with an MLE
   P*_{n,v} = argmin_{P in M_{w,n,v}} P^1_{n,v} L(P), thus not using an initial estimator", that is,
   refit beta on the **validation** fold.
6. Estimate: psi*_n = (1/V) sum_v Psi_{M_{w,n,v}}(P*_{n,v}), a **fold average**. This is the CV-TMLE of
   the data-adaptive parameter (1/V) sum_v Psi_{M_{w,n,v}}(P0) (ref [38], Hubbard et al. 2016).
7. Variance: **no estimator is given**. The theory standardizes by sigma_{w,n} = (1/V) sum_v
   sigma_{w,n,v}, with sigma^2_{w,n,v} = P0 D^2_{M_{w,n,v},P0} (a population quantity). The printed
   normalization sigma_{w,n}^{-1}(psi*_n - psi_0) => N(0,1) omits the n^{1/2} factor (a typo; the
   remainders are o_P(n^{-1/2})). **[derivation]** A plug-in is the validation-fold empirical SD of
   the fold EIF, combined as SE = sqrt((1/V) sum_v sigma-hat^2_v / n). This equals the paper's
   average-of-SDs form when the fold variances agree.

Theorem 2 (App C), conditions transcribed from the v2 HTML:
- Assume (1/V) sum_v P^1_{n,v} D_{M_{w,n,v},P*_{n,v}} = o_P(n^{-1/2}). Then
  psi*_n - (1/V) sum_v Psi_{M_{w,n,v}}(P0) = (1/V) sum_v (P^1_{n,v} - P0) D_{M_{w,n,v},P*_{n,v}}
  + (1/V) sum_v R_{M_{w,n,v}}(P*_{n,v}, P0) + o_P(n^{-1/2}).
- **Oracle model approximation condition**: assume (1/V) sum_v {Psi_{M_{w,n,v}}(P0) - Psi(P0)} = o_P(n^{-1/2}).
  A sufficient condition: let P_{0,n,v} = Pi_{M_{w,n,v}}(P0), P~_{0,n,v} = Pi(P_{0,n,v} given M0), and D~ be
  the projection of D_{M0,P_{0,n,v}} onto the tangent space T_{M_{w,n,v}}(P_{0,n,v}) in L2_0(P_{0,n,v}).
  Assume (1/V) sum_v {Psi(P~_{0,n,v}) - Psi(P_{0,n,v})} = o_P(n^{-1/2}) and
  (1/V) sum_v (P~_{0,n,v} - P0){D_{M0,P~_{0,n,v}} - D~_{M_{w,n,v},P~_{0,n,v}}} = o_P(n^{-1/2}).
  Then the same expansion holds with Psi(P0) on the left.
- **Rate of convergence condition**: (1/V) sum_v R_{M_{w,n,v}}(P*_{n,v}, P0) = o_P(n^{-1/2}).
- **Weak Donsker class condition**: conditional on the training sample, D_{M_{w,n,v},P*_{n,v}} falls in a
  P0-Donsker class ("only the targeting step depends on P^1_{n,v}, making this a very weak condition").
  Then psi*_n - Psi(P0) = O_P(n^{-1/2}).
- **Consistency of the TMLE**: norm(D_{M_{w,n,v},P*_{n,v,0}} - D_{M_{w,n,v},P0})_{P0} = o_P(1), where
  P*_{n,v,0} is the TMLE update of P^0_{n,v} computed under P0. Then
  sigma_{w,n}^{-1}(psi*_n - psi_0) = sigma_{w,n}^{-1} (1/V) sum_v (P^1_{n,v} - P0) D_{M_{w,n,v},P0} / sigma_{w,n,v} + o_P(n^{-1/2}).
- **Asymptotic normality condition**: assume that leading term => N(0,1). Then
  sigma_{w,n}^{-1}(psi*_n - psi_0) => N(0,1).
- **Asymptotic linearity condition**: assume norm(D_{M_{w,n,v},P0} - D_{M0,P0})_{P0} = o_P(1). Then
  psi*_n - Psi(P0) = P_n D_{M0,P0} + o_P(n^{-1/2}) (super-efficient influence curve).

### (2) Pi targeting in Section 5.3 and Algorithm 1

- Sec 5.3: D#_{Pi} = C(g, beta)(S - Pi(1 given W, A)), with C the clever covariate; "we can compute a
  targeted estimator Pi*_n solving P_n C(g_n, beta*_n)(S - Pi*_n(1 given W,A)) = 0". Algorithm 1
  line 14: C(g_n, beta*_n) = A/g_n(1 given W) tau_{S,beta*}(W,1) - (1-A)/g_n(0 given W) tau_{S,beta*}(W,0).
  Line 15: "Use C to perform a TMLE targeting and obtain an updated estimate of Pi0".
- **The submodel and loss are not stated** (no logistic fluctuation or offset is spelled out), and
  **one step versus iterated is not stated**.
- Order: beta_S is fit (lines 8-11) with the **initial** Pi_n and Q~_n. Pi is targeted afterwards
  (lines 13-15), and beta is **not** refit with Pi*. Nothing else is targeted. The Psi~ part needs no
  targeting because the relaxed fit is an MLE that solves the beta-score and P_W is empirical
  (Sec 4.3, Sec 7 remarks). g_n, theta_n and Q~_n are never updated.
- **[derivation]** The beta_S score D_beta^S contains (S - Pi), so once Pi is updated the beta_S score
  equation is no longer solved exactly. The paper's algorithm ignores this; atmle closes the gap by
  iterating (item 6).

### (3) beta-components of the EIFs (Lemmas 4, 5, 7, 8; App A)

Pooled-ATE part (phi = phi(W)):
- Lemma 4: D_beta^A = I_A^{-1} (A - g(1 given W)) phi(W) { Y - theta(W) - (A - g(1 given W)) sum_j beta_j phi_j(W) },
  with I_A = E[g(1-g)(1 given W) phi(W) phi(W)'] and theta(W) = E(Y given W). App A derives it by implicit
  differentiation. The g-score contribution is -(A - g) phi theta, which turns Y into Y - theta.
- Lemma 5: D_{Psi~} = tau_{A,beta}(W) - E tau_{A,beta}(W) + sum_j D_{beta,j}^A * E[phi_j(W)],
  so the beta-component is E[phi(W)]' D_beta^A. No separate g-component appears.

Bias part (phi = phi(W, A)):
- Lemma 7: D_beta^S = I_S^{-1} (S - Pi(1 given W,A)) phi(W,A) { Y - Q~(W,A) - (S - Pi(1 given W,A)) sum_j beta_j phi_j(W,A) },
  with I_S = E[Pi(1-Pi)(1 given W,A) phi(W,A) phi(W,A)'] and Q~(W,A) = E(Y given W,A).
- Lemma 8: D_{Psi#} = D_W + D_Pi + D_beta, where
  - D_W = Pi(0 given W,0) sum_j beta_j phi_j(W,0) - Pi(0 given W,1) sum_j beta_j phi_j(W,1) - Psi#;
  - D_Pi = [ A/g(1 given W) tau_{S,beta}(W,1) - (1-A)/g(0 given W) tau_{S,beta}(W,0) ] (S - Pi(1 given W,A)),
    with g(a given W) = P(A=a given W) on the **pooled** data;
  - D_beta = sum_j D_{beta,j}^S { E[Pi(0 given W,0) phi_j(W,0)] - E[Pi(0 given W,1) phi_j(W,1)] },
    with the expectations over W and A set to 0 or 1 inside phi_j.
- Defect: the last display of the App A proof of Lemma 8 swaps the arguments, writing
  A/g(1 given W) tau(W,0) - (1-A)/g(0 given W) tau(W,1). The line above it, Lemma 8 in Sec 5.2,
  Algorithm 1 line 14 and atmle all give the form above, so use that.
- Variance: Algorithm 1 line 18, P_n(D_{Psi~} - D_{Psi#})^2 / n.

### (4) Psi_2

The paper gives only these pieces. The estimand is in Sec 2.4 and its EIF D_{Psi2} in Lemma 1, with
the variance comparison in Sec 2.5. The proof of Lemma 1 (App A) remarks that under S independent of
W the Psi_2 gradient "changes a little", because P_{W given S=1} should then use the pooled W sample.
Sec 2.5 ends with "our results can be easily generalized to Psi_2". **No A-TMLE for Psi_2 is
derived.**

atmle computes it by reweighting with S/mean(S) (`run()` part 2, `inference()`, `get_tau_A_eic`,
`get_tau_S_eic`, `avg_over_S1 = TRUE`):
- Psi~_2 = mean(S/mean(S) * tau_A(W)) and
  Psi#_2 = mean(S/mean(S) * [(1-Pi*(1 given W,0)) tau_S(W,0) - (1-Pi*(1 given W,1)) tau_S(W,1)]).
- EIF: the W-component is S/mean(S) * (f(W) - the Psi_2 part). The beta-components use
  S/mean(S)-weighted column means of phi in place of E[phi]. The Pi-component is multiplied by
  Pi-bar(W)/mean(S), where Pi-bar(W) = P(S=1 given W) comes from a separate sl3 fit, and the Pi
  targeting clever covariates carry the same factor. The variance is var(eic_A - eic_S)/n, as for Psi.
- **[derivation]** The decomposition Psi_2 = Psi~_2 - Psi#_2 holds because Lemma 2's identity is
  pointwise in W, so any W-average works. The code's EIF has no explicit term for estimating P(S=1)
  in the S/mean(S) weight beyond the centring inside W_comp. It cannot be checked against the paper,
  which derives nothing for Psi_2.

### (5) Appendix B and Section 8 design details

I rechecked the PDF, the v2 HTML and its LaTeX. **None of these is stated anywhere**:
- the S mechanism for scenarios (a)-(d). W's law does not depend on S, so S is independent of W, but
  P(S=1) and how n splits are not given beyond "RWD = 1x/2x/3x RCT";
- the trial size at each plotted point;
- the **number of Monte Carlo replications**;
- the true Psi values;
- the working-model dictionary settings for (a)/(b).

For (c)/(d) the only statement is "HAL with a rich set of first-order spline basis functions"
(Sec 8). Nuisances were cross-fitted (Sec 7).

The positivity stress design (App B, Sec 8.1, Fig 3):
- S ~ Bern(expit(alpha(-2 + W1 + W2 + sin 2W1 + sin 2W2))), alpha in {0.5, 1}, giving
  inf P(S=1 given W) of about 0.05 and 0.003. S depends on W here, so the RCT/RWD split is random.
- U_Y ~ N(0, 0.2^2); external A ~ Bern(expit(-0.5 W1)); B = 0.2 + 2.1 W1 A.
- The Fig 3 x-axis spans total n of about 2000-4000.

**[derivation]** The truths follow from the DGPs. In S=1 the effect of A is the constant A
coefficient (B enters only through I(S=0)), so Psi = Psi_2 = 1.5 in (a), (b) and the positivity
scenario, and 4.2 in (c), (d).

### (6) atmle implementation (commit 84528088)

- **Denominator bound** 5/(sqrt(n) log n). It applies to **both** denominators: to |A - g_bar| in
  `fit_cate` for the tau_A pseudo-outcome, to |S - Pi(1 given W,A)| in `fit_cate` for the initial tau_S
  pseudo-outcome (the same function with A := S), and again to |S - Pi*| in `target_Pi` when the
  pseudo-outcome is rebuilt. The weights (A-g)^2 and (S-Pi)^2 are not bounded. Pi and Pi* are also
  clipped to [1e-3, 1-1e-3].
- **Working model**: `cv.glmnet` (lasso with intercept, gaussian, weights (A-g)^2 or (S-Pi)^2) on
  `hal9001::enumerate_basis` columns, after dropping basis columns whose support is below 1/sqrt(n).
  lambda = `lambda.min`, using the **same fold ids** as the nuisances. The tau_S design is on (W, A),
  with the A main-effect basis forced in unpenalized (`force_A = TRUE` by default). Defaults:
  max_degree 3, smoothness_orders 1, num_knots 20.
- **target_method = "tmle"** (the default) starts from the lasso coefficients at lambda.min (shrunk,
  not refit) and takes one closed-form step, beta + epsilon * I^{-1} E[phi], with
  epsilon = sum(H R)/sum(H^2), H = (A - g) phi' I^{-1} E[phi] and R the R-loss residual. This solves
  only the target-direction score. **"relaxed"** runs `glm.fit` OLS of the pseudo-outcome on the
  selected columns with the pseudo-weights. That solves all beta scores, as the paper's relaxed HAL does.
- **Pi targeting** fits a logistic submodel,
  `glm(S ~ -1 + offset(qlogis(Pi*)) + H0W + H1W, quasibinomial)`, with **two** epsilons (one per arm)
  rather than the single combined C. With `target_gwt = TRUE` (the default) the covariates are
  tau_S(W,a) I(A=a) and the weights are A/g + (1-A)/g0. With FALSE the covariates are
  I(A=a)/g(a given W) tau_S(W,a), unweighted. Controls-only data use one covariate.
- **Iteration**: `target_Pi_beta_S` alternates Pi targeting with beta_S re-targeting (rebuilding the
  pseudo-outcome and weights with Pi*). It stops when |mean EIF| <= 1e-4 sd(EIF)/(sqrt(n) log n) or
  after `max_iter` passes (default 50). The first pass uses the lasso-coefficient tau_S. Psi~ is
  targeted once. Q~, theta and g are never updated.
- **n_lambda**: an optional sequence of lambdas at or below lambda.min (larger models), each giving a
  result row. The default is 1.
- **App C CV-TMLE is not implemented.** All selection and targeting use the full sample; the folds are
  used only for nuisance learning and `cv.glmnet`.
- **Fold scheme**: V = n if n <= 30, 20 if n <= 500, 10 if n <= 1000, 5 if n <= 10000, else 3.
  `origami::make_folds` stratifies by S (gaussian) or by S x Y (binomial).
- **Nuisances are only partly cross-fitted.** With one learner, `fit_regression` trains on the full
  task and `predict(task)` returns in-sample predictions, which are not cross-fitted. With several
  learners it builds `Pipeline(Lrnr_cv(Stack), metalearner)`, whose predictions on the training task
  are out-of-fold under sl3's `Lrnr_cv` semantics (not executed here). The nuisances fit are
  g_bar = P(A=1 given W), theta = E(Y given W), Pi = P(S=1 given W,A), Pi_bar = P(S=1 given W) and
  Q_bar = E(Y given W,A), all on the pooled data.

### (7) Ref [9]: adaptive debiased machine learning (arXiv:2307.12544v2)

- Framework (Sec 2.2): a data-driven working model M_n approximates an unknown fixed oracle model M0
  that contains P0, and the estimator targets the working projection Psi_n = Psi o Pi_n. The examples
  of M0 include "the limiting selected subset" for the Lasso and M_{k0} for CV over a sieve.
- Theorem 3 (Sec 4.2): Psi_n(P0) - Psi_0(P0) = B_{n,0} + R_{n,0}, where B is second order (eq 5:
  Hellinger distance times the tangent-space approximation error).
- Theorem 4 (Sec 4.3, linear functionals of the outcome regression, under B2 and mu0 in H0):
  Psi_n(P0) - Psi(P0) = -<Proj_n(alpha) - alpha, Proj_n(mu0) - mu0>.
- Theorem 5 (Sec 5.1) assumes C1 (first-order expansion), C2 (||D_n - D_0|| = o_p(1)), C3 (empirical
  process remainder) and C4 (model-approximation error o_p(n^{-1/2})). The estimator is then
  asymptotically linear, regular and efficient for the **oracle parameter** Psi_0. Theorem 6 (Sec 5.2):
  if P0 is in M0, it is super-efficient for Psi but regular only over M0. Theorem 7 gives the local bias
  outside M0, b0(h; s) = h <s, D_0 - D_M>.
- Theorem 8 (Sec 6.2, B2-B7) and **Theorem 10 (App E.3, conditions E2-E7)** cover the partially
  linear ADML estimator psi_n = mean tau_n(W_i), where tau_n minimizes the R-loss over T_n. App E.1
  says this covers "the post-Lasso R-learner", which is exactly the Psi~ step of X90 on pooled data.
  E3 (Donsker) holds for HAL and for "Lasso-regularized regression over reproducing kernel Hilbert
  spaces" but "may fail in high-dimensional settings" without strong sparsity. E4 and E6 "typically
  require that T_n be finite-dimensional". E7 needs the product of working-model approximation errors
  to be o_p(n^{-1/2}).
- **Lasso, fixed versus growing dictionary**: no theorem is proved for a lasso selector specifically.
  Sec 4.2 says P(M_n subset of M0) -> 1 "holds under suitable conditions" for the Lasso, adaptive
  Lasso and SCAD, citing other work without proof. The one example worked in detail is marginal
  correlation screening over a **growing** dictionary of size k(n), with log k(n) = O(log n)
  (Example 5, Sec 4.3, proof in App H.4). The paper says the same mechanism "extends to other
  screening procedures, such as the lasso under suitable design conditions", again citing others.
  Remark 2 cites Zhao et al. (2020) for asymptotic determinism of Lasso working models.
  **[derivation]** For a **fixed** dictionary the theory gives valid inference for Psi_0, the
  projection onto the limiting selected span. That equals Psi only if tau0 lies in the span
  (mu0 in H0). A growing dictionary is what lets E6 and E7 hold nonparametrically.
- Psi# is not a linear functional of the outcome regression alone (it multiplies tau_S by
  Pi(0 given W,a)), so Theorems 8 and 10 do not cover it directly. Only the general Theorems 3, 5
  and 6 apply.
- Ref [9]'s own simulations use relaxed HAL working models, implemented in the R package `causalHAL`
  (Sec 7.1). I did not read that package.

## Third read (publication status, Karim 2026)

Third session, 2026-11-05.

### (1) Journal version: JCI 2026

**The article exists.** doi:10.1515/jci-2024-0025 resolves to De Gruyter Brill. Crossref metadata
(api.crossref.org, 2026-11-05) gives:
- title "Adaptive-TMLE for the average treatment effect based on randomized controlled trial
  augmented with real-world data";
- authors van der Laan, Qiu, Tarp, van der Laan;
- *Journal of Causal Inference* vol 14, issue 1, article number 20240025;
- published in print 2026-01-23 and online 2026-02-02;
- licence CC BY 4.0, funder Novo Nordisk.

OpenAlex records it as gold open access, with the arXiv version as the submitted version.
`docs/references.md` in cleverly-tmle (PR #493) is right, and the first read's "no journal
version" was wrong. That statement is corrected at the top of this file.

**The full text was not read.** The publisher's site answers automated requests with a bot check
(HTTP 202, empty body), and getting around it was refused. So **no locator comparison with arXiv
v2 was possible**. Here is what can be said without the text:
- The Crossref reference list has 39 entries, in the same order as arXiv v2's 39. It includes
  [9] = adaptive debiased ML, [18] = Dang et al. ES-CVTMLE, [38] = Hubbard et al., and
  [39] = Wang et al. Reference numbers are therefore unchanged.
- The Crossref abstract opens with the same text as the v2 abstract.

Until someone reads the journal PDF, a doc citing a section, lemma, theorem, algorithm or appendix
should cite the DOI for the paper and give the locator as "arXiv:2405.07186v2, Sec X". It should not
assume the journal numbering matches.

To finish this item, save the PDF from https://doi.org/10.1515/jci-2024-0025 by hand into
`cleverly-references\X90\jci\`. A later read can then compare sections 2-10, Lemmas 1-8,
Theorems 1-3, Algorithm 1 and Appendices A-D.

### (2) Karim (2026), arXiv:2607.02787

The paper exists. Its actual title is "When Does Trial-Real-World Data Fusion Improve Precision?
Model Auditing and Selection-Aware Inference for Adaptive-TMLE". The author is M. Ehsan Karim
(UBC), and the version read is **v2** (2026-07-28; v1 2026-07-02). It is a preprint. The file is
`cleverly-references\X90\karim\2607.02787.pdf`. The code is `ehsanx/atmle-efficiency` (MIT, head
`64a21a5f39afbb15ab176c93ce1c9187b04a233b`), which vendors atmle `Version: 0.1.1` inside each
compute bundle. The Web Appendices (A-G) are supplementary material and were **not** read; the main
text points to them for the estimator defaults, the DGPs and the SE-method definitions.

**Setting (Sec 2).** O = (S, W, A, Y). The estimand is the **trial-population ATE**
E[Y(1) - Y(0) given S=1], i.e. Psi_2, computed as atmle's "average over S=1" (S/mean(S) reweighting).
In the main DGPs the effect is homogeneous and enrollment is completely at random, so Psi and Psi_2
coincide. Karim states trial-enrollment positivity as **two-sided**, 0 < P(S=1 given W) < 1, and
for two-arm external data also requires P(A=1 given S=0, W) in (0,1).

**Estimator studied (Sec 3.1).** The atmle package itself: the full-sample Algorithm 1 form with
iterated (Pi, tau_S) fluctuations and a single tau_A fluctuation, R-learner working models on a
lasso-screened HAL basis refit unpenalized, and the treatment main-effect basis forced into tau_S.
It is **not** the App C adaptive CV-TMLE. Nuisances are main-terms GLMs by default, with HAL at
5 knots. The variance is the empirical influence-curve variance of D = D_A - D_S.

**DGP (Sec 4.1).** It is the paper's scenario (a)/(b) frame:
- Y = 2.5 + 0.9W1 + 1.1W2 + 2.7W3 + 1.5A + U_Y + 1{S=0} B; trial P(A=1) = 0.67; external A ~ expit(0.5 W1);
  true ATE 1.5.
- The bias B = m s(W,A)/sd0(s), with magnitude m in {0, 0.5, 1, 2, 4} (bias SD in residual-SD units)
  and shape linear, interaction or wiggly, giving 15 cells.
- n_rct = n_ext = 250 in the main grid; ladders n_rct in {250, 400, 800, 1600}; the external
  multiple ranges over 1x-3x.
- The efficiency reference is a correctly specified, cross-fitted main-terms GLM AIPW on the trial.

**Coverage of A-TMLE's own ATE interval.**
- Main grid (random enrollment): 95% Wald coverage **0.936-0.970** over 15 cells at n_rct = 250,
  B = 1000 (Sec 4.3, Table 5), and 0.926-0.986 on the reference panel up to n_rct = 800 (Table 6).
- Selective enrollment (Sec 4.5, Table 7), with S ~ Bern(Pi(W)) where 1.4% of the W-mass has
  Pi(W) outside [0.05, 0.95]:
  - The **wiggly surface at m = 4** drops from 0.81 to 0.73, 0.64 and **0.47** at n_total = 500, 800,
    1600 and 3200 with GLM nuisances, a persistent relative bias of about -13% while the SD
    shrinks at root-n.
  - With a Super Learner nuisance fit (GLM, MARS, GAM, HAL) the same data give 0.91, 0.91, 0.94
    and 0.94.
  - At n_total = 3200 under random enrollment the same surface gives 0.97.
  - More HAL knots (5 to 20) and relaxing lambda (n_lambda 1-5) do not restore coverage (0.50-0.70).
  - Karim's diagnosis: a misspecified theta enters the R-learner pseudo-outcome
    (Y - theta)/(A - g), which makes the working-model approximation error first order.

**What the block jackknife is for.** It is **not** an ATE interval. Karim's "selection-aware"
problem is inference on the **efficiency gain** R = var(D_rct)/var(D_atmle), a data-adaptive
estimand, with SEs for log R (Sec 3.3, 4.6, Table 8; B = 500 per cell, 7,500 datasets):

| method | coverage of R against a fixed truth |
| --- | --- |
| naive IF-SE | 0.70-0.87 (about 0.28 in large-n no-bias cells) |
| cross-fit | 0.15-0.52 |
| ridge variants | 0.00-0.84 |
| CV-TMLE | 0.18-0.51 |
| HulC | 0.07-0.57 |
| delete-a-fold block jackknife | 0.984-0.998, conservative (SE/MC-SD 1.6-2.2) |

The block jackknife uses **S-stratified folds, deletes one fold, re-runs atmle including working-
model reselection, and centres on the full-data gain**. Karim says consistency of the jackknife
"is not established". His CV-TMLE comparator is his own reconstruction (`se_methods.R`): it
re-solves one epsilon for tau_A and one for tau_S on each held-out fold, refitting GLM nuisances on
the training fold. It is not the paper's App C.

**Recommendation (Sec 3.2).** Report R with its block-jackknife interval, and claim an efficiency
gain over the RCT-only analysis only when overlap is adequate and the lower jackknife limit
exceeds 1. In the six real-data fusions only one clears this, marginally.

**[derivation] Relevance to X90.**
- A-TMLE's own Wald interval for the ATE was near nominal under random enrollment. The documented
  failure needs selective enrollment, a non-decaying large bias and misspecified (GLM) nuisances.
  This supports flexible nuisances and a W-dependent-enrollment, large-bias cell in X90's study.
- The jackknife result concerns a claim cleverly need not make (an efficiency-gain ratio). If X90
  reports a gain over the trial-only estimator, it should not attach a naive IF interval to it.
- Karim's CV-TMLE failure is for the gain ratio under his reconstruction. It does not test App C
  for the ATE.
