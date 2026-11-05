# X90 source read: adaptive TMLE for an RCT augmented with real-world data (research session on Eric's machine, 2026-11-05)

First-hand read of M. van der Laan, S. Qiu, J. M. Tarp and L. van der Laan, "Adaptive-TMLE for the
Average Treatment Effect based on Randomized Controlled Trial Augmented with Real-World Data",
arXiv:2405.07186 **v2** (posted 2025-01-18; v1 2024-05-12). Files on Eric's machine:
`cleverly-references\X90\` (`2405.07186.pdf` = v2, `2405.07186v2.html`, text extract `x90u.txt`).
Released code read at the commit named in section 8.

Citation status: **preprint**. No journal named anywhere (arXiv comments empty; the Berkeley CTML
listing says "Journal Article" with no venue; web search 2026-11-05). Locators are v2's. Docs must
cite `arXiv:2405.07186v2` and not present it as peer reviewed. The general A-TMLE theory it rests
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
